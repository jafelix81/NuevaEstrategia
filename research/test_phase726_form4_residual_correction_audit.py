import json
import os
import unittest
from pathlib import Path
from unittest.mock import patch

from research import phase726_form4_residual_correction_audit as p


def row(tx_date="2020-03-30", code="P", acquired="A", ownership="D", shares="100.00", price="10.00", title="Common Stock", index=0, footnotes=None):
    item = {
        "_index": index,
        "transaction_date": tx_date,
        "transaction_code": code,
        "acquired_disposed": acquired,
        "security_title": p.normalized_text(title),
        "shares_2dp": p.amount_2dp(shares),
        "price_2dp": p.amount_2dp(price),
        "ownership": ownership,
        "footnote_ids": list(footnotes or []),
    }
    item["strict_no_date"] = p.fingerprint(item, p.STRICT_FIELDS)
    item["strict_with_date"] = p.fingerprint(item, ("transaction_date",) + p.STRICT_FIELDS)
    item["relaxed_no_date"] = p.fingerprint(item, p.RELAXED_FIELDS)
    return item


def xml_doc(code="P", acquired="A", tx_date="2020-03-30", footnote="", remarks=""):
    fn = f'<footnotes><footnote id="F1">{footnote}</footnote></footnotes>' if footnote else ""
    ref = '<footnoteId id="F1"/>' if footnote else ""
    remark = f"<remarks>{remarks}</remarks>" if remarks else ""
    return f'''<ownershipDocument>{remark}{fn}<nonDerivativeTable><nonDerivativeTransaction>
      <securityTitle><value>Common Stock</value></securityTitle>
      <transactionDate><value>{tx_date}</value></transactionDate>
      <transactionCoding><transactionCode>{code}</transactionCode></transactionCoding>
      <transactionAmounts><transactionShares><value>100</value></transactionShares>
      <transactionPricePerShare><value>10</value></transactionPricePerShare>
      <transactionAcquiredDisposedCode><value>{acquired}</value></transactionAcquiredDisposedCode></transactionAmounts>
      <ownershipNature><directOrIndirectOwnership><value>D</value></directOrIndirectOwnership></ownershipNature>{ref}
    </nonDerivativeTransaction></nonDerivativeTable></ownershipDocument>'''.encode()


