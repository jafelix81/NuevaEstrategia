import unittest

from research import phase733_form4_historical_primary_source_stratified_cohort as phase


class ClassificationTests(unittest.TestCase):
    def test_explicit_public_market_purchase(self):
        bucket, plan = phase.classify_footnote_texts(
            ["The reporting person purchased the common stock on the public market."],
            True,
        )
        self.assertEqual(bucket, "BUY_OPEN_MARKET_EXPLICIT")
        self.assertFalse(plan)

    def test_open_market_purchase_under_plan_is_separate_context(self):
        bucket, plan = phase.classify_footnote_texts(
            ["The shares were purchased on the open market pursuant to a Rule 10b5-1 trading plan."],
            True,
        )
        self.assertEqual(bucket, "BUY_OPEN_MARKET_EXPLICIT")
        self.assertTrue(plan)

    def test_weighted_average_purchase_does_not_resolve_venue(self):
        bucket, _ = phase.classify_footnote_texts(
            ["These shares were purchased in multiple transactions at prices ranging from 10 to 11."],
            True,
        )
        self.assertEqual(bucket, "BUY_WITHOUT_VENUE")

    def test_private_purchase_is_not_open_market(self):
        bucket, _ = phase.classify_footnote_texts(
            ["The reporting person purchased the shares in a private placement."],
            True,
        )
        self.assertEqual(bucket, "PRIVATE_PURCHASE_CONTEXT")

    def test_open_market_sale_is_not_a_buy(self):
        bucket, _ = phase.classify_footnote_texts(
            ["The shares were sold on the open market."],
            True,
        )
        self.assertEqual(bucket, "SELL_OR_DISPOSAL_CONTEXT")

    def test_mixed_buy_and_sale_is_ambiguous(self):
        bucket, _ = phase.classify_footnote_texts(
            ["The person purchased shares on the open market and later sold shares."],
            True,
        )
        self.assertEqual(bucket, "MIXED_OR_AMBIGUOUS")

    def test_negated_market_purchase_is_not_positive(self):
        bucket, _ = phase.classify_footnote_texts(
            ["The shares were not purchased on the open market."],
            True,
        )
        self.assertEqual(bucket, "MIXED_OR_AMBIGUOUS")

    def test_unresolved_reference_is_quarantined(self):
        bucket, _ = phase.classify_footnote_texts(
            ["The shares were purchased on the public market."],
            True,
            unresolved=True,
        )
        self.assertEqual(bucket, "UNRESOLVED_OR_AMBIGUOUS")

    def test_no_transaction_reference_is_not_discretionary(self):
        bucket, _ = phase.classify_footnote_texts([], False)
        self.assertEqual(bucket, "NO_TRANSACTION_FOOTNOTE_REFERENCE")

    def test_filing_aggregation_preserves_row_level_mixed_context(self):
        self.assertEqual(
            phase.aggregate_filing_bucket(["PRIVATE_PURCHASE_CONTEXT", "OTHER_TRANSACTION_FOOTNOTE"]),
            "MIXED_OR_AMBIGUOUS",
        )
        self.assertEqual(
            phase.aggregate_filing_bucket(["BUY_OPEN_MARKET_EXPLICIT", "NO_TRANSACTION_FOOTNOTE_REFERENCE"]),
            "BUY_OPEN_MARKET_EXPLICIT",
        )

    def test_ownership_nature_reference_is_not_transaction_field(self):
        self.assertTrue(phase.is_transaction_field("TRANS_SHARES_FN"))
        self.assertTrue(phase.is_transaction_field("TRANS_PRICEPERSHARE_FN"))
        self.assertTrue(phase.is_transaction_field("DEEMED_EXECUTION_DATE_FN"))
        self.assertFalse(phase.is_transaction_field("NATURE_OF_OWNERSHIP_FN"))

    def test_sec_bulk_date_is_normalized_to_xml_iso_date(self):
        self.assertEqual(phase.normalize_sec_date("20-NOV-2026"), "2026-11-20")
        self.assertEqual(phase.normalize_sec_date("2026-11-20"), "2026-11-20")
        self.assertEqual(phase.normalize_sec_date("not-a-date"), "")


