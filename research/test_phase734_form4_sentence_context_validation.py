import unittest

from research import phase734_form4_sentence_context_validation as phase


class SentenceClassificationTests(unittest.TestCase):
    def test_same_sentence_purchase_and_open_market(self):
        self.assertEqual(
            phase.classify_sentence("The shares were purchased on the open market."),
            "SAME_SENTENCE_EXPLICIT_PURCHASE_MARKET",
        )

    def test_public_market_acquisition(self):
        self.assertEqual(
            phase.classify_sentence("The reporting person acquired common stock on the public market."),
            "SAME_SENTENCE_EXPLICIT_PURCHASE_MARKET",
        )

    def test_purchase_and_market_in_separate_sentences(self):
        result = phase.footnote_context(
            "The reporting person purchased shares. The shares trade on the open market.", "F1"
        )
        self.assertEqual(result["context_label"], "PURCHASE_AND_MARKET_SEPARATE_SENTENCES")
        self.assertEqual(result["positive_sentence_sha256"], [])

    def test_negated_purchase_market(self):
        self.assertEqual(
            phase.classify_sentence("The shares were not purchased on the open market."),
            "NEGATED_PURCHASE_MARKET",
        )

    def test_conditional_or_future_purchase(self):
        self.assertEqual(
            phase.classify_sentence("The shares may be purchased on the open market."),
            "CONDITIONAL_OR_FUTURE",
        )

    def test_private_placement(self):
        self.assertEqual(
            phase.classify_sentence("The reporting person purchased shares in a private placement."),
            "PRIVATE_PURCHASE_CONTEXT",
        )

    def test_open_market_sale(self):
        self.assertEqual(
            phase.classify_sentence("The shares were sold on the open market."),
            "OPEN_MARKET_SALE_CONTEXT",
        )

    def test_mixed_private_and_market(self):
        self.assertEqual(
            phase.classify_sentence("The shares were purchased on the open market and in a private placement."),
            "MIXED_PURCHASE_MARKET_CONTEXT",
        )

    def test_plan_context_is_separate(self):
        result = phase.footnote_context(
            "The shares were purchased on the open market pursuant to a Rule 10b5-1 trading plan.", "F2"
        )
        self.assertEqual(result["context_label"], "SAME_SENTENCE_EXPLICIT_PURCHASE_MARKET")
        self.assertTrue(result["plan_context_mention"])

    def test_compensation_context_is_separate(self):
        result = phase.footnote_context(
            "The shares were purchased on the open market after the restricted stock award vested.", "F3"
        )
        self.assertTrue(result["compensation_context_mention"])

    def test_hash_only_context(self):
        result = phase.footnote_context("The shares were purchased on the open market.", "F4")
        self.assertIn("footnote_sha256", result)
        self.assertNotIn("footnote_text", result)
        self.assertNotIn("sentence_text", result)


class SampleSelectionTests(unittest.TestCase):
    def test_archive_url_map_accepts_quarter_pairs_and_rejects_duplicates(self):
        self.assertEqual(phase.archive_url_map([("2006Q1", "url")]), {"2006Q1": "url"})
        with self.assertRaises(ValueError):
            phase.archive_url_map([("2006Q1", "a"), ("2006Q1", "b")])

    def _filings(self):
        rows = []
        for qi, quarter in enumerate(phase.p733.SAMPLE_QUARTERS):
            for bi, bucket in enumerate((phase.POSITIVE, phase.BUY_NO_VENUE, phase.PRIVATE, phase.MIXED)):
                for i in range(8):
                    rows.append({
                        "quarter": quarter,
                        "bucket": bucket,
                        "accession": f"0000000000-{10+qi:02d}-{bi*100+i+1:06d}",
                        "issuer_cik": str(100000 + qi * 1000 + bi * 20 + i),
                        "issuer_symbol": f"T{qi}{bi}{i}",
                        "filing_date": "01-JAN-2020",
                        "p_a_row_count": 1,
                        "transaction_dates": ["2020-01-01"],
                        "transaction_field_reference_pairs": [],
                        "bulk_footnote_text_sha256_by_id": {},
                        "row_bucket_counts": {bucket: 1},
                    })
        return rows

    def test_sample_has_60_unique_issuers_and_expected_roles(self):
        selected, plan = phase.select_validation_sample(self._filings())
        self.assertEqual(len(selected), 60)
        self.assertEqual(plan["prior_phase733_positive_count"], 12)
        self.assertEqual(plan["new_positive_count"], 24)
        self.assertEqual(plan["contrast_control_count"], 24)
        self.assertEqual(plan["distinct_issuer_ciks"], 60)

    def test_prior_phase733_duplicate_issuer_does_not_invalidate_incremental_sample(self):
        rows = self._filings()
        prior, _ = phase.p733.select_stratified_sample(rows)
        positives = [x for x in prior if x["bucket"] == phase.POSITIVE]
        first_cik = positives[0]["issuer_cik"]
        second_accession = positives[1]["accession"]
        for row in rows:
            if row["accession"] == second_accession:
                row["issuer_cik"] = first_cik
                break
        selected, plan = phase.select_validation_sample(rows)
        self.assertEqual(len(selected), 60)
        self.assertEqual(plan["prior_distinct_issuer_ciks"], 11)
        self.assertEqual(plan["distinct_issuer_ciks"], 59)
        self.assertFalse(plan["issuer_unique_across_sample"])
        self.assertTrue(plan["incremental_issuer_unique_and_disjoint_from_prior"])

    def test_sample_is_deterministic(self):
        rows = self._filings()
        first, plan1 = phase.select_validation_sample(rows)
        second, plan2 = phase.select_validation_sample(list(reversed(rows)))
        self.assertEqual([x["accession"] for x in first], [x["accession"] for x in second])
        self.assertEqual(plan1, plan2)


