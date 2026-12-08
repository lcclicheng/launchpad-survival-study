"""CLI entry point.

Examples:
  python -m survival_study --out out
  python -m survival_study --out out --sample-cap 200 --max-pages 60
  python -m survival_study --out out --refresh   # ignore the page cache
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from .client import CoinGeckoClient
from .report import render_html, render_markdown
from .study import run_study


def _load_dotenv() -> None:
    env_file = Path(".env")
    if env_file.exists():
        for line in env_file.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="survival_study",
        description="Solana Launchpad Survival Study (CoinGecko Onchain megafilter)")
    parser.add_argument("--out", default="out", help="output directory (default ./out)")
    parser.add_argument("--cache-dir", default="cache",
                        help="raw-response cache directory (default ./cache)")
    parser.add_argument("--sample-cap", type=int, default=200,
                        help="max pools sampled per launchpad per cohort (default 200)")
    parser.add_argument("--max-pages", type=int, default=60,
                        help="max megafilter pages per cohort (default 60)")
    parser.add_argument("--min-group", type=int, default=10,
                        help="launchpads with fewer sampled pools fold into "
                             "Other / unknown (default 10)")
    parser.add_argument("--page-delay", type=float, default=1.0,
                        help="seconds to sleep between live page fetches (default 1.0)")
    parser.add_argument("--refresh", action="store_true",
                        help="ignore cached pages and re-fetch")
    args = parser.parse_args(argv)

    _load_dotenv()
    cg = CoinGeckoClient()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    facts = run_study(cg, cache_dir=Path(args.cache_dir),
                      max_pages=args.max_pages, sample_cap=args.sample_cap,
                      min_group=args.min_group, page_delay=args.page_delay,
                      refresh=args.refresh)
    md = render_markdown(facts)
    md_path = out / "survival-study.md"
    html_path = out / "survival-study.html"
    md_path.write_text(md)
    html_path.write_text(render_html(md, "Launchpad Survival Study — Solana"))
    print(f"Wrote {md_path}")
    print(f"Wrote {html_path}")
    if facts.get("errors"):
        print("Data gaps (also listed in the report):", file=sys.stderr)
        for e in facts["errors"]:
            print(f"  - {e}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
