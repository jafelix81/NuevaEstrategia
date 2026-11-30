import unittest

from research.phase737_sec_scupdat_public_history_audit import (
    PROSPECTUS_FORMS,
    RELEVANT_FORMS,
    TARGETS,
    deduplicate_rows,
    normalize_form,
    parse_submissions_payload,
    rows_from_columnar,
    summarize_cik,
    validate_history_file,
)


class ColumnarHistoryTests(unittest.TestCase):
    def test_parses_recent_columnar_history_and_files(self):
        payload = {
            "cik": "1100663",
            "filings": {
                "recent": {
                    "form": ["SCUPDAT", "485APOS"],
                    "filingDate": ["2011-01-03", "2011-02-01"],
                    "accessionNumber": ["0001100663-11-000001", "0001100663-11-000002"],
                    "acceptanceDateTime": ["20110103120000", "20110201120000"],
                },
                "files": [{"name": "CIK0001100663-submissions-001.json", "filingFrom": "2008-01-01", "filingTo": "2010-12-31"}],
            },
        }
        rows, files = parse_submissions_payload(payload)
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["form"], "SCUPDAT")
        self.assertEqual(files[0]["name"], "CIK0001100663-submissions-001.json")

    def test_parses_historical_file_columnar_object(self):
        historical = {
            "filings": {
                "form": ["N-1A"],
                "filingDate": ["2010-06-01"],
                "accessionNumber": ["0001100663-10-000001"],
            }
        }
        rows, files = parse_submissions_payload(historical)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["form"], "N-1A")
        self.assertEqual(files, [])

    def test_parses_historical_file_with_top_level_parallel_arrays(self):
        historical = {
            "cik": "0001100663",
            "form": ["N-1A", "SCUPDAT"],
            "filingDate": ["2010-06-01", "2011-01-03"],
            "accessionNumber": ["0001100663-10-000001", "0001100663-11-000001"],
        }
        rows, files = parse_submissions_payload(historical)
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[1]["form"], "SCUPDAT")
        self.assertEqual(files, [])

    def test_rejects_inconsistent_column_lengths(self):
        with self.assertRaisesRegex(ValueError, "inconsistent lengths"):
            rows_from_columnar({
                "form": ["SCUPDAT", "497"],
                "filingDate": ["2011-01-03"],
                "accessionNumber": ["0001", "0002"],
            })

    def test_requires_form_date_and_accession_columns(self):
        with self.assertRaisesRegex(ValueError, "missing required columns"):
            rows_from_columnar({"form": ["497"], "filingDate": ["2011-01-03"]})


class DeduplicationTests(unittest.TestCase):
    def test_duplicate_accessions_merge_nonempty_fields(self):
        rows = [
            {"form": "SCUPDAT", "filingDate": "2011-01-03", "accessionNumber": "A", "acceptanceDateTime": ""},
            {"form": "SCUPDAT", "filingDate": "2011-01-03", "accessionNumber": "A", "acceptanceDateTime": "20110103120000"},
        ]
        result = deduplicate_rows(rows)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["acceptanceDateTime"], "20110103120000")

    def test_historical_file_cik_and_filing_count_are_verified(self):
        validate_history_file(
            {"cik": "1100663"}, "0001100663", [{"form": "SCUPDAT"}, {"form": "497"}], 2
        )
        with self.assertRaisesRegex(ValueError, "CIK mismatch"):
            validate_history_file({"cik": "1579982"}, "0001100663", [], 0)
        with self.assertRaisesRegex(ValueError, "filingCount mismatch"):
            validate_history_file({"cik": "1100663"}, "0001100663", [], 1)

    def test_form_normalization(self):
        self.assertEqual(normalize_form(" scupdat "), "SCUPDAT")
        self.assertEqual(normalize_form(None), "")


class ScupdatDispositionTests(unittest.TestCase):
    def test_public_scupdat_is_positive_discoverability(self):
        result = summarize_cik(
            "0001100663",
            [{
                "form": "SCUPDAT",
                "filingDate": "2011-01-03",
                "acceptanceDateTime": "20110103120000",
                "accessionNumber": "0001100663-11-000001",
                "primaryDocument": "",
            }],
            history_file_count=0,
            history_files_fetched=0,
            history_errors=[],
            history_truncated=False,
            source_files=[],
        )
        self.assertEqual(result["scupdat_count"], 1)
        self.assertEqual(result["scupdat_with_acceptance_datetime_count"], 1)
        self.assertEqual(result["scupdat_public_visibility_result"], "PRESENT_IN_PUBLIC_SUBMISSIONS_API")
        self.assertFalse(result["scupdat_records"][0]["primary_document_present"])

    def test_no_scupdat_with_complete_history_is_bounded_no_go(self):
        result = summarize_cik(
            "0001579982",
            [{"form": "485APOS", "filingDate": "2015-01-01", "accessionNumber": "A"}],
            history_file_count=2,
            history_files_fetched=2,
            history_errors=[],
            history_truncated=False,
            source_files=[],
        )
        self.assertEqual(result["scupdat_count"], 0)
        self.assertEqual(result["scupdat_public_visibility_result"], "NOT_FOUND_IN_COMPLETE_AVAILABLE_PUBLIC_SUBMISSIONS_HISTORY")
        self.assertEqual(result["prospectus_and_registration_form_counts"]["485APOS"], 1)

    def test_no_scupdat_with_incomplete_history_is_inconclusive(self):
        result = summarize_cik(
            "0001064641",
            [],
            history_file_count=2,
            history_files_fetched=1,
            history_errors=[{"file": "old.json", "error": "RuntimeError"}],
            history_truncated=False,
            source_files=[],
        )
        self.assertEqual(result["scupdat_public_visibility_result"], "INCONCLUSIVE_HISTORY_INCOMPLETE")

    def test_summary_does_not_persist_filer_name_or_address(self):
        result = summarize_cik(
            "0001174610",
            [{"form": "497", "filingDate": "2023-01-01", "accessionNumber": "A", "name": "Private Name", "address": "Private Address"}],
            history_file_count=0,
            history_files_fetched=0,
            history_errors=[],
            history_truncated=False,
            source_files=[],
        )
        rendered = str(result)
        self.assertNotIn("Private Name", rendered)
        self.assertNotIn("Private Address", rendered)


class ScopeTests(unittest.TestCase):
    def test_four_ciks_and_target_class_ids_are_fixed(self):
        self.assertEqual(set(TARGETS), {"0001100663", "0001579982", "0001064641", "0001174610"})
        self.assertEqual(len(TARGETS["0001579982"]["class_ids"]), 4)
        self.assertIn("SCUPDAT", RELEVANT_FORMS)


if __name__ == "__main__":
    unittest.main()
