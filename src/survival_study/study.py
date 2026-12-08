"""Study orchestration: enumerate cohort pools via the CoinGecko
Onchain megafilter -> attribute -> classify -> aggregate.

Methodology in one paragraph: for each cohort window (pool age at
check time), the megafilter is queried with `pool_created_hour_min/max`
age bounds, sorted by `pool_created_at_desc`, and paginated up to a
page cap. The sample is therefore the *most recently created* slice of
each window, not a random draw — the report says so. Pools are then
re-bucketed client-side by their `pool_created_at` timestamp (the API
age filter is treated as approximate), capped per launchpad, and
classified with the survival rule in mathx.py. Every failure is
recorded and rendered in the report's Data gaps — nothing is invented.
"""
from __future__ import annotations

import json
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from . import mathx
from .client import ApiError, CoinGeckoClient

NETWORK = "solana"
OTHER_LABEL = mathx.OTHER_LABEL

# DEX id (as reported by CoinGecko Onchain) -> display label.
# Attribution is by the DEX the pool sits on — see the report's
# Methodology for what that does and does not mean.
DEX_LABELS = {
    "pump-fun": "Pump.fun",
    "pumpswap": "PumpSwap",
    "raydium": "Raydium",
    "raydium-clmm": "Raydium CLMM",
    "raydium-cpmm": "Raydium CPMM",
    "raydium-launchlab": "Raydium LaunchLab",
    "orca": "Orca",
    "meteora": "Meteora",
    "meteora-dbc": "Meteora DBC",
    "meteora-damm-v2": "Meteora DAMM v2",
    "meteora-dlmm": "Meteora DLMM",
    "moonshot": "Moonshot",
    "letsbonkfun": "LetsBonk",
    "letsbonk": "LetsBonk",
    "believe": "Believe",
    "jup-studio": "Jupiter Studio",
    "fluxbeam": "FluxBeam",
    "invariant": "Invariant",
    "phoenix": "Phoenix",
    "saber": "Saber",
}


def _f(v) -> Optional[float]:
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def endpoint_str(hour_min: int, hour_max: int, page: int) -> str:
    return ("GET /onchain/pools/megafilter?networks=solana"
            f"&pool_created_hour_min={hour_min}&pool_created_hour_max={hour_max}"
            f"&sort=pool_created_at_desc&page={page}")


def parse_page(resp: dict) -> list:
    """Extract pool records from one megafilter response page."""
    included = {item.get("id"): item for item in resp.get("included", [])}
    out = []
    for item in resp.get("data", []) or []:
        a = item.get("attributes") or {}
        rel = item.get("relationships") or {}
        dex_id = ((rel.get("dex") or {}).get("data") or {}).get("id")
        dex_name = None
        if dex_id and dex_id in included:
            dex_name = ((included[dex_id].get("attributes") or {}).get("name"))
        vol = a.get("volume_usd") if isinstance(a.get("volume_usd"), dict) else {}
        reserve = _f(a.get("reserve_in_usd"))
        h24 = _f(vol.get("h24"))
        out.append({
            "name": a.get("name"),
            "address": a.get("address"),
            "created_ts": mathx.parse_ts(a.get("pool_created_at")),
            "dex_id": dex_id,
            "dex_label": DEX_LABELS.get(dex_id) or dex_name or dex_id,
            "reserve_usd": reserve,
            "volume_h24_usd": h24,
            "status": mathx.classify(reserve, h24),
        })
    return out


def _load_cache(path: Path):
    try:
        return json.loads(path.read_text())
    except (OSError, ValueError):
        return None


def fetch_cohort(cg: CoinGeckoClient, cohort_key: str, now_ts: float, *,
                 cache_dir: Optional[Path] = None, max_pages: int = 60,
                 page_delay: float = 1.0, refresh: bool = False) -> dict:
    """Fetch and bucket one cohort. Returns pools + fetch metadata."""
    _label, lo_days, hi_days = mathx.COHORTS[cohort_key]
    hour_min, hour_max = lo_days * 24, hi_days * 24
    pools, errors = [], []
    pages_fetched = 0
    pages_used = 0
    fetched_total = 0
    for page in range(1, max_pages + 1):
        resp = None
        cache_path = (cache_dir / f"megafilter-{cohort_key}-p{page}.json"
                      if cache_dir else None)
        if cache_path and not refresh:
            resp = _load_cache(cache_path)
        if resp is not None:
            pages_used += 1
        if resp is None:
            try:
                resp = cg.onchain_megafilter(hour_min=hour_min,
                                             hour_max=hour_max, page=page)
            except ApiError as exc:
                errors.append(
                    f"Cohort {cohort_key}, page {page}: {exc.endpoint} "
                    f"returned HTTP {exc.status}: {exc.message[:160]}")
                break
            pages_fetched += 1
            pages_used += 1
            if cache_path:
                cache_path.parent.mkdir(parents=True, exist_ok=True)
                cache_path.write_text(json.dumps(resp))
            if page_delay:
                time.sleep(page_delay)
        rows = parse_page(resp)
        if not rows:
            break
        fetched_total += len(rows)
        for row in rows:
            if row["created_ts"] is None:
                continue
            if mathx.cohort_for(row["created_ts"], now_ts) == cohort_key:
                pools.append(row)
    return {"pools": pools, "errors": errors,
            "pages_fetched": pages_fetched, "pages_used": pages_used,
            "fetched_total": fetched_total,
            "hour_min": hour_min, "hour_max": hour_max,
            "endpoint": endpoint_str(hour_min, hour_max, 1)}


