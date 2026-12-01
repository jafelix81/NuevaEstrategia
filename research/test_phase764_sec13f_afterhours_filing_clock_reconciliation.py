"""Offline regression tests for Phase 764 SEC 13F filing-date clocks."""
from __future__ import annotations

import hashlib
import json
import unittest
from pathlib import Path

from research.phase764_sec13f_afterhours_filing_clock_reconciliation import (
    build_audit,
    classify_event,
    is_same_day_after_hours_exception,
    parse_utc,
)

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "research" / "phase763_sec13f_acceptance_clock_filer_identity_2026-12-01.json"


def sample_event(form, acceptance_utc, acceptance_et, filing_date):
    return {
        "form": form,
        "acceptance_datetime_utc": acceptance_utc,
        "acceptance_datetime_et": acceptance_et,
        "filing_date": filing_date,
    }


class Phase764Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = json.loads(SOURCE.read_text(encoding="utf-8"))
        cls.audit = build_audit(cls.source)

    def test_phase763_input_git_blob_is_pinned(self):
        raw = SOURCE.read_bytes()
        digest = hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\x00" + raw).hexdigest()
        self.assertEqual(digest, self.audit["source"]["git_blob_sha"])

    def test_13f_forms_are_not_same_day_after_hours_exceptions(self):
        self.assertFalse(is_same_day_after_hours_exception("13F-HR"))
        self.assertFalse(is_same_day_after_hours_exception("13F-HR/A"))
        self.assertFalse(is_same_day_after_hours_exception("13F-NT"))
        self.assertTrue(is_same_day_after_hours_exception("4/A"))
        self.assertTrue(is_same_day_after_hours_exception("SCHEDULE 13D/A"))

    def test_same_day_pre_cutoff_is_valid(self):
        event = sample_event(
            "13F-HR",
            "2026-11-25T16:18:47Z",
            "2026-11-25T11:18:47-05:00",
            "2026-11-25",
        )
        self.assertEqual(classify_event(event), "SAME_DAY_BEFORE_17_30_ET")

    def test_prior_evening_13f_hr_a_is_next_business_day_filing(self):
        event = sample_event(
            "13F-HR/A",
            "2026-11-25T02:01:07Z",
            "2026-11-24T21:01:07-05:00",
            "2026-11-25",
        )
        self.assertEqual(
            classify_event(event), "NEXT_BUSINESS_DAY_AFTER_17_30_ET"
        )

    def test_prior_evening_13f_nt_is_next_business_day_filing(self):
        event = sample_event(
            "13F-NT",
            "2026-11-25T02:18:25Z",
            "2026-11-24T21:18:25-05:00",
            "2026-11-25",
        )
        self.assertEqual(
            classify_event(event), "NEXT_BUSINESS_DAY_AFTER_17_30_ET"
        )

    def test_same_day_after_cutoff_is_not_silently_accepted(self):
        event = sample_event(
            "13F-HR/A",
            "2026-11-25T23:10:27Z",
            "2026-11-25T18:10:27-05:00",
            "2026-11-25",
        )
        self.assertEqual(classify_event(event), "SAME_DAY_AFTER_17_30_REVIEW")

    def test_three_observed_relations_are_resolved(self):
        self.assertEqual(self.audit["status"], "PASS_63_OF_63_CLOCKS_RECONCILED")
        summary = self.audit["summary"]
        self.assertEqual(summary["event_count"], 63)
        self.assertEqual(summary["same_day_before_cutoff_count"], 60)
        self.assertEqual(summary["next_business_day_after_cutoff_count"], 3)
        self.assertEqual(summary["unresolved_relation_count"], 0)
        self.assertEqual(summary["relation_review_flags_remaining"], 0)

    def test_three_lower_bounds_move_to_0600_et_next_day(self):
        records = self.audit["after_hours_records"]
        self.assertEqual(len(records), 3)
        for row in records:
            self.assertEqual(
                row["legal_dissemination_floor_utc"], "2026-11-25T11:00:00Z"
            )
            self.assertEqual(
                row["revised_knowledge_lower_bound_utc"],
                "2026-11-25T11:00:00Z",
            )
            self.assertLess(
                row["revised_interval_width_seconds"],
                row["old_interval_width_seconds"],
            )

    def test_notice_remains_non_holdings_observation(self):
        notice = next(
            row for row in self.audit["after_hours_records"]
            if row["form"] == "13F-NT"
        )
        self.assertTrue(notice["notice_only"])
        self.assertEqual(
            self.audit["summary"]["research_observation_eligible_count"], 0
        )

    def test_aggregate_interval_statistics_are_recomputed_and_unchanged(self):
        summary = self.audit["summary"]
        self.assertEqual(
            summary["old_interval_width_stats_seconds"],
            summary["revised_interval_width_stats_seconds"],
        )
        self.assertEqual(
            summary["revised_interval_width_stats_seconds"],
            {
                "n": 63,
                "min_seconds": 1527,
                "median_seconds": 24142,
                "p90_nearest_rank_seconds": 159022,
                "max_seconds": 173721,
            },
        )

    def test_public_availability_and_signal_gates_remain_closed(self):
        summary = self.audit["summary"]
        self.assertEqual(summary["public_availability_certified_count"], 0)
        self.assertEqual(summary["research_observation_eligible_count"], 0)
        self.assertEqual(summary["signal_eligible_count"], 0)

    def test_utc_parser_requires_timezone(self):
        self.assertEqual(
            parse_utc("2026-11-25T11:00:00Z").isoformat(),
            "2026-11-25T11:00:00+00:00",
        )
        with self.assertRaises(ValueError):
            parse_utc("2026-11-25T11:00:00")


if __name__ == "__main__":
    unittest.main()
