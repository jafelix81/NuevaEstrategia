from __future__ import annotations
import hashlib
import json
import unittest

from research import phase757_sec13f_infotable_availability_coverage as p


def official_line(cusip="037833100", issuer="APPLE INC", description="COM", option="*", status=""):
    return f"{cusip:<9}{option:1}{issuer:<30}{description:<27}{status:<3}{'':<9}E"


def info_xml(cusip="037833100", issuer="Apple Inc.", title="COM", value="100", shares="10"):
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<informationTable xmlns="http://www.sec.gov/edgar/thirteenffiler">
  <infoTable>
    <nameOfIssuer>{issuer}</nameOfIssuer>
    <titleOfClass>{title}</titleOfClass>
    <cusip>{cusip}</cusip>
    <value>{value}</value>
    <shrsOrPrnAmt><sshPrnamt>{shares}</sshPrnamt><sshPrnamtType>SH</sshPrnamtType></shrsOrPrnAmt>
    <investmentDiscretion>SOLE</investmentDiscretion>
    <votingAuthority><Sole>10</Sole><Shared>0</Shared><None>0</None></votingAuthority>
  </infoTable>
</informationTable>""".encode()


class Phase757Tests(unittest.TestCase):
    def test_report_period_maps_to_its_quarter_specific_list(self):
        self.assertEqual(p.quarter_for_report_period("2024-12-31"), "2024Q4")
        self.assertEqual(p.quarter_for_report_period("2025-09-30"), "2025Q3")
        self.assertEqual(p.quarter_for_report_period("2026-03-31"), "2026Q1")
        self.assertEqual(p.quarter_for_report_period("2026-09-30"), "2026Q3")
        self.assertEqual(p.quarter_end_for_quarter("2026Q2"), "2026-06-30")
        self.assertIn("2025q3-txt.txt", p.OFFICIAL_LIST_URLS["2025Q3"])
        self.assertIn("2026q2-txt.txt", p.OFFICIAL_LIST_URLS["2026Q2"])
        with self.assertRaisesRegex(ValueError, "calendar_quarter_end"):
            p.quarter_for_report_period("2026-08-31")

    def test_official_list_fixed_width_parser(self):
        raw = (official_line() + "\n" + official_line("037833100", "APPLE OLD LABEL", "COM", "", "*D*") + "\n" + official_line("594918104", "MICROSOFT CORP", "COM", "", "*A*")).encode()
        records, meta = p.parse_official_list(raw, min_lines=3)
        self.assertEqual(set(records), {"037833100", "594918104"})
        self.assertEqual(records["037833100"][0]["issuer"], "APPLE INC")
        self.assertEqual(records["037833100"][0]["option_indicator"], "*")
        self.assertEqual(records["037833100"][1]["status"], "*D*")
        self.assertEqual(records["594918104"][0]["status"], "*A*")
        self.assertEqual(meta["lines"], 3)
        self.assertEqual(meta["duplicate_cusip_lines"], 1)
        self.assertEqual(meta["mixed_deleted_and_active_cusips"], 1)

    def test_official_list_rejects_truncated_input(self):
        with self.assertRaisesRegex(ValueError, "appears_incomplete"):
            p.parse_official_list(official_line().encode(), min_lines=20_000)

    def test_sec_index_json_items(self):
        raw = json.dumps({"directory": {"item": [{"name": "primary_doc.xml", "size": "20"}, {"name": "infotable.xml", "size": "100"}]}}).encode()
        items = p.parse_index_json(raw)
        self.assertEqual([x["name"] for x in items], ["primary_doc.xml", "infotable.xml"])

    def test_extract_information_table_rows(self):
        raw = info_xml()
        rows = p.extract_information_table_rows(raw)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["cusip"], "037833100")
        self.assertEqual(rows[0]["issuer"], "Apple Inc.")
        self.assertEqual(rows[0]["_share_amount"], "10")
        self.assertEqual(rows[0]["_value"], "100")

    def test_extract_ignores_non_row_infitable_nodes(self):
        raw = b"<informationTable><infoTable><nameOfIssuer>Only</nameOfIssuer></infoTable></informationTable>"
        self.assertEqual(p.extract_information_table_rows(raw), [])

    def test_exact_official_list_membership_and_check_digit(self):
        official = {"037833100": {"issuer": "APPLE INC", "description": "COM"}}
        filing = {
            "accession": "0002164859-26-000008", "report_period": "2026-06-30",
            "filing_date": "2026-11-30", "availability_upper_bound_utc": "2026-11-30T22:54:21Z",
            "next_xnys_session_open_after_upper_bound_utc": "2026-12-01T14:30:00Z",
        }
        row = p.build_row_audit(filing, {"cusip": "037833100", "issuer": "Apple Inc.", "title": "COM", "figi": "BBG000B9XRY4"}, 1, "infotable.xml", "a"*64, official)
        self.assertEqual(row["official_list_status"], "LISTED_CURRENT")
        self.assertEqual(row["cusip_check_digit_status"], "CHECK_DIGIT_MATCH")
        self.assertTrue(row["issuer_exact_match"])
        self.assertTrue(row["figi_present"])

    def test_deleted_official_list_cusip_is_not_current(self):
        official = {"037833100": [{"issuer": "APPLE INC", "description": "COM", "status": "*D*"}]}
        row = p.build_row_audit({"accession": "x"}, {"cusip": "037833100", "issuer": "Apple Inc.", "title": "COM"}, 1, "x.xml", "d"*64, official)
        self.assertEqual(row["official_list_status"], "DELETED_AS_OF_LIST")
        self.assertFalse(row["issuer_exact_match"])

    def test_mixed_active_and_deleted_cusip_status_is_conflict(self):
        official = {"037833100": [
            {"issuer": "APPLE INC", "description": "COM", "status": ""},
            {"issuer": "APPLE OLD", "description": "COM", "status": "*D*"},
        ]}
        row = p.build_row_audit({"accession": "x"}, {"cusip": "037833100", "issuer": "Apple Inc.", "title": "COM"}, 1, "x.xml", "e"*64, official)
        self.assertEqual(row["official_list_status"], "LIST_STATUS_CONFLICT")
        self.assertTrue(row["issuer_exact_match"])

    def test_nonlisted_cusip_is_not_repaired(self):
        official = {"037833100": {"issuer": "APPLE INC", "description": "COM"}}
        filing = {"accession": "0002164859-26-000008"}
        row = p.build_row_audit(filing, {"cusip": "594918104", "issuer": "Microsoft", "title": "COM"}, 2, "infotable.xml", "b"*64, official)
        self.assertEqual(row["official_list_status"], "NOT_LISTED_AS_FILED")
        self.assertEqual(row["cusip_as_filed"], "594918104")

    def test_invalid_cusip_is_quarantined(self):
        row = p.build_row_audit({"accession": "x"}, {"cusip": "BAD"}, 1, "x.xml", "c"*64, {})
        self.assertEqual(row["official_list_status"], "INVALID_CUSIP")
        self.assertEqual(row["cusip_check_digit_status"], "INVALID_LENGTH_OR_CHARACTERS")

    def test_phase755_phase756_hash_and_clock_gate(self):
        forms = ["13F-HR"] * 13 + ["13F-HR/A"] * 2
        periods = ["2024-12-31", "2025-03-31", "2025-06-30", "2025-09-30", "2025-12-31", "2026-03-31", "2026-06-30", "2026-09-30"]
        filings = [{"accession": f"0000000001-26-{i:06d}", "expected_form": form, "fetch_status": "OK", "report_period": periods[(i-1) % len(periods)]} for i, form in enumerate(forms, 1)]
        raw = json.dumps({"filings": filings}).encode()
        clocks = [{"source_role": "feed_observation", "accession": f["accession"], "form": f["expected_form"], "header_status": "PASS", "first_seen_after_acceptance": True, "next_xnys_session_open_after_upper_bound_utc": "2026-12-01T14:30:00Z"} for f in filings]
        phase756 = {"source": {"phase755_json_sha256": hashlib.sha256(raw).hexdigest()}, "records": clocks}
        validated = p.validate_frozen_inputs(json.loads(raw), phase756, raw)
        self.assertEqual(len(validated), 15)
        self.assertEqual(len({x["official_list_quarter"] for x in validated}), 8)
        clocks[0]["header_status"] = "FAIL"
        with self.assertRaisesRegex(ValueError, "pit_clock_not_passed"):
            p.validate_frozen_inputs(json.loads(raw), phase756, raw)

    def test_audit_one_filing_finds_unique_information_table_xml(self):
        accession = "0002164859-26-000008"
        cik = "0002164859"
        base = f"{p.SEC_ARCHIVES}/{int(cik)}/{accession.replace('-', '')}"
        index_url = f"{base}/index.json"
        index = json.dumps({"directory": {"item": [
            {"name": "primary_doc.xml", "size": "100"},
            {"name": "infotable.xml", "size": "200"},
        ]}}).encode()
        primary = b"<edgarSubmission><headerData><submissionType>13F-HR</submissionType></headerData></edgarSubmission>"
        table = info_xml()
        responses = {index_url: index, f"{base}/primary_doc.xml": primary, f"{base}/infotable.xml": table}
        def fake_fetch(url):
            return responses[url]
        filing = {
            "accession": accession, "primary_filer_cik": cik, "feed_path_cik": cik,
            "expected_form": "13F-HR", "report_period": "2026-06-30",
            "filing_date": "2026-11-30", "filing_manager_name": "White Sand Wealth Management LLC",
            "official_list_quarter": "2026Q2",
            "availability_upper_bound_utc": "2026-11-30T22:54:21Z",
            "next_xnys_session_open_after_upper_bound_utc": "2026-12-01T14:30:00Z",
        }
        summary, rows = p.audit_one_filing(filing, {"037833100": {"issuer": "APPLE INC", "description": "COM"}}, fetch_bytes=fake_fetch)
        self.assertEqual(summary["status"], "PASS_INFORMATION_TABLE_FOUND")
        self.assertEqual(summary["information_table_rows"], 1)
        self.assertEqual(summary["xml_filename"], "infotable.xml")
        self.assertEqual(rows[0]["official_list_status"], "LISTED_CURRENT")
        self.assertEqual(rows[0]["official_list_quarter"], "2026Q2")

    def test_export_fields_exclude_position_sizes_and_values(self):
        fields = set(p.ROW_FIELDS)
        self.assertNotIn("value", fields)
        self.assertNotIn("shares", fields)
        self.assertNotIn("_value", fields)
        self.assertNotIn("_share_amount", fields)
        self.assertNotIn("voting_authority", fields)


if __name__ == "__main__":
    unittest.main()
