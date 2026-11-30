import unittest

from research import phase745_form4_full_history_primary_context_validation as phase


class QuarterSampleTests(unittest.TestCase):
    def _filings(self, quarter):
        rows = []
        buckets = (
            phase.POSITIVE,
            phase.BUY_NO_VENUE,
            phase.PRIVATE,
            phase.MIXED,
        )
        for bi, bucket in enumerate(buckets):
            for i in range(5):
                rows.append({
                    "quarter": quarter,
                    "bucket": bucket,
                    "accession": f"0000000000-26-{bi * 100 + i + 1:06d}",
                    "issuer_cik": str(100000 + bi * 100 + i),
                    "issuer_symbol": f"T{bi}{i}",
                    "filing_date": "01-JAN-2026",
                    "p_a_row_count": 1,
                    "transaction_dates": ["2026-01-01"],
                    "transaction_field_reference_pairs": [],
                    "bulk_footnote_text_sha256_by_id": {},
                    "row_bucket_counts": {bucket: 1},
                })
        return rows

    def test_selects_one_positive_and_two_distinct_issuer_controls(self):
        selected, plan = phase.select_quarter_sample("2006Q1", 0, self._filings("2006Q1"))
        self.assertEqual(len(selected), 3)
        self.assertEqual(
            {x["sample_role"] for x in selected},
            {
                "POSITIVE_OPEN_MARKET_LEXICAL",
                "CONTROL_BUY_WITHOUT_VENUE",
                "CONTROL_PRIVATE_OR_MIXED",
            },
        )
        self.assertEqual(plan["selected_distinct_issuer_ciks"], 3)
        self.assertEqual(len({x["accession"] for x in selected}), 3)

    def test_selection_is_deterministic_under_input_reordering(self):
        rows = self._filings("2006Q1")
        first, first_plan = phase.select_quarter_sample("2006Q1", 0, rows)
        second, second_plan = phase.select_quarter_sample("2006Q1", 0, list(reversed(rows)))
        self.assertEqual(
            [(x["accession"], x["sample_role"]) for x in first],
            [(x["accession"], x["sample_role"]) for x in second],
        )
        self.assertEqual(first_plan, second_plan)

    def test_missing_positive_bucket_is_reported_not_fabricated(self):
        rows = [x for x in self._filings("2006Q2") if x["bucket"] != phase.POSITIVE]
        selected, plan = phase.select_quarter_sample("2006Q2", 1, rows)
        self.assertEqual(plan["positive_candidate_count"], 0)
        self.assertEqual(plan["positive_selected_count"], 0)
        self.assertNotIn("POSITIVE_OPEN_MARKET_LEXICAL", {x["sample_role"] for x in selected})

    def test_sample_plan_reports_repeated_issuers_across_quarters(self):
        q1, p1 = phase.select_quarter_sample("2006Q1", 0, self._filings("2006Q1"))
        q2_rows = self._filings("2006Q2")
        q2_rows[0]["issuer_cik"] = q1[0]["issuer_cik"]
        q2, p2 = phase.select_quarter_sample("2006Q2", 1, q2_rows)
        plan = phase.build_sample_plan([p1, p2], q1 + q2)
        self.assertEqual(plan["selected_total"], 6)
        self.assertGreaterEqual(plan["issuer_repeats_across_quarters"], 1)
        self.assertFalse(plan["probability_sample"])


class ResultGuardrailTests(unittest.TestCase):
    def _valid_result(self):
        controls = {
            "transaction_code_p_treated_as_open_market_proof": False,
            "lexical_bucket_treated_as_venue_truth": False,
            "same_sentence_phrase_treated_as_exchange_execution_proof": False,
            "discretion_or_informed_status_inferred": False,
            "reporting_owner_to_transaction_attribution_invented": False,
            "historical_public_availability_certified": False,
            "acceptance_or_filing_date_used_as_exact_first_public_receipt": False,
            "security_class_identity_verified": False,
            "historical_f80_membership_verified": False,
            "historical_f80_static_335_file_used_as_membership": False,
            "prices_or_forward_returns_accessed": False,
            "event_study_or_alpha_tested": False,
            "chronological_oos_tested": False,
            "bootstrap_loo_tested": False,
            "holdout_used": False,
            "signal_promoted": False,
            "production_changed": False,
            "f80_baseline_frozen": True,
            "data_spend_usd": 0,
        }
        return {
            "phase": 745,
            "archives": [{"archive_hash_match": True} for _ in range(83)],
            "source": {"all_83_archive_hashes_match_phase714": True},
            "sample_plan": {
                "quarter_count": 83,
                "selected_total": 1,
                "issuer_unique_within_each_quarter": True,
                "population_precision_estimate_authorized": False,
            },
            "coverage": {
                "primary_documents_requested": 1,
                "primary_documents_retrieved_and_parsed": 1,
            },
            "primary_results": [{
                "accession": "0000000000-26-000001",
                "sample_role": "POSITIVE_OPEN_MARKET_LEXICAL",
                "primary_status": "MATCH_BULK_AND_PRIMARY_XML",
            }],
            "controls": controls,
        }

    def test_valid_full_history_guardrails_pass(self):
        phase.validate_result(self._valid_result())

    def test_raw_footnote_text_is_rejected(self):
        result = self._valid_result()
        result["primary_results"][0]["footnote_text"] = "raw text"
        with self.assertRaises(ValueError):
            phase.validate_result(result)

    def test_duplicate_primary_accession_is_rejected(self):
        result = self._valid_result()
        result["primary_results"].append(dict(result["primary_results"][0]))
        result["sample_plan"]["selected_total"] = 2
        result["coverage"]["primary_documents_requested"] = 2
        result["coverage"]["primary_documents_retrieved_and_parsed"] = 2
        with self.assertRaises(ValueError):
            phase.validate_result(result)

    def test_low_primary_retrieval_is_rejected(self):
        result = self._valid_result()
        result["coverage"]["primary_documents_requested"] = 10
        result["coverage"]["primary_documents_retrieved_and_parsed"] = 7
        with self.assertRaises(ValueError):
            phase.validate_result(result)

    def test_unverified_population_precision_is_mandatory(self):
        result = self._valid_result()
        result["sample_plan"]["population_precision_estimate_authorized"] = True
        with self.assertRaises(ValueError):
            phase.validate_result(result)


if __name__ == "__main__":
    unittest.main()