class Phase726Tests(unittest.TestCase):
    def test_amount_normalization_two_decimal_half_up(self):
        self.assertEqual(p.amount_2dp("10.005"), "10.01")
        self.assertEqual(p.amount_2dp("(1,234.567)"), "-1234.57")

    def test_transaction_rows_parse_all_non_derivative_rows(self):
        rows = p.transaction_rows_from_xml(xml_doc(code="D", acquired="D"))
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["transaction_code"], "D")
        self.assertEqual(rows[0]["acquired_disposed"], "D")
        self.assertEqual(rows[0]["shares_2dp"], "100.00")

    def test_future_pa_filter_uses_only_purchases_and_future_dates(self):
        xml = b'''<ownershipDocument><nonDerivativeTable>
        <nonDerivativeTransaction><transactionDate><value>2020-03-30</value></transactionDate><transactionCoding><transactionCode>P</transactionCode></transactionCoding><transactionAmounts><transactionShares><value>100</value></transactionShares><transactionPricePerShare><value>10</value></transactionPricePerShare><transactionAcquiredDisposedCode><value>A</value></transactionAcquiredDisposedCode></transactionAmounts><securityTitle><value>Common Stock</value></securityTitle><ownershipNature><directOrIndirectOwnership><value>D</value></directOrIndirectOwnership></ownershipNature></nonDerivativeTransaction>
        <nonDerivativeTransaction><transactionDate><value>2020-03-30</value></transactionDate><transactionCoding><transactionCode>S</transactionCode></transactionCoding><transactionAmounts><transactionShares><value>100</value></transactionShares><transactionPricePerShare><value>10</value></transactionPricePerShare><transactionAcquiredDisposedCode><value>A</value></transactionAcquiredDisposedCode></transactionAmounts><securityTitle><value>Common Stock</value></securityTitle><ownershipNature><directOrIndirectOwnership><value>D</value></directOrIndirectOwnership></ownershipNature></nonDerivativeTransaction>
        <nonDerivativeTransaction><transactionDate><value>2020-03-18</value></transactionDate><transactionCoding><transactionCode>P</transactionCode></transactionCoding><transactionAmounts><transactionShares><value>100</value></transactionShares><transactionPricePerShare><value>10</value></transactionPricePerShare><transactionAcquiredDisposedCode><value>A</value></transactionAcquiredDisposedCode></transactionAmounts><securityTitle><value>Common Stock</value></securityTitle><ownershipNature><directOrIndirectOwnership><value>D</value></directOrIndirectOwnership></ownershipNature></nonDerivativeTransaction>
        </nonDerivativeTable></ownershipDocument>'''
        self.assertEqual(len(p.future_pa_rows(xml, "2020-03-20")), 1)

    def test_exact_nondate_match_and_candidate_date_resolves(self):
        m = p.compare_future_rows([row("2020-03-30")], [row("2020-03-18")], "2020-03-20")
        self.assertEqual(m["strict_nondate_matches"], 1)
        self.assertEqual(m["relaxed_unique_matches"], 1)
        self.assertEqual(m["relaxed_matches_candidate_date_on_or_before_original_filing"], 1)
        self.assertEqual(m["relaxed_matches_candidate_date_after_original_filing"], 0)

    def test_cross_code_change_is_detected_without_calling_it_proven_correction(self):
        m = p.compare_future_rows(
            [row("2020-03-30", code="P", acquired="A")],
            [row("2020-03-18", code="A", acquired="A")],
            "2020-03-20",
        )
        self.assertEqual(m["strict_nondate_matches"], 0)
        self.assertEqual(m["relaxed_economic_matches"], 1)
        self.assertEqual(m["relaxed_matches_with_transaction_code_change"], 1)
        flags = {
            "remarks_transaction_date_correction_language": False,
            "matched_row_footnote_transaction_date_correction_language": False,
            "any_footnote_date_correction_language_unlinked": False,
        }
        self.assertEqual(
            p.classify_candidate(m, 1, True, True, flags),
            "POTENTIAL_CROSS_CODE_OR_OWNERSHIP_CORRECTION_REQUIRES_REVIEW",
        )

    def test_mixed_exact_and_cross_code_rows_are_not_high_confidence(self):
        original = [
            row("2020-03-30", index=0),
            row("2020-03-31", code="P", acquired="A", shares="200", index=1),
        ]
        candidate = [
            row("2020-03-18", index=0),
            row("2020-03-19", code="A", acquired="A", shares="200", index=1),
        ]
        m = p.compare_future_rows(original, candidate, "2020-03-20")
        flags = {
            "remarks_transaction_date_correction_language": False,
            "matched_row_footnote_transaction_date_correction_language": False,
            "any_footnote_date_correction_language_unlinked": False,
        }
        self.assertEqual(m["strict_nondate_matches"], 1)
        self.assertEqual(m["relaxed_unique_matches"], 2)
        self.assertEqual(
            p.classify_candidate(m, 1, True, True, flags),
            "POTENTIAL_CROSS_CODE_OR_OWNERSHIP_CORRECTION_REQUIRES_REVIEW",
        )

    def test_ambiguous_relaxed_match_is_not_unique(self):
        m = p.compare_future_rows(
            [row("2020-03-30")],
            [row("2020-03-18", index=0), row("2020-03-19", index=1)],
            "2020-03-20",
        )
        self.assertEqual(m["relaxed_economic_matches"], 1)
        self.assertEqual(m["relaxed_ambiguous_groups"], 1)
        self.assertEqual(m["relaxed_unique_matches"], 0)

    def test_candidate_date_still_after_original_filing_is_not_resolved(self):
        m = p.compare_future_rows([row("2020-03-30")], [row("2020-03-25")], "2020-03-20")
        self.assertEqual(m["relaxed_matches_candidate_date_after_original_filing"], 1)
        self.assertEqual(m["relaxed_matches_candidate_date_on_or_before_original_filing"], 0)

    def test_unreferenced_footnote_is_not_row_linked(self):
        flags = p.correction_context(xml_doc(footnote="Amendment to correct the transaction date."), [])
        self.assertFalse(flags["matched_row_footnote_transaction_date_correction_language"])
        self.assertTrue(flags["any_footnote_date_correction_language_unlinked"])

    def test_row_linked_footnote_correction_is_detected(self):
        xml = xml_doc(footnote="The transaction date was entered incorrectly.")
        rows = p.transaction_rows_from_xml(xml)
        flags = p.correction_context(xml, rows)
        self.assertTrue(flags["matched_row_footnote_transaction_date_correction_language"])
        self.assertEqual(flags["matched_row_footnote_reference_count"], 1)

    def test_remarks_correction_language_is_separate_from_row_footnote(self):
        flags = p.correction_context(xml_doc(remarks="Amendment to correct the transaction date."), [])
        self.assertTrue(flags["remarks_transaction_date_correction_language"])
        self.assertFalse(flags["matched_row_footnote_transaction_date_correction_language"])

    def test_manifest_shape_and_candidate_counts(self):
        path = Path("research/phase726_form4_residual_correction_candidate_manifest_2026-11-30.json")
        manifest = json.loads(path.read_text(encoding="utf-8"))
        p.validate_manifest(manifest)

    def test_manifest_rejects_duplicate_candidate(self):
        targets = [
            {"accession": str(i), "expected_future_pa_rows": 1, "expected_candidate_4a_count": 0,
             "issuer_cik": "1", "filing_date": "2020-01-01"}
            for i in range(9)
        ]
        candidates = [
            {"target_accession": "0", "candidate_accession": "dup", "form": "4/A",
             "expected_issuer_cik": "1", "filing_date": "2020-02-01"}
            for _ in range(38)
        ]
        with self.assertRaisesRegex(ValueError, "phase726_manifest_candidate_duplicate"):
            p.validate_manifest({"phase": 726, "targets": targets, "candidates": candidates})

    def test_result_guardrails_reject_raw_transaction_date(self):
        result = {
            "phase": 726, "status": "PASS_RESIDUAL_AUDIT_COMPLETE",
            "targets": [{} for _ in range(9)], "candidates": [{} for _ in range(38)],
            "controls": {"f80_baseline_frozen": True, "data_spend_usd": 0},
        }
        result["candidates"][0]["transaction_date"] = "2020-03-30"
        with self.assertRaisesRegex(ValueError, "phase726_raw_or_identity_field_persisted"):
            p.validate_result(result)

    def test_result_guardrails_require_frozen_baseline(self):
        result = {
            "phase": 726, "status": "PASS_RESIDUAL_AUDIT_COMPLETE",
            "targets": [{} for _ in range(9)], "candidates": [{} for _ in range(38)],
            "controls": {"f80_baseline_frozen": False, "data_spend_usd": 0},
        }
        with self.assertRaisesRegex(ValueError, "phase726_baseline_or_spend_guardrail"):
            p.validate_result(result)


    def test_user_agent_uses_established_project_contact_when_secret_is_empty(self):
        with patch.dict(os.environ, {"SEC_USER_AGENT": ""}, clear=True):
            self.assertEqual(p.configure_user_agent(), p.p616.p401.SEC_UA)

    def test_user_agent_prefers_valid_secret_over_shared_fallback(self):
        secret = "NuevaEstrategia automated research qa-contact@research.test"
        with patch.dict(os.environ, {"SEC_USER_AGENT": secret}, clear=True):
            self.assertEqual(p.configure_user_agent(), secret)

    def test_user_agent_fails_closed_if_secret_and_shared_contact_are_invalid(self):
        with patch.dict(os.environ, {"SEC_USER_AGENT": "placeholder"}, clear=True):
            with patch.object(p.p616.p401, "SEC_UA", ""):
                with self.assertRaisesRegex(RuntimeError, "no SEC request was made"):
                    p.configure_user_agent()


    def test_candidate_archive_cik_uses_documented_candidate_issuer(self):
        target = {"issuer_cik": "0001864208"}
        candidate = {"candidate_issuer_cik": "0001380936"}
        self.assertEqual(p.candidate_archive_cik(candidate, target), "0001380936")

    def test_candidate_archive_cik_defaults_to_target_issuer(self):
        target = {"issuer_cik": "0001864208"}
        self.assertEqual(p.candidate_archive_cik({}, target), "0001864208")

    def test_documented_cross_issuer_is_excluded_but_unverified_mismatch_is_not(self):
        target = {"issuer_cik": "0001864208"}
        candidate = {"candidate_issuer_cik": "0001380936"}
        self.assertTrue(p.documented_cross_issuer(candidate, target, "0001380936"))
        self.assertFalse(p.documented_cross_issuer({}, target, "0001380936"))
        self.assertFalse(p.documented_cross_issuer(candidate, target, "0001864208"))


if __name__ == "__main__":
    unittest.main()
