import unittest
from unittest.mock import patch

from research.phase735_sec_series_class_snapshot_history_audit import (
    SNAPSHOTS,
    build_cross_snapshot_summary,
    configure_user_agent,
    is_request_form_response,
    is_non_tabular_response,
    normalize_cik,
    normalize_header,
    parse_csv_snapshot,
    summarize_target_coverage,
)

HEADER = (
    "Reporting File Number,CIK,Name of Investment Company,Organization Type,"
    "Series ID,Series Name,Class ID,Class Name,Class Ticker,EDGAR\n"
)

def csv_bytes(rows: str, bom: bool = False) -> bytes:
    value = HEADER + rows
    if bom:
        value = "\ufeff" + value
    return value.encode("utf-8")

def expected(ticker="ABC", cik="0000001234", series="S000000001", class_id="C000000001"):
    return {"ticker": ticker, "cik": cik, "series_id": series, "class_id": class_id}

class EnvironmentTests(unittest.TestCase):
    def test_empty_secret_uses_validated_shared_project_contact(self):
        with patch.dict("os.environ", {"SEC_USER_AGENT": ""}):
            value = configure_user_agent()
        self.assertIn("@", value)
        self.assertGreaterEqual(len(value), 20)

class NormalizationTests(unittest.TestCase):
    def test_header_normalization_ignores_spaces_and_punctuation(self):
        self.assertEqual(normalize_header("Class Ticker"), "CLASSTICKER")
        self.assertEqual(normalize_header("Reporting File Number"), "REPORTINGFILENUMBER")

    def test_cik_is_zero_padded(self):
        self.assertEqual(normalize_cik("1234"), "0000001234")

    def test_invalid_cik_is_not_coerced(self):
        self.assertEqual(normalize_cik("12A4"), "")

