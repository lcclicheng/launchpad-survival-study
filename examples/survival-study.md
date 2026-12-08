# Launchpad Survival Study — Solana

Of the pools created on Solana launch venues in a window, how many still have real liquidity 7 and 30 days later — by launchpad.

- Generated: 2026-12-08 12:55 UTC
- Data attribution: CoinGecko API (https://www.coingecko.com/en/api)

## Headline findings

- **30-day cohort** (pools created 30–37 days before the check): **25.7%** of sampled pools are still alive (181 of 703 pools with known status, from 738 sampled); 7.5% clear the strict $10,000-reserve bar.
  - By launchpad in this cohort: **Raydium CLMM** survives best at 71.1% (n=38); **Bags.fm** is lowest at 4.5% (n=22).
- **7-day cohort** (pools created 7–14 days before the check): **1.4%** of sampled pools are still alive (8 of 568 pools with known status, from 568 sampled); 0.0% clear the strict $10,000-reserve bar.
  - By launchpad in this cohort: **PumpSwap** survives best at 4.4% (n=114); **Raydium CLMM** is lowest at 0.0% (n=12).

## 30-day cohort — pools created 30–37 days ago

Source endpoint: `GET /onchain/pools/megafilter?networks=solana&pool_created_hour_min=720&pool_created_hour_max=888&sort=pool_created_at_desc&page=1` (paginated; 60 pages used, 0 of them fetched live this run and the rest read from the same-day response cache, 1200 pools returned, 1200 inside the window after client-side re-bucketing, 738 after the per-launchpad sample cap).

Sampled pools were created between 2026-11-05 04:11 UTC and 2026-11-08 12:45 UTC — the newest slice of the window (see Methodology).

| Launchpad (pool DEX) | Pools sampled | Alive | Alive % | Alive % (strict) | Median survivor reserve | Largest survivor |
|---|---|---|---|---|---|---|
| Raydium CLMM | 38 | 27 | 71.1% | 63.2% | $39,363,555 | QNT / USDC ($4,323,795,677) |
| Meteora | 11 | 5 | 45.5% | 9.1% | $1,591 | MASK / USDC ($12,338) |
| Raydium | 56 | 20 | 35.7% | 19.6% | $12,958 | BB84 / SOL ($30,276) |
| Orca | 31 | 9 | 29.0% | 12.9% | $4,105 | HIMS / USDC ($65,592) |
| PumpSwap | 200 | 56 | 28.0% | 1.5% | $2,155 | LAURA / WBTC ($20,123) |
| Raydium LaunchLab | 39 | 10 | 25.6% | 12.8% | $7,023 | Casino / DKNG ($16,776) |
| Meteora DAMM v2 | 73 | 16 | 21.9% | 4.1% | $2,887 | MEME / SOL ($36,331) |
| Pump.fun | 200 | 31 | 15.5% | 0.5% | $1,425 | SFS / SOL ($82,287) |
| StonkFun | 16 | 1 | 6.2% | 0.0% | $1,590 | Cimecat / PRIVACY ($1,590) |
| Bags.fm | 22 | 1 | 4.5% | 0.0% | $2,643 | DDOSALX / SOL ($2,643) |
| Manifest | 35 | 0 | unavailable | unavailable | unavailable | — |
| Other / unknown | 17 | 5 | 29.4% | 5.9% | $4,998 | DEEP / SOL ($81,851) |
| **All sampled** | **738** | **181** | **25.7%** | **7.5%** | **$2,807** | — |

### Per-launchpad notes

- **Raydium CLMM**: 27 of 38 pools with known status alive (71.1%); strict 63.2%.
- **Meteora**: 5 of 11 pools with known status alive (45.5%); strict 9.1%.
- **Raydium**: 20 of 56 pools with known status alive (35.7%); strict 19.6%.
- **Orca**: 9 of 31 pools with known status alive (29.0%); strict 12.9%.
- **PumpSwap**: 56 of 200 pools with known status alive (28.0%); strict 1.5%.
- **Raydium LaunchLab**: 10 of 39 pools with known status alive (25.6%); strict 12.8%.
- **Meteora DAMM v2**: 16 of 73 pools with known status alive (21.9%); strict 4.1%.
- **Pump.fun**: 31 of 200 pools with known status alive (15.5%); strict 0.5%.
- **StonkFun**: 1 of 16 pools with known status alive (6.2%); strict 0.0%.
- **Bags.fm**: 1 of 22 pools with known status alive (4.5%); strict 0.0%.
- **Manifest**: 0 of 0 pools with known status alive (unavailable); strict unavailable. 35 sampled pool(s) had no reserve/volume data and were excluded from the rates.
- **Other / unknown**: 5 of 17 pools with known status alive (29.4%); strict 5.9%.
- Folded into Other / unknown (below the minimum group size): Moonshot (n=7), Meteora DBC (n=8), FluxBeam (n=1), DeepSwap (n=1).

## 7-day cohort — pools created 7–14 days ago

Source endpoint: `GET /onchain/pools/megafilter?networks=solana&pool_created_hour_min=168&pool_created_hour_max=336&sort=pool_created_at_desc&page=1` (paginated; 60 pages used, 0 of them fetched live this run and the rest read from the same-day response cache, 1200 pools returned, 1200 inside the window after client-side re-bucketing, 568 after the per-launchpad sample cap).

Sampled pools were created between 2026-12-01 10:47 UTC and 2026-12-01 12:50 UTC — the newest slice of the window (see Methodology).

| Launchpad (pool DEX) | Pools sampled | Alive | Alive % | Alive % (strict) | Median survivor reserve | Largest survivor |
|---|---|---|---|---|---|---|
| PumpSwap | 114 | 5 | 4.4% | 0.0% | $1,333 | TLOAF / SOL ($1,669) |
| Pump.fun | 200 | 1 | 0.5% | 0.0% | $1,467 | WoW / SOL ($1,467) |
| Meteora DAMM v2 | 190 | 0 | 0.0% | 0.0% | unavailable | — |
| Meteora DBC | 20 | 0 | 0.0% | 0.0% | unavailable | — |
| Meteora DLMM Pro | 12 | 0 | 0.0% | 0.0% | unavailable | — |
| Raydium CLMM | 12 | 0 | 0.0% | 0.0% | unavailable | — |
| Other / unknown | 20 | 2 | 10.0% | 0.0% | $2,651 | COORB / SOL ($3,778) |
| **All sampled** | **568** | **8** | **1.4%** | **0.0%** | **$1,408** | — |

### Per-launchpad notes

- **PumpSwap**: 5 of 114 pools with known status alive (4.4%); strict 0.0%.
- **Pump.fun**: 1 of 200 pools with known status alive (0.5%); strict 0.0%.
- **Meteora DAMM v2**: 0 of 190 pools with known status alive (0.0%); strict 0.0%.
- **Meteora DBC**: 0 of 20 pools with known status alive (0.0%); strict 0.0%.
- **Meteora DLMM Pro**: 0 of 12 pools with known status alive (0.0%); strict 0.0%.
- **Raydium CLMM**: 0 of 12 pools with known status alive (0.0%); strict 0.0%.
- **Other / unknown**: 2 of 20 pools with known status alive (10.0%); strict 0.0%.
- Folded into Other / unknown (below the minimum group size): FluxBeam (n=4), letsbonk.fun (n=2), Orca (n=5), Raydium LaunchLab (n=3), Raydium (n=5), StonkFun (n=1).

## Methodology

- Check time: 2026-12-08 12:55 UTC (all ages and the survival test are as of this moment).
- Survival definition: a pool counts as **alive** at check time if its reserve is at least $1,000 and it traded in the last 24 hours (h24 volume > $0). The strict variant requires a reserve of at least $10,000 (and h24 volume > $0). Both thresholds are editorial choices of this study, not CoinGecko's.
- Cohort intake: CoinGecko Onchain **megafilter** (`GET /onchain/pools/megafilter`, Analyst tier), `networks=solana`, sorted by `pool_created_at_desc`, with the pool-age bounds `pool_created_hour_min/max` set to each cohort window (7–14 and 30–37 days, in hours). The age filter is approximate, so every returned pool was re-bucketed client-side by its `pool_created_at` timestamp; pools outside both windows were excluded.
- Pagination: at most 60 pages per cohort, stopping at the first empty page. Because results are sorted newest-first, **the sample is the most recently created slice of each window, not a random draw** — read the rates as 'of the sampled pools', never as a census.
- Sample caps: at most 200 pools per launchpad per cohort; launchpads with fewer than 10 sampled pools are folded into 'Other / unknown'. Raw API responses are cached locally (git-ignored) so the study is reproducible from the same snapshot.
- Launchpad attribution: a pool is attributed to the DEX reported in its CoinGecko `dex` relationship (Pump.fun, PumpSwap, Raydium, …). That is a fact about where the *pool* sits, and only an inference about where the *token* was launched: a PumpSwap pool, for example, is normally created when a Pump.fun bonding-curve token graduates, and a new Raydium or Orca pool is usually a new pair for an existing token rather than a launch at all. The tables say 'launchpad (pool DEX)' for exactly this reason.
- Current reserve and h24 volume come from the same megafilter response that enumerated the pool — survival is tested against the pool's state at check time, not at a later re-fetch.
- Percentages use pools with known status as the denominator; pools missing reserve or volume data are counted separately in the notes, never silently dropped or counted as dead.
- Index survivorship: the megafilter can only return pools still present in the CoinGecko/GeckoTerminal index at check time. If pools that died completely are dropped from the index, they vanish from the denominator — which would bias survival upward, more so for the older cohort. This may partly explain why the 30-day rates read higher than the 7-day rates; the two cohorts also differ in venue mix and in the width of the sampled slice. Read them as two snapshots, not as points on one survival curve.
- Reserve figures are CoinGecko's computed `reserve_in_usd` (pool balances x reported token price). For pools whose base token merely shares a famous ticker (QNT, HYPE, HBAR namesakes on Solana), that price can be spoofed, producing reserves in the billions against a few dollars of daily volume. Groups where this materially distorts the figures are flagged in Data gaps; the study reports the API figures as-is and flags them rather than silently rewriting them.

## Data gaps

- 30-day cohort / Raydium CLMM: median survivor reserve is $39,363,555 and the largest survivor (QNT / USDC) reports a reserve of $4,323,795,677. Reserves this large, on pools for same-name tokens with minimal daily volume, are CoinGecko's computed figure (balances x reported price) and are not credible as real, withdrawable liquidity — treat this group's median-reserve and strict-rate figures as inflated by spoofed prices.
- 30-day cohort / Manifest: 35 sampled pool(s) missing reserve or h24 volume; excluded from survival rates.

---

This report is generated automatically from public API data for research purposes only. It is **not financial advice**. Survival rates describe the sampled pools only; they are not a census of every token launched on Solana.
