import unittest

import numpy as np
import pandas as pd

from research.phase775_independent_alpha_gate import (
    apply_transaction_costs,
    assert_matched_exposure,
    assert_untouched_holdout,
    point_in_time_universe,
    turnover_from_weights,
    validate_signal_timestamps,
    validate_terminal_return_coverage,
)


class Phase775IndependentAlphaGateTests(unittest.TestCase):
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
