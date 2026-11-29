import csv
import tempfile
import unittest
import zipfile
from io import StringIO
from pathlib import Path

from research.phase700_sec13f_cusip_checkdigit_audit import (
    audit_dataset_zip,
    classify_cusip,
    expected_cusip_check_digit,
)


def write_tsv(archive, name, header, rows):
    buffer = StringIO()
    writer = csv.writer(buffer, delimiter="\t", lineterminator="\n")
    writer.writerow(header)
    writer.writerows(rows)
    archive.writestr(name, buffer.getvalue())


def write_fixture(path, include_unjoined=False):
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        write_tsv(
            archive,
            "SUBMISSION.tsv",
            ["ACCESSION_NUMBER", "SUBMISSIONTYPE", "FILING_DATE", "PERIODOFREPORT"],
            [
                ["PRE", "13F-HR", "15-MAY-2018", "31-MAR-2018"],
                ["POST", "13F-HR", "27-NOV-2026", "30-SEP-2026"],
            ],
        )
        info_rows = [
            ["PRE", "1", "037833100", "COM", "", "SH"],
            ["PRE", "2", "594918104", "COM", "", "SH"],
            ["POST", "1", "023135106", "COM", "", "SH"],
            ["POST", "2", "037833101", "COM", "", "SH"],
            ["POST", "3", "", "COM", "", "SH"],
            ["POST", "4", "1234567?8", "COM", "", "SH"],
            ["POST", "5", "74251V902", "CALL", "", "SH"],
            ["POST", "6", "48019R908", "COM", "Call", "SH"],
            ["POST", "7", "48019R908", "COM", "", "SH"],
        ]
        if include_unjoined:
            info_rows.append(["UNKNOWN", "1", "037833100", "COM", "", "SH"])
        write_tsv(
            archive,
            "INFOTABLE.tsv",
            ["ACCESSION_NUMBER", "INFOTABLE_SK", "CUSIP", "TITLEOFCLASS", "PUTCALL", "SSHPRNAMTTYPE"],
            info_rows,
        )


class Phase700CusipTests(unittest.TestCase):
    def test_known_standard_cusips_have_valid_check_digits(self):
        self.assertEqual(expected_cusip_check_digit("037833100"), 0)
        self.assertEqual(expected_cusip_check_digit("594918104"), 4)
        self.assertEqual(expected_cusip_check_digit("023135106"), 6)
        self.assertEqual(classify_cusip("037833100")["status"], "CHECK_DIGIT_MATCH")
        self.assertEqual(classify_cusip("594918104")["status"], "CHECK_DIGIT_MATCH")
        self.assertEqual(classify_cusip("023135106")["status"], "CHECK_DIGIT_MATCH")

    def test_special_cusip_characters_are_supported(self):
        self.assertEqual(expected_cusip_check_digit("A12345673"), 3)
        self.assertEqual(expected_cusip_check_digit("*12345675"), 5)
        self.assertEqual(expected_cusip_check_digit("@12345674"), 4)
        self.assertEqual(expected_cusip_check_digit("#12345673"), 3)

    def test_wrong_check_digit_is_detected_not_repaired(self):
        result = classify_cusip("037833101")
        self.assertEqual(result["status"], "CHECK_DIGIT_MISMATCH")
        self.assertEqual(result["expected_check_digit"], "0")
        self.assertEqual(result["observed_check_digit"], "1")
        self.assertEqual(result["raw_as_filed"], "037833101")

    def test_invalid_length_and_alphabet_are_separate(self):
        self.assertEqual(classify_cusip("12345678")["status"], "INVALID_LENGTH")
        self.assertEqual(classify_cusip("1234567?8")["status"], "INVALID_CUSIP_ALPHABET")

    def test_missing_cusip_is_not_treated_as_zero_or_valid(self):
        self.assertEqual(classify_cusip("")["status"], "MISSING")

    def test_lowercase_or_whitespace_is_flagged_without_losing_source_value(self):
        result = classify_cusip(" 037833100 ")
        self.assertEqual(result["status"], "CHECK_DIGIT_MATCH")
        self.assertTrue(result["noncanonical_case_or_whitespace"])
        self.assertEqual(result["raw_as_filed"], " 037833100 ")

    def test_realistic_zip_audit_stratifies_by_filing_date_and_never_repairs(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "fixture.zip"
            write_fixture(path)
            result = audit_dataset_zip(path, label="fixture", source_url="offline://fixture")
        info = result["infotable"]
        self.assertEqual(info["rows_seen"], 9)
        self.assertEqual(info["check_digit_match_rows"], 3)
        self.assertEqual(info["check_digit_mismatch_rows"], 4)
        self.assertEqual(info["option_marked_explicit_check_digit_mismatch_rows"], 2)
        self.assertEqual(info["private_or_special_issue_code_check_digit_mismatch_rows"], 1)
        self.assertEqual(info["non_option_like_check_digit_mismatch_rows"], 1)
        self.assertEqual(result["by_instrument_bucket"]["OPTION_MARKED_EXPLICIT"]["CHECK_DIGIT_MISMATCH"], 2)
        self.assertEqual(result["by_instrument_bucket"]["PRIVATE_OR_SPECIAL_ISSUE_CODE"]["CHECK_DIGIT_MISMATCH"], 1)
        self.assertEqual(info["status_counts"]["MISSING"], 1)
        self.assertEqual(info["status_counts"]["INVALID_CUSIP_ALPHABET"], 1)
        self.assertEqual(info["filings_with_one_or_more_check_digit_mismatches"], 1)
        self.assertIn("USD_THOUSANDS", result["by_filing_value_regime"])
        self.assertIn("USD_NEAREST_DOLLAR", result["by_filing_value_regime"])
        self.assertEqual(result["status"], "REVIEW_CHECK_DIGIT_EXCEPTIONS")
        self.assertFalse(result["controls"]["cusip_repaired"])
        self.assertFalse(result["controls"]["trading_signal_eligible"])

    def test_unjoined_rows_are_reported_and_fail_closed(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "fixture.zip"
            write_fixture(path, include_unjoined=True)
            result = audit_dataset_zip(path, label="fixture", source_url="offline://fixture")
        self.assertEqual(result["infotable"]["unjoined_accession_rows"], 1)
        self.assertEqual(result["status"], "REVIEW_CHECK_DIGIT_EXCEPTIONS")


if __name__ == "__main__":
    unittest.main()
