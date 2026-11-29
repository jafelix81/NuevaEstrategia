import csv
import tempfile
import unittest
import zipfile
from pathlib import Path

from research.phase698_sec_13f_actual_dataset_revalidation import audit_dataset_zip


TABLES = {
    "SUBMISSION.tsv": (
        ["ACCESSION_NUMBER","CIK","SUBMISSIONTYPE","FILING_DATE","PERIODOFREPORT"],
        [
            ["A","0000000001","13F-HR","2018-05-15","2018-03-31"],
            ["N","0000000002","13F-NT","2018-05-15","2018-03-31"],
        ],
    ),
    "COVERPAGE.tsv": (
        ["ACCESSION_NUMBER","FORM13FFILENUMBER","REPORTTYPE"],
        [
            ["A","028-00001","13F HOLDINGS REPORT"],
            ["N","028-00002","13F NOTICE"],
        ],
    ),
    "OTHERMANAGER.tsv": (
        ["ACCESSION_NUMBER","OTHERMANAGER_SK","CIK","FORM13FFILENUMBER","NAME"],
        [
            ["A","1","0000000001","028-00001","Manager A"],
            ["N","1","0000000002","028-00002","Manager N"],
        ],
    ),
    "OTHERMANAGER2.tsv": (
        ["ACCESSION_NUMBER","SEQUENCENUMBER","CIK","FORM13FFILENUMBER","NAME"],
        [["A","1","0000000001","028-00001","Manager A"]],
    ),
    "SUMMARYPAGE.tsv": (
        ["ACCESSION_NUMBER","OTHERINCLUDEDMANAGERSCOUNT"],
        [["A","1"],["N","0"]],
    ),
    "INFOTABLE.tsv": (
        ["ACCESSION_NUMBER","INFOTABLE_SK","OTHERMANAGER"],
        [["A","1","1"]],
    ),
}


def write_fixture(path: Path, *, summary_count: str = "1", manager_ref: str = "1", cover_accession: str = "A") -> None:
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name, (header, rows) in TABLES.items():
            if name == "SUMMARYPAGE.tsv":
                rows = [["A", summary_count], ["N", "0"]]
            if name == "COVERPAGE.tsv":
                rows = [[cover_accession, "028-00001", "13F HOLDINGS REPORT"], ["N","028-00002","13F NOTICE"]]
            if name == "INFOTABLE.tsv":
                rows = [["A", "1", manager_ref]]
            content = []
            from io import StringIO
            buffer = StringIO()
            writer = csv.writer(buffer, delimiter="\t", lineterminator="\n")
            writer.writerow(header)
            writer.writerows(rows)
            archive.writestr(name, buffer.getvalue())


class Phase698Tests(unittest.TestCase):
    def audit_fixture(self, *, summary_count: str = "1", manager_ref: str = "1", cover_accession: str = "A"):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "fixture.zip"
            write_fixture(path, summary_count=summary_count, manager_ref=manager_ref, cover_accession=cover_accession)
            return audit_dataset_zip(
                path,
                label="fixture",
                source_url="offline://fixture",
                zip_bytes=path.stat().st_size,
                zip_sha256="fixture-sha256",
            )

    def test_official_five_column_othermanager2_schema_passes(self):
        result = self.audit_fixture()
        self.assertEqual(result["status"], "PASS_STRUCTURE_WITH_DATA_EXCEPTIONS")
        self.assertEqual(result["schema"]["othermanager2_header"], TABLES["OTHERMANAGER2.tsv"][0])
        self.assertTrue(result["schema"]["othermanager2_required_five_column_contract_present"])

    def test_submission_coverpage_and_summarypage_reconcile(self):
        result = self.audit_fixture()
        self.assertEqual(result["filer_join"]["common_accessions"], 2)
        self.assertEqual(result["filer_join"]["submission_missing_coverpage"], 0)
        self.assertEqual(result["filer_join"]["coverpage_without_submission"], 0)
        self.assertEqual(result["summarypage_reconciliation"]["mismatches"], 0)

    def test_notice_filing_is_not_treated_as_zero_holdings_or_infotable(self):
        result = self.audit_fixture()
        self.assertEqual(result["filer_join"]["notice_accessions"], 1)
        self.assertEqual(result["othermanager_roster"]["notice_accessions_without_roster"], 0)
        self.assertEqual(result["infotable_join_controls"].get("notice_rows"), 0)

    def test_summarypage_mismatch_forces_review(self):
        result = self.audit_fixture(summary_count="2")
        self.assertEqual(result["status"], "REVIEW_STRUCTURE")
        self.assertEqual(result["summarypage_reconciliation"]["mismatches"], 1)

    def test_unmatched_numeric_group_reference_is_preserved_as_exception(self):
        result = self.audit_fixture(manager_ref="9")
        self.assertEqual(result["status"], "PASS_STRUCTURE_WITH_DATA_EXCEPTIONS")
        self.assertEqual(result["infotable_group_reference_audit"]["unmatched_sequence_tokens"], 1)
        self.assertEqual(result["controls"]["trading_signal_eligible"], False)


    def test_equal_cardinality_but_different_accession_sets_force_review(self):
        result = self.audit_fixture(cover_accession="B")
        self.assertEqual(result["filer_join"]["submission_unique_accessions"], 2)
        self.assertEqual(result["filer_join"]["coverpage_unique_accessions"], 2)
        self.assertEqual(result["filer_join"]["submission_missing_coverpage"], 1)
        self.assertEqual(result["filer_join"]["coverpage_without_submission"], 1)
        self.assertEqual(result["status"], "REVIEW_STRUCTURE")

if __name__ == "__main__":
    unittest.main()
