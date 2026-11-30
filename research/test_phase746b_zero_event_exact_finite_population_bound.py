import itertools
import math
import unittest

from research.phase746b_zero_event_exact_finite_population_bound import (
    audit_manifest,
    exact_zero_event_upper_bound,
    max_zero_probability_allocation,
)


def brute_max_zero_probability(Ns, ns, K):
    best = -1.0
    best_alloc = None
    ranges = [range(N - n + 1) for N, n in zip(Ns, ns)]
    for alloc in itertools.product(*ranges):
        if sum(alloc) != K:
            continue
        p = 1.0
        for N, n, k in zip(Ns, ns, alloc):
            for j in range(n):
                p *= (N - k - j) / (N - j)
        if p > best:
            best, best_alloc = p, list(alloc)
    return best, best_alloc


class ExactAllocationTests(unittest.TestCase):
    def test_heap_matches_exhaustive_allocation_small_population(self):
        Ns, ns = [8, 9, 7], [2, 3, 2]
        for K in range(sum(N - n for N, n in zip(Ns, ns)) + 1):
            logp, allocation = max_zero_probability_allocation(Ns, ns, K)
            brute, brute_alloc = brute_max_zero_probability(Ns, ns, K)
            self.assertAlmostEqual(math.exp(logp), brute, places=12)
            self.assertEqual(sum(allocation), K)
            self.assertIsNotNone(brute_alloc)

    def test_zero_event_upper_bound_is_nonzero_and_brackets_alpha(self):
        result = exact_zero_event_upper_bound([100, 120], [10, 12], alpha=0.05)
        self.assertGreater(result["upper_population_positive_count"], 0)
        self.assertGreaterEqual(
            result["max_zero_observation_probability_at_upper_count"], 0.05
        )
        self.assertLess(
            result["max_zero_observation_probability_at_first_rejected_count"], 0.05
        )

    def test_rejects_invalid_counts(self):
        with self.assertRaises(ValueError):
            max_zero_probability_allocation([10], [11], 0)
        with self.assertRaises(ValueError):
            exact_zero_event_upper_bound([10], [2], alpha=1.0)


class ManifestAuditTests(unittest.TestCase):
    def test_phase746_control_zero_event_bounds(self):
        manifest = {
            "phase": 746,
            "status": "PASS_PROBABILITY_SAMPLE_PRIMARY_ADJUDICATION",
            "generated_utc": "2026-11-30T18:18:00Z",
            "sample_design": {
                "role_plans": {
                    "CONTROL_BUY_WITHOUT_VENUE": {
                        "population_total": 220,
                        "sample_total": 22,
                        "strata": {
                            "a": {"population_count": 100, "sample_count": 10},
                            "b": {"population_count": 120, "sample_count": 12},
                        },
                    },
                    "CONTROL_PRIVATE_PURCHASE": {
                        "population_total": 220,
                        "sample_total": 22,
                        "strata": {
                            "a": {"population_count": 100, "sample_count": 10},
                            "b": {"population_count": 120, "sample_count": 12},
                        },
                    },
                }
            },
            "primary_results": [],
        }
        for role in ("CONTROL_BUY_WITHOUT_VENUE", "CONTROL_PRIVATE_PURCHASE"):
            for _ in range(22):
                manifest["primary_results"].append({
                    "sample_role": role,
                    "primary_status": "MATCH_BULK_AND_PRIMARY_XML",
                    "same_sentence_positive_row_count": 0,
                })
        out = audit_manifest(manifest)
        self.assertTrue(out["preregistered_degenerate_normal_intervals_flagged"])
        self.assertGreater(
            out["zero_event_bounds"]["CONTROL_BUY_WITHOUT_VENUE"][
                "upper_population_positive_rate"
            ],
            0.0,
        )

    def test_manifest_with_nonresponse_fails_closed(self):
        manifest = {
            "phase": 746,
            "status": "PASS_PROBABILITY_SAMPLE_PRIMARY_ADJUDICATION",
            "generated_utc": "2026-11-30T18:18:00Z",
            "sample_design": {
                "role_plans": {
                    "CONTROL_BUY_WITHOUT_VENUE": {
                        "population_total": 10, "sample_total": 1,
                        "strata": {"a": {"population_count": 10, "sample_count": 1}},
                    },
                    "CONTROL_PRIVATE_PURCHASE": {
                        "population_total": 10, "sample_total": 1,
                        "strata": {"a": {"population_count": 10, "sample_count": 1}},
                    },
                }
            },
            "primary_results": [
                {"sample_role": "CONTROL_BUY_WITHOUT_VENUE", "primary_status": "FAILED", "same_sentence_positive_row_count": 0},
                {"sample_role": "CONTROL_PRIVATE_PURCHASE", "primary_status": "MATCH_BULK_AND_PRIMARY_XML", "same_sentence_positive_row_count": 0},
            ],
        }
        with self.assertRaisesRegex(ValueError, "nonresponse_present"):
            audit_manifest(manifest)


if __name__ == "__main__":
    unittest.main()
