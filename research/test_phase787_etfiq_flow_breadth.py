import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from research.phase787_etfiq_flow_breadth import (
    ATTRIBUTION,
    apply_round_trip_cost,
    build_analysis,
    candidate_asset,
    circular_block_bootstrap_ci,
    compute_flow_breadth,
    compute_momentum_20,
    extract_tri_points,
    first_available_point,
    flow_age_in_sessions,
    first_close_after,
    latest_source_receipt_at,
    momentum_asset,
    sanitize_source_payload,
    append_jsonl,
)


def flow_payload(rows, as_of="2026-12-16"):
    return {
        "cite": {
            "publisher": "ETFIQ",
            "class": "ETFIQ-computed",
            "as_of": as_of,
            "license_text": "Computed by ETFIQ. Free to use with attribution: ETFIQ (etfiq.com).",
        },
        "asOf": as_of,
        "funds": rows,
        "total": {"funds": len(rows)},
    }


def flow_row(ticker, value, **overrides):
    row = {
        "ticker": ticker,
        "category": "Stocks",
        "basis": "daily",
        "held": False,
        "status": "ok",
        "flowPctOfStartNetAssets": value,
    }
    row.update(overrides)
    return row


def tri_payload(rows):
    return {
        "cite": {
            "publisher": "ETFIQ",
            "license_text": "Computed by ETFIQ. Free to use with attribution: ETFIQ (etfiq.com).",
            "etfiq_fields": ["tri", "first", "last", "count"],
            "vendor_fields": ["close"],
        },
        "first": rows[0]["date"],
        "last": rows[-1]["date"],
        "count": len(rows),
        "series": rows,
    }


class FakeSession:
    def __init__(self, day):
        self._day = day

    def date(self):
        return self._day


class FakeCalendar:
    def sessions_in_range(self, start, end):
        from datetime import date, timedelta
        a, b = date.fromisoformat(str(start)[:10]), date.fromisoformat(str(end)[:10])
        out = []
        d = a
        while d <= b:
            if d.weekday() < 5:
                out.append(FakeSession(d))
            d += timedelta(days=1)
        return out

    def session_close(self, session):
        from datetime import datetime, time
        return datetime.combine(session.date(), time(21, 0), tzinfo=timezone.utc)


