import unittest
from datetime import datetime, timezone

from research.phase756_sec13f_acceptance_clock_pit_audit import (
    apply_availability_clock,
    build_targets,
    distribution,
    next_xnys_session_open_after,
    parse_acceptance_header,
    submission_text_url,
)


def header(accession, form, filing_date, acceptance):
    return f"""ACCESSION NUMBER: {accession}
CONFORMED SUBMISSION TYPE: {form}
FILED AS OF DATE: {filing_date.replace('-', '')}
<ACCEPTANCE-DATETIME>{acceptance}
"""


class Phase756Tests(unittest.TestCase):
    def test_13f_hr_acceptance_header_parses_eastern_and_utc(self):
        accession = "0002164859-26-000008"
        parsed = parse_acceptance_header(
            header(accession, "13F-HR", "2026-11-30", "20261130162019"),
            accession,
            "13F-HR",
            "2026-11-30",
        )
        self.assertEqual(parsed["header_status"], "PASS")
        self.assertEqual(parsed["acceptance_datetime_utc"], "2026-11-30T21:20:19Z")
        self.assertTrue(parsed["acceptance_datetime_et"].startswith("2026-11-30T16:20:19-05:00"))
        self.assertEqual(parsed["acceptance_clock_bucket"], "AFTER_HOURS_CLOCK")

    def test_13f_hr_a_acceptance_header_matches_amendment_form(self):
        accession = "0001132699-26-000008"
        parsed = parse_acceptance_header(
            header(accession, "13F-HR/A", "2026-11-30", "20261130162233"),
            accession,
            "13F-HR/A",
            "2026-11-30",
        )
        self.assertEqual(parsed["header_status"], "PASS")
        self.assertTrue(parsed["form_type_match"])

    def test_form_mismatch_fails_closed(self):
        accession = "0001132699-26-000008"
        parsed = parse_acceptance_header(
            header(accession, "13F-HR", "2026-11-30", "20261130162233"),
            accession,
            "13F-HR/A",
            "2026-11-30",
        )
        self.assertEqual(parsed["header_status"], "HEADER_MISMATCH_OR_INVALID")

    def test_accession_and_filing_date_mismatches_fail_closed(self):
        accession = "0002164859-26-000008"
        wrong_accession = parse_acceptance_header(
            header("0002164859-26-000009", "13F-HR", "2026-11-30", "20261130162019"),
            accession,
            "13F-HR",
            "2026-11-30",
        )
        wrong_date = parse_acceptance_header(
            header(accession, "13F-HR", "2026-11-29", "20261129162019"),
            accession,
            "13F-HR",
            "2026-11-30",
        )
        self.assertEqual(wrong_accession["header_status"], "HEADER_MISMATCH_OR_INVALID")
        self.assertEqual(wrong_date["header_status"], "HEADER_MISMATCH_OR_INVALID")

    def test_missing_acceptance_is_not_a_pass(self):
        accession = "0002164859-26-000008"
        parsed = parse_acceptance_header(
            "ACCESSION NUMBER: 0002164859-26-000008\nCONFORMED SUBMISSION TYPE: 13F-HR\nFILED AS OF DATE: 20261130\n",
            accession,
            "13F-HR",
            "2026-11-30",
        )
        self.assertEqual(parsed["header_status"], "MISSING_OR_INVALID_ACCEPTANCE_DATETIME")

    def test_premarket_acceptance_uses_same_day_open(self):
        result = next_xnys_session_open_after("2026-11-30T13:00:00Z")
        self.assertEqual(result.isoformat(), "2026-11-30T14:30:00+00:00")

    def test_after_hours_acceptance_uses_next_session_open(self):
        result = next_xnys_session_open_after("2026-11-30T21:20:19Z")
        self.assertEqual(result.isoformat(), "2026-12-01T14:30:00+00:00")

    def test_thanksgiving_holiday_uses_next_trading_session(self):
        result = next_xnys_session_open_after("2026-11-26T15:00:00Z")
        self.assertEqual(result.isoformat(), "2026-11-27T14:30:00+00:00")

    def test_friday_after_close_skips_weekend(self):
        result = next_xnys_session_open_after("2026-11-27T22:00:00Z")
        self.assertEqual(result.isoformat(), "2026-11-30T14:30:00+00:00")

    def test_exact_open_timestamp_is_strictly_advanced(self):
        result = next_xnys_session_open_after("2026-11-30T14:30:00Z")
        self.assertEqual(result.isoformat(), "2026-12-01T14:30:00+00:00")

    def test_feed_first_seen_is_used_as_upper_bound(self):
        row = {
            "source_role": "feed_observation",
            "header_status": "PASS",
            "acceptance_datetime_utc": "2026-11-30T21:20:19Z",
            "first_observed_at_utc": "2026-11-30T22:54:21Z",
            "report_period": "2026-06-30",
            "filing_date": "2026-11-30",
        }
        apply_availability_clock([row])
        self.assertTrue(row["first_seen_after_acceptance"])
        self.assertEqual(row["collector_latency_seconds"], 5642.0)
        self.assertEqual(row["availability_upper_bound_utc"], "2026-11-30T22:54:21Z")
        self.assertEqual(
            row["next_xnys_session_open_after_upper_bound_utc"],
            "2026-12-01T14:30:00Z",
        )
        self.assertEqual(row["report_period_to_filing_lag_days"], 153)

    def test_first_seen_before_acceptance_is_quarantined(self):
        row = {
            "source_role": "feed_observation",
            "header_status": "PASS",
            "acceptance_datetime_utc": "2026-11-30T21:20:19Z",
            "first_observed_at_utc": "2026-11-30T21:00:00Z",
            "report_period": "2026-06-30",
            "filing_date": "2026-11-30",
        }
        apply_availability_clock([row])
        self.assertFalse(row["first_seen_after_acceptance"])
        self.assertEqual(row["observation_order_status"], "FIRST_SEEN_PRECEDES_ACCEPTANCE")
        self.assertIsNone(row["next_xnys_session_open_after_upper_bound_utc"])

    def test_phase755_targets_include_15_feed_rows_and_three_chain_documents(self):
        filings = []
        for i in range(15):
            filings.append({
                "accession": f"0000000001-26-{i + 1:06d}",
                "fetch_status": "OK",
                "primary_filer_cik": "0000000001",
                "expected_form": "13F-HR/A" if i in (13, 14) else "13F-HR",
                "filing_date": "2026-11-30",
                "report_period": "2026-09-30",
                "filing_manager_name": "Example Manager",
                "form13f_file_number": "028-12345",
                "feed_updated_utc": "2026-11-30T21:20:19Z",
                "first_observed_at_utc": "2026-11-30T22:54:21Z",
            })
        phase755 = {
            "filings": filings,
            "amendment_parent_audit": [
                {
                    "amendment_accession": filings[13]["accession"],
                    "report_period": "2026-09-30",
                    "matching_original_parents": [{
                        "accession": "0000000001-26-000101",
                        "form": "13F-HR",
                        "filing_date": "2026-11-03",
                        "form13f_file_number": "028-12345",
                    }],
                    "previous_amendment": {
                        "accession": "0000000001-26-000100",
                        "form": "13F-HR/A",
                        "filing_date": "2026-11-04",
                        "form13f_file_number": "028-12345",
                    },
                },
                {
                    "amendment_accession": filings[14]["accession"],
                    "report_period": "2026-03-31",
                    "matching_original_parents": [{
                        "accession": "0000000001-26-000102",
                        "form": "13F-HR",
                        "filing_date": "2026-04-16",
                        "form13f_file_number": "028-12345",
                    }],
                    "previous_amendment": None,
                },
            ],
        }
        targets = build_targets(phase755)
        self.assertEqual(len(targets), 18)
        self.assertEqual(sum(x["source_role"] == "feed_observation" for x in targets), 15)
        self.assertEqual(sum(x["source_role"] == "original_parent" for x in targets), 2)
        self.assertEqual(sum(x["source_role"] == "prior_amendment" for x in targets), 1)

    def test_newedge_accession_prefix_is_not_used_as_archive_cik(self):
        url = submission_text_url("0001861796", "0001580642-26-007949")
        self.assertIn("/1861796/000158064226007949/", url)
        self.assertTrue(url.endswith("/0001580642-26-007949.txt"))

    def test_distribution_is_deterministic(self):
        result = distribution([1, 2, 3, 4, 100])
        self.assertEqual(result["count"], 5)
        self.assertEqual(result["median"], 3)
        self.assertEqual(result["p90"], 100)


if __name__ == "__main__":
    unittest.main()
