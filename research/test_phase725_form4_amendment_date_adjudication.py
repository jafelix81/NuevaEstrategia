from __future__ import annotations

import json
import unittest

from research import phase725_form4_amendment_date_adjudication as p


def row(day, key="a", strict=None):
    return {
        "transaction_date": day,
        "date_agnostic_fingerprint": key,
        "strict_fingerprint": strict or f"{key}-{day}",
    }


class Phase725Tests(unittest.TestCase):
    def test_full_date_only_row_set_correction_resolves_future_rows(self):
        metrics = p.compare_complete_row_sets(
            [row("2020-03-30"), row("2020-03-31", "b")],
            [row("2020-03-18"), row("2020-03-19", "b")],
            "2020-03-20",
        )
        self.assertTrue(metrics["full_nondate_row_set_equal"])
        self.assertTrue(metrics["full_set_differs_only_in_transaction_dates"])
        self.assertEqual(metrics["matched_future_rows_candidate_date_on_or_before_original_filing"], 2)
        self.assertEqual(metrics["matched_future_rows_candidate_date_after_original_filing"], 0)
        self.assertEqual(metrics["classification"], "FULL_DATE_ONLY_ROW_SET_MATCH_RESOLVES_ALL_FUTURE_DATE_ANOMALIES")

    def test_full_date_only_set_but_candidate_dates_still_after_filing(self):
        metrics = p.compare_complete_row_sets(
            [row("2020-03-30")], [row("2020-03-25")], "2020-03-20"
        )
        self.assertEqual(metrics["matched_future_rows_candidate_date_after_original_filing"], 1)
        self.assertEqual(metrics["classification"], "FULL_DATE_ONLY_ROW_SET_MATCH_BUT_FUTURE_DATES_REMAIN")

    def test_partial_date_correction_resolves_matched_future_rows(self):
        metrics = p.compare_complete_row_sets(
            [row("2020-03-30"), row("2020-03-31", "b"), row("2020-03-15", "c")],
            [row("2020-03-18"), row("2020-03-15", "c")],
            "2020-03-20",
        )
        self.assertFalse(metrics["full_nondate_row_set_equal"])
        self.assertEqual(metrics["matched_future_rows_unambiguous"], 1)
        self.assertEqual(metrics["unmatched_future_rows"], 1)
        self.assertEqual(metrics["classification"], "PARTIAL_OR_UNRESOLVED_ROW_OVERLAP")

    def test_no_economic_row_match(self):
        metrics = p.compare_complete_row_sets(
            [row("2020-03-30")], [row("2020-03-18", "different")], "2020-03-20"
        )
        self.assertEqual(metrics["classification"], "NO_ECONOMIC_ROW_MATCH")

    def test_duplicate_nondate_fingerprints_are_ambiguous(self):
        metrics = p.compare_complete_row_sets(
            [row("2020-03-30"), row("2020-03-31")],
            [row("2020-03-18"), row("2020-03-19")],
            "2020-03-20",
        )
        self.assertEqual(metrics["matched_future_rows_ambiguous"], 2)
        self.assertEqual(metrics["matched_future_rows_unambiguous"], 0)
        self.assertEqual(metrics["classification"], "ROW_OVERLAP_WITH_AMBIGUOUS_DUPLICATE_PAIRING")

    def test_mixed_resolved_and_still_future_rows(self):
        metrics = p.compare_complete_row_sets(
            [row("2020-03-30"), row("2020-03-31", "b")],
            [row("2020-03-18"), row("2020-03-25", "b")],
            "2020-03-20",
        )
        self.assertEqual(metrics["matched_future_rows_candidate_date_on_or_before_original_filing"], 1)
        self.assertEqual(metrics["matched_future_rows_candidate_date_after_original_filing"], 1)

    def test_text_context_detects_explicit_date_correction(self):
        xml = b"""<ownershipDocument>
          <remarks>Amendment to correct the transaction date shown in the original filing.</remarks>
          <footnotes><footnote id="F1">The date of transaction was entered incorrectly.</footnote></footnotes>
          <nonDerivativeTable><nonDerivativeTransaction>
            <transactionCoding><transactionCode>P</transactionCode></transactionCoding>
            <transactionAmounts><transactionAcquiredDisposedCode>A</transactionAcquiredDisposedCode></transactionAmounts>
            <transactionDate><footnoteId id="F1"/></transactionDate>
          </nonDerivativeTransaction></nonDerivativeTable>
        </ownershipDocument>"""
        flags = p.correction_text_context(xml)
        self.assertTrue(flags["correction_language_present"])
        self.assertTrue(flags["date_correction_language_present"])
        self.assertTrue(flags["date_correction_language_in_remarks"])
        self.assertTrue(flags["date_correction_language_in_referenced_footnotes"])
        self.assertEqual(flags["referenced_footnote_count"], 1)

    def test_plan_language_alone_is_not_correction_language(self):
        xml = b"""<ownershipDocument><footnotes><footnote id="F1">This transaction was made under a Rule 10b5-1 plan.</footnote></footnotes></ownershipDocument>"""
        flags = p.correction_text_context(xml)
        self.assertFalse(flags["correction_language_present"])
        self.assertFalse(flags["date_correction_language_present"])

    def test_unreferenced_footnote_does_not_enter_p_a_context(self):
        xml = b"""<ownershipDocument>
          <footnotes><footnote id="F1">An amendment corrects the transaction date.</footnote></footnotes>
          <nonDerivativeTable><nonDerivativeTransaction>
            <transactionCoding><transactionCode>P</transactionCode></transactionCoding>
            <transactionAmounts><transactionAcquiredDisposedCode>A</transactionAcquiredDisposedCode></transactionAmounts>
          </nonDerivativeTransaction></nonDerivativeTable>
        </ownershipDocument>"""
        flags = p.correction_text_context(xml)
        self.assertFalse(flags["correction_language_present"])
        self.assertEqual(flags["referenced_footnote_count"], 0)

    def test_result_guardrails_require_seven_pairs_and_frozen_baseline(self):
        result = {
            "phase": 725, "status": "PASS_XML_PAIR_ADJUDICATION_COMPLETE",
            "pairs": [{} for _ in range(7)],
            "controls": {
                "owner_ciks_persisted": False, "owner_names_persisted": False,
                "transaction_dates_persisted": False, "shares_or_prices_persisted": False,
                "raw_xml_persisted": False, "raw_remarks_persisted": False,
                "raw_footnote_text_persisted": False, "footnote_ids_persisted": False,
                "returns_tested": False, "alpha_tested": False, "oos_tested": False,
                "bootstrap_loo_tested": False, "holdout_used": False,
                "signal_promoted": False, "production_changed": False,
                "f80_baseline_frozen": True, "data_spend_usd": 0,
            },
        }
        p.validate_result(result)
        result["pairs"].pop()
        with self.assertRaisesRegex(ValueError, "phase725_pair_count_invalid"):
            p.validate_result(result)

    def test_result_guardrails_reject_raw_row_fields(self):
        result = {
            "phase": 725, "status": "PASS_XML_PAIR_ADJUDICATION_COMPLETE",
            "pairs": [{"transaction_date": "2020-03-30"}] + [{} for _ in range(6)],
            "controls": {"f80_baseline_frozen": True, "data_spend_usd": 0},
        }
        with self.assertRaisesRegex(ValueError, "phase725_raw_or_identity_field_persisted"):
            p.validate_result(result)


if __name__ == "__main__":
    unittest.main()