def _cap_per_launchpad(pools: list, cap: int) -> list:
    seen: dict = {}
    out = []
    for p in pools:
        key = p.get("dex_label") or OTHER_LABEL
        seen[key] = seen.get(key, 0) + 1
        if seen[key] <= cap:
            out.append(p)
    return out


def _aggregate(pools: list, min_group: int) -> tuple:
    """Group by launchpad label; fold small groups into Other/unknown."""
    groups: dict = {}
    for p in pools:
        groups.setdefault(p.get("dex_label") or OTHER_LABEL, []).append(p)
    folded_names, folded_pools = [], []
    summaries = {}
    for label, rows in groups.items():
        if label != OTHER_LABEL and len(rows) < min_group:
            folded_names.append(f"{label} (n={len(rows)})")
            folded_pools.extend(rows)
        else:
            summaries[label] = mathx.summarise_group(rows)
    other = list(groups.get(OTHER_LABEL, [])) + folded_pools
    if other:
        summaries[OTHER_LABEL] = mathx.summarise_group(other)
    return summaries, folded_names


def run_study(cg: CoinGeckoClient, *, now_ts: Optional[float] = None,
              cache_dir: Optional[Path] = None, max_pages: int = 60,
              sample_cap: int = 200, min_group: int = 10,
              page_delay: float = 1.0, refresh: bool = False) -> dict:
    """Run the full study. Returns the facts dict consumed by report.py."""
    now_ts = now_ts if now_ts is not None else time.time()
    facts: dict = {
        "generated_at": datetime.fromtimestamp(now_ts, tz=timezone.utc)
                        .strftime("%Y-%m-%d %H:%M UTC"),
        "now_ts": now_ts,
        "sample_cap": sample_cap, "min_group": min_group,
        "max_pages": max_pages,
        "cohorts": {}, "errors": [],
    }
    for key in mathx.COHORTS:
        got = fetch_cohort(cg, key, now_ts, cache_dir=cache_dir,
                           max_pages=max_pages, page_delay=page_delay,
                           refresh=refresh)
        facts["errors"] += got["errors"]
        sampled = _cap_per_launchpad(got["pools"], sample_cap)
        summaries, folded = _aggregate(sampled, min_group)
        totals = mathx.summarise_group(sampled)
        quality_flags = []
        for label, g in summaries.items():
            med = g.get("median_survivor_reserve")
            if med is not None and med > 1_000_000:
                big = g.get("largest_survivor") or {}
                quality_flags.append(
                    f"{mathx.COHORTS[key][0]} / {label}: median survivor "
                    f"reserve is ${med:,.0f} and the largest survivor "
                    f"({big.get('name') or big.get('address')}) reports a "
                    f"reserve of ${float(big.get('reserve_usd') or 0):,.0f}. "
                    "Reserves this large, on pools for same-name tokens "
                    "with minimal daily volume, are CoinGecko's computed "
                    "figure (balances x reported price) and are not "
                    "credible as real, withdrawable liquidity — treat "
                    "this group's median-reserve and strict-rate figures "
                    "as inflated by spoofed prices.")
        created = [p["created_ts"] for p in sampled
                   if p.get("created_ts") is not None]
        fmt = "%Y-%m-%d %H:%M UTC"
        created_range = (
            (datetime.fromtimestamp(min(created), tz=timezone.utc).strftime(fmt),
             datetime.fromtimestamp(max(created), tz=timezone.utc).strftime(fmt))
            if created else None)
        facts["cohorts"][key] = {
            "label": mathx.COHORTS[key][0],
            "window_days": (mathx.COHORTS[key][1], mathx.COHORTS[key][2]),
            "endpoint": got["endpoint"],
            "pages_fetched": got["pages_fetched"],
            "pages_used": got["pages_used"],
            "fetched_total": got["fetched_total"],
            "in_window": len(got["pools"]),
            "sampled_total": len(sampled),
            "sample_created_range": created_range,
            "folded_groups": folded,
            "groups": summaries,
            "totals": totals,
            "quality_flags": quality_flags,
            "errors": got["errors"],
        }
    return facts
