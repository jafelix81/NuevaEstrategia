import csv
import tempfile
import unittest
import zipfile
from io import StringIO
from pathlib import Path

from research.phase699_sec13f_value_regime_and_holdings_integrity import (
    audit_dataset_zip,
    classify_empirical_scale_candidate,
    parse_13f_case_xml,
    parse_index_accepted,
    required_value_unit,
)

INFO_HEADER = [
    "ACCESSION_NUMBER", "INFOTABLE_SK", "NAMEOFISSUER", "TITLEOFCLASS", "CUSIP",
    "VALUE", "SSHPRNAMT", "SSHPRNAMTTYPE", "PUTCALL", "INVESTMENTDISCRETION",
    "OTHERMANAGER", "VOTING_AUTH_SOLE", "VOTING_AUTH_SHARED", "VOTING_AUTH_NONE",
]

def write_tsv(archive, name, header, rows):
    buffer = StringIO()
    writer = csv.writer(buffer, delimiter="\t", lineterminator="\n")
    writer.writerow(header)
    writer.writerows(rows)
    archive.writestr(name, buffer.getvalue())


def write_fixture(path, *, duplicate=False, value_mismatch=False, entry_mismatch=False,
                  new_holdings=False, confidential=False, rounding_diff=0):
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        write_tsv(archive, "SUBMISSION.tsv",
            ["ACCESSION_NUMBER", "CIK", "SUBMISSIONTYPE", "FILING_DATE", "PERIODOFREPORT"],
            [
                ["A", "0000000001", "13F-HR/A" if new_holdings else "13F-HR", "15-MAY-2018", "31-MAR-2018"],
                ["N", "0000000002", "13F-NT", "15-MAY-2018", "31-MAR-2018"],
            ])
        write_tsv(archive, "COVERPAGE.tsv",
            ["ACCESSION_NUMBER", "ISAMENDMENT", "AMENDMENTNO", "AMENDMENTTYPE", "CONFDENIEDEXPIRED", "REPORTTYPE", "FORM13FFILENUMBER"],
            [
                ["A", "Y" if new_holdings else "N", "1" if new_holdings else "", "NEW HOLDINGS" if new_holdings else "", "N", "13F HOLDINGS REPORT", "028-00001"],
                ["N", "N", "", "", "N", "13F NOTICE", "028-00002"],
            ])
        expected_entries = "1" if new_holdings else ("3" if entry_mismatch else "2")
        expected_value = "0" if new_holdings else ("400" if value_mismatch else str(300 + rounding_diff))
        confidential_flag = "Y" if confidential else "N"
        write_tsv(archive, "SUMMARYPAGE.tsv",
            ["ACCESSION_NUMBER", "OTHERINCLUDEDMANAGERSCOUNT", "TABLEENTRYTOTAL", "TABLEVALUETOTAL", "ISCONFIDENTIALOMITTED"],
            [
                ["A", "0", expected_entries, expected_value, confidential_flag],
                ["N", "0", "", "", "N"],
            ])
        rows = [
            ["A", "1", "Issuer A", "COM", "123456789", "100", "10", "SH", "", "SOLE", "", "10", "0", "0"],
            ["A", "2", "Issuer B", "COM", "987654321", "200", "20", "SH", "", "SOLE", "", "20", "0", "0"],
        ]
        if duplicate:
            rows.append(rows[0])
        write_tsv(archive, "INFOTABLE.tsv", INFO_HEADER, rows)


