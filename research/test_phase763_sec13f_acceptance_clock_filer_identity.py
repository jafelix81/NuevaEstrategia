import unittest
from datetime import datetime, timezone

from research.phase763_sec13f_acceptance_clock_filer_identity import (
    acceptance_date_matches_filing_date_utc,
    acceptance_filing_date_relation,
    compute_knowledge_interval,
    extract_path_cik,
    normalize_accession,
    normalize_cik,
    recent_records,
    research_observation_gate,
    resolve_filer_match,
    verify_first_seen_provenance,
)


class Phase763AcceptanceClockFilerIdentityTests(unittest.TestCase):
    def test_accession_and_cik_normalization(self):
        self.assertEqual(normalize_accession("0001062993-26-006287"), "000106299326006287")
        self.assertEqual(normalize_cik("1318055"), "0001318055")

    def test_archive_path_cik_is_separate_from_accession_prefix(self):
        url = "https://www.sec.gov/Archives/edgar/data/1318055/000106299326006287/0001062993-26-006287-index.htm"
        self.assertEqual(extract_path_cik(url), "0001318055")
        self.assertNotEqual(extract_path_cik(url), "0001062993")

    def test_acceptance_filing_date_uses_sec_utc_date_not_et_date(self):
        acceptance = datetime(2026, 11, 25, 2, 1, 7, tzinfo=timezone.utc)
        self.assertEqual(acceptance.date().isoformat(), "2026-11-25")
        self.assertTrue(acceptance_date_matches_filing_date_utc(acceptance, "2026-11-25"))
        self.assertFalse(acceptance_date_matches_filing_date_utc(acceptance, "2026-11-24"))

    def test_after_hours_acceptance_keeps_filing_date_relation_separate(self):
        from zoneinfo import ZoneInfo
        utc = ZoneInfo("UTC")
        et = ZoneInfo("America/New_York")
        accepted_after_midnight_utc = datetime(2026, 11, 25, 2, 1, 7, tzinfo=utc)
        self.assertEqual(
            acceptance_filing_date_relation(accepted_after_midnight_utc, accepted_after_midnight_utc.astimezone(et), "2026-11-25"),
            "UTC_MATCH_ET_PREVIOUS_DATE",
        )
        accepted_1810_et = datetime(2026, 11, 24, 23, 10, 27, tzinfo=utc)
        self.assertEqual(
            acceptance_filing_date_relation(accepted_1810_et, accepted_1810_et.astimezone(et), "2026-11-25"),
            "NEITHER_DATE_MATCHES_REVIEW",
        )

    def test_recent_submissions_index_preserves_acceptance_clock(self):
        payload = {
            "filings": {
                "recent": {
                    "accessionNumber": ["0001062993-26-006287"],
                    "form": ["13F-HR"],
                    "filingDate": ["2026-11-25"],
                    "reportDate": ["2026-09-30"],
                    "acceptanceDateTime": ["2026-11-25T20:00:00.000Z"],
                    "primaryDocument": ["primary_doc.xml"],
                }
            }
        }
        row = recent_records(payload)["000106299326006287"]
        self.assertEqual(row["form"], "13F-HR")
        self.assertEqual(row["acceptanceDateTime"], "2026-11-25T20:00:00.000Z")
        self.assertEqual(row["reportDate"], "2026-09-30")

    def test_path_cik_match_can_resolve_accession_prefix_mismatch(self):
        acc = "0001062993-26-006287"
        sources = {
            "0001318055": {
                "company_name": "Example Adviser LLC",
                "source_url": "https://data.sec.gov/submissions/CIK0001318055.json",
                "sha256": "abc", "response_bytes": 100,
                "records": {"000106299326006287": {"form": "13F-HR"}},
            },
            "0001062993": {"company_name": "Other Entity", "records": {}},
        }
        result = resolve_filer_match(acc, "0001318055", "0001062993", sources)
        self.assertEqual(result["verified_cik"], "0001318055")
        self.assertEqual(result["identity_status"], "VERIFIED_PATH_CIK_PREFIX_DIFFERS")
        self.assertTrue(result["path_cik_match"])
        self.assertFalse(result["accession_prefix_match"])

    def test_accession_prefix_match_can_expose_path_mismatch(self):
        acc = "0001062993-26-006287"
        sources = {
            "0001318055": {"company_name": "Path Entity", "records": {}},
            "0001062993": {
                "company_name": "Filer Entity",
                "source_url": "https://data.sec.gov/submissions/CIK0001062993.json",
                "sha256": "def", "response_bytes": 100,
                "records": {"000106299326006287": {"form": "13F-HR"}},
            },
        }
        result = resolve_filer_match(acc, "0001318055", "0001062993", sources)
        self.assertEqual(result["verified_cik"], "0001062993")
        self.assertEqual(result["identity_status"], "VERIFIED_ACCESSION_PREFIX_CIK_PATH_DIFFERS")
        self.assertFalse(result["path_cik_match"])
        self.assertTrue(result["accession_prefix_match"])

    def test_multiple_or_missing_matches_fail_closed(self):
        acc = "0001062993-26-006287"
        multiple = {
            "0001318055": {"company_name": "A", "records": {"000106299326006287": {}}},
            "0001062993": {"company_name": "B", "records": {"000106299326006287": {}}},
        }
        missing = {"0001318055": {"company_name": "A", "records": {}}}
        self.assertEqual(resolve_filer_match(acc, "0001318055", "0001062993", multiple)["identity_status"], "MULTIPLE_CIK_MATCHES")
        self.assertEqual(resolve_filer_match(acc, "0001318055", "0001062993", missing)["identity_status"], "NO_CIK_MATCH")

    def test_initial_baseline_uses_acceptance_as_lower_bound(self):
        acceptance = datetime(2026, 11, 25, 20, 0, tzinfo=timezone.utc)
        first_seen = datetime(2026, 11, 26, 14, 29, tzinfo=timezone.utc)
        result = compute_knowledge_interval(acceptance, None, first_seen)
        self.assertEqual(result["status"], "BOUNDED_ACCEPTANCE_INITIAL_FIRST_SEEN")
        self.assertEqual(result["width_seconds"], int((first_seen - acceptance).total_seconds()))

    def test_prior_poll_lower_bound_takes_precedence_when_later(self):
        acceptance = datetime(2026, 11, 25, 20, 0, tzinfo=timezone.utc)
        prior_poll = datetime(2026, 11, 27, 5, 22, tzinfo=timezone.utc)
        first_seen = datetime(2026, 11, 27, 15, 36, tzinfo=timezone.utc)
        result = compute_knowledge_interval(acceptance, prior_poll, first_seen)
        self.assertEqual(result["status"], "BOUNDED_PRIOR_POLL_ACCEPTANCE_FIRST_SEEN")
        self.assertEqual(result["lower"], "2026-11-27T05:22:00Z")

    def test_lower_after_upper_is_quarantined(self):
        acceptance = datetime(2026, 11, 27, 16, 0, tzinfo=timezone.utc)
        first_seen = datetime(2026, 11, 27, 15, 36, tzinfo=timezone.utc)
        result = compute_knowledge_interval(acceptance, None, first_seen)
        self.assertEqual(result["status"], "INVALID_LOWER_AFTER_UPPER")
        self.assertIsNone(result["width_seconds"])

    def test_first_seen_provenance_requires_matching_hash_and_receipt(self):
        event = {
            "accession": "0001062993-26-006287",
            "first_seen_poll_run_id": "123",
            "feed_name": "13F-HR",
            "feed_page_raw_sha256": "abc",
            "feed_page_received_at_utc": "2026-11-26T14:29:24Z",
            "first_seen_at_utc": "2026-11-26T14:29:24Z",
        }
        observations = [{
            "accession": "0001062993-26-006287",
            "poll_run_id": "123",
            "feed_name": "13F-HR",
            "canonical_event_emitted": "True",
            "page_raw_sha256": "abc",
            "page_received_at_utc": "2026-11-26T14:29:24Z",
        }]
        self.assertTrue(verify_first_seen_provenance(event, observations)["verified"])
        observations[0]["page_raw_sha256"] = "different"
        self.assertFalse(verify_first_seen_provenance(event, observations)["verified"])

    def test_clock_and_manager_alone_do_not_open_research_gate(self):
        self.assertFalse(research_observation_gate(True, True, False, False, False))
        self.assertTrue(research_observation_gate(True, True, True, True, True))


if __name__ == "__main__":
    unittest.main()
