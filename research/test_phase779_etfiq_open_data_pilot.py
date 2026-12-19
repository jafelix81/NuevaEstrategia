import unittest

from research.phase779_etfiq_open_data_pilot import (
    ATTRIBUTION,
    build_flow_snapshot,
    build_index_summary,
    build_series_snapshot,
    classify_asof,
    extract_tri_points,
    validate_etfiq_citation,
)


def citation(*, etfiq_fields=None, vendor_fields=None, as_of="2026-11-30", file_class="ETFIQ-computed"):
    value = {
        "publisher": "ETFIQ",
        "class": file_class,
        "as_of": as_of,
        "license_text": "Computed by ETFIQ. Free to use with attribution: ETFIQ (etfiq.com).",
    }
    if etfiq_fields is not None:
        value["etfiq_fields"] = etfiq_fields
    if vendor_fields is not None:
        value["vendor_fields"] = vendor_fields
    return value


def flow_row(ticker="SPY", **overrides):
    row = {
        "ticker": ticker,
        "name": ticker + " fund",
        "issuer": "Test issuer",
        "category": "Stocks",
        "theme": None,
        "flowUsd": 200.0,
        "roundTripUsd": 50.0,
        "startNetAssetsUsd": 10000.0,
        "startNetAssetsDate": "2026-11-25",
        "flowPctOfStartNetAssets": 2.0,
        "navDate": "2026-11-25",
        "basis": "daily",
        "held": False,
        "status": "ok",
    }
    row.update(overrides)
    return row


