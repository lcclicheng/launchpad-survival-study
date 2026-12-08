# Launchpad Survival Study

**How many Solana launchpad tokens are still alive a week later? We
checked. Almost none of them.**

Everyone quotes launchpad volume. Nobody quotes the denominator: of
all the pools created on Solana's launch venues, how many still have
real liquidity 7 and 30 days later? This study enumerates two cohorts
of Solana pools through CoinGecko's Onchain **megafilter** (Analyst
tier), attributes each pool to its venue, and tests every sampled pool
against a printed survival rule — reserve ≥ $1,000 **and** at least
one trade in the last 24 hours — with a stricter $10,000-reserve
variant as a sensitivity line. The output is a Markdown + HTML report
in which **every percentage is printed next to its sample size** and
every figure names the endpoint it came from.

Built for the **CoinGecko × Superteam "Long Tail" Hackathon —
Analytics, Data & Media track** (December 2026). This is a new project
built from scratch during the hackathon window (from 1 Dec 2026); it
is a different project from the Token Due-Diligence Agent (AI Agents
track) and the LP Position Planner (Trading track) entered in the
same hackathon.

**Demo video:** https://www.youtube.com/watch?v=ygOuGVY1wWk

## Headline findings (live run, 8 Dec 2026, Analyst key)

Full report: `examples/survival-study.md`.

- **7-day cohort — 1.4% alive.** Of 568 sampled pools created 7–14
  days before the check (the sample is the newest slice of the
  window: pools created 1 Dec 2026, 10:47–12:50 UTC), only **8** still
  had ≥ $1,000 of reserve and any trade in the last 24 hours.
  **None** cleared the strict $10,000 bar. Pump.fun: **1 of 200**
  sampled pools alive (0.5%). PumpSwap: 5 of 114 (4.4%). Meteora
  DAMM v2: **0 of 190**.
- **30-day cohort — 25.7% alive.** Of 738 sampled pools created 30–37
  days before the check (created 5–8 Nov 2026), **181 of 703** pools
  with known status were alive; 7.5% cleared the strict bar.
  Pump.fun improved to 15.5% (31 of 200), PumpSwap to 28.0% (56 of
  200) — but read the caveats below before quoting the contrast.
- **Venue spread is enormous.** In the 30-day cohort, Raydium CLMM
  pools read 71.1% alive (n=38) while Bags.fm read 4.5% (n=22) — and
  the CLMM figure itself carries a data-quality flag (next section).

### Read this before quoting the numbers

The study flags its own weaknesses in the report; the big three:

1. **The samples are slices, not censuses.** Megafilter sorts by
   creation time, newest first, and the study caps pagination — so
   each cohort sample is the most recently created slice of its
   window (for the 7-day cohort, a ~2-hour slice of 1 Dec). Rates are
   "of the sampled pools", always with n printed.
2. **Index survivorship may inflate the 30-day rates.** Pools the
   index has dropped entirely can't be sampled; if dropped pools are
   disproportionately dead, older cohorts look healthier than they
   were. The 7-day vs 30-day gap is therefore **not** a survival
   curve — the cohorts also differ in venue mix.
3. **Some reserves are spoofed.** A cluster of Raydium CLMM pools
   named after major cross-chain tokens (QNT, HYPE, HBAR namesakes)
   reports reserves in the *billions* against ~$54 of daily volume —
   CoinGecko's computed `reserve_in_usd` (balances × reported price)
   with a manipulated price. The report keeps the API figures and
   flags the group in Data gaps rather than silently rewriting them;
   CLMM's median-survivor-reserve ($39.4M) and strict rate should be
   read as inflated.

## Quick start (judges: this is all you need)

```bash
git clone <this-repo-url>
cd survival-study
python3 -m venv .venv && source .venv/bin/activate   # Python 3.11+
pip install -r requirements.txt
cp .env.example .env   # fill in COINGECKO_API_KEY (megafilter needs Analyst tier or above)
# Pro / Analyst keys: also set COINGECKO_API_BASE=https://pro-api.coingecko.com/api/v3

PYTHONPATH=src python -m survival_study --out out
# -> out/survival-study.md  and  out/survival-study.html
```

Open the `.md` file, or the `.html` file in any browser. Re-running
reuses the cached raw responses in `cache/` (git-ignored), so a
second run reproduces the same study instantly; `--refresh` forces a
fresh pull.

### Options

| Flag | Meaning | Default |
|---|---|---|
| `--out` | Output directory | `./out` |
| `--cache-dir` | Raw-response cache directory | `./cache` |
| `--sample-cap` | Max pools sampled per launchpad per cohort | 200 |
| `--max-pages` | Max megafilter pages per cohort (20 pools/page) | 60 |
| `--min-group` | Launchpads below this sample fold into "Other / unknown" | 10 |
| `--page-delay` | Seconds between live page fetches | 1.0 |
| `--refresh` | Ignore the cache and re-fetch | off |

Never commit a real key: `.env` is git-ignored and the repo contains
only `.env.example`.

## Methodology (summary)

