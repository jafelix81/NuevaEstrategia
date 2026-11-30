import unittest

from research import phase746_form4_probability_sample_validation as phase


class SECXSDDateTests(unittest.TestCase):
    def test_timezone_qualified_xml_dates_reconcile_to_bulk_calendar_dates(self):
        raw_dates = ["2022-05-31-05:00", "2022-06-01-05:00"]
        normalized = sorted(phase.p733.normalize_sec_date(x) for x in raw_dates)
        filing = {
            "p_a_row_count": 2,
            "transaction_dates": ["2022-05-31", "2022-06-01"],
            "transaction_field_reference_pairs": [],
            "bulk_footnote_text_sha256_by_id": {},
            "row_bucket_counts": {"BUY_OPEN_MARKET_EXPLICIT": 2},
            "bucket": "BUY_OPEN_MARKET_EXPLICIT",
            "issuer_cik": "0001408057",
        }
        primary = {
            "p_a_row_count": 2,
            "transaction_dates": normalized,
            "transaction_field_reference_pairs": [],
            "footnote_text_sha256_by_id": {},
            "row_bucket_counts": {"BUY_OPEN_MARKET_EXPLICIT": 2},
            "bucket": "BUY_OPEN_MARKET_EXPLICIT",
            "issuer_cik": "0001408057",
        }
        matches = phase.p734.bulk_primary_component_matches(filing, primary)
        self.assertEqual(normalized, filing["transaction_dates"])
        self.assertTrue(matches["transaction_dates"])
        self.assertTrue(all(matches.values()))

    def test_timezone_qualified_dates_are_not_utc_shifted(self):
        self.assertEqual(
            phase.p733.normalize_sec_date("2013-03-28-04:00"),
            "2013-03-28",
        )
        self.assertEqual(
            phase.p733.normalize_sec_date("2023-04-07-05:00"),
            "2023-04-07",
        )
        self.assertEqual(
            phase.p733.normalize_sec_date("2026-01-04+00:00"),
            "2026-01-04",
        )
        self.assertEqual(phase.p733.normalize_sec_date("2026-01-04-15:00"), "")


class AllocationTests(unittest.TestCase):
    def test_allocation_hits_target_and_respects_population(self):
        counts = {"2006-2010": 100, "2011-2015": 200, "2016-2020": 50, "2021-2026": 5}
        allocation = phase.allocate_counts(counts, 120, 10)
        self.assertEqual(sum(allocation.values()), 120)
        self.assertTrue(all(0 <= allocation[k] <= counts[k] for k in counts))
        self.assertTrue(all(allocation[k] >= min(10, counts[k]) for k in counts))

    def test_allocation_censuses_small_population(self):
        counts = {"a": 2, "b": 3}
        self.assertEqual(phase.allocate_counts(counts, 20, 5), counts)

    def test_zero_population_returns_zero_allocations(self):
        self.assertEqual(phase.allocate_counts({"a": 0, "b": 0}, 10, 2), {"a": 0, "b": 0})


class ProbabilitySampleTests(unittest.TestCase):
    def _filings(self):
        rows = []
        accession_n = 1
        for year in (2008, 2013, 2018, 2024):
            quarter = f"{year}Q1"
            for bucket in phase.BUCKETS.values():
                for i in range(50):
                    rows.append({
                        "quarter": quarter,
                        "bucket": bucket,
                        "accession": f"0000000000-{str(year)[2:]}-{accession_n:06d}",
                        "issuer_cik": "12345",
                        "issuer_symbol": "TEST",
                        "filing_date": f"01-JAN-{year}",
                        "p_a_row_count": 1,
                        "transaction_dates": [f"{year}-01-01"],
                        "transaction_field_reference_pairs": [],
                        "bulk_footnote_text_sha256_by_id": {},
                        "row_bucket_counts": {bucket: 1},
                    })
                    accession_n += 1
        return rows

    def test_seeded_sample_is_reproducible(self):
        rows = self._filings()
        first, plan1 = phase.select_probability_sample(rows, seed="seed-a")
        second, plan2 = phase.select_probability_sample(list(reversed(rows)), seed="seed-a")
        self.assertEqual(
            [(x["accession"], x["sample_role"]) for x in first],
            [(x["accession"], x["sample_role"]) for x in second],
        )
        self.assertEqual(plan1, plan2)

    def test_different_seed_changes_sample(self):
        rows = self._filings()
        first, _ = phase.select_probability_sample(rows, seed="seed-a")
        second, _ = phase.select_probability_sample(rows, seed="seed-b")
        self.assertNotEqual(
            {x["accession"] for x in first},
            {x["accession"] for x in second},
        )

    def test_accession_sampling_does_not_deduplicate_issuers(self):
        rows = self._filings()
        selected, plan = phase.select_probability_sample(rows, seed="seed-a")
        self.assertEqual(plan["issuer_deduplicated"], False)
        self.assertLess(plan["distinct_issuer_ciks"], plan["selected_total"])
        self.assertGreater(plan["issuer_repeats_in_sample"], 0)

    def test_all_roles_have_known_inclusion_probabilities(self):
        selected, plan = phase.select_probability_sample(self._filings(), seed="seed-a")
        self.assertEqual(plan["selected_total"], len(selected))
        for row in selected:
            n = row["sample_stratum_count"]
            N = row["population_stratum_count"]
            self.assertAlmostEqual(row["inclusion_probability"], n / N)
            self.assertAlmostEqual(row["sampling_weight"], N / n)
            self.assertGreater(row["inclusion_probability"], 0)
            self.assertLessEqual(row["inclusion_probability"], 1)


