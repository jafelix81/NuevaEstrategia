import unittest

from research.phase712_sec13f_asof_filing_date_official_list_audit import (
    asof_membership,
    latest_list_for_filing_date,
    parse_official_list,
    report_period_list_version,
)


class Phase712AsOfFilingDateTests(unittest.TestCase):
    def test_june_filings_use_q1_list_conservatively(self):
        self.assertEqual(latest_list_for_filing_date("2026-06-01"), "2026Q1")
        self.assertEqual(latest_list_for_filing_date("2026-06-29"), "2026Q1")
        # Q2 PDF is dated June 30 with an intraday run time. Date-only bulk
        # filing data cannot establish which event happened first on that day.
        self.assertEqual(latest_list_for_filing_date("2026-06-30"), "2026Q1")

    def test_july_and_august_filings_use_q2_list(self):
        self.assertEqual(latest_list_for_filing_date("2026-07-01"), "2026Q2")
        self.assertEqual(latest_list_for_filing_date("2026-08-31"), "2026Q2")

    def test_outside_coverage_fails_closed(self):
        with self.assertRaisesRegex(ValueError, "outside_official_list_coverage"):
            latest_list_for_filing_date("2026-03-31")
        with self.assertRaisesRegex(ValueError, "outside_official_list_coverage"):
            latest_list_for_filing_date("2026-10-01")

    def test_old_report_period_does_not_select_old_list_for_late_amendment(self):
        self.assertIsNone(report_period_list_version("2019-06-30"))
        version, status = asof_membership(
            "46132E107",
            "2026-08-18",
            {"2026Q1": set(), "2026Q2": {"46132E107"}},
        )
        self.assertEqual(version, "2026Q2")
        self.assertEqual(status, "LISTED_AS_FILED")

    def test_report_period_version_is_separate_diagnostic(self):
        self.assertEqual(report_period_list_version("2025-12-31"), "2025Q4")
        self.assertEqual(report_period_list_version("2026-03-31"), "2026Q1")
        self.assertEqual(report_period_list_version("2026-06-30"), "2026Q2")

    def test_membership_is_exact_and_does_not_repair_cusip(self):
        version, status = asof_membership(
            "46132E107",
            "2026-07-27",
            {"2026Q1": set(), "2026Q2": {"46132E108"}},
        )
        self.assertEqual(version, "2026Q2")
        self.assertEqual(status, "NOT_LISTED_AS_FILED")

    def test_missing_list_version_fails_closed(self):
        with self.assertRaisesRegex(ValueError, "missing_official_list_version"):
            asof_membership("46132E107", "2026-07-01", {"2026Q1": set()})

    def test_official_list_parser_preserves_nine_character_identifiers(self):
        ids = parse_official_list(
            "46132E108 ISSUER ONE\n74251V102 ISSUER TWO\n",
            min_lines=2,
        )
        self.assertEqual(ids, {"46132E108", "74251V102"})


if __name__ == "__main__":
    unittest.main()
