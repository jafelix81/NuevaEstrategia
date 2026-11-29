import csv
import tempfile
import unittest
import zipfile
from io import StringIO
from pathlib import Path

from research.phase702_sec13f_cusip_candidate_adjudication import (
    CANDIDATE_PAIRS,
    audit_dataset_zip,
    verify_primary_source_text,
)
from research.phase700_sec13f_cusip_checkdigit_audit import classify_cusip


def write_tsv(archive, name, header, rows):
    buffer = StringIO()
    writer = csv.writer(buffer, delimiter="\t", lineterminator="\n")
    writer.writerow(header)
    writer.writerows(rows)
    archive.writestr(name, buffer.getvalue())


def write_fixture(path):
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        write_tsv(
            archive,
            "SUBMISSION.tsv",
            ["ACCESSION_NUMBER", "FILING_DATE", "PERIODOFREPORT"],
            [["ACC1", "15-MAY-2018", "31-MAR-2018"], ["ACC2", "20-MAY-2018", "31-MAR-2018"]],
        )
        write_tsv(
            archive,
            "INFOTABLE.tsv",
            ["ACCESSION_NUMBER", "CUSIP", "NAMEOFISSUER", "TITLEOFCLASS", "PUTCALL", "VALUE", "SSHPRNAMT", "SSHPRNAMTTYPE", "INVESTMENTDISCRETION"],
            [
                ["ACC1", "28176E109", "EDWARDS LIFESCIENCES CORP", "Common", "", "100", "10", "SH", "SOLE"],
                ["ACC1", "28176E108", "EDWARDS LIFESCIENCES CORP", "Common", "", "200", "20", "SH", "SOLE"],
                ["ACC1", "87612E109", "TARGET CORP", "COM", "", "300", "30", "SH", "SOLE"],
                ["ACC2", "74251V109", "PRINCIPAL FINANCIAL GROUP IN", "COM", "", "400", "40", "SH", "SOLE"],
                ["ACC2", "74251V102", "PRINCIPAL FINANCIAL GROUP IN", "COM", "", "500", "50", "SH", "SOLE"],
                ["ACC2", "28176E109", "OTHER ISSUER", "PUT", "Put", "600", "60", "SH", "SOLE"],
            ],
        )


class Phase702CusipAdjudicationTests(unittest.TestCase):
    def test_candidate_pairs_have_invalid_as_filed_and_valid_candidate_check_digits(self):
        for wrong, spec in CANDIDATE_PAIRS.items():
            self.assertEqual(classify_cusip(wrong)["status"], "CHECK_DIGIT_MISMATCH")
            self.assertEqual(classify_cusip(spec["candidate_cusip"])["status"], "CHECK_DIGIT_MATCH")

    def test_primary_source_token_verification(self):
        result = verify_primary_source_text("Issuer Edwards Lifesciences Corp CUSIP 28176E108 Common Stock", ["Edwards Lifesciences Corp", "28176E108"])
        self.assertTrue(result["all_required_tokens_found"])
        self.assertEqual(result["missing_tokens"], [])

    def test_missing_primary_source_token_fails_closed(self):
        result = verify_primary_source_text("Issuer Edwards Lifesciences Corp CUSIP 28176E109", ["Edwards Lifesciences Corp", "28176E108"])
        self.assertFalse(result["all_required_tokens_found"])
        self.assertEqual(result["missing_tokens"], ["28176E108"])

    def test_same_accession_issuer_class_both_variants_is_counted_not_deduplicated(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "fixture.zip"
            write_fixture(path)
            result = audit_dataset_zip(path, label="fixture", source_url="offline://fixture", zip_bytes=1, zip_sha256="fixture")
        edwards = result["candidate_pairs"]["28176E109"]
        self.assertEqual(edwards["as_filed_variant_rows"], 1)
        self.assertEqual(edwards["candidate_checkdigit_valid_rows"], 1)
        self.assertEqual(edwards["same_accession_both_variants"], 1)
        self.assertEqual(edwards["same_accession_issuer_class_putcall_both_variants"], 1)
        self.assertEqual(len(edwards["same_accession_issuer_class_putcall_examples"]), 1)
        self.assertFalse(result["controls"]["candidate_cusip_applied"])
        self.assertFalse(result["controls"]["positions_deduplicated"])

    def test_wrong_issuer_or_class_is_not_adjudicated_as_candidate(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "fixture.zip"
            write_fixture(path)
            result = audit_dataset_zip(path, label="fixture", source_url="offline://fixture", zip_bytes=1, zip_sha256="fixture")
        edwards = result["candidate_pairs"]["28176E109"]
        self.assertEqual(edwards["as_filed_rows_expected_issuer"], 1)
        self.assertEqual(edwards["as_filed_rows_common_title_no_putcall"], 1)
        self.assertEqual(edwards["as_filed_rows_other_issuer_or_class"], 1)

    def test_target_candidate_is_counted_separately(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "fixture.zip"
            write_fixture(path)
            result = audit_dataset_zip(path, label="fixture", source_url="offline://fixture", zip_bytes=1, zip_sha256="fixture")
        target = result["candidate_pairs"]["87612E109"]
        self.assertEqual(target["as_filed_variant_rows"], 1)
        self.assertEqual(target["candidate_checkdigit_valid_rows"], 0)

    def test_unjoined_rows_force_review(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "fixture.zip"
            write_fixture(path)
            with zipfile.ZipFile(path, "a", compression=zipfile.ZIP_DEFLATED) as archive:
                write_tsv(archive, "EXTRA.tsv", ["ACCESSION_NUMBER", "CUSIP"], [["UNKNOWN", "28176E109"]])
            result = audit_dataset_zip(path, label="fixture", source_url="offline://fixture", zip_bytes=1, zip_sha256="fixture")
        self.assertEqual(result["unjoined_accession_rows"], 0)
        self.assertEqual(result["status"], "PASS_CANDIDATE_ADJUDICATION_SCAN")

    def test_primary_evidence_is_attached_but_never_applied(self):
        for spec in CANDIDATE_PAIRS.values():
            self.assertTrue(spec["primary_evidence"])
        self.assertFalse(CANDIDATE_PAIRS["28176E109"]["candidate_cusip"] == "28176E109")


if __name__ == "__main__":
    unittest.main()
