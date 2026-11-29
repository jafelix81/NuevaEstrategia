from __future__ import annotations

import copy
import json
import tempfile
import unittest
from pathlib import Path

from research import phase719_form4_reconciliation_residual_diagnostics as p


MANIFEST_PATH = Path("research/phase719_phase718_reconciliation_target_manifest_2026-11-29.json")


class Phase719Tests(unittest.TestCase):
    def test_committed_target_manifest_has_67_unique_accessions(self):
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        p.validate_manifest(manifest)
        self.assertEqual(len(manifest["targets"]), 67)
        self.assertEqual(len({x[1] for x in manifest["targets"]}), 67)

    def test_manifest_rejects_duplicate_accessions(self):
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        manifest["targets"][-1] = list(manifest["targets"][0])
        with self.assertRaises(ValueError):
            p.validate_manifest(manifest)

    def test_manifest_prior_residual_counts_are_exact(self):
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        self.assertEqual(sum(not x[2] for x in manifest["targets"]), 54)
        self.assertEqual(sum(not x[3] for x in manifest["targets"]), 56)
        self.assertEqual(len(manifest["targets"]), 67)

    def test_candidate_reuses_deterministic_phase718_sample_reasons(self):
        candidate = {"accession": "0000000001-06-000001", "bulk_pa_rows": 1}
        selected = {"accession": "0000000001-06-000001", "sample_reasons": ["OPEN_MARKET_ONLY", "MULTI_OWNER"]}
        enriched = p.candidate_with_selected_reasons(
            candidate, selected, ["OPEN_MARKET_ONLY", "MULTI_OWNER"]
        )
        self.assertEqual(enriched["sample_reasons"], selected["sample_reasons"])
        self.assertNotIn("sample_reasons", candidate)

    def test_candidate_rejects_sample_reason_drift(self):
        with self.assertRaises(ValueError):
            p.candidate_with_selected_reasons(
                {"accession": "0000000001-06-000001"},
                {"accession": "0000000001-06-000001", "sample_reasons": ["OPEN_MARKET_ONLY"]},
                ["PRIVATE_ONLY"],
            )

    def test_summary_separates_field_mismatches_from_row_pairing(self):
        manifest = {
            "expected_phase718_sample_size": 170,
            "expected_row_matches": 116,
            "expected_footnote_reference_matches": 114,
            "expected_after_filing_anomaly_sample": 15,
            "expected_after_filing_date_count_matches": 15,
            "targets": [
                ["2006Q1", "0000000001-06-000001", False, False, ["AFTER_FILING_DATE"]],
                ["2008Q1", "0000000002-08-000002", False, True, ["OPEN_MARKET_ONLY"]],
            ],
        }
        base = {
            "bulk_xml_row_fingerprint_multiset_match": False,
            "bulk_xml_footnote_reference_multiset_match": False,
            "bulk_xml_footnote_reference_field_id_multiset_match": True,
            "all_individual_field_multisets_match": True,
            "bulk_xml_field_multiset_match": {name: True for name in (
                "transaction_date", "transaction_code", "acquired_disposed",
                "shares", "price", "security_title", "direct_indirect"
            )},
            "bulk_xml_field_mismatch_names": [],
            "xml_only_footnote_reference_counts": {"XML_ONLY_FIELD:TRANSACTION_CODE": 1},
            "unmapped_xml_footnote_reference_counts": {},
            "bucket_changed_on_primary_xml": False,
            "after_filing_date_count_match": True,
            "after_filing_anomaly_confirmed_in_primary_xml": True,
            "after_filing_row_identity_reconciled": False,
            "primary_xml_open_market_transaction_field_mention": True,
            "primary_xml_open_market_context_field_mention": False,
            "primary_xml_private_transaction_field_mention": False,
            "primary_xml_private_context_field_mention": False,
            "primary_xml_remarks_open_market_mention": False,
            "primary_xml_remarks_private_mention": False,
            "issuer_cik_match": True,
            "reporting_owner_count_match": True,
            "numeric_precision_diagnostics": {
                "non_numeric_key_multiset_match": True,
                "groups_compared": 1,
                "price_exact_group_matches": 0,
                "price_group_mismatches": 1,
                "price_rounding_group_matches_by_dp": {"0": 0, "2": 1, "3": 1, "4": 0, "6": 0},
                "price_sorted_abs_diff_summary": {"count": 2, "median": 0.0028, "p90": 0.00328, "max": 0.0034},
                "shares_exact_group_matches": 0,
                "shares_group_mismatches": 1,
                "shares_rounding_group_matches_by_dp": {"0": 0, "2": 1, "4": 0, "6": 0},
                "shares_sorted_abs_diff_summary": {"count": 2, "median": 0.003, "p90": 0.0038, "max": 0.004},
            },
        }
        results = [
            {"xml_parse_status": "PASS", "sample_reasons": ["AFTER_FILING_DATE"], "comparison": dict(base)},
            {"xml_parse_status": "PASS", "sample_reasons": ["OPEN_MARKET_ONLY"], "comparison": {
                **base,
                "bulk_xml_field_mismatch_names": ["price"],
                "bulk_xml_field_multiset_match": {**base["bulk_xml_field_multiset_match"], "price": False},
                "all_individual_field_multisets_match": False,
                "xml_only_footnote_reference_counts": {},
                "after_filing_date_count_match": True,
                "after_filing_anomaly_confirmed_in_primary_xml": False,
                "after_filing_row_identity_reconciled": False,
            }},
        ]
        summary = p.summarize(manifest, {}, [], 170, results)["summary"]
        self.assertEqual(summary["rechecked_all_individual_field_multisets_match"], 1)
        self.assertEqual(summary["individual_field_multiset_mismatches"], {"price": 1})
        self.assertEqual(summary["rechecked_exact_footnote_reference_field_id_matches"], 2)
        self.assertEqual(summary["xml_only_footnote_reference_counts"], {"XML_ONLY_FIELD:TRANSACTION_CODE": 1})
        self.assertEqual(summary["after_filing_anomaly_targets_rechecked"], 1)
        self.assertEqual(summary["after_filing_date_count_matches_in_rechecked_targets"], 1)
        self.assertEqual(summary["numeric_precision_diagnostics"]["non_numeric_key_groups_compared"], 2)
        self.assertEqual(summary["numeric_precision_diagnostics"]["price"]["rounding_group_matches_by_dp"]["2"], 2)
        self.assertEqual(summary["numeric_precision_diagnostics"]["shares"]["group_mismatches"], 2)

    def test_result_validation_rejects_raw_owner_or_footnote_text(self):
        manifest = {
            "targets": [["2006Q1", "0000000001-06-000001", False, False, []]],
        }
        result = {
            "phase": 719,
            "source": {"quarter_count": 1},
            "summary": {"phase719_diagnostic_targets": 67},
            "controls": {
                "p_code_treated_as_open_market_proof": False,
                "footnote_mentions_treated_as_truth_or_polarity": False,
                "remarks_mentions_treated_as_truth_or_polarity": False,
                "transaction_date_used_as_public_availability": False,
                "acceptance_datetime_treated_as_exact_first_public_receipt": False,
                "multi_owner_transactions_attributed_to_individual_owner": False,
                "historical_f80_membership_inferred_from_current_symbol": False,
                "returns_tested": False, "alpha_tested": False,
                "chronological_oos_tested": False, "bootstrap_loo_tested": False,
                "holdout_used": False, "signal_promoted": False,
                "production_changed": False, "f80_baseline_frozen": True,
                "data_spend_usd": 0,
            },
            "sample": [{"reporting_owner_name": "not allowed"}],
        }
        with self.assertRaises(ValueError):
            p.validate_result(result, manifest)


if __name__ == "__main__":
    unittest.main()