class SampleSelectionTests(unittest.TestCase):
    def test_sample_is_deterministic_and_one_issuer_per_quarter(self):
        filings = []
        for quarter in phase.SAMPLE_QUARTERS[:2]:
            for index, bucket in enumerate(phase.SAMPLE_BUCKETS[:3]):
                filings.append({
                    "quarter": quarter,
                    "bucket": bucket,
                    "accession": f"0000000000-{quarter[:4][-2:]}-{index + 1:06d}",
                    "issuer_cik": f"{1000 + index}",
                })
        first, plan1 = phase.select_stratified_sample(filings)
        second, plan2 = phase.select_stratified_sample(list(reversed(filings)))
        self.assertEqual(
            [(x["quarter"], x["bucket"], x["accession"]) for x in first],
            [(x["quarter"], x["bucket"], x["accession"]) for x in second],
        )
        self.assertEqual(plan1, plan2)
        for quarter in phase.SAMPLE_QUARTERS[:2]:
            issuers = [x["issuer_cik"] for x in first if x["quarter"] == quarter]
            self.assertEqual(len(issuers), len(set(issuers)))

    def test_sample_has_no_duplicate_accessions(self):
        filings = [{
            "quarter": phase.SAMPLE_QUARTERS[0],
            "bucket": phase.SAMPLE_BUCKETS[0],
            "accession": "0000000000-26-000001",
            "issuer_cik": "1234",
        }]
        selected, _ = phase.select_stratified_sample(filings)
        self.assertEqual(len(selected), 1)
        self.assertEqual(len({x["accession"] for x in selected}), 1)


class PrimaryXmlTests(unittest.TestCase):
    def _submission(self):
        return b"""<SEC-HEADER>
ACCESSION NUMBER: 0000000000-26-000001
</SEC-HEADER>
<XML>
<?xml version="1.0" encoding="UTF-8"?>
<ownershipDocument>
  <documentType>4</documentType>
  <issuer>
    <issuerCik>0000001234</issuerCik>
  </issuer>
  <nonDerivativeTable>
    <nonDerivativeTransaction>
      <transactionCoding><transactionCode><value>P</value></transactionCode></transactionCoding>
      <transactionAmounts>
        <transactionAcquiredDisposedCode><value>A</value></transactionAcquiredDisposedCode>
        <transactionShares><value>100</value><footnoteId id="F1"/></transactionShares>
      </transactionAmounts>
    </nonDerivativeTransaction>
  </nonDerivativeTable>
  <footnotes>
    <footnote id="F1">The shares were purchased on the public market.</footnote>
  </footnotes>
</ownershipDocument>
</XML>
"""

    def test_primary_xml_p_a_and_footnote_reconcile(self):
        result = phase.extract_primary_xml(
            self._submission(),
            "0000000000-26-000001",
            "1234",
        )
        self.assertEqual(result["document_type"], "4")
        self.assertEqual(result["p_a_row_count"], 1)
        self.assertEqual(result["transaction_footnote_ids"], ["F1"])
        self.assertEqual(result["bucket"], "BUY_OPEN_MARKET_EXPLICIT")
        self.assertEqual(result["row_bucket_counts"], {"BUY_OPEN_MARKET_EXPLICIT": 1})
        self.assertEqual(result["transaction_field_reference_pairs"], [{"field": "TRANS_SHARES_FN", "footnote_id": "F1"}])
        self.assertEqual(len(result["footnote_text_sha256_by_id"]["F1"]), 64)
        self.assertNotIn("footnote_text", result)

    def test_primary_xml_issuer_mismatch_rejected(self):
        with self.assertRaises(ValueError):
            phase.extract_primary_xml(
                self._submission(),
                "0000000000-26-000001",
                "9999",
            )

    def test_primary_xml_accession_mismatch_rejected(self):
        with self.assertRaises(ValueError):
            phase.extract_primary_xml(
                self._submission(),
                "0000000000-26-000002",
                "1234",
            )


class GuardrailTests(unittest.TestCase):
    def test_manifest_requires_12_archives_and_keeps_baseline_frozen(self):
        result = {
            "phase": 733,
            "archives": [{} for _ in phase.SAMPLE_QUARTERS],
            "source": {"all_selected_archive_hashes_match_phase714": True},
            "coverage": {"primary_documents_requested": 1, "primary_documents_retrieved_and_parsed": 1},
            "controls": {
                "transaction_code_p_treated_as_open_market_proof": False,
                "footnote_keyword_treated_as_truth_or_intent": False,
                "primary_xml_used_to_infer_discretionary_intent": False,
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
        phase.validate_result(result)

    def test_manifest_rejects_raw_footnote_text(self):
        result = {
            "phase": 733,
            "archives": [{} for _ in phase.SAMPLE_QUARTERS],
            "source": {"all_selected_archive_hashes_match_phase714": True},
            "coverage": {"primary_documents_requested": 1},
            "controls": {
                "transaction_code_p_treated_as_open_market_proof": False,
                "footnote_keyword_treated_as_truth_or_intent": False,
                "primary_xml_used_to_infer_discretionary_intent": False,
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
            "primary_results": [{"footnote_text": "raw text must not persist"}],
        }
        with self.assertRaises(ValueError):
            phase.validate_result(result)


if __name__ == "__main__":
    unittest.main()