class Phase787Tests(unittest.TestCase):
    def test_flow_breadth_uses_only_valid_daily_stock_etfs(self):
        rows = [
            flow_row("A", 1.0),
            flow_row("B", -1.0),
            flow_row("C", 0.0),
            flow_row("D", 5.0, held=True),
            flow_row("E", 5.0, status="review"),
            flow_row("F", 5.0, category="Bonds"),
            flow_row("G", None),
        ]
        result = compute_flow_breadth(flow_payload(rows), min_count=4)
        self.assertEqual(result["valid_stock_etfs"], 3)
        self.assertEqual(result["positive_flow_stock_etfs"], 1)
        self.assertAlmostEqual(result["positive_flow_breadth"], 1 / 3)
        self.assertFalse(result["coverage_eligible"])
        self.assertEqual(result["held_rows_excluded"], 1)
        self.assertEqual(result["non_ok_rows_excluded"], 1)

    def test_duplicate_ticker_is_excluded_not_double_counted(self):
        rows = [flow_row("A", 1.0), flow_row("A", -1.0), flow_row("B", 1.0)]
        result = compute_flow_breadth(flow_payload(rows), min_count=1)
        self.assertEqual(result["valid_stock_etfs"], 1)
        self.assertEqual(result["duplicate_tickers_excluded"], ["A"])

    def test_flow_requires_etfiq_computed_attribution_license(self):
        payload = flow_payload([flow_row("A", 1.0)])
        payload["cite"]["license_text"] = "Unknown terms"
        with self.assertRaisesRegex(ValueError, "attribution_license"):
            compute_flow_breadth(payload, min_count=1)

    def test_flow_asof_must_be_valid_date(self):
        payload = flow_payload([flow_row("A", 1.0)])
        payload["asOf"] = "not-a-date"
        with self.assertRaisesRegex(ValueError, "flow_as_of"):
            compute_flow_breadth(payload, min_count=1)

    def test_tri_parser_keeps_only_etfiq_tri_and_rejects_duplicate_dates(self):
        payload = tri_payload([
            {"date": "2026-12-15", "tri": 100.0, "close": 500.0},
            {"date": "2026-12-16", "tri": 101.0, "close": 505.0},
        ])
        points = extract_tri_points(payload)
        self.assertEqual(points, [
            {"date": "2026-12-15", "tri": 100.0},
            {"date": "2026-12-16", "tri": 101.0},
        ])
        payload["series"].append({"date": "2026-12-16", "tri": 102.0, "close": 510.0})
        with self.assertRaisesRegex(ValueError, "duplicate_tri_dates"):
            extract_tri_points(payload)

    def test_tri_parser_rejects_non_etfiq_tri_field(self):
        payload = tri_payload([{"date": "2026-12-16", "tri": 100.0}])
        payload["cite"]["etfiq_fields"] = ["first", "last"]
        with self.assertRaisesRegex(ValueError, "tri_not_declared"):
            extract_tri_points(payload)

    def test_momentum_uses_exact_prior_20_sessions_and_signal_date(self):
        dates = [f"2026-11-{i:02d}" for i in range(1, 22)]
        prior = dates[:20]
        points = [{"date": d, "tri": 100.0 + i} for i, d in enumerate(dates)]
        result = compute_momentum_20(points, dates[-1], prior)
        self.assertAlmostEqual(result, 120.0 / 100.0 - 1.0)
        self.assertIsNone(compute_momentum_20(points[:-1], dates[-1], prior))

    def test_candidate_and_momentum_decisions_are_fixed_at_half_and_zero(self):
        self.assertEqual(candidate_asset(0.5), "SPY")
        self.assertEqual(candidate_asset(0.499), "SH")
        self.assertEqual(momentum_asset(0.0001), "SPY")
        self.assertEqual(momentum_asset(0.0), "SH")

    def test_flow_age_is_session_based_and_future_or_non_session_is_rejected(self):
        cal = FakeCalendar()
        self.assertEqual(flow_age_in_sessions(cal, "2026-12-16", "2026-12-17"), 1)
        self.assertEqual(flow_age_in_sessions(cal, "2026-12-17", "2026-12-17"), 0)
        self.assertIsNone(flow_age_in_sessions(cal, "2026-12-18", "2026-12-17"))
        self.assertIsNone(flow_age_in_sessions(cal, "2026-12-12", "2026-12-17"))

    def test_signal_knowledge_clock_includes_late_index_receipt_across_close(self):
        flow = {"received_at_utc": "2026-12-18T20:59:00Z"}
        index = {"received_at_utc": "2026-12-18T21:01:00Z"}
        spy = {"received_at_utc": "2026-12-18T20:59:30Z"}
        sh = {"received_at_utc": "2026-12-18T21:00:00Z"}
        known_at = latest_source_receipt_at(flow, index, spy, sh)
        self.assertEqual(known_at, datetime(2026, 12, 18, 21, 1, tzinfo=timezone.utc))
        self.assertEqual(first_close_after(FakeCalendar(), known_at), "2026-12-21")

    def test_costs_are_applied_to_two_sides(self):
        self.assertAlmostEqual(apply_round_trip_cost(0.01, 10), 0.008)
        self.assertAlmostEqual(apply_round_trip_cost(-0.01, 20), -0.014)
        with self.assertRaisesRegex(ValueError, "invalid_cost"):
            apply_round_trip_cost(0.01, -1)

    def test_bootstrap_requires_30_independent_observations(self):
        self.assertIsNone(circular_block_bootstrap_ci([0.01] * 29))
        result = circular_block_bootstrap_ci([0.01] * 30, reps=200, block_length=5)
        self.assertEqual(result, [0.01, 0.01])

    def test_bootstrap_is_deterministic(self):
        values = [((i % 7) - 3) / 1000 for i in range(40)]
        self.assertEqual(
            circular_block_bootstrap_ci(values, reps=300),
            circular_block_bootstrap_ci(values, reps=300),
        )

    def test_analysis_keeps_small_samples_non_promotable(self):
        outcomes = []
        for i in range(12):
            outcomes.append({
                "exit_session": f"2027-01-{i + 1:02d}",
                "candidate_net_5bps": 0.01,
                "baseline_net_5bps": 0.0,
                "candidate_net_10bps": 0.009,
                "baseline_net_10bps": -0.001,
                "candidate_net_20bps": 0.007,
                "baseline_net_20bps": -0.003,
            })
        result = build_analysis(outcomes, "2026-12-18T20:00:00Z")
        self.assertEqual(result["status"], "INSUFFICIENT_INDEPENDENT_OBSERVATIONS")
        self.assertEqual(result["independent_observations"], 12)
        self.assertIsNone(result["cohort_1_first_30"])

    def test_analysis_separates_first_and_second_30_observation_cohorts(self):
        outcomes = []
        for i in range(60):
            outcomes.append({
                "exit_session": f"2027-{1 + i // 28:02d}-{1 + i % 28:02d}",
                "candidate_net_5bps": 0.002,
                "baseline_net_5bps": 0.001,
                "candidate_net_10bps": 0.001,
                "baseline_net_10bps": 0.0,
                "candidate_net_20bps": -0.001,
                "baseline_net_20bps": -0.002,
            })
        result = build_analysis(outcomes, "2026-12-18T20:00:00Z")
        self.assertEqual(result["status"], "TWO_COHORTS_AVAILABLE_NO_PROMOTION")
        self.assertIsNotNone(result["cohort_1_first_30"])
        self.assertIsNotNone(result["cohort_2_next_30"])

    def test_first_seen_tri_value_is_not_replaced_by_later_correction(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "tri_points.jsonl"
            append_jsonl(path, {
                "ticker": "SPY", "date": "2026-12-18", "tri": 700.0,
                "version": "first_seen", "known_at_utc": "2026-12-23T01:30:00Z",
            })
            append_jsonl(path, {
                "ticker": "SPY", "date": "2026-12-18", "tri": 701.0,
                "version": "correction", "known_at_utc": "2026-12-24T01:30:00Z",
            })
            first = first_available_point(
                __import__("research.phase787_etfiq_flow_breadth", fromlist=["read_jsonl"]).read_jsonl(path),
                "SPY", "2026-12-18",
            )
            self.assertEqual(first["tri"], 700.0)

    def test_sanitized_flow_snapshot_excludes_issuer_owned_aum_and_nav_fields(self):
        payload = flow_payload([
            flow_row(
                "SPY", 0.5,
                flowUsd=1000,
                roundTripUsd=0,
                startNetAssetsUsd=999999,
                startNetAssetsDate="2026-12-15",
                navDate="2026-12-15",
                sharesOutstanding=12345,
            )
        ])
        sanitized = sanitize_source_payload("flow", payload)
        row = sanitized["funds"][0]
        self.assertEqual(row["flowPctOfStartNetAssets"], 0.5)
        self.assertNotIn("startNetAssetsUsd", row)
        self.assertNotIn("startNetAssetsDate", row)
        self.assertNotIn("navDate", row)
        self.assertNotIn("sharesOutstanding", row)

    def test_sanitized_tri_snapshot_excludes_vendor_close(self):
        payload = tri_payload([
            {"date": "2026-12-16", "tri": 100.0, "close": 500.0}
        ])
        sanitized = sanitize_source_payload("spy_tri", payload)
        self.assertEqual(sanitized["series"], [{"date": "2026-12-16", "tri": 100.0}])
        self.assertNotIn("close", sanitized["series"][0])


if __name__ == "__main__":
    unittest.main()
