import unittest

from research.phase710b_sec13f_cross_filer_eligibility_census import (
    audit_reportability,
    MIN_OFFICIAL_LIST_LINES_BY_QUARTER,
    parse_official_list,
    report_quarter_label,
)


def target(cik, period, cusip, issuer, rows=1):
    return {
        "filer_cik": cik,
        "report_period": period,
        "report_quarter": report_quarter_label(period),
        "cusip_as_filed": cusip,
        "issuer_as_filed": issuer,
        "title_of_class_as_filed": "COMMON STOCK",
        "put_call_as_filed": "<BLANK>",
        "row_count": rows,
        "accessions": ["0000000000-26-000001"],
        "filing_dates": ["2026-08-01"],
    }


class Phase710CrossFilerEligibilityTests(unittest.TestCase):
    def test_report_period_maps_to_its_own_quarter(self):
        self.assertEqual(report_quarter_label("2025-12-31"), "2025Q4")
        self.assertEqual(report_quarter_label("2026-03-31"), "2026Q1")
        self.assertEqual(report_quarter_label("2026-06-30"), "2026Q2")
        self.assertEqual(report_quarter_label("2026-09-30"), "2026Q3")

    def test_report_quarter_parser_rejects_invalid_date(self):
        with self.assertRaises(ValueError):
            report_quarter_label("2026-06")

    def test_q4_2025_text_list_has_its_own_completeness_guard(self):
        self.assertEqual(MIN_OFFICIAL_LIST_LINES_BY_QUARTER["2025Q4"], 10000)
        self.assertEqual(MIN_OFFICIAL_LIST_LINES_BY_QUARTER["2026Q1"], 20000)
        self.assertEqual(MIN_OFFICIAL_LIST_LINES_BY_QUARTER["2026Q2"], 20000)

    def test_official_list_parser_handles_trailing_markers(self):
        parsed = parse_official_list(
            "B38564108*CMB TECH SHS E\nG0250X149*AMCOR PLC COM E\n",
            min_lines=2,
        )
        self.assertEqual(parsed, {"B38564108", "G0250X149"})

    def test_reportability_uses_matching_quarter_not_any_other_quarter(self):
        rows = [
            target("0000000001", "2026-03-31", "000182663", "ISSUER A", 2),
            target("0000000002", "2026-06-30", "000201836", "ISSUER B", 3),
        ]
        result = audit_reportability(rows, {
            "2026Q1": {"000182663"},
            "2026Q2": set(),
        })
        q1 = result["by_report_quarter"]["2026Q1"]
        q2 = result["by_report_quarter"]["2026Q2"]
        self.assertEqual(q1["listed_ids"], 1)
        self.assertEqual(q1["rows_with_listed_ids"], 2)
        self.assertEqual(q2["not_listed_ids"], 1)
        self.assertEqual(q2["rows_with_not_listed_ids"], 3)
        self.assertEqual(result["targets"][0]["official_list_membership"], "LISTED_AS_FILED")
        self.assertEqual(result["targets"][1]["official_list_membership"], "NOT_LISTED_AS_FILED")

    def test_same_identifier_across_filers_preserves_clusters_but_deduplicates_id_count(self):
        rows = [
            target("0000000001", "2026-06-30", "000201836", "ISSUER B", 2),
            target("0000000002", "2026-06-30", "000201836", "ISSUER B", 3),
        ]
        result = audit_reportability(rows, {"2026Q1": set(), "2026Q2": set()})
        q2 = result["by_report_quarter"]["2026Q2"]
        self.assertEqual(q2["clusters"], 2)
        self.assertEqual(q2["distinct_filers"], 2)
        self.assertEqual(q2["distinct_as_filed_ids"], 1)
        self.assertEqual(q2["rows"], 5)

    def test_2025q4_reportability_uses_2025q4_list(self):
        rows = [target("0000000003", "2025-12-31", "000182663", "ISSUER C", 4)]
        result = audit_reportability(rows, {
            "2025Q4": {"000182663"},
            "2026Q1": set(),
            "2026Q2": set(),
        })
        q4 = result["by_report_quarter"]["2025Q4"]
        self.assertEqual(q4["listed_ids"], 1)
        self.assertEqual(q4["rows_with_listed_ids"], 4)
        self.assertEqual(result["targets"][0]["official_list_membership"], "LISTED_AS_FILED")

    def test_no_cross_quarter_fallback_when_list_is_missing(self):
        with self.assertRaisesRegex(ValueError, "missing_official_list_for_report_quarter"):
            audit_reportability(
                [target("0000000001", "2026-09-30", "000201836", "ISSUER B")],
                {"2026Q1": set(), "2026Q2": set()},
            )

    def test_source_ids_are_not_mutated_by_membership_audit(self):
        rows = [target("0000000001", "2026-06-30", "000201836", "ISSUER B")]
        before = rows[0]["cusip_as_filed"]
        audit_reportability(rows, {"2026Q1": set(), "2026Q2": set()})
        self.assertEqual(rows[0]["cusip_as_filed"], before)


if __name__ == "__main__":
    unittest.main()