- **Cohorts.** Pool age at check time: 7–14 days ("7-day") and 30–37
  days ("30-day"). Intake is the megafilter's `pool_created_hour_min/
  max` age bounds; every returned pool is then re-bucketed
  client-side by its `pool_created_at` timestamp, because the API age
  filter is approximate.
- **Attribution.** A pool is attributed to the DEX in its CoinGecko
  `dex` relationship (Pump.fun, PumpSwap, Raydium, Meteora, …). That
  is a fact about where the *pool* sits and only an inference about
  where the *token* launched — a PumpSwap pool is normally a graduated
  Pump.fun token, and a new Orca pool is usually a new pair, not a
  launch. The report's tables say "launchpad (pool DEX)" for exactly
  this reason, and small/unknown venues are folded into an honest
  "Other / unknown" row.
- **Survival.** Alive = reserve ≥ $1,000 and h24 volume > $0 at check
  time, both taken from the same megafilter response that enumerated
  the pool. Strict variant: reserve ≥ $10,000. Pools missing reserve
  or volume (e.g. Manifest, whose pools return neither) are excluded
  from the rates and counted in Data gaps — never counted as dead.

The full methodology, with every caveat, is printed inside the report
itself.

## How CoinGecko API is used

CoinGecko's **Onchain API** is the data core — there is no other data
source:

| Purpose | Endpoint |
|---|---|
| Cohort intake: Solana pools filtered by age (hours), sorted by creation time, paginated, with base/quote token and DEX sideloaded | `GET /onchain/pools/megafilter?networks=solana&pool_created_hour_min={h}&pool_created_hour_max={h}&sort=pool_created_at_desc&include=base_token,quote_token,dex&page={n}` |

Each pool's current `reserve_in_usd`, `volume_usd.h24`,
`pool_created_at` and `dex` relationship come from that same response
— enumeration and survival testing are a single, consistent snapshot.
The megafilter is an Analyst-tier endpoint; the hackathon Analyst key
is used via environment variables only, with retry/backoff on 429/5xx,
and CoinGecko attribution appears in every generated report, per the
CoinGecko attribution guide.

## How Solana is used

Everything measured here **is** Solana onchain activity: the pools
are Solana DEX/launchpad pool accounts (Pump.fun bonding curves,
PumpSwap, Raydium, Meteora, Orca, …) on the `solana` network of the
CoinGecko Onchain API, addressed by their Solana pool addresses.
Creation timestamps, reserves and trading volume are the pools' real
onchain record — the survival rates are computed from that record,
not from any off-chain source.

## Project structure

```
src/survival_study/
  client.py   CoinGecko client (key handling, retries, megafilter)
  mathx.py    pure functions: cohort bucketing, survival rule, medians, aggregation
  study.py    enumerate -> attribute -> classify -> aggregate (failures recorded)
  report.py   Markdown + HTML report rendering
  cli.py      argument parsing, .env loading, file output
tests/        unit tests with mock responses (no network)
examples/     the live study from 8 Dec 2026 (Analyst key), md + html
cache/        raw megafilter responses (git-ignored, reproducible snapshot)
```

## Tests

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
# 16 tests, all offline (mock CoinGecko client), covering:
# cohort bucketing at the window boundaries, survival classification
# at both thresholds, median math, unknown-status exclusion,
# attribution fallback to the included DEX name, small-group folding,
# per-launchpad sample caps, out-of-window exclusion, the
# inflated-reserve data-quality flag, and megafilter-failure
# degradation (a failed cohort lands in Data gaps while the other
# cohort still reports).
```

An independent recomputation from the cached raw responses (separate
code path, no shared code) reproduced the headline rates exactly:
30-day 25.7% alive / 7.5% strict; 7-day 1.4% / 0.0%.

## Screenshots

Rendered from the live run in `examples/` (Analyst key, 8 Dec 2026):

- Report (HTML): the headline findings block — 7-day cohort 1.4%
  alive (8 of 568), 30-day cohort 25.7% (181 of 703) — followed by the
  30-day table with Raydium CLMM at 71.1% and Pump.fun at 15.5%.
- Report (HTML): the 7-day table — PumpSwap 4.4%, Pump.fun 0.5%,
  Meteora DAMM v2 0 of 190 — and the Data gaps section carrying the
  spoofed-reserve flag for Raydium CLMM (largest "survivor" QNT/USDC
  at a reported $4.32B reserve).
- Terminal: the study run writing `survival-study.md` / `.html`, with
  no data-gap errors on stderr.
- Tests: `python -m unittest discover -s tests -v` — 16 tests, all
  passing.

The full report behind these shots is committed under `examples/`.

## Known limitations (stated honestly)

- Newest-slice sampling (see above): rates describe the sampled
  pools, and the 7-day sample is a ~2-hour creation slice. A wider
  study would page deeper or sample multiple slices per window.
- Possible index-survivorship bias in the older cohort (see above).
- `reserve_in_usd` is CoinGecko's computed figure and can be spoofed
  by same-name tokens; affected groups are flagged, not corrected.
- Order-book venues whose pools expose no reserve/volume in the
  megafilter response (Manifest) cannot be survival-tested and show
  as unknown.
- "Alive" is a liquidity test, not a quality or safety judgement: a
  pool can be alive and still be a bad token.

## License

MIT — see `LICENSE`.

*This tool produces research reports from public data. It is not financial advice.*
