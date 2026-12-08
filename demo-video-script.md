# Demo Video Script — Launchpad Survival Study (≤ 3 minutes)

Record screen + voiceover (or captions). Total target: **~2:00**.
Show the terminal and the generated HTML report only — no slides.

## Scene 1 — The missing denominator (0:00–0:25)
- **Screen:** A launchpad page (Pump.fun), cursor circling the "new launches" feed and a big volume figure.
- **VO:** "Every day, thousands of tokens launch on Solana, and every launchpad quotes the same number: volume. Here is the number nobody quotes. Of all those pools, how many still have real liquidity one week later? Not 'did the chart go up' — is there a thousand dollars of reserve left, and did anyone trade in the last twenty-four hours?"
- **VO:** "So I pulled two cohorts of pools from CoinGecko's megafilter and tested every one of them."

## Scene 2 — The 7-day verdict (0:25–1:05)
- **Screen:** Terminal. Type live:
  `PYTHONPATH=src python -m survival_study --out out`
- **Screen:** Open `out/survival-study.html`; show the Headline findings, then the 7-day cohort table.
- **VO:** "The study takes pools created seven to fourteen days ago, and thirty to thirty-seven days ago, attributes each one to its venue, and applies one printed rule: alive means at least a thousand dollars of reserve and a trade in the last day. The seven-day result is brutal. Of five hundred sixty-eight sampled pools, eight were alive. One point four percent. Pump.fun: one survivor out of two hundred sampled. Meteora's DAMM: zero out of a hundred ninety. And not one pool in the sample cleared the strict bar of ten thousand dollars of reserve."

## Scene 3 — Thirty days, and the venue spread (1:05–1:35)
- **Screen:** Scroll to the 30-day cohort table; highlight Pump.fun 15.5%, PumpSwap 28.0%, Raydium CLMM 71.1%, Bags.fm 4.5%.
- **VO:** "At thirty days, a quarter of the sampled pools are alive — a hundred eighty-one of seven hundred three. And the spread between venues is the story: graduated Pump.fun tokens on PumpSwap survive at twenty-eight percent, Pump.fun's own curve at fifteen and a half, Bags.fm under five. Where a token launches changes its odds by an order of magnitude."

## Scene 4 — The study flags itself (1:35–1:55)
- **Screen:** Scroll to Data gaps (the Raydium CLMM flag) and the Methodology caveats.
- **VO:** "And the study grades its own homework. That seventy-one percent for Raydium CLMM? Its largest 'survivor' is a QNT namesake pool reporting four point three *billion* dollars of reserve against a hundred forty-five thousand of daily volume — a spoofed price, flagged in the open, not silently corrected. The samples are the newest slice of each window, the exact creation range is printed, and pools the index dropped can't be counted — which may flatter the thirty-day numbers. All of that is in the report, next to the figures it affects."

## Scene 5 — Close (1:55–2:10)
- **Screen:** README on GitHub; the "How CoinGecko API is used" and "How Solana is used" sections.
- **VO:** "Launchpad Survival Study: real CoinGecko megafilter data, a printed survival rule, sample sizes next to every percentage, and the caveats where everyone can see them. Code, tests and the full live study are in the repo. It's a research tool, not financial advice — thanks for watching."

## Recording checklist
- [ ] Terminal font large; fresh shell; repo cloned per README Quick start
- [ ] `.env` with the Analyst key in place before recording (never show `.env` on screen); the run reuses `cache/` so it completes in seconds on camera — say so, or `--refresh` for a fully live pull (several minutes)
- [ ] If re-running fresh, update the Scene 2/3 numbers from the new report before recording
- [ ] Export ≤ 3:00, upload unlisted/public to YouTube or Loom; paste the link into README.md and submission-copy.md
