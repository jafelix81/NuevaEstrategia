from __future__ import annotations

import csv
import tempfile
import unittest
from pathlib import Path

from research.phase727_form144_acceptance_reconciliation import build_summary


def event(accession: str = "A", *, acceptance: str = "", first_seen: str = "2026-11-19T22:00:00Z") -> dict[str, str]:
    return {
        "accession": accession,
        "submission_acceptance_utc": acceptance,
        "feed_updated_utc": "2026-11-19T20:00:00Z",
        "first_seen_interval_upper_bound_utc": first_seen,
        "first_seen_interval_status": "BOUNDED_BY_SUCCESSIVE_SUCCESSFUL_POLLS",
    }


def reconciliation(
    accession: str = "A",
    *,
    acceptance: str = "2026-11-19T20:00:00Z",
    first_seen: str = "2026-11-19T22:00:00Z",
    feed_updated: str = "2026-11-19T20:00:00Z",
    public: str = "False",
    signal: str = "False",
) -> dict[str, str]:
    return {
        "accession": accession,
        "acceptance_utc": acceptance,
        "acceptance_source": "SEC_filing_detail_index",
        "feed_updated_utc": feed_updated,
        "first_seen_at_utc": first_seen,
        "first_seen_upper_minus_acceptance_seconds": "7200.0",
        "public_availability_certified": public,
        "signal_eligible": signal,
    }


def write_csv(path: Path, rows: list[dict[str, str]]) -> None:
    fields = list(rows[0])
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


class Phase727AcceptanceReconciliationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.events_path = self.root / "events.csv"
        self.reconciliation_path = self.root / "acceptance_reconciliation.csv"

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def build(self, events: list[dict[str, str]], reconciliations: list[dict[str, str]]):
        write_csv(self.events_path, events)
        write_csv(self.reconciliation_path, reconciliations)
        return build_summary(self.events_path, self.reconciliation_path)

    def test_missing_event_acceptance_is_recovered_without_public_or_signal_promotion(self) -> None:
        summary = self.build([event()], [reconciliation()])
        counts = summary["counts"]
        self.assertEqual(counts["event_acceptance_missing_before_join"], 1)
        self.assertEqual(counts["event_acceptance_recovered_from_reconciliation"], 1)
        self.assertEqual(counts["event_acceptance_unresolved_after_join"], 0)
        self.assertEqual(counts["public_availability_certified_accessions"], 0)
        self.assertEqual(counts["signal_eligible_accessions"], 0)
        self.assertTrue(summary["controls"]["no_public_availability_certified_accessions"])
        self.assertTrue(summary["controls"]["no_signal_eligible_accessions"])
        self.assertTrue(summary["controls"]["f80_top20_partial50_baseline_c20_frozen"])
        self.assertEqual(summary["disposition"], "PASS_DERIVED_ACCEPTANCE_CLOCK_RECONCILIATION_ONLY_NO_PUBLIC_AVAILABILITY_OR_SIGNAL")

    def test_prepopulated_event_acceptance_must_match_reconciliation(self) -> None:
        summary = self.build(
            [event(acceptance="2026-11-19T20:00:00Z")],
            [reconciliation()],
        )
        self.assertEqual(summary["counts"]["event_acceptance_prepopulated_and_matching"], 1)
        self.assertEqual(summary["counts"]["event_acceptance_missing_before_join"], 0)

    def test_conflicting_acceptance_values_fail_closed(self) -> None:
        with self.assertRaisesRegex(ValueError, "acceptance_reconciliation_integrity_failure"):
            self.build(
                [event(acceptance="2026-11-19T20:01:00Z")],
                [reconciliation()],
            )

    def test_feed_updated_mismatch_fails_closed(self) -> None:
        with self.assertRaisesRegex(ValueError, "acceptance_reconciliation_integrity_failure"):
            self.build(
                [event()],
                [reconciliation(feed_updated="2026-11-19T20:01:00Z")],
            )

    def test_first_seen_upper_bound_mismatch_fails_closed(self) -> None:
        with self.assertRaisesRegex(ValueError, "acceptance_reconciliation_integrity_failure"):
            self.build(
                [event()],
                [reconciliation(first_seen="2026-11-19T23:00:00Z")],
            )

    def test_acceptance_after_first_seen_upper_bound_fails_closed(self) -> None:
        bad = reconciliation(first_seen="2026-11-19T19:00:00Z")
        bad["first_seen_upper_minus_acceptance_seconds"] = "-3600.0"
        with self.assertRaisesRegex(ValueError, "acceptance_reconciliation_integrity_failure"):
            self.build(
                [event(first_seen="2026-11-19T19:00:00Z")],
                [bad],
            )

    def test_timezone_naive_acceptance_fails_closed(self) -> None:
        with self.assertRaisesRegex(ValueError, "timezone_naive_acceptance_utc"):
            self.build(
                [event()],
                [reconciliation(acceptance="2026-11-19T20:00:00")],
            )

    def test_unreconciled_new_event_is_reported_not_imputed(self) -> None:
        summary = self.build([event(), event("B", acceptance="")], [reconciliation()])
        self.assertEqual(summary["counts"]["event_accessions_without_reconciliation"], 1)
        self.assertEqual(summary["counts"]["event_acceptance_unresolved_after_join"], 1)
        self.assertEqual(summary["disposition"], "PASS_WITH_UNRESOLVED_NEW_EVENTS_OR_NON_SIGNAL_FLAGS")

    def test_duplicate_event_accession_fails_closed(self) -> None:
        with self.assertRaisesRegex(ValueError, "duplicate_event_accession"):
            self.build([event(), event()], [reconciliation()])

    def test_duplicate_reconciliation_accession_fails_closed(self) -> None:
        with self.assertRaisesRegex(ValueError, "duplicate_acceptance_reconciliation_accession"):
            self.build([event()], [reconciliation(), reconciliation()])

    def test_public_availability_or_signal_flag_is_not_silently_admitted(self) -> None:
        summary = self.build([event()], [reconciliation(public="True", signal="True")])
        self.assertFalse(summary["controls"]["no_public_availability_certified_accessions"])
        self.assertFalse(summary["controls"]["no_signal_eligible_accessions"])
        self.assertEqual(summary["disposition"], "PASS_WITH_UNRESOLVED_NEW_EVENTS_OR_NON_SIGNAL_FLAGS")

    def test_summary_contains_hashes_but_no_accession_level_identifiers(self) -> None:
        accession = "000000000000001"
        summary = self.build([event(accession)], [reconciliation(accession)])
        self.assertEqual(len(summary["source_files"]["events"]["sha256"]), 64)
        self.assertEqual(len(summary["source_files"]["acceptance_reconciliation"]["sha256"]), 64)
        self.assertNotIn(accession, str(summary))


if __name__ == "__main__":
    unittest.main()
