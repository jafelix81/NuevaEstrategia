from __future__ import annotations

import json
import unittest
from pathlib import Path

from research import phase722_form4_after_filing_date_adjudication as p

MANIFEST = Path("research/phase722_form4_after_filing_date_target_manifest_2026-11-29.json")


class Phase722Tests(unittest.TestCase):
    def test_manifest_has_fifteen_targets_and_exact_row_totals(self):
        data = json.loads(MANIFEST.read_text(encoding="utf-8"))
        p.validate_manifest(data)
        self.assertEqual(len(data["targets"]), 15)
        self.assertEqual(sum(x["expected_pa_rows"] for x in data["targets"]), 41)
        self.assertEqual(sum(x["expected_after_filing_rows"] for x in data["targets"]), 25)

    def test_manifest_rejects_duplicate_accession(self):
        data = json.loads(MANIFEST.read_text(encoding="utf-8"))
        data["targets"][-1] = dict(data["targets"][0])
        with self.assertRaises(ValueError):
            p.validate_manifest(data)

    def test_manifest_rejects_future_rows_above_total(self):
        data = json.loads(MANIFEST.read_text(encoding="utf-8"))
        data["targets"][0]["expected_after_filing_rows"] = 4
        with self.assertRaises(ValueError):
            p.validate_manifest(data)

    def test_date_relation_and_gap_are_explicit(self):
        self.assertEqual(p.date_relation("2020-03-22", "2020-03-20"), "AFTER")
        self.assertEqual(p.date_relation("2020-03-20", "2020-03-20"), "ON")
        self.assertEqual(p.date_relation("2020-03-19", "2020-03-20"), "BEFORE")
        self.assertEqual(p.date_relation("", "2020-03-20"), "UNKNOWN")
        self.assertEqual(p.day_gap("2020-03-22", "2020-03-20"), 2)

    def test_gap_summary_is_deterministic(self):
        summary = p.gap_summary([1, 2, 4, 5])
        self.assertEqual(summary["count"], 4)
        self.assertEqual(summary["min_days"], 1)
        self.assertEqual(summary["median_days"], 3)
        self.assertEqual(summary["max_days"], 5)

    def test_context_classifier_emits_flags_not_text(self):
        flags = p.classify_context_flags([
            "The transaction date reflects the settlement date under a purchase agreement.",
            "The transaction was scheduled pursuant to a Rule 10b5-1 plan.",
        ])
        self.assertTrue(flags["mentions_plan_or_10b5"])
        self.assertTrue(flags["mentions_settlement_or_delivery"])
        self.assertTrue(flags["mentions_expected_or_future"])
        self.assertTrue(flags["mentions_agreement_or_contract"])
        self.assertFalse(any(isinstance(v, str) for v in flags.values()))

    def test_context_classifier_handles_empty_text(self):
        self.assertFalse(any(p.classify_context_flags([]).values()))

    def test_validate_result_rejects_raw_or_personal_fields(self):
        data = json.loads(MANIFEST.read_text(encoding="utf-8"))
        result = {
            "phase": 722,
            "records": [{"footnote_text": "raw text"}] * 15,
            "controls": {
                "transaction_date_treated_as_public_availability": False,
                "transaction_date_treated_as_proof_of_post_filing_execution": False,
                "p_code_treated_as_open_market_proof": False,
                "footnote_or_remarks_flags_treated_as_truth_or_intent": False,
                "multi_owner_transactions_attributed_to_individual_owner": False,
                "current_symbol_inferred_as_historical_f80_membership": False,
                "returns_tested": False, "alpha_tested": False,
                "chronological_oos_tested": False, "bootstrap_loo_tested": False,
                "holdout_used": False, "signal_promoted": False, "production_changed": False,
                "f80_baseline_frozen": True, "data_spend_usd": 0,
            },
        }
        with self.assertRaises(ValueError):
            p.validate_result(result, data)

    def test_summarize_does_not_infer_public_availability_or_alpha(self):
        data = json.loads(MANIFEST.read_text(encoding="utf-8"))
        records = []
        for target in data["targets"]:
            records.append({
                "record_status": "PASS",
                "header_status": "PASS",
                "header_form_type": "4",
                "issuer_cik_match": True,
                "expected_symbol_match": True,
                "owner_count_match": True,
                "pa_row_count_match": True,
                "after_filing_rows_match": True,
                "primary_xml_sha256_matches_phase721": True,
                "pa_row_count": target["expected_pa_rows"],
                "after_filing_rows": target["expected_after_filing_rows"],
                "period_of_report_vs_filing": "ON",
                "future_rows_vs_period_of_report": {"ON": target["expected_after_filing_rows"]},
                "aff10b5one": "UNKNOWN",
                "date_field_footnote_reference_count": 0,
                "after_filing_date_field_footnote_reference_count": 0,
                "after_filing_any_footnote_reference_count": 0,
                "date_footnote_context_flags": {},
                "after_filing_footnote_context_flags": {},
                "remarks_context_flags": {},
            })
        result = p.summarize(data, records)
        self.assertEqual(result["status"], "PASS_PRIMARY_DATE_SEMANTICS_AUDIT")
        self.assertEqual(result["summary"]["total_pa_rows"], 41)
        self.assertEqual(result["summary"]["total_after_filing_rows"], 25)
        self.assertFalse(result["controls"]["transaction_date_treated_as_public_availability"])
        self.assertFalse(result["controls"]["alpha_tested"])


if __name__ == "__main__":
    unittest.main()