class Phase699Tests(unittest.TestCase):
    def test_filing_date_selects_legacy_thousands_before_cutoff(self):
        self.assertEqual(required_value_unit("02-JAN-2023"), "USD_THOUSANDS")
        self.assertEqual(required_value_unit("2022-12-31"), "USD_THOUSANDS")

    def test_cutoff_day_uses_nearest_dollar(self):
        self.assertEqual(required_value_unit("03-JAN-2023"), "USD_NEAREST_DOLLAR")
        self.assertEqual(required_value_unit("2026-11-27"), "USD_NEAREST_DOLLAR")

    def test_post_2023_factor_1000_is_anomaly_not_legacy_convention(self):
        result = classify_empirical_scale_candidate("2026-11-27", 1000)
        self.assertEqual(result["status"], "POST_2023_AS_FILED_1000X_ANOMALY_CANDIDATE")
        self.assertEqual(result["expected_price_ratio_factor"], 1)
        self.assertFalse(result["normalization_applied"])

    def test_pre_2023_factor_1_is_anomaly_candidate(self):
        result = classify_empirical_scale_candidate("2018-05-15", 1)
        self.assertEqual(result["status"], "PRE_2023_AS_FILED_1X_ANOMALY_CANDIDATE")

    def test_unknown_empirical_scale_fails_closed(self):
        result = classify_empirical_scale_candidate("2026-11-27", None)
        self.assertEqual(result["status"], "UNRESOLVED_NO_VALID_EMPIRICAL_SCALE")
        self.assertFalse(result["normalization_applied"])

    def audit(self, **kwargs):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "fixture.zip"
            write_fixture(path, **kwargs)
            return audit_dataset_zip(path, label="fixture", source_url="offline://fixture")

    def test_holdings_rows_reconcile_to_summary_page_without_rescaling(self):
        result = self.audit()
        self.assertEqual(result["status"], "PASS_RECONCILIATION_WITH_EXCEPTIONS")
        self.assertEqual(result["summarypage_reconciliation"]["entry_total_matches"], 1)
        self.assertEqual(result["summarypage_reconciliation"]["value_total_exact_matches"], 1)
        self.assertEqual(result["expected_value_unit_by_filing_date"]["USD_THOUSANDS"]["comparable_filings"], 1)
        self.assertTrue(result["controls"]["values_preserved_as_filed"])
        self.assertFalse(result["controls"]["automatic_rescaling"])

    def test_notice_is_not_counted_as_zero_holdings(self):
        result = self.audit()
        self.assertEqual(result["submission_type_counts"]["13F-NT"], 1)
        self.assertEqual(result["infotable"]["notice_rows"], 0)

    def test_duplicate_information_table_key_forces_review(self):
        result = self.audit(duplicate=True)
        self.assertEqual(result["status"], "REVIEW_DATA_EXCEPTIONS")
        self.assertEqual(result["infotable"]["duplicate_line_keys"], 1)

    def test_summary_entry_mismatch_forces_review(self):
        result = self.audit(entry_mismatch=True)
        self.assertEqual(result["summarypage_reconciliation"]["entry_total_mismatches"], 1)
        self.assertEqual(result["status"], "REVIEW_DATA_EXCEPTIONS")

    def test_large_summary_value_mismatch_forces_review(self):
        result = self.audit(value_mismatch=True)
        self.assertEqual(result["summarypage_reconciliation"]["value_total_large_mismatches"], 1)
        self.assertEqual(result["status"], "REVIEW_DATA_EXCEPTIONS")

    def test_rounding_difference_inside_per_row_bound_is_not_large_mismatch(self):
        result = self.audit(rounding_diff=1)
        self.assertEqual(result["summarypage_reconciliation"]["value_total_within_rounding_bound"], 1)
        self.assertEqual(result["summarypage_reconciliation"].get("value_total_large_mismatches", 0), 0)
        self.assertEqual(result["status"], "PASS_RECONCILIATION_WITH_EXCEPTIONS")

    def test_new_holdings_amendment_is_additive_not_full_portfolio_comparison(self):
        result = self.audit(new_holdings=True)
        self.assertEqual(result["amendment_role_counts"]["NEW_HOLDINGS"], 1)
        self.assertEqual(result["summarypage_reconciliation"]["new_holdings_amendments_not_comparable"], 1)
        self.assertEqual(result["summarypage_reconciliation"].get("full_table_comparable_filings", 0), 0)
        self.assertEqual(result["status"], "PASS_RECONCILIATION_WITH_EXCEPTIONS")

    def test_confidential_omission_is_quarantined_from_full_table_comparison(self):
        result = self.audit(confidential=True)
        self.assertEqual(result["confidential_omission_flag_counts"]["Y"], 1)
        self.assertEqual(result["summarypage_reconciliation"]["confidential_omission_filings_not_comparable"], 1)
        self.assertEqual(result["summarypage_reconciliation"].get("full_table_comparable_filings", 0), 0)

    def test_sec_index_accepted_timestamp_is_preserved_without_timezone_inference(self):
        html = b"<html><body><div>Filing Date</div><div>2026-08-04</div><div>Accepted</div><div>2026-08-04 09:15:39</div></body></html>"
        self.assertEqual(parse_index_accepted(html), "2026-08-04 09:15:39")

    def test_primary_xml_case_records_amendment_and_unit_without_rescaling(self):
        info = b"""<informationTable><infoTable><cusip>023135106</cusip><value>38015</value><sshPrnamt>152578</sshPrnamt><titleOfClass>COM</titleOfClass></infoTable><infoTable><cusip>594918104</cusip><value>25021</value><sshPrnamt>48783</sshPrnamt><titleOfClass>COM</titleOfClass></infoTable></informationTable>"""
        cover = b"""<edgarSubmission><formData><coverPage><periodOfReport>2026-09-30</periodOfReport><isAmendment>0</isAmendment><summaryPage><tableEntryTotal>2</tableEntryTotal><tableValueTotal>63036</tableValueTotal></summaryPage></coverPage></formData></edgarSubmission>"""
        case = {
            "label": "fixture", "accession": "0001717977-26-000005",
            "filing_date": "2026-11-27", "report_period": "2026-09-30",
            "prior_empirical_scale_factor": 1000, "prior_price_screen_rows": 15,
        }
        result = parse_13f_case_xml(info, cover, case)
        self.assertEqual(result["information_table_rows"], 2)
        self.assertEqual(result["information_table_raw_value_sum"], "63036")
        self.assertTrue(result["raw_value_sum_matches_cover_total_exactly"])
        self.assertEqual(result["unit_adjudication"]["status"], "POST_2023_AS_FILED_1000X_ANOMALY_CANDIDATE")
        self.assertFalse(result["source_values_normalized"])


if __name__ == "__main__":
    unittest.main()