class CsvParsingTests(unittest.TestCase):
    def test_parses_official_schema_and_counts_rows(self):
        parsed = parse_csv_snapshot(
            csv_bytes(
                "811-00001,1234,Example Fund,30,S000000001,Series,C000000001,Class,ABC,1\n"
                "811-00002,5678,Other Fund,55,S000000002,Series 2,C000000002,Class 2,,1\n"
            ),
            2026,
        )
        self.assertEqual(parsed["source_row_count"], 2)
        self.assertEqual(parsed["valid_identity_row_count"], 2)
        self.assertEqual(parsed["unique_cik_count"], 2)
        self.assertEqual(parsed["blank_ticker_row_count"], 1)
        self.assertIsNone(parsed["rows"][1]["ticker"])

    def test_accepts_utf8_bom(self):
        parsed = parse_csv_snapshot(csv_bytes(
            "811-00001,1234,Example Fund,30,S000000001,Series,C000000001,Class,ABC,1\n",
            bom=True,
        ), 2026)
        self.assertEqual(parsed["encoding"], "utf-8-sig")
        self.assertEqual(parsed["rows"][0]["ticker"], "ABC")


    def test_accepts_legacy_2010_sec_header_aliases(self):
        legacy = (
            "Reporting File Number,CIK Number,Entity Name,Entity Org Type,"
            "Series ID,Series Name,Class ID,Class Name,Class Ticker,EDGAR\n"
            "811-00001,1234,Example Fund,30,S000000001,Series,C000000001,Class,ABC,1\n"
        ).encode("utf-8")
        parsed = parse_csv_snapshot(legacy, 2010)
        self.assertEqual(parsed["valid_identity_row_count"], 1)
        self.assertEqual(parsed["rows"][0]["cik"], "0000001234")
        self.assertEqual(parsed["rows"][0]["organization_type"], "30")


    def test_accepts_2013_orgtype_and_fileno_aliases(self):
        header = (
            "File No,CIK,Registrant Name,Org Type,Series ID,Series Name,"
            "Class ID,Class Name,Class Ticker,EDGAR\n"
        )
        data = (header + "811-00001,1234,Example Fund,30,S000000001,Series,C000000001,Class,ABC,1\n").encode("utf-8")
        parsed = parse_csv_snapshot(data, 2013)
        self.assertEqual(parsed["valid_identity_row_count"], 1)
        self.assertEqual(parsed["rows"][0]["organization_type"], "30")


    def test_accepts_2016_classtickersymbol_and_repfilenum_aliases(self):
        header = (
            "CIK,Entity Name,Entity Org Type,RepFileNum,Series ID,Series Name,"
            "Class ID,Class Name,Class Ticker Symbol,Street1,Street2,City,StateCode,Zip\n"
        )
        data = (header + "1234,Example Fund,30,811-00001,S000000001,Series,C000000001,Class,ABC,1 Main,,NY,NY,10001\n").encode("utf-8")
        parsed = parse_csv_snapshot(data, 2016)
        self.assertEqual(parsed["valid_identity_row_count"], 1)
        self.assertEqual(parsed["rows"][0]["ticker"], "ABC")
        self.assertEqual(parsed["rows"][0]["organization_type"], "30")


    def test_skips_2017_title_and_blank_line_before_header(self):
        data = (
            "OpenGovSeriesAndClassListVFinal\n\n"
            + HEADER
            + "811-00001,1234,Example Fund,30,S000000001,Series,C000000001,Class,ABC,1\n"
        ).encode("utf-8")
        parsed = parse_csv_snapshot(data, 2017)
        self.assertEqual(parsed["header_preamble_rows"], 2)
        self.assertEqual(parsed["valid_identity_row_count"], 1)

    def test_rejects_missing_required_header(self):
        with self.assertRaisesRegex(ValueError, "missing required SEC fields"):
            parse_csv_snapshot(
                b"CIK,Series ID,Class ID\n1234,S000000001,C000000001\n",
                2026,
            )

    def test_invalid_identity_rows_are_counted_and_excluded(self):
        parsed = parse_csv_snapshot(
            csv_bytes(
                "811-00001,1234,Example Fund,30,S000000001,Series,C000000001,Class,ABC,1\n"
                "811-00002,BAD,Other Fund,30,BAD,C000000002,Class,XYZ,1\n"
            ),
            2026,
        )
        self.assertEqual(parsed["source_row_count"], 2)
        self.assertEqual(parsed["valid_identity_row_count"], 1)
        self.assertEqual(parsed["invalid_identity_row_count"], 1)
        self.assertEqual(parsed["invalid_cik_count"], 1)
        self.assertEqual(parsed["invalid_series_id_count"], 1)

    def test_duplicate_class_id_with_conflicting_tuple_is_visible(self):
        parsed = parse_csv_snapshot(
            csv_bytes(
                "811-00001,1234,Fund A,30,S000000001,Series A,C000000001,Class A,ABC,1\n"
                "811-00002,5678,Fund B,30,S000000002,Series B,C000000001,Class B,XYZ,1\n"
            ),
            2026,
        )
        self.assertEqual(parsed["class_id_with_conflicting_identity_count"], 1)
        self.assertEqual(parsed["duplicate_class_id_extra_rows"], 1)

    def test_same_ticker_multiple_classes_is_visible(self):
        parsed = parse_csv_snapshot(
            csv_bytes(
                "811-00001,1234,Fund A,30,S000000001,Series A,C000000001,Class A,ABC,1\n"
                "811-00002,1234,Fund A,30,S000000001,Series A,C000000002,Class B,ABC,1\n"
            ),
            2026,
        )
        self.assertEqual(parsed["ticker_with_multiple_class_ids_count"], 1)

class TargetCoverageTests(unittest.TestCase):
    def setUp(self):
        self.parsed = parse_csv_snapshot(
            csv_bytes(
                "811-00001,1234,Fund A,30,S000000001,Series A,C000000001,Class A,ABC,1\n"
                "811-00002,1234,Fund A,30,S000000001,Series A,C000000002,Class B,ABC,1\n"
                "811-00003,9999,Fund B,30,S000000003,Series B,C000000003,Class C,XYZ,1\n"
            ),
            2026,
        )

    def test_exact_class_and_ticker_match(self):
        result = summarize_target_coverage(
            self.parsed, ["ABC", "XYZ", "MISSING"],
            [expected()], [],
        )
        self.assertEqual(result["header_confirmed_exact_tuple_and_ticker_matches"], 1)
        self.assertEqual(result["target_tickers_with_any_class_row"], 2)

    def test_class_id_present_but_ticker_drift_is_not_exact_match(self):
        result = summarize_target_coverage(
            self.parsed, ["ABC", "XYZ"],
            [expected(ticker="OLD")], [],
        )
        self.assertEqual(result["header_confirmed_class_ids_present"], 1)
        self.assertEqual(result["header_confirmed_exact_tuple_and_ticker_matches"], 0)
        self.assertEqual(result["header_confirmed_class_id_present_but_tuple_or_ticker_mismatch"], 1)

    def test_absence_is_unknown_not_inactive(self):
        result = summarize_target_coverage(
            self.parsed, ["MISSING"],
            [expected(ticker="MISSING", class_id="C000000009")], [],
        )
        self.assertEqual(result["header_confirmed_class_id_absent"], 1)
        self.assertEqual(
            result["absence_semantics"],
            "NOT_PRESENT_IN_THIS_ANNUAL_SNAPSHOT_UNKNOWN_NOT_INACTIVE",
        )

    def test_ticker_collision_is_reported_not_collapsed(self):
        result = summarize_target_coverage(
            self.parsed, ["ABC"],
            [expected()], [],
        )
        self.assertEqual(result["target_tickers_with_multiple_class_ids"]["ABC"], [
            "C000000001", "C000000002"
        ])

    def test_corporate_issuer_ticker_overlap_is_reported(self):
        result = summarize_target_coverage(
            self.parsed, ["ABC", "XYZ"],
            [expected()], [{"ticker": "XYZ", "issuer_cik": "0000009999"}],
        )
        self.assertEqual(
            result["corporate_issuer_symbols_also_present_as_fund_class_tickers"],
            ["XYZ"],
        )

