import unittest

import numpy as np
import pandas as pd

from research.phase775_independent_alpha_gate import (
    apply_transaction_costs,
    apply_matched_transaction_costs,
    assert_matched_exposure,
    insider_cluster_scores,
    paired_incremental_summary,
    residual_low_volatility_scores,
    assert_untouched_holdout,
    point_in_time_sector_map,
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
        market = pd.Series(rng.normal(0, 0.01, 62), index=index)
        sector = pd.DataFrame({"TECH": rng.normal(0, 0.008, 62)}, index=index)
        low_noise = rng.normal(0, 0.002, 62)
        high_noise = rng.normal(0, 0.03, 62)
        assets = pd.DataFrame({
            "LOW": 0.7 * market.to_numpy() + 0.5 * sector["TECH"].to_numpy() + low_noise,
            "HIGH": 0.7 * market.to_numpy() + 0.5 * sector["TECH"].to_numpy() + high_noise,
        }, index=index)
        signal_at = index[59]
        scores_a = residual_low_volatility_scores(
            assets, market, sector, self.sector_vintages(["LOW", "HIGH"]), signal_at,
        )
        assets.loc[index[60]:, :] = 0.50
        market.loc[index[60]:] = 0.50
        sector.loc[index[60]:, "TECH"] = 0.50
        scores_b = residual_low_volatility_scores(
            assets, market, sector, self.sector_vintages(["LOW", "HIGH"]), signal_at,
        )
        pd.testing.assert_series_equal(scores_a, scores_b)
        self.assertGreater(scores_a["LOW"], scores_a["HIGH"])

    def test_residual_low_volatility_excludes_signal_session_intraday_and_post_close(self):
        rng = np.random.default_rng(1775)
        index = pd.date_range("2025-01-01", periods=62, freq="B", tz="UTC")
        market = pd.Series(rng.normal(0, 0.01, 62), index=index)
        sectors = pd.DataFrame({"TECH": rng.normal(0, 0.008, 62)}, index=index)
        assets = pd.DataFrame({
            "A": 0.7 * market.to_numpy() + 0.5 * sectors["TECH"].to_numpy()
                 + rng.normal(0, 0.01, 62)
        }, index=index)
        vintages = self.sector_vintages(["A"])
        for signal_at in (
            index[59] + pd.Timedelta(hours=10),
            index[59] + pd.Timedelta(hours=23),
        ):
            before = residual_low_volatility_scores(
                assets, market, sectors, vintages, signal_at,
            )
            changed_assets = assets.copy()
            changed_market = market.copy()
            changed_sectors = sectors.copy()
            changed_assets.loc[index[59], "A"] = 10.0
            changed_market.loc[index[59]] = -10.0
            changed_sectors.loc[index[59], "TECH"] = 20.0
            after = residual_low_volatility_scores(
                changed_assets, changed_market, changed_sectors, vintages, signal_at,
            )
            pd.testing.assert_series_equal(before, after)

    def test_residual_low_volatility_fails_closed_without_pit_sector_map(self):
        index = pd.date_range("2025-01-01", periods=60, freq="B", tz="UTC")
        market = pd.Series(np.zeros(60), index=index)
        sectors = pd.DataFrame({"TECH": np.zeros(60)}, index=index)
        assets = pd.DataFrame({"A": np.ones(60) * 0.01}, index=index)
        with self.assertRaisesRegex(ValueError, "missing_pit_sector_mapping"):
            residual_low_volatility_scores(assets, market, sectors, self.sector_vintages([]), index[-1])

    def test_volatility_target_ignores_future_returns(self):
        index = pd.date_range("2025-01-01", periods=22, freq="B", tz="UTC")
        values = np.array([0.01, -0.01] * 10 + [0.005, -0.005])
        returns = pd.Series(values, index=index)
        signal_at = index[20]
        weight_a = volatility_target_weight(returns, signal_at)
        returns.loc[index[21]:] = 0.90
        weight_b = volatility_target_weight(returns, signal_at)
        self.assertAlmostEqual(weight_a, weight_b)

    def test_volatility_target_excludes_signal_session_intraday_and_post_close(self):
        index = pd.date_range("2025-01-01", periods=22, freq="B", tz="UTC")
        returns = pd.Series(np.array([0.01, -0.01] * 11), index=index)
        changed = returns.copy()
        changed.loc[index[19]] = 0.95
        for signal_at in (
            index[19] + pd.Timedelta(hours=10),
            index[19] + pd.Timedelta(hours=23),
        ):
            before = volatility_target_weight(returns, signal_at, window=18)
            after = volatility_target_weight(changed, signal_at, window=18)
            self.assertAlmostEqual(before, after)

    def test_volatility_target_requires_full_lagged_window(self):
        index = pd.date_range("2025-01-01", periods=10, freq="B", tz="UTC")
        returns = pd.Series(np.zeros(10), index=index)
        with self.assertRaisesRegex(ValueError, "insufficient_realized_volatility_history"):
            volatility_target_weight(returns, index[-1])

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
