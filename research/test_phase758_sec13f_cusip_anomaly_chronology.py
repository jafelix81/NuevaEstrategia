import unittest
from pathlib import Path

from research.phase758_sec13f_cusip_anomaly_chronology import (
    CANDIDATE_ALTERNATES, DELETE_ADD_TRANSITIONS, EXPECTED_PHASE757_CSV_SHA256,
    candidate_review, parse_list_with_line_numbers, parse_pdf_extracted_text, recompute_phase757_membership, read_phase757_inputs, status_for_records,
)

def make_line(cusip, issuer, description="COM", status=""):
    return cusip.ljust(9) + " " + issuer.ljust(30)[:30] + description.ljust(27)[:27] + status.ljust(3)[:3] + " " * 10

class Phase758Tests(unittest.TestCase):
    def test_status_classification(self):
        self.assertEqual(status_for_records([]), "NOT_LISTED_AS_FILED")
        self.assertEqual(status_for_records([{"status": ""}]), "LISTED_CURRENT")
        self.assertEqual(status_for_records([{"status": "*A*"}]), "LISTED_CURRENT")
        self.assertEqual(status_for_records([{"status": "*D*"}]), "DELETED_AS_OF_LIST")
        self.assertEqual(status_for_records([{"status": "*D*"}, {"status": ""}]), "LIST_STATUS_CONFLICT")

    def test_official_list_parser_preserves_line_numbers_and_status(self):
        raw = (
            make_line("040413205", "ARISTA NETWORKS INC", "COM SHS") + "\n"
            + make_line("30231G102", "EXXON MOBIL CORP", "COM", "*D*") + "\n"
            + make_line("30233Q108", "EXXONMOBIL HOLDINGS CORP", "COM SHS", "*A*") + "\n"
        ).encode("utf-8")
        parsed, meta = parse_list_with_line_numbers(raw, quarter="2026Q3", source_url="https://example.invalid/list.txt", min_lines=0)
        self.assertEqual(parsed["040413205"][0]["line_number"], 1)
        self.assertEqual(parsed["30231G102"][0]["status"], "*D*")
        self.assertEqual(parsed["30233Q108"][0]["status"], "*A*")
        self.assertEqual(meta["unique_cusips"], 3)

    def test_pdf_parser_uses_base_security_rows_and_status_transitions(self):
        page = "\n".join([
            "List of Section 13F Securities",
            "This list is current as of September 30, 2025.",
            "Run Date: 10/1/2025",
            "Run Time: 10:03 Year: 2025 Qtr: 3",
            "B38564 10 8 * CMB.TECH NV SHS",
            "B38564 90 8 CMB.TECH NV CALL",
            "C00948 20 5 AGRIFORCE GROWING SYSTEMS LT COM DELETED",
            "C00948 30 4 AGRIFORCE GROWING SYSTEMS LT COM ADDED",
        ])
        records, meta = parse_pdf_extracted_text(
            [page], quarter="2025Q3", source_url="https://example.invalid/13flist2025q3.pdf", min_unique_cusips=0
        )
        self.assertEqual(meta["current_as_of"], "2025-09-30")
        self.assertEqual(meta["run_date"], "2025-10-01")
        self.assertEqual(meta["run_time"], "10:03")
        self.assertEqual(meta["unique_cusips"], 3)
        self.assertEqual(meta["option_rows_excluded"], 1)
        self.assertEqual(status_for_records(records["C00948205"]), "DELETED_AS_OF_LIST")
        self.assertEqual(status_for_records(records["C00948304"]), "LISTED_CURRENT")
        self.assertNotIn("B38564908", records)

    def test_corrected_membership_overrides_stale_quarter_status(self):
        row = {
            "official_list_quarter": "2025Q3",
            "cusip_as_filed": "123456789",
            "official_list_status": "NOT_LISTED_AS_FILED",
        }
        corrected = recompute_phase757_membership(
            [row], {"2025Q3": {"123456789": [{"status": ""}]}}
        )
        self.assertEqual(corrected[0]["corrected_official_list_status"], "LISTED_CURRENT")
        self.assertTrue(corrected[0]["membership_status_changed"])

    def test_candidate_alternates_are_only_hypotheses(self):
        q3 = {"040413205": [{
            "cusip": "040413205", "issuer": "ARISTA NETWORKS INC",
            "description": "COM SHS", "status": "", "line_number": 1,
            "raw_line": "040413205*ARISTA NETWORKS INC",
        }]}
        result = candidate_review("040413106", q3)
        self.assertTrue(result["candidate_verified"])
        self.assertEqual(result["review_disposition"], "ISSUER_LABEL_CANDIDATE_ONLY")
        self.assertEqual(result["candidate_cusip"], "040413205")

    def test_delete_add_pair_is_not_equivalence(self):
        q3 = {
            "30231G102": [{"cusip": "30231G102", "issuer": "EXXON MOBIL CORP", "description": "COM", "status": "*D*", "line_number": 1, "raw_line": "30231G102*EXXON MOBIL CORP"}],
            "30233Q108": [{"cusip": "30233Q108", "issuer": "EXXONMOBIL HOLDINGS CORP", "description": "COM SHS", "status": "*A*", "line_number": 2, "raw_line": "30233Q108*EXXONMOBIL HOLDINGS CORP"}],
        }
        result = candidate_review("30231G102", q3)
        self.assertTrue(result["candidate_verified"])
        self.assertEqual(result["review_disposition"], "DELETE_ADD_PAIR_NOT_EQUIVALENCE")

    def test_frozen_phase757_input_hash_and_denominator(self):
        _, anomalies, digest, _ = read_phase757_inputs(
            Path("research/phase757_sec13f_infotable_identity_rows_2026-11-30.csv"),
            Path("research/phase757_sec13f_infotable_availability_coverage_2026-11-30.json"),
        )
        self.assertEqual(digest, EXPECTED_PHASE757_CSV_SHA256)
        self.assertEqual(len(anomalies), 16)
        self.assertEqual(len({x["cusip_as_filed"] for x in anomalies}), 16)
        self.assertEqual(len(CANDIDATE_ALTERNATES), 6)
        self.assertEqual(len(DELETE_ADD_TRANSITIONS), 2)

if __name__ == "__main__":
    unittest.main()