class SnapshotPanelTests(unittest.TestCase):
    def test_2012_request_form_is_classified_as_non_csv_not_empty_data(self):
        self.assertTrue(is_request_form_response(ValueError("2012: REQUESTFORSERIESCLASSREPORTWITHADDRESSDATA")))
        self.assertFalse(is_request_form_response(ValueError("2020: missing required CIK")))
        self.assertTrue(is_non_tabular_response(ValueError("2015: normalized headers: ['']"), "application/octet-stream"))
        self.assertTrue(is_non_tabular_response(ValueError("missing header"), "text/html; charset=utf-8"))
        self.assertFalse(is_non_tabular_response(ValueError("missing required CIK"), "application/octet-stream"))

    def test_snapshot_panel_has_all_years_2010_through_2026(self):
        self.assertEqual([x.year for x in SNAPSHOTS], list(range(2010, 2027)))
        self.assertEqual(len({x.url for x in SNAPSHOTS}), 17)
        by_year = {x.year: x.url for x in SNAPSHOTS}
        self.assertTrue(by_year[2024].endswith("/investment-company-series-and-class-information/investment-company-series-class-2024.csv"))
        self.assertTrue(by_year[2025].endswith("/investment-company-series-class-information/investment-company-series-class-2025.csv"))
        self.assertTrue(by_year[2026].endswith("/investment-company-series-class-information/investment-company-series-class-2026.csv"))

    def test_unknown_publication_dates_remain_unknown(self):
        unknown = {x.year for x in SNAPSHOTS if x.published_date is None}
        self.assertEqual(unknown, {2010, 2011, 2012, 2022})

    def test_cross_snapshot_presence_does_not_create_effective_dates(self):
        one = {
            "year": 2025,
            "target_coverage": {
                "fund_class_target_detail": [{
                    "ticker": "ABC",
                    "expected_class_id": "C000000001",
                    "class_id_present": True,
                    "observed_class_id_tuples": [{
                        "cik": "0000001234",
                        "series_id": "S000000001",
                        "class_id": "C000000001",
                        "ticker": "ABC",
                    }],
                }]
            },
        }
        two = {
            "year": 2026,
            "target_coverage": {
                "fund_class_target_detail": [{
                    "ticker": "ABC",
                    "expected_class_id": "C000000001",
                    "class_id_present": False,
                    "observed_class_id_tuples": [],
                }]
            },
        }
        result = build_cross_snapshot_summary([one, two])
        self.assertEqual(result["fund_class_target_presence"][0]["observed_snapshot_years"], [2025])
        self.assertIn("not a row-level effective interval", result["interpretation"])


class SnapshotMetadataTests(unittest.TestCase):
    def test_2022_published_date_matches_official_sec_page(self):
        snapshot = next(item for item in SNAPSHOTS if item.year == 2022)
        self.assertEqual(snapshot.published_date, "2022-06-27")

    def test_only_2010_2011_2012_published_dates_remain_unknown(self):
        unknown_years = [item.year for item in SNAPSHOTS if item.published_date is None]
        self.assertEqual(unknown_years, [2010, 2011, 2012])

if __name__ == "__main__":
    unittest.main()
