# Superteam Earn Submission Copy — Long Tail (Analytics, Data & Media track)

Copy-paste into the submission form. Replace the bracketed placeholders.

## Project name
Launchpad Survival Study

## Team / contact
- Builder: Ernest Li
- X handle: [@rillvela](https://x.com/rillvela)
- GitHub repo: https://github.com/lcclicheng/launchpad-survival-study
- Live demo: the repo itself (CLI tool) + the full live study in `examples/`; demo video: https://www.youtube.com/watch?v=ygOuGVY1wWk

## One-line description
Of all the pools created on Solana's launchpads, how many still have real liquidity 7 and 30 days later? A reproducible study, built on CoinGecko's megafilter, that answers by launchpad — with sample sizes printed next to every percentage and its own caveats flagged in the open.

## Description
Launchpad marketing quotes gross volume; nobody quotes the denominator. The Launchpad Survival Study enumerates two cohorts of Solana pools through CoinGecko's Onchain megafilter (Analyst tier) — pools created 7–14 and 30–37 days before the check — attributes each pool to the DEX/venue reported by the API, and tests every sampled pool against a printed survival rule: reserve ≥ $1,000 and at least one trade in the last 24 hours (strict variant: reserve ≥ $10,000). Headline findings from the live run of 8 Dec 2026: in the 7-day cohort, only **1.4%** of sampled pools were still alive (8 of 568; Pump.fun 1 of 200, Meteora DAMM v2 0 of 190, and **none** of 568 cleared the strict $10,000 bar). In the 30-day cohort, **25.7%** were alive (181 of 703 pools with known status, from 738 sampled; Pump.fun 15.5%, PumpSwap 28.0%, strict 7.5%). The study is deliberately honest about its own limits, in the report itself: megafilter's newest-first sort makes each sample the most recently created slice of its window (the 7-day sample is a ~2-hour creation slice of 1 Dec, and the report prints the exact creation range); pools dropped from the index can't be sampled, which may inflate the older cohort — so the two cohorts are presented as snapshots, not a survival curve; and a cluster of Raydium CLMM pools named after major cross-chain tokens (QNT/USDC "reserve" $4.32B against ~$145k of daily volume) exposes spoofed `reserve_in_usd` values, which the report flags in Data gaps instead of silently rewriting. Every figure cites the megafilter endpoint and page parameters that produced it; pools with missing reserve/volume (e.g. Manifest) are excluded from rates and counted openly, never treated as dead. An independent recomputation from the cached raw responses reproduced the headline rates exactly. The project includes 16 offline unit tests with mock API responses.

## How CoinGecko API is used
CoinGecko's Onchain API is the only data source. Cohort intake uses the Analyst-tier megafilter — `GET /onchain/pools/megafilter?networks=solana&pool_created_hour_min={h}&pool_created_hour_max={h}&sort=pool_created_at_desc&include=base_token,quote_token,dex&page={n}` — with the pool-age bounds set to each cohort window (168–336 and 720–888 hours), paginated up to 60 pages per cohort. Each pool's `pool_created_at`, current `reserve_in_usd`, `volume_usd.h24` and `dex` relationship come from that same response, so enumeration and survival testing are one consistent snapshot; pools are re-bucketed client-side by timestamp because the API age filter is approximate. Raw responses are cached locally (git-ignored) so the study is reproducible from the same snapshot. The client supports both API bases via environment variables, retries with backoff, and attributes all data to CoinGecko in every report.

## How Solana is used
The objects under study are Solana onchain objects: DEX and launchpad pool accounts (Pump.fun bonding curves, PumpSwap, Raydium, Meteora, Orca and others) on the `solana` network of the CoinGecko Onchain API, addressed by their Solana pool addresses. Creation timestamps, reserves and 24-hour volume are the pools' real onchain trading record; the survival rates are computed from that record.

## What was built during the hackathon
The entire project — client, statistics module, study orchestration, report renderer, CLI, tests, docs — was written from scratch during the Long Tail build window (from 1 Dec 2026) for the Analytics, Data & Media track. It is a separate, new project from the Token Due-Diligence Agent (AI Agents track) and the LP Position Planner (Trading track) entered in the same hackathon (one project, one track, as the rules require); only general engineering patterns (env-based key handling, source-cited reports, explicit data gaps) carry over.

## Anything else
Research only — every report carries a "not financial advice" note and states that survival rates describe the sampled pools, not a census of all Solana launches. MIT licensed.
