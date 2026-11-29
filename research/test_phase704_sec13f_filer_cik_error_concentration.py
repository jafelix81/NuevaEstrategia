import unittest

from research.phase704_sec13f_filer_cik_error_concentration import (
    accession_submitter_prefix,
    audit_records,
    normalize_cik,
)


class Phase704FilerCikConcentrationTests(unittest.TestCase):
    def setUp(self):
        self.filings = {
            "0001140361-26-032721": {
                "filer_cik": "0001086619",
                "filer_cik_as_filed": "1086619",
                "form": "13F-HR",
                "filing_date": "2026-08-13",
                "report_period": "2026-06-30",
                "submitter_prefix": "0001140361",
            },
            "0001140361-26-032435": {
                "filer_cik": "0001698484",
                "filer_cik_as_filed": "1698484",
                "form": "13F-HR",
                "filing_date": "2026-08-12",
                "report_period": "2026-06-30",
                "submitter_prefix": "0001140361",
            },
            "0001767902-26-000006": {
                "filer_cik": "0001767902",
                "filer_cik_as_filed": "1767902",
                "form": "13F-HR",
                "filing_date": "2026-08-14",
                "report_period": "2026-06-30",
                "submitter_prefix": "0001767902",
            },
            "0001234567-26-000001": {
                "filer_cik": None,
                "filer_cik_as_filed": "",
                "form": "13F-HR",
                "filing_date": "2026-08-14",
                "report_period": "2026-06-30",
                "submitter_prefix": "0001234567",
            },
        }

    def test_cik_normalization_and_submitter_prefix_are_separate(self):
        self.assertEqual(normalize_cik("1086619"), "0001086619")
        self.assertEqual(accession_submitter_prefix("0001140361-26-032721"), "0001140361")
        self.assertNotEqual(accession_submitter_prefix("0001140361-26-032721"), "0001086619")

    def test_actual_filer_cik_not_accession_prefix_drives_concentration(self):
        rows = [
            {"accession": "0001140361-26-032721", "cusip": "75513E105", "issuer": "RTX CORPORATION", "title": "COM", "put_call": ""},
            {"accession": "0001140361-26-032721", "cusip": "74762E106", "issuer": "QUANTA SVCS INC", "title": "COM", "put_call": ""},
            {"accession": "0001140361-26-032435", "cusip": "75513E105", "issuer": "RTX CORPORATION", "title": "COM", "put_call": ""},
            {"accession": "0001767902-26-000006", "cusip": "75513E105", "issuer": "RTX CORPORATION", "title": "COM", "put_call": ""},
            {"accession": "0001234567-26-000001", "cusip": "75513E105", "issuer": "RTX CORPORATION", "title": "COM", "put_call": ""},
            {"accession": "9999999999-26-000001", "cusip": "75513E105", "issuer": "RTX CORPORATION", "title": "COM", "put_call": ""},
        ]
        result = audit_records(rows, self.filings)
        self.assertEqual(result["status"], "REVIEW_FILER_CIK_ATTRIBUTION")
        self.assertEqual(result["counts"]["non_option_like_mismatch_rows"], 5)
        self.assertEqual(result["counts"]["missing_filer_cik_rows"], 1)
        self.assertEqual(result["counts"]["unjoined_accession_rows"], 1)
        self.assertEqual(result["filer_count"], 3)
        top = result["top_filers_by_mismatch_rows"]
        self.assertEqual(top[0]["filer_cik"], "0001086619")
        self.assertEqual(top[0]["mismatch_rows"], 2)
        self.assertEqual(top[0]["accession_breakdown"][0]["accession"], "0001140361-26-032721")
        self.assertEqual(top[0]["accession_breakdown"][0]["mismatch_rows"], 2)
        self.assertEqual(result["filer_concentration"]["clusters_spanning_multiple_filers"], 1)
        self.assertEqual(result["filer_concentration"]["rows_in_clusters_spanning_multiple_filers"], 3)
        self.assertEqual(result["accession_prefix_vs_filer_cik"]["rows_where_prefix_differs_from_filer_cik"], 3)
        self.assertEqual(result["accession_prefix_vs_filer_cik"]["rows_where_prefix_equals_filer_cik"], 1)

    def test_option_and_9x_rows_are_not_in_non_option_cohort(self):
        rows = [
            {"accession": "0001140361-26-032721", "cusip": "75513E105", "issuer": "RTX CORPORATION", "title": "CALL", "put_call": "PUT"},
            {"accession": "0001140361-26-032721", "cusip": "12345690X", "issuer": "UNKNOWN", "title": "COM", "put_call": ""},
        ]
        result = audit_records(rows, self.filings)
        self.assertEqual(result["counts"]["non_option_like_mismatch_rows"], 0)
        self.assertEqual(result["filer_count"], 0)

    def test_cluster_records_distinct_filer_ciks(self):
        rows = [
            {"accession": "0001140361-26-032721", "cusip": "75513E105", "issuer": "RTX CORPORATION", "title": "COM", "put_call": ""},
            {"accession": "0001140361-26-032435", "cusip": "75513E105", "issuer": "RTX CORPORATION", "title": "COM", "put_call": ""},
            {"accession": "0001767902-26-000006", "cusip": "75513E105", "issuer": "RTX CORPORATION", "title": "COM", "put_call": ""},
        ]
        result = audit_records(rows, self.filings)
        cluster = result["top_clusters_by_filer_diversity"][0]
        self.assertEqual(cluster["distinct_filer_ciks"], 3)
        self.assertEqual(cluster["distinct_accessions"], 3)
        self.assertEqual(cluster["filer_ciks"], ["0001086619", "0001698484", "0001767902"])

    def test_hhi_and_effective_filer_count(self):
        rows = [
            {"accession": "0001140361-26-032721", "cusip": "75513E105", "issuer": "RTX CORPORATION", "title": "COM", "put_call": ""},
            {"accession": "0001140361-26-032721", "cusip": "74762E106", "issuer": "QUANTA SVCS INC", "title": "COM", "put_call": ""},
            {"accession": "0001140361-26-032435", "cusip": "75513E105", "issuer": "RTX CORPORATION", "title": "COM", "put_call": ""},
            {"accession": "0001140361-26-032435", "cusip": "74762E106", "issuer": "QUANTA SVCS INC", "title": "COM", "put_call": ""},
        ]
        result = audit_records(rows, self.filings)
        self.assertAlmostEqual(result["filer_concentration"]["hhi"], 0.5)
        self.assertAlmostEqual(result["filer_concentration"]["effective_number_of_filers"], 2.0)

    def test_source_identity_and_strategy_controls_are_fail_closed(self):
        result = audit_records([], self.filings)
        self.assertFalse(result["controls"]["accession_prefix_used_as_filer_identity"])
        self.assertFalse(result["controls"]["candidate_cusips_applied"])
        self.assertFalse(result["controls"]["trading_signal_eligible"])
        self.assertTrue(result["controls"]["f80_baseline_frozen"])


if __name__ == "__main__":
    unittest.main()
