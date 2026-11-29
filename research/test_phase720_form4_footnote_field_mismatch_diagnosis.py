from __future__ import annotations

import json
import unittest
from pathlib import Path

from research import phase720_form4_footnote_field_mismatch_diagnosis as p


MANIFEST_PATH = Path("research/phase720_form4_footnote_field_mismatch_target_manifest_2026-11-29.json")


class Phase720Tests(unittest.TestCase):
    def test_manifest_has_18_unique_accessions(self):
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        p.validate_manifest(manifest)
        self.assertEqual(len(manifest["targets"]), 18)
        self.assertEqual(len({x[1] for x in manifest["targets"]}), 18)

    def test_reconstruction_includes_target_free_phase718_quarters(self):
        manifest = {"targets": [["2006Q1", "0000000001-06-000001"], ["2024Q1", "0000000002-24-000002"]]}
        quarters = p.sample_reconstruction_quarters(manifest)
        self.assertEqual(len(quarters), 12)
        self.assertIn("2012Q1", quarters)
        self.assertTrue({x[0] for x in manifest["targets"]}.issubset(set(quarters)))

    def test_manifest_rejects_duplicate_or_invalid_quarter(self):
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        manifest["targets"][-1] = list(manifest["targets"][0])
        with self.assertRaises(ValueError):
            p.validate_manifest(manifest)
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        manifest["targets"][0][0] = "1900Q1"
        with self.assertRaises(ValueError):
            p.validate_manifest(manifest)

    def test_summary_aggregates_field_names_and_direction_counts_without_ids(self):
        manifest = {
            "targets": [
                ["2006Q1", "0000000001-06-000001"],
                ["2008Q1", "0000000002-08-000002"],
            ]
        }
        counts = {
            "bulk_reference_instances": 3,
            "xml_reference_instances": 2,
            "bulk_extra_reference_instances": 2,
            "xml_extra_reference_instances": 1,
        }
        comparison = {
            "bulk_xml_footnote_reference_field_id_multiset_match": False,
            "bulk_xml_footnote_reference_field_id_mismatch_fields": ["TRANS_PRICEPERSHARE_FN"],
            "bulk_xml_footnote_reference_field_id_mismatch_counts": {"TRANS_PRICEPERSHARE_FN": counts},
            "xml_only_footnote_reference_counts": {"XML_ONLY_FIELD:TRANSACTION_CODING": 2},
            "unmapped_xml_footnote_reference_counts": {},
            "bulk_xml_row_fingerprint_multiset_match": False,
            "all_individual_field_multisets_match": True,
            "bucket_changed_on_primary_xml": False,
            "issuer_cik_match": True,
            "reporting_owner_count_match": True,
        }
        results = [
            {"xml_parse_status": "PASS", "comparison": comparison},
            {"xml_parse_status": "PASS", "comparison": comparison},
        ]
        summary = p.summarize(manifest, {}, [], 170, results)["summary"]
        self.assertEqual(summary["mapped_footnote_field_id_mismatches"], 2)
        self.assertEqual(summary["mismatch_accessions_by_bulk_field"], {"TRANS_PRICEPERSHARE_FN": 2})
        self.assertEqual(
            summary["reference_instance_counts_by_mismatched_field"]["TRANS_PRICEPERSHARE_FN"],
            {
                "bulk_reference_instances": 6,
                "xml_reference_instances": 4,
                "bulk_extra_reference_instances": 4,
                "xml_extra_reference_instances": 2,
            },
        )
        self.assertEqual(summary["xml_only_footnote_reference_counts"], {"XML_ONLY_FIELD:TRANSACTION_CODING": 4})
        serialized = json.dumps(summary)
        self.assertNotIn("F1", serialized)
        self.assertNotIn("F2", serialized)

    def test_result_validation_rejects_unmapped_xml_fields(self):
        manifest = {"targets": [["2006Q1", "0000000001-06-000001"]]}
        result = {
            "phase": 720,
            "summary": {"phase720_diagnostic_targets": 18, "unmapped_xml_footnote_reference_total": 1},
            "controls": {
                "footnote_ids_persisted": False, "footnote_prose_persisted": False,
                "owner_names_persisted": False, "xml_only_fields_counted_as_bulk_mismatches": False,
                "p_code_treated_as_open_market_proof": False,
                "footnote_mentions_treated_as_truth_or_polarity": False,
                "transaction_date_used_as_public_availability": False,
                "returns_tested": False, "alpha_tested": False,
                "chronological_oos_tested": False, "bootstrap_loo_tested": False,
                "holdout_used": False, "signal_promoted": False, "production_changed": False,
                "f80_baseline_frozen": True, "data_spend_usd": 0,
            },
        }
        with self.assertRaises(ValueError):
            p.validate_result(result, manifest)


if __name__ == "__main__":
    unittest.main()
