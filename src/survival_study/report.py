"""Render the survival study as Markdown and standalone HTML.

Structure: headline findings -> per-cohort headline tables ->
per-launchpad notes -> Methodology -> Data gaps. Every percentage is
printed next to its sample size. Unavailable data is stated
explicitly — never estimated silently.
"""
from __future__ import annotations

import html

from . import mathx

DISCLAIMER = ("This report is generated automatically from public API data "
              "for research purposes only. It is **not financial advice**. "
              "Survival rates describe the sampled pools only; they are "
              "not a census of every token launched on Solana.")

ATTRIBUTION = "Data attribution: CoinGecko API (https://www.coingecko.com/en/api)"

SURVIVAL_DEF = (
    f"a pool counts as **alive** at check time if its reserve is at least "
    f"${mathx.ALIVE_RESERVE_USD:,.0f} and it traded in the last 24 hours "
    f"(h24 volume > $0). The strict variant requires a reserve of at least "
    f"${mathx.STRICT_RESERVE_USD:,.0f} (and h24 volume > $0). Both "
    f"thresholds are editorial choices of this study, not CoinGecko's.")


def _usd(v) -> str:
    if v is None:
        return "unavailable"
    try:
        f = float(v)
    except (TypeError, ValueError):
        return "unavailable"
    if f != 0 and abs(f) < 0.01:
        return "$" + f"{f:.8f}".rstrip("0")
    return f"${f:,.2f}" if abs(f) < 1000 else f"${f:,.0f}"


def _pct(v) -> str:
    return "unavailable" if v is None else f"{float(v):.1f}%"


def _ranked_groups(cohort: dict) -> list:
    """(label, summary) pairs, best survival first, Other/unknown last."""
    named = [(k, v) for k, v in cohort.get("groups", {}).items()
             if k != mathx.OTHER_LABEL]
    other = [(k, v) for k, v in cohort.get("groups", {}).items()
             if k == mathx.OTHER_LABEL]
    named.sort(key=lambda kv: (kv[1].get("alive_pct") is not None,
                               kv[1].get("alive_pct") or 0), reverse=True)
    return named + other


def headline_findings(facts: dict) -> list:
    lines = []
    for key, cohort in facts.get("cohorts", {}).items():
        t = cohort.get("totals", {})
        if cohort.get("errors") and not cohort.get("groups"):
            lines.append(
                f"- **{cohort['label']}**: unavailable — the cohort query "
                f"failed (see Data gaps).")
            continue
        if t.get("alive_pct") is None:
            lines.append(
                f"- **{cohort['label']}**: no usable pools in the sample.")
            continue
        lines.append(
            f"- **{cohort['label']}** (pools created "
            f"{cohort['window_days'][0]}–{cohort['window_days'][1]} days "
            f"before the check): **{_pct(t['alive_pct'])}** of sampled "
            f"pools are still alive ({t['alive']} of {t['known']} pools "
            f"with known status, from {cohort['sampled_total']} sampled); "
            f"{_pct(t['alive_strict_pct'])} clear the strict "
            f"${mathx.STRICT_RESERVE_USD:,.0f}-reserve bar.")
        ranked = [(k, v) for k, v in _ranked_groups(cohort)
                  if k != mathx.OTHER_LABEL and v.get("alive_pct") is not None]
        if len(ranked) >= 2:
            best, worst = ranked[0], ranked[-1]
            lines.append(
                f"  - By launchpad in this cohort: **{best[0]}** survives "
                f"best at {_pct(best[1]['alive_pct'])} "
                f"(n={best[1]['known']}); **{worst[0]}** is lowest at "
                f"{_pct(worst[1]['alive_pct'])} (n={worst[1]['known']}).")
    return lines


