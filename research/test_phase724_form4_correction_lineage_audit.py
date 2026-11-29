from __future__ import annotations

import json
import unittest
from datetime import date

from research import phase724_form4_correction_lineage_audit as p


class Phase724Tests(unittest.TestCase):
    def test_owner_ciks_are_extracted_without_names(self):
        xml = b"""<ownershipDocument>
          <reportingOwner><reportingOwnerId><rptOwnerCik>12345</rptOwnerCik><rptOwnerName>Person A</rptOwnerName></reportingOwnerId></reportingOwner>
          <reportingOwner><reportingOwnerId><rptOwnerCik>0000012345</rptOwnerCik><rptOwnerName>Person B</rptOwnerName></reportingOwnerId></reportingOwner>
        </ownershipDocument>"""
        owners = p.owner_ciks_from_xml(xml)
        self.assertEqual(owners, ["0000012345"])
        self.assertNotIn("Person", str(owners))

    def test_owner_cik_missing_fails_closed(self):
        with self.assertRaisesRegex(ValueError, "reporting_owner_cik_missing"):
            p.owner_ciks_from_xml(b"<ownershipDocument><reportingOwner/></ownershipDocument>")

    def test_submissions_recent_column_arrays(self):
        payload = {"filings": {"recent": {
            "accessionNumber": ["0000000001-26-000001", "0000000001-26-000002"],
            "form": ["4", "4/A"],
            "filingDate": ["2026-01-02", "2026-01-03"],
            "reportDate": ["2026-01-01", "2026-01-01"],
            "primaryDocument": ["one.xml", "two.xml"],
        }}}
        rows = p.submissions_records(payload)
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[1]["form"], "4/A")
        self.assertEqual(rows[1]["history_source"], "RECENT")

    def test_submissions_column_mismatch_fails_closed(self):
        payload = {"filings": {"recent": {
            "accessionNumber": ["a", "b"], "form": ["4"], "filingDate": ["2026-01-02"]
        }}}
        with self.assertRaisesRegex(ValueError, "submissions_column_length_mismatch"):
            p.submissions_records(payload)

    def test_archive_overlap_filters_only_old_chunks(self):
        payload = {"filings": {"files": [
            {"name": "CIK0000000001-submissions-001.json", "filingFrom": "2006-01-01", "filingTo": "2010-01-01"},
            {"name": "CIK0000000001-submissions-002.json", "filingFrom": "2010-01-02", "filingTo": "2020-01-01"},
            {"name": "CIK0000000001-submissions-003.json", "filingFrom": "2020-01-02", "filingTo": "2026-01-01"},
        ]}}
        self.assertEqual(
            p.archive_names_to_fetch(payload, date(2015, 1, 1)),
            ["CIK0000000001-submissions-002.json", "CIK0000000001-submissions-003.json"],
        )

    def test_exact_and_date_agnostic_fingerprints(self):
        base = {
            "transaction_date": "2020-03-30", "transaction_code": "P",
            "acquired_disposed": "A", "security_title": "common stock",
            "shares": "100", "price": "10.5", "ownership": "D",
        }
        corrected = dict(base, transaction_date="2020-03-29")
        self.assertNotEqual(p.row_fingerprint(base, True), p.row_fingerprint(corrected, True))
        self.assertEqual(p.row_fingerprint(base, False), p.row_fingerprint(corrected, False))

    def test_decimal_token_is_exact_not_rounded(self):
        self.assertEqual(p.decimal_token("1,000.0000"), "1000")
        self.assertEqual(p.decimal_token("$10.500"), "10.5")
        self.assertEqual(p.decimal_token("(2.50)"), "-2.5")

    def test_pa_rows_only_selects_purchase_acquisition(self):
        xml = b"""<ownershipDocument><nonDerivativeTable>
          <nonDerivativeTransaction>
            <securityTitle><value>Common Stock</value></securityTitle>
            <transactionDate><value>2020-03-30</value></transactionDate>
            <transactionCoding><transactionCode>P</transactionCode></transactionCoding>
            <transactionAmounts><transactionShares><value>100</value></transactionShares><transactionPricePerShare><value>10</value></transactionPricePerShare><transactionAcquiredDisposedCode><value>A</value></transactionAcquiredDisposedCode></transactionAmounts>
            <ownershipNature><directOrIndirectOwnership><value>D</value></directOrIndirectOwnership></ownershipNature>
          </nonDerivativeTransaction>
          <nonDerivativeTransaction>
            <securityTitle><value>Common Stock</value></securityTitle>
            <transactionDate><value>2020-03-30</value></transactionDate>
            <transactionCoding><transactionCode>P</transactionCode></transactionCoding>
            <transactionAmounts><transactionShares><value>100</value></transactionShares><transactionPricePerShare><value>10</value></transactionPricePerShare><transactionAcquiredDisposedCode><value>D</value></transactionAcquiredDisposedCode></transactionAmounts>
          </nonDerivativeTransaction>
        </nonDerivativeTable></ownershipDocument>"""
        rows = p.pa_rows_from_xml(xml)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["shares"], "100")
        self.assertEqual(len(rows[0]["strict_fingerprint"]), 64)
        self.assertEqual(len(rows[0]["date_agnostic_fingerprint"]), 64)

    def test_candidate_windows_include_all_later_4a_and_near_date_4(self):
        target = {"accession": "0000000001-20-000001", "filing_date": "2020-03-20"}
        rows = [
            {"accession": "0000000001-20-000002", "form": "4/A", "filing_date": "2021-12-01"},
            {"accession": "0000000001-20-000003", "form": "4", "filing_date": "2020-03-29"},
            {"accession": "0000000001-20-000004", "form": "4", "filing_date": "2020-05-10"},
            {"accession": "0000000001-20-000005", "form": "8-K", "filing_date": "2020-03-29"},
        ]
        future = [date(2020, 3, 30)]
        selected = p.candidate_records_for_target(rows, target, future)
        self.assertEqual({x["accession"] for x in selected}, {
            "0000000001-20-000002", "0000000001-20-000003"
        })

    def test_multiset_overlap_does_not_overcount(self):
        self.assertEqual(p.multiset_overlap(["a", "a", "b"], ["a", "c"]), 1)

    def test_candidate_header_accepts_form4a_and_form4(self):
        base = (
            "ACCESSION NUMBER: 0000000001-20-000001\n"
            "CONFORMED SUBMISSION TYPE: {form}\n"
            "FILED AS OF DATE: 20200324\n"
            "<ACCEPTANCE-DATETIME>20200324123456\n"
        )
        for form in ("4", "4/A"):
            parsed = p.parse_candidate_header(base.format(form=form), "0000000001-20-000001", "2020-03-24")
            self.assertEqual(parsed["header_status"], "PASS")
            self.assertTrue(parsed["form_type_match"])

    def test_candidate_header_rejects_non_form4(self):
        raw = (
            "ACCESSION NUMBER: 0000000001-20-000001\n"
            "CONFORMED SUBMISSION TYPE: 3\n"
            "FILED AS OF DATE: 20200324\n"
            "<ACCEPTANCE-DATETIME>20200324123456\n"
        )
        parsed = p.parse_candidate_header(raw, "0000000001-20-000001", "2020-03-24")
        self.assertEqual(parsed["header_status"], "HEADER_MISMATCH_OR_INVALID")

    def test_candidate_classification_is_conservative(self):
        self.assertEqual(
            p.classify_candidate("4/A", True, 1, 1, 1),
            "STRONG_SAME_PERIOD_ROW_CORRECTION_CANDIDATE",
        )
        self.assertEqual(
            p.classify_candidate("4/A", True, 1, 0, 1),
            "POSSIBLE_DATE_CORRECTION_CANDIDATE",
        )
        self.assertEqual(
            p.classify_candidate("4/A", False, 1, 0, 0),
            "UNRELATED_SAME_OWNER_AMENDMENT",
        )
        self.assertEqual(
            p.classify_candidate("4", False, 1, 0, 1),
            "LATER_FORM4_POSSIBLE_ECONOMIC_ROW_MATCH",
        )
        self.assertEqual(
            p.classify_candidate("4", False, 0, 1, 1),
            "NO_REPORTING_OWNER_OVERLAP",
        )

    def test_result_guardrails_reject_owner_identity_or_transaction_rows(self):
        result = {
            "phase": 724, "targets": [],
            "controls": {
                "owner_ciks_persisted": False, "owner_names_persisted": False,
                "row_dates_persisted": False, "row_values_persisted": False,
                "raw_xml_persisted": False, "raw_submissions_persisted": False,
                "returns_tested": False, "alpha_tested": False, "oos_tested": False,
                "bootstrap_loo_tested": False, "holdout_used": False,
                "signal_promoted": False, "production_changed": False,
                "f80_baseline_frozen": True, "data_spend_usd": 0,
            },
        }
        p.validate_result(result)
        bad = json.loads(json.dumps(result))
        bad["owner_cik"] = "0000000001"
        with self.assertRaisesRegex(ValueError, "phase724_raw_or_identity_field_persisted"):
            p.validate_result(bad)

    def test_result_requires_target_linkage_for_candidate_rows(self):
        result = {
            "phase": 724, "targets": [], "candidate_filings": [{"accession": "candidate"}],
            "controls": {
                "owner_ciks_persisted": False, "owner_names_persisted": False,
                "row_dates_persisted": False, "row_values_persisted": False,
                "raw_xml_persisted": False, "raw_submissions_persisted": False,
                "returns_tested": False, "alpha_tested": False, "oos_tested": False,
                "bootstrap_loo_tested": False, "holdout_used": False,
                "signal_promoted": False, "production_changed": False,
                "f80_baseline_frozen": True, "data_spend_usd": 0,
            },
        }
        with self.assertRaisesRegex(ValueError, "phase724_candidate_target_linkage_missing"):
            p.validate_result(result)
        result["candidate_filings"][0]["target_accession"] = "target"
        p.validate_result(result)

    def test_result_guardrails_require_frozen_baseline(self):
        result = {
            "phase": 724, "targets": [],
            "controls": {"f80_baseline_frozen": False, "data_spend_usd": 0},
        }
        with self.assertRaisesRegex(ValueError, "phase724_baseline_or_spend_guardrail"):
            p.validate_result(result)


if __name__ == "__main__":
    unittest.main()