class Phase779Tests(unittest.TestCase):
    def test_asof_requires_exact_last_completed_session(self):
        self.assertEqual(classify_asof("2026-11-27", "2026-11-30"), "STALE_AS_OF")
        self.assertEqual(classify_asof("2026-11-30", "2026-11-30"), "AS_OF_CURRENT")
        self.assertEqual(classify_asof("2026-12-01", "2026-11-30"), "FUTURE_AS_OF")

    def test_stale_flow_rows_are_recorded_but_not_feature_eligible(self):
        payload = {
            "cite": citation(as_of="2026-11-27"),
            "asOf": "2026-11-27",
            "funds": [flow_row("SPY")],
            "total": {"funds": 1, "flowUsd": 200},
        }
        result = build_flow_snapshot(
            payload,
            last_completed_session="2026-11-30",
            first_seen_at_utc="2026-12-01T22:00:00Z",
            target_tickers=("SPY", "QQQ"),
        )
        self.assertEqual(result["freshness"], "STALE_AS_OF")
        self.assertEqual(result["target_rows_valid"], 1)
        self.assertFalse(result["rows"][0]["data_eligible_for_prospective_feature"])
        self.assertFalse(result["rows"][0]["signal_eligible"])
        self.assertEqual(result["target_rows_missing"], ["QQQ"])

    def test_current_flow_row_uses_only_etfiq_computed_fields(self):
        payload = {
            "cite": citation(as_of="2026-11-30"),
            "asOf": "2026-11-30",
            "funds": [flow_row(startNetAssetsUsd="DO_NOT_READ", startNetAssetsDate="invalid", navDate="invalid")],
            "total": {"funds": 1, "flowUsd": 200},
        }
        result = build_flow_snapshot(
            payload,
            last_completed_session="2026-11-30",
            first_seen_at_utc="2026-12-01T22:00:00Z",
            target_tickers=("SPY",),
        )
        row = result["rows"][0]
        self.assertTrue(row["data_eligible_for_prospective_feature"])
        self.assertFalse(row["signal_eligible"])
        self.assertAlmostEqual(row["flow_pct_of_start_aum_published"], 2.0)
        self.assertAlmostEqual(row["flow_ex_round_trip_usd"], 150.0)
        self.assertNotIn("nav_anchor_valid", row)
        self.assertNotIn("flow_ex_round_trip_pct_of_start_aum", row)
        self.assertFalse(any("start_net_assets" in key or "nav_date" in key for key in row))


    def test_flow_file_must_be_etfiq_computed(self):
        payload = {
            "cite": citation(as_of="2026-11-30", file_class="mixed"),
            "asOf": "2026-11-30",
            "funds": [flow_row()],
            "total": {"funds": 1, "flowUsd": 200},
        }
        with self.assertRaisesRegex(ValueError, "not classified as ETFIQ-computed"):
            build_flow_snapshot(
                payload,
                last_completed_session="2026-11-30",
                first_seen_at_utc="2026-12-01T22:00:00Z",
                target_tickers=("SPY",),
            )

    def test_missing_ticker_is_not_imputed_as_zero(self):
        payload = {
            "cite": citation(as_of="2026-11-30"),
            "asOf": "2026-11-30",
            "funds": [flow_row("SPY")],
            "total": {"funds": 1},
        }
        result = build_flow_snapshot(
            payload,
            last_completed_session="2026-11-30",
            first_seen_at_utc="2026-12-01T22:00:00Z",
            target_tickers=("SPY", "IWM"),
        )
        self.assertEqual(result["target_rows_missing"], ["IWM"])
        self.assertEqual([r["ticker"] for r in result["rows"]], ["SPY"])

    def test_duplicate_ticker_rows_are_quarantined(self):
        payload = {
            "cite": citation(as_of="2026-11-30"),
            "asOf": "2026-11-30",
            "funds": [flow_row("SPY"), flow_row("SPY", flowUsd=300.0)],
            "total": {"funds": 2},
        }
        result = build_flow_snapshot(
            payload,
            last_completed_session="2026-11-30",
            first_seen_at_utc="2026-12-01T22:00:00Z",
            target_tickers=("SPY",),
        )
        self.assertEqual(result["rows"], [])
        self.assertEqual(result["target_rows_quarantined"][0]["reason"], "DUPLICATE_TICKER_ROWS")

    def test_held_or_non_ok_flow_rows_are_excluded(self):
        payload = {
            "cite": citation(as_of="2026-11-30"),
            "asOf": "2026-11-30",
            "funds": [
                flow_row("SPY", held=True),
                flow_row("QQQ", status="review"),
            ],
            "total": {"funds": 2},
        }
        result = build_flow_snapshot(
            payload,
            last_completed_session="2026-11-30",
            first_seen_at_utc="2026-12-01T22:00:00Z",
            target_tickers=("SPY", "QQQ"),
        )
        self.assertEqual(result["rows"], [])
        self.assertEqual(
            {item["reason"] for item in result["target_rows_quarantined"]},
            {"HELD_OUT_BY_PUBLISHER", "PUBLISHER_STATUS_NOT_OK"},
        )

    def test_issuer_owned_aum_nav_fields_are_ignored(self):
        payload = {
            "cite": citation(as_of="2026-11-30"),
            "asOf": "2026-11-30",
            "funds": [flow_row("SPY", navDate="2026-11-30", startNetAssetsDate="not-a-date", startNetAssetsUsd="not-numeric")],
            "total": {"funds": 1},
        }
        result = build_flow_snapshot(
            payload,
            last_completed_session="2026-11-30",
            first_seen_at_utc="2026-12-01T22:00:00Z",
            target_tickers=("SPY",),
        )
        self.assertEqual(result["target_rows_valid"], 1)
        self.assertEqual(result["target_rows_quarantined"], [])
        self.assertNotIn("nav_anchor_valid", result["rows"][0])
        self.assertNotIn("flow_ex_round_trip_pct_of_start_aum", result["rows"][0])

    def test_missing_round_trip_is_not_assumed_zero(self):
        payload = {
            "cite": citation(as_of="2026-11-30"),
            "asOf": "2026-11-30",
            "funds": [flow_row("SPY", roundTripUsd=None)],
            "total": {"funds": 1},
        }
        result = build_flow_snapshot(
            payload,
            last_completed_session="2026-11-30",
            first_seen_at_utc="2026-12-01T22:00:00Z",
            target_tickers=("SPY",),
        )
        row = result["rows"][0]
        self.assertIsNone(row["round_trip_usd"])
        self.assertIsNone(row["flow_ex_round_trip_usd"])

    def test_tri_parser_extracts_only_etfiq_tri_values(self):
        payload = {
            "cite": citation(
                etfiq_fields=["tri", "first", "last", "count"],
                vendor_fields=["close"],
                as_of="2026-11-30",
            ),
            "first": "2026-11-25",
            "last": "2026-11-30",
            "count": 2,
            "series": [
                {"date": "2026-11-25", "tri": 100.0, "close": 500.0},
                {"date": "2026-11-30", "tri": 101.0, "close": 505.0},
            ],
        }
        points = extract_tri_points(payload)
        self.assertEqual(points, [
            {"date": "2026-11-25", "tri": 100.0},
            {"date": "2026-11-30", "tri": 101.0},
        ])
        summary, rows = build_series_snapshot(
            "SPY",
            payload,
            {
                "url": "https://etfiq.com/data/series/spy.json",
                "first_seen_at_utc": "2026-12-01T22:00:00Z",
                "response_sha256": "a" * 64,
                "response_bytes": 1234,
            },
            last_completed_session="2026-11-30",
        )
        self.assertTrue(summary["vendor_close_excluded"])
        self.assertEqual(rows[0]["attribution"], ATTRIBUTION)
        self.assertNotIn("close", rows[0])

    def test_tri_parallel_arrays_are_supported(self):
        payload = {
            "dates": ["2026-11-25", "2026-11-30"],
            "tri": [100.0, 101.0],
        }
        self.assertEqual(len(extract_tri_points(payload)), 2)

    def test_duplicate_tri_dates_fail_closed(self):
        payload = {
            "series": [
                {"date": "2026-11-30", "tri": 100.0},
                {"date": "2026-11-30", "tri": 101.0},
            ]
        }
        with self.assertRaisesRegex(ValueError, "duplicate TRI date"):
            extract_tri_points(payload)

    def test_series_requires_tri_to_be_etfiq_computed(self):
        payload = {
            "cite": citation(etfiq_fields=["first", "last"], vendor_fields=["close"]),
            "series": [{"date": "2026-11-30", "tri": 100.0, "close": 500.0}],
        }
        with self.assertRaisesRegex(ValueError, "tri is not identified"):
            build_series_snapshot(
                "SPY",
                payload,
                {
                    "url": "https://etfiq.com/data/series/spy.json",
                    "first_seen_at_utc": "2026-12-01T22:00:00Z",
                    "response_sha256": "b" * 64,
                    "response_bytes": 10,
                },
                last_completed_session="2026-11-30",
            )

    def test_series_declared_dates_must_match_points(self):
        payload = {
            "cite": citation(etfiq_fields=["tri"], vendor_fields=["close"]),
            "first": "2026-11-25",
            "last": "2026-12-01",
            "series": [{"date": "2026-11-25", "tri": 100.0}],
        }
        with self.assertRaisesRegex(ValueError, "last-date metadata"):
            build_series_snapshot(
                "SPY",
                payload,
                {
                    "url": "https://etfiq.com/data/series/spy.json",
                    "first_seen_at_utc": "2026-12-01T22:00:00Z",
                    "response_sha256": "c" * 64,
                    "response_bytes": 10,
                },
                last_completed_session="2026-11-30",
            )

    def test_flow_array_count_is_preserved_separately_from_declared_total(self):
        payload = {
            "cite": citation(as_of="2026-11-30"),
            "asOf": "2026-11-30",
            "funds": [flow_row("SPY"), flow_row("QQQ")],
            "fundsPublished": 4,
            "fundsNotRead": 2,
            "total": {"funds": 1},
        }
        result = build_flow_snapshot(
            payload,
            last_completed_session="2026-11-30",
            first_seen_at_utc="2026-12-01T22:00:00Z",
            target_tickers=("SPY", "QQQ"),
        )
        self.assertEqual(result["total_rows_in_snapshot"], 2)
        self.assertEqual(result["total_funds_reported"], 1)
        self.assertEqual(result["funds_published"] - result["funds_not_read"], 2)

    def test_flow_index_coverage_is_preserved(self):
        payload = {
            "cite": citation(as_of="2026-11-25"),
            "asOf": "2026-11-25",
            "daily": {"funds": 2952, "assetsPct": 57.7},
            "monthly": {"funds": 4410},
            "coverage": {
                "universe": {"funds": 5162},
                "daily": {"funds": 2952, "assetsPct": 57.7},
            },
        }
        result = build_index_summary(payload, "2026-11-30")
        self.assertEqual(result["daily_funds_index"], 2952)
        self.assertEqual(result["daily_assets_pct_index"], 57.7)
        self.assertEqual(result["freshness"], "STALE_AS_OF")


if __name__ == "__main__":
    unittest.main()
