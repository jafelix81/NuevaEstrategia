import unittest

from research.phase711_sec13f_older_quarter_official_pdf_adjudication import (
    adjudicate,
    parse_cusip_lines,
    quarter_label,
)


class Phase711OlderQuarterPdfTests(unittest.TestCase):
    def test_quarter_label(self):
        self.assertEqual(quarter_label("2019-06-30"), "2019Q2")
        self.assertEqual(quarter_label("2021-09-30"), "2021Q3")
        self.assertEqual(quarter_label("2024-12-31"), "2024Q4")
        self.assertEqual(quarter_label("2025-09-30"), "2025Q3")

    def test_pdf_line_parser_rejoins_six_two_one_cusip_segments(self):
        ids, rows = parse_cusip_lines([
            "B38564 10 8 * CMB.TECH NV SHS",
            "30292L 10 7 FRP HLDGS INC COM",
            "CUSIP NO ISSUER NAME ISSUER DESCRIPTION",
        ])
        self.assertEqual(ids, {"B38564108", "30292L107"})
        self.assertEqual(rows, 2)

    def test_pdf_line_parser_accepts_multiple_rows_in_a_wrapped_line(self):
        ids, rows = parse_cusip_lines([
            "B38564 10 8 * CMB.TECH NV SHS   30292L 10 7 FRP HLDGS INC COM"
        ])
        self.assertEqual(ids, {"B38564108", "30292L107"})
        self.assertEqual(rows, 2)

    def test_adjudication_is_quarter_specific(self):
        targets = [
            {"report_quarter":"2019Q2","cusip_as_filed":"30292L107","row_count":2,"filer_cik":"1"},
            {"report_quarter":"2021Q3","cusip_as_filed":"30303M102","row_count":1,"filer_cik":"2"},
        ]
        result = adjudicate(targets, {
            "2019Q2":{"30292L107"},
            "2021Q3":set(),
            "2024Q4":set(),
            "2025Q3":set(),
        })
        self.assertEqual(result["by_report_quarter"]["2019Q2"]["listed_ids"], 1)
        self.assertEqual(result["by_report_quarter"]["2021Q3"]["not_listed_ids"], 1)
        self.assertEqual(result["targets"][0]["official_list_membership"], "LISTED_AS_FILED")
        self.assertEqual(result["targets"][1]["official_list_membership"], "NOT_LISTED_AS_FILED")

    def test_missing_quarter_pdf_list_fails_closed(self):
        targets = [{"report_quarter":"2025Q3","cusip_as_filed":"123456789","row_count":1,"filer_cik":"1"}]
        with self.assertRaisesRegex(ValueError, "missing_pdf_list_for_quarter"):
            adjudicate(targets, {"2019Q2":set()})

    def test_empty_pdf_parse_is_not_accepted(self):
        ids, rows = parse_cusip_lines(["CUSIP NO ISSUER NAME", "Run Date: 10/1/2025"])
        self.assertEqual(ids, set())
        self.assertEqual(rows, 0)


if __name__ == "__main__":
    unittest.main()
