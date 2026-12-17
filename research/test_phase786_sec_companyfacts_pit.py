import tempfile
import unittest

from research.phase786_sec_companyfacts_pit import (
    accession_acceptance_index,
    extract_point_in_time_facts,
    parse_utc,
    write_immutable_snapshot,
)


class Phase786CompanyFactsTests(unittest.TestCase):
    def setUp(self):
        self.submissions = {"filings": {"recent": {
            "accessionNumber": ["0000320193-25-000001", "0000320193-25-000002"],
            "acceptanceDateTime": ["2025-10-31T20:30:00.000Z", "2025-11-03T15:00:00.000Z"],
            "form": ["10-K", "10-K/A"],
            "filingDate": ["2025-10-31", "2025-11-03"],
        }}}
        self.companyfacts = {"cik": 320193, "facts": {"us-gaap": {
            "Revenue": {"units": {"USD": [
                {"val": 100, "start": "2024-09-29", "end": "2025-09-27", "accn": "0000320193-25-000001", "form": "10-K", "filed": "2025-10-31", "fy": 2025, "fp": "FY"},
                {"val": 110, "start": "2024-09-29", "end": "2025-09-27", "accn": "0000320193-25-000002", "form": "10-K/A", "filed": "2025-11-03", "fy": 2025, "fp": "FY"},
            ]}}
        }}}

    def test_acceptance_index_uses_exact_timezone_aware_accession_clock(self):
        idx = accession_acceptance_index(self.submissions)
        self.assertEqual(idx["0000320193-25-000001"]["accepted_at"].isoformat(), "2025-10-31T20:30:00+00:00")

    def test_period_end_is_not_availability_and_amendment_is_separate_vintage(self):
        early = extract_point_in_time_facts(self.companyfacts, self.submissions, "2025-11-01T00:00:00Z")
        late = extract_point_in_time_facts(self.companyfacts, self.submissions, "2025-11-04T00:00:00Z")
        self.assertEqual([x["value"] for x in early["eligible"]], [100])
        self.assertEqual([x["value"] for x in late["eligible"]], [100, 110])
        self.assertEqual(len({x["accession"] for x in late["eligible"]}), 2)

    def test_missing_acceptance_clock_is_quarantined_not_backdated(self):
        bad = {"cik": 320193, "facts": {"us-gaap": {"Revenue": {"units": {"USD": [
            {"val": 5, "accn": "0000320193-25-000999", "form": "10-K", "filed": "2025-10-31"}
        ]}}}}
        result = extract_point_in_time_facts(bad, self.submissions, "2025-12-01T00:00:00Z")
        self.assertEqual(result["eligible_count"], 0)
        self.assertEqual(result["quarantined"][0]["reason"], "ACCESSION_ACCEPTANCE_NOT_FOUND")

    def test_form_or_filing_date_mismatch_is_quarantined(self):
        facts = {"cik": 320193, "facts": {"us-gaap": {"Revenue": {"units": {"USD": [
            {"val": 5, "accn": "0000320193-25-000001", "form": "10-Q", "filed": "2025-10-31"}
        ]}}}}
        result = extract_point_in_time_facts(facts, self.submissions, "2025-12-01T00:00:00Z")
        self.assertEqual(result["quarantined"][0]["reason"], "FORM_MISMATCH")

    def test_naive_acceptance_clock_is_rejected(self):
        broken = {"filings": {"recent": {**self.submissions["filings"]["recent"],
            "acceptanceDateTime": ["2025-10-31T20:30:00", "2025-11-03T15:00:00Z"]}}}
        with self.assertRaisesRegex(ValueError, "explicit_timezone_required"):
            accession_acceptance_index(broken)

    def test_conflicting_duplicate_accession_is_rejected(self):
        broken = {"filings": {"recent": {key: list(value) + [value[0]] for key, value in self.submissions["filings"]["recent"].items()}}}
        broken["filings"]["recent"]["acceptanceDateTime"][-1] = "2025-11-01T00:00:00Z"
        with self.assertRaisesRegex(ValueError, "conflicting_submission_accession"):
            accession_acceptance_index(broken)

    def test_immutable_snapshot_preserves_bytes_and_refuses_overwrite(self):
        raw = b'{"facts":{"us-gaap":{}}}'
        with tempfile.TemporaryDirectory() as tmp:
            result = write_immutable_snapshot(tmp, "companyfacts_CIK0000320193", raw, {"ETag": '"abc"'}, "2025-12-01T00:00:00Z")
            with open(result["raw_path"], "rb") as handle:
                self.assertEqual(handle.read(), raw)
            with self.assertRaises(FileExistsError):
                write_immutable_snapshot(tmp, "companyfacts_CIK0000320193", raw, {"ETag": '"abc"'}, "2025-12-01T00:00:00Z")

    def test_naive_asof_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "explicit_timezone_required"):
            parse_utc("2025-12-01T00:00:00", "asof")


if __name__ == "__main__":
    unittest.main()