def _cohort_section(key: str, cohort: dict) -> list:
    lines = [f"## {cohort['label']} — pools created "
             f"{cohort['window_days'][0]}–{cohort['window_days'][1]} days ago",
             "",
             f"Source endpoint: `{cohort['endpoint']}` (paginated; "
             f"{cohort.get('pages_used', cohort['pages_fetched'])} pages "
             f"used, {cohort['pages_fetched']} of them fetched live this "
             f"run and the rest read from the same-day response cache, "
             f"{cohort['fetched_total']} pools returned, "
             f"{cohort['in_window']} inside the window after client-side "
             f"re-bucketing, {cohort['sampled_total']} after the "
             f"per-launchpad sample cap).",
             ""]
    if cohort.get("sample_created_range"):
        lo, hi = cohort["sample_created_range"]
        lines += [f"Sampled pools were created between {lo} and {hi} — "
                  f"the newest slice of the window (see Methodology).",
                  ""]
    if not cohort.get("groups"):
        lines.append("No usable data for this cohort (see Data gaps).")
        return lines
    lines += ["| Launchpad (pool DEX) | Pools sampled | Alive | Alive % | "
              "Alive % (strict) | Median survivor reserve | Largest survivor |",
              "|---|---|---|---|---|---|---|"]
    for label, g in _ranked_groups(cohort):
        largest = g.get("largest_survivor")
        largest_txt = ("—" if not largest else
                       f"{largest.get('name') or largest.get('address')} "
                       f"({_usd(largest.get('reserve_usd'))})")
        lines.append(
            f"| {label} | {g['sampled']} | {g['alive']} | "
            f"{_pct(g['alive_pct'])} | {_pct(g['alive_strict_pct'])} | "
            f"{_usd(g['median_survivor_reserve'])} | {largest_txt} |")
    t = cohort["totals"]
    lines.append(
        f"| **All sampled** | **{t['sampled']}** | **{t['alive']}** | "
        f"**{_pct(t['alive_pct'])}** | **{_pct(t['alive_strict_pct'])}** | "
        f"**{_usd(t['median_survivor_reserve'])}** | — |")
    lines += ["", "### Per-launchpad notes", ""]
    for label, g in _ranked_groups(cohort):
        note = (f"- **{label}**: {g['alive']} of {g['known']} pools with "
                f"known status alive ({_pct(g['alive_pct'])}); strict "
                f"{_pct(g['alive_strict_pct'])}.")
        if g.get("unknown"):
            note += (f" {g['unknown']} sampled pool(s) had no reserve/"
                     f"volume data and were excluded from the rates.")
        lines.append(note)
    if cohort.get("folded_groups"):
        lines.append(
            "- Folded into Other / unknown (below the "
            f"minimum group size): {', '.join(cohort['folded_groups'])}.")
    return lines


def _methodology(facts: dict) -> list:
    lines = ["## Methodology", "",
             f"- Check time: {facts['generated_at']} (all ages and the "
             f"survival test are as of this moment).",
             f"- Survival definition: {SURVIVAL_DEF}",
             "- Cohort intake: CoinGecko Onchain **megafilter** "
             "(`GET /onchain/pools/megafilter`, Analyst tier), "
             "`networks=solana`, sorted by `pool_created_at_desc`, with "
             "the pool-age bounds `pool_created_hour_min/max` set to each "
             "cohort window (7–14 and 30–37 days, in hours). The age "
             "filter is approximate, so every returned pool was "
             "re-bucketed client-side by its `pool_created_at` "
             "timestamp; pools outside both windows were excluded.",
             f"- Pagination: at most {facts['max_pages']} pages per "
             "cohort, stopping at the first empty page. Because results "
             "are sorted newest-first, **the sample is the most recently "
             "created slice of each window, not a random draw** — read "
             "the rates as 'of the sampled pools', never as a census.",
             f"- Sample caps: at most {facts['sample_cap']} pools per "
             f"launchpad per cohort; launchpads with fewer than "
             f"{facts['min_group']} sampled pools are folded into "
             "'Other / unknown'. Raw API responses are cached locally "
             "(git-ignored) so the study is reproducible from the same "
             "snapshot.",
             "- Launchpad attribution: a pool is attributed to the DEX "
             "reported in its CoinGecko `dex` relationship (Pump.fun, "
             "PumpSwap, Raydium, …). That is a fact about where the "
             "*pool* sits, and only an inference about where the *token* "
             "was launched: a PumpSwap pool, for example, is normally "
             "created when a Pump.fun bonding-curve token graduates, "
             "and a new Raydium or Orca pool is usually a new pair for "
             "an existing token rather than a launch at all. The tables "
             "say 'launchpad (pool DEX)' for exactly this reason.",
             "- Current reserve and h24 volume come from the same "
             "megafilter response that enumerated the pool — survival is "
             "tested against the pool's state at check time, not at a "
             "later re-fetch.",
             "- Percentages use pools with known status as the "
             "denominator; pools missing reserve or volume data are "
             "counted separately in the notes, never silently dropped "
             "or counted as dead.",
             "- Index survivorship: the megafilter can only return "
             "pools still present in the CoinGecko/GeckoTerminal index "
             "at check time. If pools that died completely are dropped "
             "from the index, they vanish from the denominator — which "
             "would bias survival upward, more so for the older cohort. "
             "This may partly explain why the 30-day rates read higher "
             "than the 7-day rates; the two cohorts also differ in "
             "venue mix and in the width of the sampled slice. Read "
             "them as two snapshots, not as points on one survival "
             "curve.",
             "- Reserve figures are CoinGecko's computed `reserve_in_usd` "
             "(pool balances x reported token price). For pools whose "
             "base token merely shares a famous ticker (QNT, HYPE, HBAR "
             "namesakes on Solana), that price can be spoofed, producing "
             "reserves in the billions against a few dollars of daily "
             "volume. Groups where this materially distorts the figures "
             "are flagged in Data gaps; the study reports the API "
             "figures as-is and flags them rather than silently "
             "rewriting them.",
             ""]
    return lines


