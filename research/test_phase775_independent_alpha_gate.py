import unittest

import numpy as np
import pandas as pd

from research.phase775_independent_alpha_gate import (
    apply_transaction_costs,
    apply_matched_transaction_costs,
    assert_matched_exposure,
    assert_matched_average_exposure,
    insider_cluster_scores,
    paired_incremental_summary,
    residual_low_volatility_scores,
    assert_untouched_holdout,
    point_in_time_sector_map,
    point_in_time_return_series,
    point_in_time_universe,
    turnover_from_weights,
    validate_signal_timestamps,
    validate_terminal_return_coverage,
    volatility_target_weight,
)


class Phase775IndependentAlphaGateTests(unittest.TestCase):

    def test_residual_low_volatility_uses_only_signal_time_history(self):
        rng = np.random.default_rng(775)
        index = pd.date_range("2025-01-01", periods=62, freq="B", tz="UTC")
        market_values = rng.normal(0, 0.01, 62)
        sector_values = rng.normal(0, 0.008, 62)
        low_noise = rng.normal(0, 0.002, 62)
        high_noise = rng.normal(0, 0.03, 62)
        low_values = 0.7 * market_values + 0.5 * sector_values + low_noise
        high_values = 0.7 * market_values + 0.5 * sector_values + high_noise
        assets = pd.concat([
            self.return_vintages("LOW", index, low_values),
            self.return_vintages("HIGH", index, high_values),
        ], ignore_index=True)
        market = self.return_vintages("MARKET", index, market_values)
        sectors = self.return_vintages("TECH", index, sector_values)
        signal_at = index[59] + pd.Timedelta(hours=22)
        scores_a = residual_low_volatility_scores(
            assets, market, sectors, self.sector_vintages(["LOW", "HIGH"]), signal_at,
            membership_vintages=self.membership_vintages(["LOW", "HIGH"]),
        )
        future_mask = pd.to_datetime(assets["observation_date"], utc=True) > index[59]
        assets.loc[future_mask, "value"] = 0.50
        future_mask = pd.to_datetime(market["observation_date"], utc=True) > index[59]
        market.loc[future_mask, "value"] = 0.50
        future_mask = pd.to_datetime(sectors["observation_date"], utc=True) > index[59]
        sectors.loc[future_mask, "value"] = 0.50
        scores_b = residual_low_volatility_scores(
            assets, market, sectors, self.sector_vintages(["LOW", "HIGH"]), signal_at,
            membership_vintages=self.membership_vintages(["LOW", "HIGH"]),
        )
        pd.testing.assert_series_equal(scores_a, scores_b)
        self.assertGreater(scores_a["LOW"], scores_a["HIGH"])

    def test_residual_low_volatility_ignores_future_only_security_vintage(self):
        index = pd.date_range("2025-01-01", periods=60, freq="B", tz="UTC")
        asset = self.return_vintages("A", index, np.linspace(-0.01, 0.01, 60))
        future_index = pd.date_range("2026-01-01", periods=2, freq="B", tz="UTC")
        future = self.return_vintages("FUTURE", future_index, np.array([0.10, 0.20]))
        assets = pd.concat([asset, future], ignore_index=True)
        market = self.return_vintages("MARKET", index, np.linspace(-0.005, 0.005, 60))
        sectors = self.return_vintages("TECH", index, np.linspace(-0.004, 0.004, 60))
        scores = residual_low_volatility_scores(
            assets, market, sectors, self.sector_vintages(["A", "FUTURE"]),
            index[-1] + pd.Timedelta(hours=22),
            membership_vintages=self.membership_vintages(["A"]),
        )
        self.assertEqual(scores.index.tolist(), ["A"])

    def test_residual_low_volatility_fails_closed_when_active_member_has_no_sector(self):
        index = pd.date_range("2025-01-01", periods=60, freq="B", tz="UTC")
        assets = pd.concat([
            self.return_vintages("A", index, np.linspace(-0.01, 0.01, 60)),
            self.return_vintages("B", index, np.linspace(-0.02, 0.02, 60)),
        ], ignore_index=True)
        market = self.return_vintages("MARKET", index, np.linspace(-0.005, 0.005, 60))
        sectors = self.return_vintages("TECH", index, np.linspace(-0.004, 0.004, 60))
        with self.assertRaisesRegex(ValueError, "missing_pit_sector_mapping"):
            residual_low_volatility_scores(
                assets, market, sectors, self.sector_vintages(["A"]),
                index[-1] + pd.Timedelta(hours=22),
                membership_vintages=self.membership_vintages(["A", "B"]),
            )

    def test_residual_low_volatility_fails_closed_without_pit_sector_map(self):
        index = pd.date_range("2025-01-01", periods=60, freq="B", tz="UTC")
        assets = self.return_vintages("A", index, np.ones(60) * 0.01)
        market = self.return_vintages("MARKET", index, np.zeros(60))
        sectors = self.return_vintages("TECH", index, np.zeros(60))
        with self.assertRaisesRegex(ValueError, "missing_pit_sector_mapping"):
            residual_low_volatility_scores(
                assets, market, sectors, self.sector_vintages([]),
                index[-1] + pd.Timedelta(hours=22),
                membership_vintages=self.membership_vintages(["A"]),
            )

    def test_volatility_target_ignores_future_and_late_revised_returns(self):
        index = pd.date_range("2025-01-01", periods=22, freq="B", tz="UTC")
        values = np.array([0.01, -0.01] * 10 + [0.005, -0.005])
        returns = self.return_vintages("MARKET", index, values)
        signal_at = index[19] + pd.Timedelta(hours=22)
        weight_a = volatility_target_weight(returns, signal_at)
        future_mask = pd.to_datetime(returns["observation_date"], utc=True) > index[19]
        returns.loc[future_mask, "value"] = 0.90
        weight_b = volatility_target_weight(returns, signal_at)
        self.assertAlmostEqual(weight_a, weight_b)

    def test_volatility_target_requires_full_lagged_window(self):
        index = pd.date_range("2025-01-01", periods=10, freq="B", tz="UTC")
        returns = self.return_vintages("MARKET", index, np.zeros(10))
        with self.assertRaisesRegex(ValueError, "insufficient_realized_volatility_history"):
            volatility_target_weight(returns, index[-1] + pd.Timedelta(hours=22))


    def test_return_vintage_rejects_known_at_before_session_close(self):
        frame = self.return_vintages(
            "MARKET", pd.date_range("2025-01-02", periods=1, tz="UTC"), np.array([0.01]),
        )
        frame.loc[0, "known_at"] = "2025-01-02T20:59:59Z"
        with self.assertRaisesRegex(ValueError, "return_known_before_session_close"):
            point_in_time_return_series(frame, "MARKET", "2025-01-02T22:00:00Z")

    def test_return_vintage_is_unavailable_to_intraday_signal_before_close(self):
        frame = self.return_vintages(
            "MARKET", pd.date_range("2025-01-02", periods=1, tz="UTC"), np.array([0.01]),
        )
        with self.assertRaisesRegex(ValueError, "no_return_vintage_known_at_signal"):
            point_in_time_return_series(frame, "MARKET", "2025-01-02T20:59:59Z")

    def test_return_vintage_accepts_post_close_known_value(self):
        frame = self.return_vintages(
            "MARKET", pd.date_range("2025-01-02", periods=1, tz="UTC"), np.array([0.01]),
        )
        result = point_in_time_return_series(frame, "MARKET", "2025-01-02T22:00:00Z")
        self.assertAlmostEqual(result.iloc[0], 0.01)

    def test_return_vintage_requires_explicit_session_close_clock(self):
        frame = self.return_vintages(
            "MARKET", pd.date_range("2025-01-02", periods=1, tz="UTC"), np.array([0.01]),
        ).drop(columns=["session_close_at"])
        with self.assertRaisesRegex(ValueError, "missing_return_vintage_columns"):
            point_in_time_return_series(frame, "MARKET", "2025-01-02T22:00:00Z")

    def test_point_in_time_return_series_selects_only_known_vintage(self):
        vintages = pd.DataFrame([
            {
                "series_id": "MARKET", "observation_date": "2025-01-02", "value": 0.01,
                "session_close_at": "2025-01-02T21:00:00Z",
                "known_at": "2025-01-02T21:00:00Z", "superseded_at": "2025-01-04T21:00:00Z",
                "source_id": "fixture", "source_sha256": "a" * 64,
            },
            {
                "series_id": "MARKET", "observation_date": "2025-01-02", "value": 0.02,
                "session_close_at": "2025-01-02T21:00:00Z",
                "known_at": "2025-01-04T21:00:00Z", "superseded_at": None,
                "source_id": "fixture", "source_sha256": "b" * 64,
            },
            {
                "series_id": "MARKET", "observation_date": "2025-01-03", "value": 0.03,
                "session_close_at": "2025-01-03T21:00:00Z",
                "known_at": "2025-01-03T21:00:00Z", "superseded_at": None,
                "source_id": "fixture", "source_sha256": "c" * 64,
            },
        ])
        early = point_in_time_return_series(vintages, "MARKET", "2025-01-03T22:00:00Z")
        late = point_in_time_return_series(vintages, "MARKET", "2025-01-04T22:00:00Z")
        self.assertAlmostEqual(early.loc[pd.Timestamp("2025-01-02", tz="UTC")], 0.01)
        self.assertAlmostEqual(late.loc[pd.Timestamp("2025-01-02", tz="UTC")], 0.02)

    def test_point_in_time_return_series_rejects_overlapping_vintages(self):
        vintages = pd.DataFrame([
            {
                "series_id": "MARKET", "observation_date": "2025-01-02", "value": 0.01,
                "session_close_at": "2025-01-02T20:00:00Z",
                "known_at": "2025-01-02T21:00:00Z", "superseded_at": None,
                "source_id": "fixture", "source_sha256": "a" * 64,
            },
            {
                "series_id": "MARKET", "observation_date": "2025-01-02", "value": 0.02,
                "session_close_at": "2025-01-02T20:00:00Z",
                "known_at": "2025-01-02T22:00:00Z", "superseded_at": None,
                "source_id": "fixture", "source_sha256": "b" * 64,
            },
        ])
        with self.assertRaisesRegex(ValueError, "multiple_active_return_vintages"):
            point_in_time_return_series(vintages, "MARKET", "2025-01-03T00:00:00Z")

    def test_point_in_time_return_series_rejects_date_only_first_seen(self):
        vintages = pd.DataFrame([{
            "series_id": "MARKET", "observation_date": "2025-01-02", "value": 0.01,
            "session_close_at": "2025-01-02T20:00:00Z",
            "known_at": "2025-01-02", "superseded_at": None,
            "source_id": "fixture", "source_sha256": "a" * 64,
        }])
        with self.assertRaisesRegex(ValueError, "explicit_timezone"):
            point_in_time_return_series(vintages, "MARKET", "2025-01-03T00:00:00Z")

    def test_point_in_time_return_series_requires_source_hash(self):
        vintages = pd.DataFrame([{
            "series_id": "MARKET", "observation_date": "2025-01-02", "value": 0.01,
            "session_close_at": "2025-01-02T20:00:00Z",
            "known_at": "2025-01-02T21:00:00Z", "superseded_at": None,
            "source_id": "fixture", "source_sha256": "unknown",
        }])
        with self.assertRaisesRegex(ValueError, "invalid_return_source_sha256"):
            point_in_time_return_series(vintages, "MARKET", "2025-01-03T00:00:00Z")

    def test_point_in_time_return_series_excludes_not_yet_seen_same_day_value(self):
        vintages = pd.DataFrame([{
            "series_id": "MARKET", "observation_date": "2025-01-02", "value": 0.01,
            "session_close_at": "2025-01-02T20:00:00Z",
            "known_at": "2025-01-02T21:00:00Z", "superseded_at": None,
            "source_id": "fixture", "source_sha256": "a" * 64,
        }])
        with self.assertRaisesRegex(ValueError, "no_return_vintage_known_at_signal"):
            point_in_time_return_series(vintages, "MARKET", "2025-01-02T20:00:00Z")


    def test_insider_cluster_counts_only_public_known_verified_cash_purchases(self):
        signal_at = pd.Timestamp("2026-12-01T16:00:00Z")
        events = pd.DataFrame([
            {"security_id":"A","owner_id":"O1","transaction_date":"2026-11-20T00:00:00Z","first_public_at":"2026-11-21T12:00:00Z","is_open_market_purchase":True,"execution_verified":True,"is_derivative":False,"identity_status":"VERIFIED"},
            {"security_id":"A","owner_id":"O2","transaction_date":"2026-11-22T00:00:00Z","first_public_at":"2026-11-23T12:00:00Z","is_open_market_purchase":True,"execution_verified":True,"is_derivative":False,"identity_status":"VERIFIED"},
            {"security_id":"A","owner_id":"O3","transaction_date":"2026-11-24T00:00:00Z","first_public_at":"2026-12-02T12:00:00Z","is_open_market_purchase":True,"execution_verified":True,"is_derivative":False,"identity_status":"VERIFIED"},
            {"security_id":"A","owner_id":"O4","transaction_date":"2026-11-24T00:00:00Z","first_public_at":"2026-11-25T12:00:00Z","is_open_market_purchase":False,"execution_verified":True,"is_derivative":False,"identity_status":"VERIFIED"},
            {"security_id":"A","owner_id":"O5","transaction_date":"2026-11-24T00:00:00Z","first_public_at":"2026-11-25T12:00:00Z","is_open_market_purchase":True,"execution_verified":True,"is_derivative":True,"identity_status":"VERIFIED"},
            {"security_id":"A","owner_id":"O6","transaction_date":"2026-11-24T00:00:00Z","first_public_at":"2026-11-25T12:00:00Z","is_open_market_purchase":True,"execution_verified":True,"is_derivative":False,"identity_status":"UNRESOLVED"},
        ])
        scores = insider_cluster_scores(events, signal_at)
        self.assertEqual(scores.to_dict(), {"A": 2})


    def test_insider_cluster_rejects_date_only_first_public_clock(self):
        events = pd.DataFrame([{
            "security_id": "A", "owner_id": "O1",
            "transaction_date": "2026-11-20",
            "first_public_at": "2026-11-21",
            "is_open_market_purchase": True, "execution_verified": True,
            "is_derivative": False, "identity_status": "VERIFIED",
        }])
        with self.assertRaisesRegex(ValueError, "explicit_timezone:first_public_at"):
            insider_cluster_scores(events, "2026-12-01T16:00:00Z")

    def test_terminal_return_rejects_date_only_knowledge_clock(self):
        positions = pd.DataFrame([{
            "security_id": "A", "exit_at": "2024-03-01T21:00:00Z",
        }])
        outcomes = pd.DataFrame([{
            "security_id": "A", "last_trade_at": "2024-02-01T21:00:00Z",
            "is_delisted": True, "terminal_return": -0.42,
            "known_at": "2024-02-15",
        }])
        with self.assertRaisesRegex(ValueError, "explicit_timezone:known_at"):
            validate_terminal_return_coverage(
                positions, outcomes, "2024-03-05T00:00:00Z",
            )

    def test_terminal_return_rejects_date_only_label_cutoff(self):
        positions = pd.DataFrame([{
            "security_id": "A", "exit_at": "2024-03-01T21:00:00Z",
        }])
        outcomes = pd.DataFrame([{
            "security_id": "A", "last_trade_at": "2024-02-01T21:00:00Z",
            "is_delisted": True, "terminal_return": -0.42,
            "known_at": "2024-02-15T00:00:00Z",
        }])
        with self.assertRaisesRegex(ValueError, "signal_timestamp_must_be_timezone_aware"):
            validate_terminal_return_coverage(positions, outcomes, "2024-03-05")

    def test_paired_incremental_summary_withholds_inference_for_eight_rebalances(self):
        dates = pd.date_range("2024-01-01", periods=8, freq="21D")
        candidate = pd.Series(np.repeat(0.001, 8), index=dates)
        baseline = pd.Series(np.repeat(0.0009, 8), index=dates)
        result = paired_incremental_summary(candidate, baseline)
        self.assertEqual(result["status"], "INSUFFICIENT_INDEPENDENT_REBALANCES")
        self.assertEqual(result["independent_rebalance_observations"], 8)
        self.assertEqual(result["block_bootstrap_95"], {})

    def test_paired_incremental_summary_bootstrap_is_deterministic(self):
        dates = pd.date_range("2020-01-01", periods=40, freq="21D")
        candidate = pd.Series(np.linspace(0.001, 0.002, 40), index=dates)
        baseline = pd.Series(np.zeros(40), index=dates)
        a = paired_incremental_summary(candidate, baseline, block_lengths=(2, 4), bootstrap_samples=200)
        b = paired_incremental_summary(candidate, baseline, block_lengths=(2, 4), bootstrap_samples=200)
        self.assertEqual(a, b)
        self.assertEqual(a["status"], "BOOTSTRAP_AVAILABLE_NOT_PROMOTION")
        self.assertEqual(set(a["block_bootstrap_95"]), {"2", "4"})

    def test_paired_incremental_summary_rejects_date_mismatch(self):
        candidate = pd.Series([0.01, 0.02], index=pd.to_datetime(["2024-01-02", "2024-01-03"]))
        baseline = pd.Series([0.01, 0.02], index=pd.to_datetime(["2024-01-02", "2024-01-04"]))
        with self.assertRaisesRegex(ValueError, "dates_not_aligned"):
            paired_incremental_summary(candidate, baseline)


    def test_pit_sector_map_excludes_future_known_sector(self):
        frame = pd.DataFrame([{
            "security_id": "A", "effective_from": "2020-01-01T00:00:00Z",
            "effective_to": None, "known_at": "2024-01-03T00:00:00Z",
            "superseded_at": None, "identity_status": "VERIFIED", "sector": "TECH",
        }])
        self.assertEqual(point_in_time_sector_map(frame, "2024-01-02T16:00:00Z"), {})

    def test_matched_costs_apply_same_rate_to_both_books(self):
        dates = pd.to_datetime(["2024-01-02", "2024-02-01"])
        candidate = pd.DataFrame({"date":dates,"gross_return":[0.01,0.02],"turnover":[1.0,0.5]})
        baseline = pd.DataFrame({"date":dates,"gross_return":[0.009,0.018],"turnover":[0.8,0.4]})
        cand_net, base_net = apply_matched_transaction_costs(candidate, baseline, 10.0)
        self.assertTrue((cand_net["cost_bps_per_side"] == 10.0).all())
        self.assertTrue((base_net["cost_bps_per_side"] == 10.0).all())
        self.assertAlmostEqual(cand_net.loc[0,"net_return"], 0.009)
        self.assertAlmostEqual(base_net.loc[0,"net_return"], 0.0082)

    def test_turnover_counts_buys_and_sells(self):
        self.assertAlmostEqual(turnover_from_weights({}, {"A": 1.0}), 1.0)
        self.assertAlmostEqual(turnover_from_weights({"A": 1.0}, {}), 1.0)
        self.assertAlmostEqual(turnover_from_weights({}, {"A": 1.0, "B": -1.0}), 2.0)

    def test_transaction_cost_is_applied_to_turnover(self):
        frame = pd.DataFrame({"gross_return": [0.01], "turnover": [2.0]})
        result = apply_transaction_costs(frame, 10.0)
        self.assertAlmostEqual(result.loc[0, "cost_return"], 0.002)
        self.assertAlmostEqual(result.loc[0, "net_return"], 0.008)

    def test_transaction_cost_rejects_invalid_inputs(self):
        with self.assertRaises(ValueError):
            apply_transaction_costs(pd.DataFrame({"gross_return": [0.1], "turnover": [-1.0]}), 10.0)
        with self.assertRaises(ValueError):
            apply_transaction_costs(pd.DataFrame({"gross_return": [0.1], "turnover": [1.0]}), -1.0)

    def return_vintages(self, series_id, index, values):
        rows = []
        for date, value in zip(index, values):
            observation_date = pd.Timestamp(date).tz_convert("UTC").normalize()
            known_at = observation_date + pd.Timedelta(hours=21)
            rows.append({
                "series_id": str(series_id),
                "observation_date": observation_date.strftime("%Y-%m-%d"),
                "value": float(value),
                "session_close_at": known_at.isoformat().replace("+00:00", "Z"),
                "known_at": known_at.isoformat().replace("+00:00", "Z"),
                "superseded_at": None,
                "source_id": "synthetic-fixture",
                "source_sha256": "a" * 64,
            })
        return pd.DataFrame(rows, columns=[
            "series_id", "observation_date", "value", "session_close_at", "known_at",
            "superseded_at", "source_id", "source_sha256",
        ])

    def sector_vintages(self, security_ids):
        rows = [{
            "security_id": security_id, "effective_from": "2020-01-01T00:00:00Z",
            "effective_to": None, "known_at": "2020-01-01T00:00:00Z",
            "superseded_at": None, "identity_status": "VERIFIED", "sector": "TECH",
        } for security_id in security_ids]
        return pd.DataFrame(rows, columns=[
            "security_id", "effective_from", "effective_to", "known_at",
            "superseded_at", "identity_status", "sector",
        ])

    def membership_vintages(self, security_ids):
        rows = [{
            "security_id": security_id,
            "effective_from": "2020-01-01T00:00:00Z",
            "effective_to": None,
            "known_at": "2020-01-01T00:00:00Z",
            "superseded_at": None,
            "identity_status": "VERIFIED",
        } for security_id in security_ids]
        return pd.DataFrame(rows, columns=[
            "security_id", "effective_from", "effective_to", "known_at",
            "superseded_at", "identity_status",
        ])

    def membership_fixture(self):
        return pd.DataFrame([
            {
                "security_id": "A", "effective_from": "2020-01-01T00:00:00Z",
                "effective_to": None, "known_at": "2020-01-01T00:00:00Z",
                "superseded_at": None, "identity_status": "VERIFIED",
            },
            {
                "security_id": "B", "effective_from": "2020-01-01T00:00:00Z",
                "effective_to": None, "known_at": "2024-01-03T00:00:00Z",
                "superseded_at": None, "identity_status": "VERIFIED",
            },
        ])

    def test_pit_universe_excludes_future_known_membership(self):
        result = point_in_time_universe(self.membership_fixture(), "2024-01-02T16:00:00Z")
        self.assertEqual(result, ["A"])

    def test_pit_universe_rejects_date_only_known_at(self):
        frame = self.membership_fixture().iloc[[0]].copy()
        frame.loc[frame.index[0], "known_at"] = "2020-01-01"
        with self.assertRaisesRegex(ValueError, "explicit_timezone:known_at"):
            point_in_time_universe(frame, "2024-01-02T16:00:00Z")

    def test_pit_universe_requires_timezone_aware_signal(self):
        with self.assertRaisesRegex(ValueError, "signal_timestamp_must_be_timezone_aware"):
            point_in_time_universe(self.membership_fixture(), "2024-01-02")

    def test_pit_universe_rejects_malformed_optional_timestamp(self):
        frame = self.membership_fixture().iloc[[0]].copy()
        frame.loc[frame.index[0], "effective_to"] = "not-a-date"
        with self.assertRaisesRegex(ValueError, "malformed_membership_timestamp"):
            point_in_time_universe(frame, "2024-01-02T16:00:00Z")

    def test_pit_universe_rejects_unverified_active_identity(self):
        frame = self.membership_fixture().iloc[[0]].copy()
        frame.loc[frame.index[0], "identity_status"] = "UNRESOLVED"
        with self.assertRaisesRegex(ValueError, "active_identity_not_verified"):
            point_in_time_universe(frame, "2024-01-02T16:00:00Z")

    def test_pit_universe_rejects_overlapping_active_vintages(self):
        frame = self.membership_fixture().iloc[[0]].copy()
        duplicate = frame.copy()
        duplicate["known_at"] = "2021-01-01T00:00:00Z"
        frame = pd.concat([frame, duplicate], ignore_index=True)
        with self.assertRaisesRegex(ValueError, "multiple_active_membership_vintages"):
            point_in_time_universe(frame, "2024-01-02T16:00:00Z")

    def test_signal_rejects_blank_security_id(self):
        frame = pd.DataFrame([{
            "security_id": " ", "signal_at": "2024-01-02T16:00:00Z",
            "feature_known_at": "2024-01-02T15:00:00Z",
            "entry_at": "2024-01-03T14:30:00Z",
        }])
        with self.assertRaisesRegex(ValueError, "missing_signal_security_id"):
            validate_signal_timestamps(frame)

    def test_signal_timestamps_reject_date_only_clocks(self):
        frame = pd.DataFrame([{
            "security_id": "A", "signal_at": "2024-01-02",
            "feature_known_at": "2024-01-02T15:00:00Z",
            "entry_at": "2024-01-03T14:30:00Z",
        }])
        with self.assertRaisesRegex(ValueError, "explicit_timezone:signal_at"):
            validate_signal_timestamps(frame)

    def test_signal_rejects_feature_known_after_signal(self):
        frame = pd.DataFrame([{
            "security_id": "A", "signal_at": "2024-01-02T16:00:00Z",
            "feature_known_at": "2024-01-02T16:01:00Z",
            "entry_at": "2024-01-03T14:30:00Z",
        }])
        with self.assertRaisesRegex(ValueError, "feature_not_known_at_signal"):
            validate_signal_timestamps(frame)

    def test_signal_requires_entry_after_signal(self):
        frame = pd.DataFrame([{
            "security_id": "A", "signal_at": "2024-01-02T16:00:00Z",
            "feature_known_at": "2024-01-02T15:00:00Z",
            "entry_at": "2024-01-02T15:59:00Z",
        }])
        with self.assertRaisesRegex(ValueError, "entry_not_after_signal"):
            validate_signal_timestamps(frame)

    def test_terminal_return_coverage_rejects_unknown_delisting_status(self):
        positions = pd.DataFrame([{"security_id": "A", "exit_at": "2024-03-01T00:00:00Z"}])
        outcomes = pd.DataFrame([{
            "security_id": "A", "last_trade_at": "2024-02-01T00:00:00Z",
            "is_delisted": None, "terminal_return": -0.42,
            "known_at": "2024-02-15T00:00:00Z",
        }])
        with self.assertRaisesRegex(ValueError, "invalid_delisting_status"):
            validate_terminal_return_coverage(positions, outcomes, "2024-03-05T00:00:00Z")

    def test_delisted_position_requires_terminal_return(self):
        positions = pd.DataFrame([{"security_id": "A", "exit_at": "2024-03-01T00:00:00Z"}])
        outcomes = pd.DataFrame([{
            "security_id": "A", "last_trade_at": "2024-02-01T00:00:00Z",
            "is_delisted": True, "terminal_return": np.nan,
            "known_at": "2024-02-15T00:00:00Z",
        }])
        with self.assertRaisesRegex(ValueError, "delisted_position_without_known_terminal_return"):
            validate_terminal_return_coverage(positions, outcomes, "2024-03-05T00:00:00Z")

    def test_terminal_return_coverage_passes_complete_outcome(self):
        positions = pd.DataFrame([{"security_id": "A", "exit_at": "2024-03-01T00:00:00Z"}])
        outcomes = pd.DataFrame([{
            "security_id": "A", "last_trade_at": "2024-02-01T00:00:00Z",
            "is_delisted": True, "terminal_return": -0.42,
            "known_at": "2024-02-15T00:00:00Z",
        }])
        validate_terminal_return_coverage(positions, outcomes, "2024-03-05T00:00:00Z")

    def test_candidate_and_baseline_must_match_exposure_and_calendar(self):
        candidate = pd.DataFrame({
            "date": ["2024-01-02", "2024-02-01"],
            "gross_exposure": [1.0, 0.8], "net_exposure": [1.0, 0.8],
            "rebalance_flag": [True, True],
        })
        baseline = candidate.copy()
        assert_matched_exposure(candidate, baseline)
        baseline.loc[1, "gross_exposure"] = 1.0
        with self.assertRaisesRegex(ValueError, "gross_exposure_mismatch"):
            assert_matched_exposure(candidate, baseline)

    def test_average_exposure_match_allows_variable_daily_weights_under_common_cap(self):
        candidate = pd.DataFrame({
            "date": ["2024-01-02", "2024-02-01"],
            "gross_exposure": [0.8, 1.0], "net_exposure": [0.8, 1.0],
            "rebalance_flag": [True, True],
        })
        baseline = pd.DataFrame({
            "date": ["2024-01-02", "2024-02-01"],
            "gross_exposure": [0.9, 0.9], "net_exposure": [0.9, 0.9],
            "rebalance_flag": [True, True],
        })
        assert_matched_average_exposure(candidate, baseline, max_gross_exposure=1.0)
        with self.assertRaisesRegex(ValueError, "average_gross_exposure_mismatch"):
            assert_matched_average_exposure(candidate, baseline.assign(gross_exposure=[0.8, 0.8]))
        with self.assertRaisesRegex(ValueError, "gross_exposure_cap_exceeded"):
            assert_matched_average_exposure(candidate, baseline, max_gross_exposure=0.95)
        with self.assertRaisesRegex(ValueError, "rebalance_calendar_mismatch"):
            assert_matched_average_exposure(candidate, baseline.assign(rebalance_flag=[True, False]))

    def test_holdout_must_start_after_previously_inspected_period(self):
        with self.assertRaisesRegex(ValueError, "holdout_overlaps_previously_inspected_period"):
            assert_untouched_holdout(
                "2020-12-31", "2023-12-31", "2024-01-01",
                "2025-12-31", "2026-01-01", "2026-12-01",
            )
        assert_untouched_holdout(
            "2020-12-31", "2023-12-31", "2024-01-01",
            "2026-12-01", "2026-12-02", "2026-12-01",
        )


if __name__ == "__main__":
    unittest.main()