class GuardrailTests(unittest.TestCase):
    def _base_result(self):
        return {
            "phase": 734,
            "archives": [{} for _ in phase.p733.SAMPLE_QUARTERS],
            "source": {"archive_hashes_match_phase714": True},
            "sample_plan": {
                "prior_phase733_positive_count": 12,
                "new_positive_count": 24,
                "contrast_control_count": 24,
            },
            "coverage": {
                "primary_documents_requested": 60,
                "primary_documents_retrieved_and_parsed": 60,
            },
            "controls": {
                "lexical_bucket_treated_as_venue_truth": False,
                "sentence_level_phrase_treated_as_exchange_execution_proof": False,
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
            },
        }

    def test_raw_footnote_text_is_rejected(self):
        result = self._base_result()
        result["primary_results"] = [{"footnote_text": "raw text"}]
        with self.assertRaises(ValueError):
            phase.validate_result(result)

    def test_missing_independent_sample_is_rejected(self):
        result = self._base_result()
        result["sample_plan"]["new_positive_count"] = 23
        with self.assertRaises(ValueError):
            phase.validate_result(result)


class BulkPrimaryReconciliationTests(unittest.TestCase):
    def _pair(self):
        filing = {
            "p_a_row_count": 2,
            "transaction_dates": ["2022-01-03", "2022-01-04"],
            "transaction_field_reference_pairs": [{"field": "transactionDate", "footnote_id": "F1"}],
            "bulk_footnote_text_sha256_by_id": {"F1": "abc"},
            "row_bucket_counts": {"BUY_OPEN_MARKET_EXPLICIT": 2},
            "bucket": "BUY_OPEN_MARKET_EXPLICIT",
            "issuer_cik": "00012345",
        }
        primary = {
            "p_a_row_count": 2,
            "transaction_dates": ["2022-01-03", "2022-01-04"],
            "transaction_field_reference_pairs": [{"field": "transactionDate", "footnote_id": "F1"}],
            "footnote_text_sha256_by_id": {"F1": "abc"},
            "row_bucket_counts": {"BUY_OPEN_MARKET_EXPLICIT": 2},
            "bucket": "BUY_OPEN_MARKET_EXPLICIT",
            "issuer_cik": "12345",
        }
        return filing, primary

    def test_all_reconciliation_components_match(self):
        filing, primary = self._pair()
        matches = phase.bulk_primary_component_matches(filing, primary)
        self.assertEqual(len(matches), 7)
        self.assertTrue(all(matches.values()))

    def test_each_reconciliation_component_is_identified(self):
        mutations = {
            "p_a_row_count": lambda p: p.update(p_a_row_count=3),
            "transaction_dates": lambda p: p.update(transaction_dates=["2022-01-03"]),
            "transaction_field_reference_pairs": lambda p: p.update(transaction_field_reference_pairs=[]),
            "footnote_text_hashes": lambda p: p.update(footnote_text_sha256_by_id={"F1": "different"}),
            "row_bucket_counts": lambda p: p.update(row_bucket_counts={"BUY_WITHOUT_VENUE": 2}),
            "filing_bucket": lambda p: p.update(bucket="BUY_WITHOUT_VENUE"),
            "issuer_cik": lambda p: p.update(issuer_cik="99999"),
        }
        for expected_false, mutate in mutations.items():
            with self.subTest(component=expected_false):
                filing, primary = self._pair()
                mutate(primary)
                matches = phase.bulk_primary_component_matches(filing, primary)
                self.assertFalse(matches[expected_false])
                self.assertEqual(sum(not value for value in matches.values()), 1)


if __name__ == "__main__":
    unittest.main()