def render_markdown(facts: dict) -> str:
    lines = ["# Launchpad Survival Study — Solana",
             "",
             "Of the pools created on Solana launch venues in a window, "
             "how many still have real liquidity 7 and 30 days later — "
             "by launchpad.",
             "",
             f"- Generated: {facts['generated_at']}",
             f"- {ATTRIBUTION}",
             "",
             "## Headline findings",
             ""]
    lines += headline_findings(facts)
    lines.append("")
    for key, cohort in facts.get("cohorts", {}).items():
        lines += _cohort_section(key, cohort)
        lines.append("")
    lines += _methodology(facts)
    lines += ["## Data gaps", ""]
    gaps = list(facts.get("errors", []))
    for cohort in facts.get("cohorts", {}).values():
        gaps += cohort.get("quality_flags", [])
    for cohort in facts.get("cohorts", {}).values():
        for label, g in cohort.get("groups", {}).items():
            if g.get("unknown"):
                gaps.append(
                    f"{cohort['label']} / {label}: {g['unknown']} sampled "
                    f"pool(s) missing reserve or h24 volume; excluded "
                    f"from survival rates.")
    if gaps:
        for g in gaps:
            lines.append(f"- {g}")
    else:
        lines.append("- None: every planned endpoint returned data.")
    lines += ["", "---", "", DISCLAIMER, ""]
    return "\n".join(lines)


def render_html(markdown_text: str, title: str) -> str:
    # Minimal, dependency-free Markdown -> HTML for the subset we emit
    # (same approach as the sibling lp-planner report renderer).
    body, in_table = [], False
    for line in markdown_text.splitlines():
        s = line.strip()
        if s.startswith("|") and s.endswith("|"):
            cells = [c.strip() for c in s.strip("|").split("|")]
            if all(set(c) <= set("-: ") for c in cells):
                continue
            tag = "th" if not in_table else "td"
            if not in_table:
                body.append("<table>"); in_table = True
            body.append("<tr>" + "".join(f"<{tag}>{html.escape(c)}</{tag}>" for c in cells) + "</tr>")
            continue
        if in_table:
            body.append("</table>"); in_table = False
        if s.startswith("# "):
            body.append(f"<h1>{html.escape(s[2:])}</h1>")
        elif s.startswith("## "):
            body.append(f"<h2>{html.escape(s[3:])}</h2>")
        elif s.startswith("### "):
            body.append(f"<h3>{html.escape(s[4:])}</h3>")
        elif s.startswith("- "):
            body.append(f"<p>• {html.escape(s[2:])}</p>")
        elif s in ("", "---"):
            continue
        else:
            body.append(f"<p>{html.escape(s)}</p>")
    if in_table:
        body.append("</table>")
    css = ("body{font-family:system-ui,sans-serif;max-width:860px;margin:2rem auto;padding:0 1rem}"
           "table{border-collapse:collapse}td,th{border:1px solid #ccc;padding:4px 8px;text-align:left}")
    return ("<!doctype html><html lang='en'><head><meta charset='utf-8'>"
            f"<title>{html.escape(title)}</title>"
            f"<style>{css}</style></head><body>" + "\n".join(body) + "</body></html>\n")
