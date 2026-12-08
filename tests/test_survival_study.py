"""Unit tests with recorded/mock API responses — no network access."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from survival_study import mathx
from survival_study.client import ApiError
from survival_study.report import render_html, render_markdown
from survival_study.study import parse_page, run_study

DAY = 86_400
NOW = 1_800_000_000  # fixed check time for deterministic bucketing


def iso(ts):
    from datetime import datetime, timezone
    return datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def pool_item(created_ts, dex="pump-fun", reserve="5000", h24="100",
              name="TOK/SOL", addr="Pool111"):
    return {
        "attributes": {"name": name, "address": addr,
                       "pool_created_at": iso(created_ts),
                       "reserve_in_usd": reserve,
                       "volume_usd": {"h24": h24}},
        "relationships": {"dex": {"data": {"id": dex, "type": "dex"}}},
    }


def page(items, dex_names=None):
    included = [{"id": k, "type": "dex", "attributes": {"name": v}}
                for k, v in (dex_names or {}).items()]
    return {"data": items, "included": included}


class FakeCG:
    """Serves canned megafilter pages keyed by (hour_min, page).

    A value that is an ApiError is raised instead of returned; a missing
    key returns an empty page (which stops pagination).
    """

    def __init__(self, pages):
        self.pages = pages
        self.calls = []

    def onchain_megafilter(self, *, networks="solana", hour_min=None,
                           hour_max=None, page=1, sort="pool_created_at_desc",
                           include="base_token,quote_token,dex"):
        self.calls.append((hour_min, page))
        resp = self.pages.get((hour_min, page), {"data": [], "included": []})
        if isinstance(resp, ApiError):
            raise resp
        return resp


def cohort_pages(alive_specs, cohort="d30"):
    """Build one page of pools for a cohort from (dex, reserve, h24) specs."""
    lo = 30 if cohort == "d30" else 7
    items = [pool_item(NOW - (lo + 1) * DAY, dex=d, reserve=str(r),
                       h24=str(v), name=f"T{i}/SOL", addr=f"Pool{i}")
             for i, (d, r, v) in enumerate(alive_specs)]
    return items


class TestBucketing(unittest.TestCase):
    def test_cohort_windows(self):
        self.assertEqual(mathx.cohort_for(NOW - 30 * DAY, NOW), "d30")
        self.assertEqual(mathx.cohort_for(NOW - 37 * DAY, NOW), "d30")
        self.assertEqual(mathx.cohort_for(NOW - 33 * DAY, NOW), "d30")
        self.assertEqual(mathx.cohort_for(NOW - 7 * DAY, NOW), "d7")
        self.assertEqual(mathx.cohort_for(NOW - 14 * DAY, NOW), "d7")
        self.assertEqual(mathx.cohort_for(NOW - 10 * DAY, NOW), "d7")

    def test_outside_windows(self):
        self.assertIsNone(mathx.cohort_for(NOW - 20 * DAY, NOW))
        self.assertIsNone(mathx.cohort_for(NOW - 3 * DAY, NOW))
        self.assertIsNone(mathx.cohort_for(NOW - 40 * DAY, NOW))
        self.assertIsNone(mathx.cohort_for(NOW + DAY, NOW))

    def test_parse_ts(self):
        self.assertEqual(mathx.parse_ts(iso(NOW)), float(NOW))
        self.assertEqual(mathx.parse_ts(NOW), float(NOW))
        self.assertIsNone(mathx.parse_ts("not a date"))
        self.assertIsNone(mathx.parse_ts(None))


class TestClassify(unittest.TestCase):
    def test_thresholds(self):
        self.assertEqual(mathx.classify(999.99, 10), "dead")
        self.assertEqual(mathx.classify(1_000, 10), "alive")
        self.assertEqual(mathx.classify(9_999, 10), "alive")
        self.assertEqual(mathx.classify(10_000, 10), "alive_strict")
        self.assertEqual(mathx.classify(50_000, 0), "dead")   # no trades
        self.assertEqual(mathx.classify(50_000, -5), "dead")

    def test_unknown(self):
        self.assertEqual(mathx.classify(None, 10), "unknown")
        self.assertEqual(mathx.classify(5_000, None), "unknown")
        self.assertEqual(mathx.classify(None, None), "unknown")


class TestMedianAndSummary(unittest.TestCase):
    def test_median(self):
        self.assertEqual(mathx.median([3, 1, 2]), 2.0)
        self.assertEqual(mathx.median([1, 2, 3, 4]), 2.5)
        self.assertEqual(mathx.median([5]), 5.0)
        self.assertIsNone(mathx.median([]))
        self.assertIsNone(mathx.median([None]))

    def test_summary_rates_exclude_unknown(self):
        pools = [
            {"name": "A/SOL", "address": "P1", "reserve_usd": 20_000.0,
             "volume_h24_usd": 5.0, "status": "alive_strict"},
            {"name": "B/SOL", "address": "P2", "reserve_usd": 2_000.0,
             "volume_h24_usd": 5.0, "status": "alive"},
            {"name": "C/SOL", "address": "P3", "reserve_usd": 10.0,
             "volume_h24_usd": 0.0, "status": "dead"},
            {"name": "D/SOL", "address": "P4", "reserve_usd": None,
             "volume_h24_usd": None, "status": "unknown"},
        ]
        s = mathx.summarise_group(pools)
        self.assertEqual(s["sampled"], 4)
        self.assertEqual(s["known"], 3)
        self.assertEqual(s["unknown"], 1)
        self.assertAlmostEqual(s["alive_pct"], 200.0 / 3)
        self.assertAlmostEqual(s["alive_strict_pct"], 100.0 / 3)
        self.assertEqual(s["median_survivor_reserve"], 11_000.0)
        self.assertEqual(s["largest_survivor"]["name"], "A/SOL")


class TestParsePage(unittest.TestCase):
    def test_attribution_known_and_fallback(self):
        resp = page([
            pool_item(NOW - 31 * DAY, dex="pump-fun"),
            pool_item(NOW - 31 * DAY, dex="some-new-dex"),
            pool_item(NOW - 31 * DAY, dex=None),
        ], dex_names={"some-new-dex": "NewDex"})
        rows = parse_page(resp)
        self.assertEqual(rows[0]["dex_label"], "Pump.fun")
        # Unknown id falls back to the included dex name — not a guess.
        self.assertEqual(rows[1]["dex_label"], "NewDex")
        self.assertIsNone(rows[2]["dex_label"])

    def test_missing_fields_become_unknown(self):
        item = pool_item(NOW - 31 * DAY)
        item["attributes"]["reserve_in_usd"] = None
        rows = parse_page(page([item]))
        self.assertEqual(rows[0]["status"], "unknown")


class TestRunStudy(unittest.TestCase):
    def test_end_to_end_grouping_and_folding(self):
        specs30 = ([("pump-fun", 2_000, 10)] * 6
                   + [("pump-fun", 10, 0)] * 6
                   + [("pumpswap", 20_000, 10)] * 11
                   + [("orca", 2_000, 10)] * 3)  # below min_group -> folded
        pages = {(720, 1): page(cohort_pages(specs30, "d30")),
                 (168, 1): page(cohort_pages([("pump-fun", 2_000, 10)] * 12, "d7"))}
        facts = run_study(FakeCG(pages), now_ts=NOW, cache_dir=None,
                          page_delay=0)
        d30 = facts["cohorts"]["d30"]
        self.assertEqual(d30["groups"]["Pump.fun"]["sampled"], 12)
        self.assertAlmostEqual(d30["groups"]["Pump.fun"]["alive_pct"], 50.0)
        self.assertEqual(d30["groups"]["PumpSwap"]["alive_strict"], 11)
        self.assertIn("Orca (n=3)", d30["folded_groups"])
        self.assertEqual(d30["groups"]["Other / unknown"]["sampled"], 3)
        self.assertEqual(facts["cohorts"]["d7"]["totals"]["alive"], 12)
        self.assertEqual(facts["errors"], [])

    def test_failed_cohort_lands_in_data_gaps(self):
        pages = {(720, 1): ApiError("megafilter", 403, "plan restricted"),
                 (168, 1): page(cohort_pages([("pump-fun", 2_000, 10)] * 12, "d7"))}
        facts = run_study(FakeCG(pages), now_ts=NOW, cache_dir=None,
                          page_delay=0)
        self.assertEqual(facts["cohorts"]["d30"]["groups"], {})
        self.assertEqual(facts["cohorts"]["d7"]["totals"]["alive"], 12)
        self.assertTrue(any("403" in e for e in facts["errors"]))
        md = render_markdown(facts)
        self.assertIn("## Data gaps", md)
        self.assertIn("unavailable", md)
        self.assertIn("7-day cohort", md)  # surviving cohort still reports

    def test_sample_cap_per_launchpad(self):
        pages = {(720, 1): page(cohort_pages([("pump-fun", 2_000, 10)] * 15, "d30")),
                 (168, 1): page([])}
        facts = run_study(FakeCG(pages), now_ts=NOW, cache_dir=None,
                          sample_cap=5, page_delay=0)
        self.assertEqual(facts["cohorts"]["d30"]["sampled_total"], 5)

    def test_inflated_reserve_group_flagged(self):
        pages = {(720, 1): page(cohort_pages(
                     [("raydium-clmm", 5_000_000, 100)] * 11, "d30")),
                 (168, 1): page([])}
        facts = run_study(FakeCG(pages), now_ts=NOW, cache_dir=None,
                          page_delay=0)
        flags = facts["cohorts"]["d30"]["quality_flags"]
        self.assertEqual(len(flags), 1)
        self.assertIn("Raydium CLMM", flags[0])
        self.assertIn("not credible", flags[0])
        md = render_markdown(facts)
        self.assertIn("spoofed", md)

    def test_out_of_window_rows_excluded(self):
        items = cohort_pages([("pump-fun", 2_000, 10)] * 11, "d30")
        items.append(pool_item(NOW - 20 * DAY, dex="pump-fun"))  # gap window
        pages = {(720, 1): page(items), (168, 1): page([])}
        facts = run_study(FakeCG(pages), now_ts=NOW, cache_dir=None,
                          page_delay=0)
        self.assertEqual(facts["cohorts"]["d30"]["in_window"], 11)
        self.assertEqual(facts["cohorts"]["d30"]["fetched_total"], 12)


class TestReport(unittest.TestCase):
    def _facts(self):
        pages = {(720, 1): page(cohort_pages(
                     [("pump-fun", 2_000, 10)] * 11
                     + [("pump-fun", 5, 0)] * 11, "d30")),
                 (168, 1): page(cohort_pages([("pump-fun", 2_000, 10)] * 12, "d7"))}
        return run_study(FakeCG(pages), now_ts=NOW, cache_dir=None,
                         page_delay=0)

    def test_markdown_structure(self):
        md = render_markdown(self._facts())
        for needle in ("# Launchpad Survival Study", "## Headline findings",
                       "## Methodology", "## Data gaps",
                       "CoinGecko API", "not financial advice",
                       "50.0%", "11 of 22 pools"):
            self.assertIn(needle, md)

    def test_html_renders_table(self):
        out = render_html(render_markdown(self._facts()), "t")
        self.assertIn("<table>", out)
        self.assertIn("Pump.fun", out)


if __name__ == "__main__":
    unittest.main()