class EstimatorTests(unittest.TestCase):
    def test_missing_documents_produce_worst_case_nonresponse_bounds(self):
        role = "POSITIVE_OPEN_MARKET_LEXICAL"
        plan = {
            "population_total": 200,
            "sample_total": 20,
            "strata": {
                "2006-2010": {"population_count": 100, "sample_count": 10, "inclusion_probability": 0.1, "sampling_weight": 10.0},
                "2011-2015": {"population_count": 100, "sample_count": 10, "inclusion_probability": 0.1, "sampling_weight": 10.0},
            },
        }
        rows = []
        for i in range(10):
            rows.append({
                "sample_role": role,
                "sampling_stratum": "2006-2010",
                "primary_status": phase.EXACT_STATUS,
                "same_sentence_positive_row_count": 1 if i < 5 else 0,
            })
        for i in range(9):
            rows.append({
                "sample_role": role,
                "sampling_stratum": "2011-2015",
                "primary_status": phase.EXACT_STATUS,
                "same_sentence_positive_row_count": 1 if i == 0 else 0,
            })
        rows.append({
            "sample_role": role,
            "sampling_stratum": "2011-2015",
            "primary_status": "PRIMARY_FETCH_OR_PARSE_FAILED",
            "same_sentence_positive_row_count": 0,
        })
        estimate = phase.estimate_role_bounds(role, plan, rows)
        self.assertFalse(estimate["point_estimate_available"])
        self.assertAlmostEqual(estimate["nonresponse_lower_bound"], 0.30)
        self.assertAlmostEqual(estimate["nonresponse_upper_bound"], 0.35)
        self.assertEqual(estimate["missing_or_quarantined"], 1)
        self.assertLessEqual(
            estimate["design_based_95pct_worst_case_interval"]["lower"],
            estimate["nonresponse_lower_bound"],
        )
        self.assertGreaterEqual(
            estimate["design_based_95pct_worst_case_interval"]["upper"],
            estimate["nonresponse_upper_bound"],
        )

    def test_complete_response_returns_point_estimate(self):
        role = "CONTROL_BUY_WITHOUT_VENUE"
        plan = {
            "population_total": 100,
            "sample_total": 10,
            "strata": {
                "2006-2010": {"population_count": 100, "sample_count": 10, "inclusion_probability": 0.1, "sampling_weight": 10.0},
            },
        }
        rows = [{
            "sample_role": role,
            "sampling_stratum": "2006-2010",
            "primary_status": phase.EXACT_STATUS,
            "same_sentence_positive_row_count": 1 if i < 2 else 0,
        } for i in range(10)]
        estimate = phase.estimate_role_bounds(role, plan, rows)
        self.assertTrue(estimate["point_estimate_available"])
        self.assertAlmostEqual(estimate["point_estimate"], 0.2)
        self.assertAlmostEqual(estimate["nonresponse_lower_bound"], estimate["nonresponse_upper_bound"])


    def test_worst_case_variance_checks_interior_nonresponse_assignments(self):
        role = "CONTROL_BUY_WITHOUT_VENUE"
        plan = {
            "population_total": 1000,
            "sample_total": 10,
            "strata": {
                "2006-2010": {
                    "population_count": 1000,
                    "sample_count": 10,
                    "inclusion_probability": 0.01,
                    "sampling_weight": 100.0,
                },
            },
        }
        rows = [
            {
                "sample_role": role,
                "sampling_stratum": "2006-2010",
                "primary_status": phase.EXACT_STATUS,
                "same_sentence_positive_row_count": 1 if i == 0 else 0,
            }
            for i in range(2)
        ]
        rows.extend([
            {
                "sample_role": role,
                "sampling_stratum": "2006-2010",
                "primary_status": "QUARANTINE_BULK_PRIMARY_MISMATCH",
                "same_sentence_positive_row_count": 0,
            }
            for _ in range(8)
        ])
        estimate = phase.estimate_role_bounds(role, plan, rows)
        self.assertEqual(
            estimate["strata"]["2006-2010"]["worst_case_variance_successes"], 5
        )
        self.assertGreater(
            estimate["sampling_standard_error_worst_case"],
            max(
                estimate["sampling_standard_error_lower_scenario"],
                estimate["sampling_standard_error_upper_scenario"],
            ),
        )
        self.assertTrue(
            estimate["design_based_95pct_worst_case_interval"][
                "variance_maximized_over_all_feasible_missing_outcomes"
            ]
        )

    def test_manifest_is_persisted_before_failed_acceptance_validation(self):
        import json
        import tempfile
        from pathlib import Path

        invalid_result = {"phase": 746, "status": "INCOMPLETE"}
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "partial" / "manifest.json"
            with self.assertRaises(ValueError):
                phase.persist_manifest_then_validate(invalid_result, output)
            self.assertTrue(output.exists())
            self.assertEqual(json.loads(output.read_text()), invalid_result)


if __name__ == "__main__":
    unittest.main()
