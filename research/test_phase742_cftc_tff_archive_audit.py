import unittest

from research.phase742_cftc_tff_archive_audit import (
    audit_rows,
    compare_overlap,
    locate_key_columns,
    parse_csv_text,
    parse_date,
)

CSV = """Market_and_Exchange_Names,CFTC_Contract_Market_Code,Report_Date_as_YYYY-MM-DD,Open_Interest_All,Dealer_Positions_Long_All,Dealer_Positions_Short_All,Asset_Mgr_Positions_Long_All,Asset_Mgr_Positions_Short_All,Lev_Money_Positions_Long_All,Lev_Money_Positions_Short_All,Other_Rept_Positions_Long_All,Other_Rept_Positions_Short_All,NonRept_Positions_Long_All,NonRept_Positions_Short_All,Pct_of_OI_Dealer_Long_All
E-MINI S&P 500 - CME,001602,2016-01-05,"1,234",500,400,300,200,100,90,80,70,60,50,40.0
E-MINI S&P 500 - CME,001602,2016-01-12,"1,240",510,410,310,210,110,100,90,80,70,60,41.0
"""


class Phase742ArchiveAuditTests(unittest.TestCase):
    def test_header_normalization_and_leading_zero_market_code(self):
        headers, rows = parse_csv_text(CSV)
        self.assertIn("report_date_as_yyyy_mm_dd", headers)
        summary = audit_rows("sample", {"url": "x", "format": "futures_only", "period": "2016"}, headers, rows)
        self.assertEqual(summary["unique_market_codes"], 1)
        self.assertEqual(next(iter(summary["_rows_by_key"]))[1], "001602")

    def test_date_formats(self):
        self.assertEqual(parse_date("2016-01-05T00:00:00.000"), "2016-01-05")
        self.assertEqual(parse_date("01/05/2016"), "2016-01-05")
        self.assertEqual(parse_date("12/27/2016 12:00:00 AM"), "2016-12-27")
        self.assertEqual(parse_date("20160105"), "2016-01-05")
        self.assertEqual(parse_date("bad"), "")

    def test_required_key_columns(self):
        with self.assertRaisesRegex(ValueError, "Missing required"):
            locate_key_columns(["report_date_as_yyyy_mm_dd", "market_and_exchange_names"])

    def test_duplicate_report_date_market_key_is_detected(self):
        headers, rows = parse_csv_text(CSV)
        rows.append(dict(rows[0]))
        summary = audit_rows("sample", {"url": "x", "format": "futures_only", "period": "2016"}, headers, rows)
        self.assertEqual(summary["duplicate_report_date_market_keys"], 1)

    def test_aggregate_and_annual_2016_overlap_compares_only_2016_rows(self):
        headers, rows = parse_csv_text(CSV)
        aggregate_rows = [dict(x) for x in rows]
        aggregate_rows[0]["report_date_as_yyyy_mm_dd"] = "1/5/2016 12:00:00 AM"
        aggregate_rows[1]["report_date_as_yyyy_mm_dd"] = "1/12/2016 12:00:00 AM"
        aggregate_rows[0]["open_interest_all"] = "1,234"
        annual_rows = [dict(x) for x in rows]
        annual_rows[0]["open_interest_all"] = "1234"
        aggregate_rows.append({
            **dict(rows[0]),
            "report_date_as_yyyy_mm_dd": "12/29/2015 12:00:00 AM",
        })
        spec = {"url": "x", "format": "futures_only", "period": "2016"}
        aggregate = audit_rows("aggregate", spec, headers, aggregate_rows)
        annual = audit_rows("annual", spec, headers, annual_rows)
        result = compare_overlap(aggregate, annual)
        self.assertEqual(result["left_key_count"], 2)
        self.assertEqual(result["right_key_count"], 2)
        self.assertTrue(result["exact_overlap_match"])

    def test_derived_percentage_difference_preserves_raw_position_match(self):
        headers, rows = parse_csv_text(CSV)
        left = audit_rows("left", {"url": "x", "format": "futures_only", "period": "2016"}, headers, rows)
        changed = [dict(x) for x in rows]
        changed[0]["pct_of_oi_dealer_long_all"] = "39.9"
        right = audit_rows("right", {"url": "x", "format": "futures_only", "period": "2016"}, headers, changed)
        result = compare_overlap(left, right)
        self.assertTrue(result["exact_raw_position_overlap_match"])
        self.assertEqual(result["raw_position_mismatch_cells"], 0)
        self.assertEqual(result["derived_metric_mismatch_cells"], 1)
        self.assertFalse(result["exact_overlap_match"])

    def test_overlap_duplicate_key_prevents_exact_match(self):
        headers, rows = parse_csv_text(CSV)
        duplicate_rows = rows + [dict(rows[0])]
        spec = {"url": "x", "format": "futures_only", "period": "2016"}
        left = audit_rows("left", spec, headers, duplicate_rows)
        right = audit_rows("right", spec, headers, rows)
        result = compare_overlap(left, right)
        self.assertEqual(result["left_duplicate_2016_keys"], 1)
        self.assertFalse(result["exact_overlap_match"])

    def test_raw_position_value_mismatch_is_detected(self):
        headers, rows = parse_csv_text(CSV)
        left = audit_rows("left", {"url": "x", "format": "futures_only", "period": "2016"}, headers, rows)
        changed = [dict(x) for x in rows]
        changed[0]["open_interest_all"] = "999"
        right = audit_rows("right", {"url": "x", "format": "futures_only", "period": "2016"}, headers, changed)
        result = compare_overlap(left, right)
        self.assertEqual(result["raw_position_mismatch_cells"], 1)
        self.assertFalse(result["exact_raw_position_overlap_match"])


if __name__ == "__main__":
    unittest.main()
