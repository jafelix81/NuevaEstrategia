import unittest
from research.phase774_sec13f_cover_table_value_mismatch_adjudication import (
    ROW_FIELDS, KEY_FIELDS, compare_artifact_rows, parse_cover, parse_table,
    signatures, value_rounding_diagnostic,
)


class Phase774Tests(unittest.TestCase):
    def test_parse_summary_page_sibling_and_cover_identity(self):
        raw = b"""<?xml version="1.0"?>
        <edgarSubmission xmlns="urn:sec:test">
          <headerData><submissionType>13F-HR</submissionType><filerInfo>
            <periodOfReport>09-30-2026</periodOfReport><filer><credentials><cik>0001781919</cik></credentials></filer>
          </filerInfo></headerData>
          <formData><coverPage><filingManager><name>Core Capital</name></filingManager>
            <form13FFileNumber>028-27209</form13FFileNumber></coverPage>
            <summaryPage><tableEntryTotal>207</tableEntryTotal><tableValueTotal>175139776</tableValueTotal>
              <isConfidentialOmitted>false</isConfidentialOmitted></summaryPage></formData>
        </edgarSubmission>"""
        cover = parse_cover(raw)
        self.assertEqual(cover["form"], "13F-HR")
        self.assertEqual(cover["cik"], "0001781919")
        self.assertEqual(cover["manager"], "Core Capital")
        self.assertEqual(cover["file_number"], "028-27209")
        self.assertEqual(cover["report_period"], "2026-09-30")
        self.assertEqual(cover["entry_total"], 207)
        self.assertEqual(cover["value_total"], 175139776)
        self.assertTrue(cover["summary_page_present"])
        self.assertFalse(cover["confidential_omitted"])

    def test_reject_cover_totals_missing_from_summary_page(self):
        raw = b"""<edgarSubmission><headerData><submissionType>13F-HR</submissionType></headerData>
        <formData><coverPage><tableEntryTotal>10</tableEntryTotal><tableValueTotal>100</tableValueTotal></coverPage></formData>
        </edgarSubmission>"""
        cover = parse_cover(raw)
        self.assertIsNone(cover["entry_total"])
        self.assertIsNone(cover["value_total"])
        self.assertFalse(cover["summary_page_present"])

    def test_parse_information_table_values_and_fields(self):
        raw = b"""<informationTable xmlns="urn:sec:test"><infoTable>
          <nameOfIssuer>ACME INC</nameOfIssuer><titleOfClass>COM</titleOfClass><cusip>123456789</cusip>
          <value>125000</value><shrsOrPrnAmt><sshPrnamt>5000</sshPrnamt><sshPrnamtType>SH</sshPrnamtType></shrsOrPrnAmt>
          <investmentDiscretion>SOLE</investmentDiscretion><votingAuthority><sole>5000</sole><shared>0</shared><none>0</none></votingAuthority>
        </infoTable></informationTable>"""
        rows = parse_table(raw)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["issuer_as_filed"], "ACME INC")
        self.assertEqual(rows[0]["value_raw"], "125000")
        self.assertEqual(rows[0]["shares_raw"], "5000")
        self.assertEqual(rows[0]["share_type"], "SH")
        self.assertEqual(rows[0]["investment_discretion"], "SOLE")

    def test_independent_rounding_sensitivity_bound_is_not_exact_gate(self):
        self.assertEqual(value_rounding_diagnostic(0, 42)["status"], "EXACT_MATCH")
        self.assertEqual(value_rounding_diagnostic(10, 571)["status"], "WITHIN_INDEPENDENT_ROUNDING_BOUND_NOT_PROOF")
        self.assertEqual(value_rounding_diagnostic(-1, 7574)["status"], "WITHIN_INDEPENDENT_ROUNDING_BOUND_NOT_PROOF")
        self.assertEqual(value_rounding_diagnostic(-5, 207)["status"], "WITHIN_INDEPENDENT_ROUNDING_BOUND_NOT_PROOF")
        self.assertEqual(value_rounding_diagnostic(500250, 42)["status"], "EXCEEDS_INDEPENDENT_ROUNDING_BOUND")
        self.assertEqual(value_rounding_diagnostic(4779403, 483)["status"], "EXCEEDS_INDEPENDENT_ROUNDING_BOUND")
        self.assertEqual(value_rounding_diagnostic(-340, 194)["status"], "EXCEEDS_INDEPENDENT_ROUNDING_BOUND")

    def test_exact_duplicate_and_duplicate_key_are_distinct(self):
        base = {
            "issuer_as_filed": "ACME", "title_as_filed": "COM", "cusip_as_filed": "123456789",
            "put_call": "", "value_raw": "100", "shares_raw": "10", "share_type": "SH",
            "investment_discretion": "SOLE", "other_manager": "", "voting_sole": "10",
            "voting_shared": "0", "voting_none": "0", "figi": "",
        }
        second = dict(base, value_raw="101")
        self.assertEqual(sum(v > 1 for v in signatures([base, second], KEY_FIELDS).values()), 1)
        self.assertEqual(sum(v > 1 for v in signatures([base, second], ROW_FIELDS).values()), 0)

    def test_artifact_rows_compare_in_order_and_all_fields(self):
        base = {
            "issuer_as_filed": "ACME", "title_as_filed": "COM", "cusip_as_filed": "123456789",
            "put_call": "", "value_raw": "100", "shares_raw": "10", "share_type": "SH",
            "investment_discretion": "SOLE", "other_manager": "", "voting_sole": "10",
            "voting_shared": "0", "voting_none": "0", "figi": "",
        }
        artifact = [{**base, "row_no": "1"}]
        self.assertTrue(compare_artifact_rows([base], artifact)["exact_ordered_row_match"])
        artifact[0]["value_raw"] = "99"
        self.assertFalse(compare_artifact_rows([base], artifact)["exact_ordered_row_match"])


if __name__ == "__main__":
    unittest.main()
