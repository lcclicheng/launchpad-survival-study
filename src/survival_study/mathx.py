"""Pure functions for the survival study: cohort bucketing, survival
classification, medians and per-group aggregation.

No I/O here — everything is unit-testable offline.

Survival definition (editorial choice, printed in every report):
- "alive": reserve_in_usd >= ALIVE_RESERVE_USD and h24 volume > 0.
- "alive (strict)": reserve_in_usd >= STRICT_RESERVE_USD and h24 volume > 0.
A pool whose reserve or h24 volume is missing has status "unknown" and
is excluded from both the numerator and the denominator of the rates.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Optional

OTHER_LABEL = "Other / unknown"

ALIVE_RESERVE_USD = 1_000.0
STRICT_RESERVE_USD = 10_000.0
DAY = 86_400

# Cohort windows, in days of pool age at check time.
# key -> (label, min_age_days, max_age_days)
COHORTS = {
    "d30": ("30-day cohort", 30, 37),
    "d7": ("7-day cohort", 7, 14),
}


def parse_ts(value) -> Optional[float]:
    """Parse an ISO-8601 timestamp (or epoch seconds) to epoch seconds."""
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    s = str(value).strip()
    if not s:
        return None
    try:
        return float(s)
    except ValueError:
        pass
    try:
        dt = datetime.fromisoformat(s.replace("Z", "+00:00"))
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.timestamp()


def cohort_for(created_ts: float, now_ts: float) -> Optional[str]:
    """Return the cohort key a pool belongs to, by age at check time.

    Boundaries are inclusive on both ends; the windows do not overlap,
    so a pool lands in at most one cohort.
    """
    age_days = (now_ts - created_ts) / DAY
    for key, (_label, lo, hi) in COHORTS.items():
        if lo <= age_days <= hi:
            return key
    return None


def classify(reserve_usd, volume_h24_usd) -> str:
    """Survival status of one pool: 'alive', 'alive_strict', 'dead' or
    'unknown' (missing inputs). 'alive_strict' implies the strict bar."""
    if reserve_usd is None or volume_h24_usd is None:
        return "unknown"
    if volume_h24_usd <= 0:
        return "dead"
    if reserve_usd >= STRICT_RESERVE_USD:
        return "alive_strict"
    if reserve_usd >= ALIVE_RESERVE_USD:
        return "alive"
    return "dead"


def median(values) -> Optional[float]:
    vals = sorted(v for v in values if v is not None)
    if not vals:
        return None
    n = len(vals)
    mid = n // 2
    if n % 2:
        return float(vals[mid])
    return (float(vals[mid - 1]) + float(vals[mid])) / 2.0


def summarise_group(pools: list) -> dict:
    """Aggregate one (cohort, launchpad) group of pool records.

    Each record is a dict with keys: name, address, reserve_usd,
    volume_h24_usd, status (from classify()).
    """
    known = [p for p in pools if p.get("status") != "unknown"]
    alive = [p for p in known if p.get("status") in ("alive", "alive_strict")]
    strict = [p for p in known if p.get("status") == "alive_strict"]
    largest = None
    for p in alive:
        if p.get("reserve_usd") is not None and (
                largest is None or p["reserve_usd"] > largest["reserve_usd"]):
            largest = p
    n = len(known)
    return {
        "sampled": len(pools),
        "known": n,
        "unknown": len(pools) - n,
        "alive": len(alive),
        "alive_pct": (100.0 * len(alive) / n) if n else None,
        "alive_strict": len(strict),
        "alive_strict_pct": (100.0 * len(strict) / n) if n else None,
        "median_survivor_reserve": median([p.get("reserve_usd") for p in alive]),
        "largest_survivor": (
            {"name": largest.get("name"), "address": largest.get("address"),
             "reserve_usd": largest.get("reserve_usd")} if largest else None),
    }
