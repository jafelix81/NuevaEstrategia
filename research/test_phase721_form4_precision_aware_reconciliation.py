from __future__ import annotations

import json
import unittest
from pathlib import Path

from research import phase721_form4_precision_aware_reconciliation as p

MANIFEST = Path("research/phase721_form4_precision_aware_reconciliation_target_manifest_2026-11-29.json")


class Phase721Tests(unittest.TestCase):
    def test_manifest_has_74_targets_and_all_15_after_filing_cases(self):
        data = json.loads(MANIFEST.read_text(encoding="utf-8"))
        p.validate_manifest(data)
        self.assertEqual(len(data["targets"]), 74)
        self.assertEqual(sum("AFTER_FILING_DATE" in x[4] for x in data["targets"]), 15)
        self.assertEqual(len(data["residual_accessions"]), 67)
        self.assertEqual(len(data["control_accessions"]), 7)
        self.assertEqual(set(data["residual_accessions"]) | set(data["control_accessions"]), {x[1] for x in data["targets"]})

    def test_manifest_rejects_duplicate_accession(self):
        data = json.loads(MANIFEST.read_text(encoding="utf-8"))
        data["targets"][-1] = list(data["targets"][0])
        with self.assertRaises(ValueError):
            p.validate_manifest(data)

    def test_manifest_rejects_missing_after_filing_case(self):
        data = json.loads(MANIFEST.read_text(encoding="utf-8"))
        data["targets"] = [x for x in data["targets"] if "AFTER_FILING_DATE" not in x[4]][:-1]
        with self.assertRaises(ValueError):
            p.validate_manifest(data)

    def test_rounding_is_explicit_half_up_to_two_decimals(self):
        self.assertEqual(p.round_decimal_token("1.2349"), "1.23")
        self.assertEqual(p.round_decimal_token("1.2350"), "1.24")
        self.assertEqual(p.round_decimal_token("0"), "0.00")
        self.assertEqual(p.round_decimal_token(""), "<BLANK>")

    def test_non_finite_and_invalid_numeric_tokens_are_rejected(self):
        for token in ("NaN", "Infinity", "not-a-number"):
            with self.assertRaises(ValueError):
                p.round_decimal_token(token)

    def test_precision_row_key_ignores_only_sub_cent_numeric_differences(self):
        a = {"normalized_fields": {
            "transaction_date": "2020-01-02", "transaction_code": "P",
            "acquired_disposed": "A", "security_title": "COMMON",
            "direct_indirect": "D", "shares": "10.001", "price": "12.3449",
        }}
        b = {"normalized_fields": {
            "transaction_date": "2020-01-02", "transaction_code": "P",
            "acquired_disposed": "A", "security_title": "COMMON",
            "direct_indirect": "D", "shares": "10.004", "price": "12.3441",
        }}
        self.assertEqual(p.precision_row_key(a), p.precision_row_key(b))
        b["normalized_fields"]["transaction_code"] = "S"
        self.assertNotEqual(p.precision_row_key(a), p.precision_row_key(b))

    def test_precision_row_counter_preserves_multiplicity(self):
        row = {"normalized_fields": {
            "transaction_date": "2020-01-02", "transaction_code": "P",
            "acquired_disposed": "A", "security_title": "COMMON",
            "direct_indirect": "D", "shares": "10.001", "price": "12.345",
        }}
        self.assertEqual(sum(p.precision_row_counter([row, row]).values()), 2)

    def test_stable_reference_counter_uses_non_numeric_key_not_numeric_fingerprint(self):
        bulk = [{"normalized_fields": {
            "transaction_date": "2020-01-02", "transaction_code": "P",
            "acquired_disposed": "A", "security_title": "COMMON", "direct_indirect": "D",
            "shares": "10.001", "price": "12.345",
        }, "refs": [("TRANS_PRICEPERSHARE_FN", "F1")]}]
        xml = [{"normalized_fields": {
            "transaction_date": "2020-01-02", "transaction_code": "P",
            "acquired_disposed": "A", "security_title": "COMMON", "direct_indirect": "D",
            "shares": "10.004", "price": "12.344",
        }, "refs": [{"bulk_field": "TRANS_PRICEPERSHARE_FN", "footnote_id": "F1", "xml_field_path": "transactionamounts.transactionpricepershare"}]}]
        self.assertEqual(
            p.stable_reference_counter(bulk, "bulk"),
            p.stable_reference_counter(xml, "xml"),
        )

    def test_stable_reference_counter_detects_field_or_footnote_id_change(self):
        bulk = [{"normalized_fields": {
            "transaction_date": "2020-01-02", "transaction_code": "P",
            "acquired_disposed": "A", "security_title": "COMMON", "direct_indirect": "D",
        }, "refs": [("TRANS_PRICEPERSHARE_FN", "F1")]}]
        xml = [{"normalized_fields": {
            "transaction_date": "2020-01-02", "transaction_code": "P",
            "acquired_disposed": "A", "security_title": "COMMON", "direct_indirect": "D",
        }, "refs": [{"bulk_field": "TRANS_PRICEPERSHARE_FN", "footnote_id": "F2", "xml_field_path": "transactionamounts.transactionpricepershare"}]}]
        self.assertNotEqual(
            p.stable_reference_counter(bulk, "bulk"),
            p.stable_reference_counter(xml, "xml"),
        )

    def test_xml_only_or_unmapped_fields_are_not_silently_discarded(self):
        xml = [{"normalized_fields": {
            "transaction_date": "2020-01-02", "transaction_code": "P",
            "acquired_disposed": "A", "security_title": "COMMON", "direct_indirect": "D",
        }, "refs": [{"bulk_field": "UNMAPPED_XML_FIELD", "footnote_id": "F1", "xml_field_path": "unknown.path"}]}]
        counter = p.stable_reference_counter(xml, "xml")
        self.assertEqual(next(iter(counter))[1], "UNMAPPED_XML_FIELD:unknown.path")

    def test_after_filing_filter_uses_filing_date_not_acceptance_timestamp(self):
        rows = [
            {"transaction_date": "2020-01-02"},
            {"transaction_date": "2020-01-03"},
            {"transaction_date": ""},
        ]
        self.assertEqual(len(p.after_filing_rows(rows, "2020-01-02")), 1)

    def test_result_validation_rejects_raw_or_personal_fields(self):
        data = json.loads(MANIFEST.read_text(encoding="utf-8"))
        result = {
            "phase": 721, "quarters": [{}] * 12, "sample": [{}] * 74,
            "controls": {
                "exact_two_decimal_equivalence_claimed_as_full_precision_identity": False,
                "stable_key_footnote_match_claimed_as_unique_transaction_owner_attribution": False,
                "p_code_treated_as_open_market_proof": False,
                "footnote_mentions_treated_as_truth_or_polarity": False,
                "remarks_mentions_treated_as_truth_or_polarity": False,
                "transaction_date_used_as_public_availability": False,
                "acceptance_datetime_treated_as_exact_first_public_receipt": False,
                "multi_owner_transactions_attributed_to_individual_owner": False,
                "historical_f80_membership_inferred_from_current_symbol": False,
                "returns_tested": False, "alpha_tested": False,
                "chronological_oos_tested": False, "bootstrap_loo_tested": False,
                "holdout_used": False, "signal_promoted": False, "production_changed": False,
                "f80_baseline_frozen": True, "data_spend_usd": 0,
            },
        }
        result["sample"][0]["reporting_owner_name"] = "forbidden"
        with self.assertRaises(ValueError):
            p.validate_result(result, data)

    def test_result_validation_accepts_metadata_only_shape(self):
        data = json.loads(MANIFEST.read_text(encoding="utf-8"))
        result = {
            "phase": 721, "quarters": [{}] * 12, "sample": [{}] * 74,
            "controls": {
                "exact_two_decimal_equivalence_claimed_as_full_precision_identity": False,
                "stable_key_footnote_match_claimed_as_unique_transaction_owner_attribution": False,
                "p_code_treated_as_open_market_proof": False,
                "footnote_mentions_treated_as_truth_or_polarity": False,
                "remarks_mentions_treated_as_truth_or_polarity": False,
                "transaction_date_used_as_public_availability": False,
                "acceptance_datetime_treated_as_exact_first_public_receipt": False,
                "multi_owner_transactions_attributed_to_individual_owner": False,
                "historical_f80_membership_inferred_from_current_symbol": False,
                "returns_tested": False, "alpha_tested": False,
                "chronological_oos_tested": False, "bootstrap_loo_tested": False,
                "holdout_used": False, "signal_promoted": False, "production_changed": False,
                "f80_baseline_frozen": True, "data_spend_usd": 0,
            },
        }
        p.validate_result(result, data)


if __name__ == "__main__":
    unittest.main()
