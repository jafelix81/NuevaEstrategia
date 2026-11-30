import copy
import json
import unittest
from pathlib import Path

from research.phase753_form4_primary_source_owner_adjudication import validate

SUMMARY = json.loads(Path("research/phase753_form4_primary_source_owner_adjudication_2026-11-30.json").read_text(encoding="utf-8"))

class Phase753AdjudicationTests(unittest.TestCase):
    def test_frozen_summary_passes(self):
        validate(SUMMARY)

    def test_corporate_owner_is_actor(self):
        self.assertEqual(SUMMARY["adjudication"]["actor_reporting_owner_type"], "CORPORATE_REPORTING_OWNER")
        self.assertEqual(SUMMARY["adjudication"]["actor_owner_label"], "OWNER_1")

    def test_individual_is_not_transaction_actor(self):
        self.assertFalse(SUMMARY["adjudication"]["individual_owner_is_transaction_actor"])
        self.assertEqual(SUMMARY["adjudication"]["individual_reporting_owner_label"], "OWNER_2")

    def test_four_rows_collapse_to_one_issuer_event(self):
        self.assertEqual(SUMMARY["adjudication"]["transaction_rows_reviewed"], 4)
        self.assertEqual(SUMMARY["adjudication"]["issuer_clusters"], 1)
        self.assertEqual(SUMMARY["decision"]["independent_event_count"], 1)

    def test_historical_f80_membership_stays_unresolved(self):
        self.assertEqual(SUMMARY["universe_and_availability"]["historical_f80_membership"], "UNRESOLVED")

    def test_public_availability_stays_uncertified(self):
        self.assertFalse(SUMMARY["universe_and_availability"]["first_public_availability_certified"])

    def test_signal_stays_ineligible(self):
        self.assertFalse(SUMMARY["decision"]["signal_eligible"])

    def test_accession_field_is_rejected(self):
        bad = copy.deepcopy(SUMMARY)
        bad["adjudication"]["accession"] = "forbidden"
        with self.assertRaisesRegex(ValueError, "forbidden_fields"):
            validate(bad)

    def test_raw_footnote_text_is_rejected(self):
        bad = copy.deepcopy(SUMMARY)
        bad["raw_footnote_text"] = "forbidden"
        with self.assertRaisesRegex(ValueError, "forbidden_fields"):
            validate(bad)

    def test_four_independent_events_is_rejected(self):
        bad = copy.deepcopy(SUMMARY)
        bad["adjudication"]["issuer_clusters"] = 4
        with self.assertRaisesRegex(ValueError, "issuer_independence_gate_failed"):
            validate(bad)

    def test_individual_actor_assignment_is_rejected(self):
        bad = copy.deepcopy(SUMMARY)
        bad["adjudication"]["individual_owner_is_transaction_actor"] = True
        with self.assertRaisesRegex(ValueError, "individual_must_not_be_actor"):
            validate(bad)

if __name__ == "__main__":
    unittest.main()
