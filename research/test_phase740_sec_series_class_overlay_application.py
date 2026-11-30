import copy
import unittest
from pathlib import Path

from research import phase735_sec_series_class_snapshot_history_audit as p735
from research.phase740_sec_series_class_overlay_application import (
    apply_iefa_overlay,
    build_summary,
    read_json,
    reconcile_snapshots,
)

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "research/phase740_phase735_aggregate_evidence_input_2026-11-30.json"
OVERLAY = ROOT / "research/phase739_sec_series_class_crosswalk_correction_overlay_2026-11-30.json"


class Phase740OverlayApplicationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.summary = build_summary(ROOT)

    def test_frozen_universe_and_role_crosswalk_are_verified(self):
        crosswalk = self.summary["current_identity_role_crosswalk"]
        self.assertEqual(self.summary["frozen_universe"]["ticker_count"], 335)
        self.assertFalse(self.summary["frozen_universe"]["ixus_in_universe"])
        self.assertEqual(crosswalk["fund_class_targets"], 28)
        self.assertEqual(crosswalk["corporate_issuer_targets"], 7)
        self.assertEqual(crosswalk["total_role_classified_targets"], 35)

    def test_iefa_prior_mapping_must_match_exactly(self):
        tickers, fund, _ = p735.load_target_inputs(ROOT)
        overlay = read_json(OVERLAY)
        bad = copy.deepcopy(overlay)
        bad["prior_internal_expected_mapping"]["series_id"] = "S000000000"
        with self.assertRaisesRegex(ValueError, "prior tuple"):
            apply_iefa_overlay(fund, bad, tickers)

    def test_iefa_is_corrected_to_primary_source_tuple(self):
        value = self.summary["current_identity_role_crosswalk"]["corrected_iefa"]
        self.assertEqual(
            (value["cik"], value["series_id"], value["class_id"], value["ticker"]),
            ("0001100663", "S000038930", "C000119715", "IEFA"),
        )
        self.assertEqual(self.summary["iefa_ixus_correction"]["prior_series_id"], "S000038931")

    def test_ixus_is_companion_reference_only_not_a_target(self):
        companion = self.summary["iefa_ixus_correction"]["companion_reference_only"]
        self.assertEqual(
            (companion["cik"], companion["series_id"], companion["class_id"], companion["ticker"]),
            ("0001100663", "S000038931", "C000119716", "IXUS"),
        )
        self.assertFalse(companion["added_to_frozen_universe_crosswalk"])

    def test_iefa_matches_14_of_14_annual_snapshots_after_overlay(self):
        snap = self.summary["snapshot_reconciliation"]
        self.assertEqual(snap["iefa_observed_snapshot_count"], 14)
        self.assertEqual(snap["iefa_exact_tuple_matches_after_overlay"], 14)
        self.assertEqual(snap["iefa_observed_years"], list(range(2013, 2027)))

    def test_2026_snapshot_reconciles_28_of_28(self):
        latest = self.summary["snapshot_reconciliation"]["latest_snapshot"]
        self.assertEqual(latest["class_ids_present_of_28"], 28)
        self.assertEqual(latest["exact_tuple_matches_before_overlay"], 27)
        self.assertEqual(latest["exact_tuple_matches_after_overlay"], 28)

    def test_2010_through_2012_absence_is_not_converted_to_a_match(self):
        rows = self.summary["snapshot_reconciliation"]["snapshot_rows"][:3]
        self.assertEqual([x["year"] for x in rows], [2010, 2011, 2012])
        self.assertTrue(all(not x["iefa_class_present"] for x in rows))
        self.assertTrue(all(
            x["exact_tuple_matches_before_overlay"] == x["exact_tuple_matches_after_overlay"]
            for x in rows
        ))

    def test_2022_publication_date_uses_phase736_correction(self):
        row = next(
            x for x in self.summary["snapshot_reconciliation"]["snapshot_rows"]
            if x["year"] == 2022
        )
        self.assertEqual(row["published_date"], "2022-06-27")

    def test_tampered_annual_iefa_tuple_fails_closed(self):
        evidence = read_json(EVIDENCE)
        bad = copy.deepcopy(evidence)
        row = next(x for x in bad["snapshots"] if x["year"] == 2025)
        row["iefa_observed"][0]["series_id"] = "S000038931"
        with self.assertRaisesRegex(ValueError, "does not match"):
            reconcile_snapshots(bad, self.summary["iefa_ixus_correction"])

    def test_missing_annual_snapshot_fails_closed(self):
        evidence = read_json(EVIDENCE)
        bad = copy.deepcopy(evidence)
        bad["snapshots"].pop()
        with self.assertRaisesRegex(ValueError, "17 annual snapshots"):
            reconcile_snapshots(bad, self.summary["iefa_ixus_correction"])

    def test_source_manifest_hash_mismatch_fails_closed(self):
        evidence = read_json(EVIDENCE)
        bad = copy.deepcopy(evidence)
        bad["source_manifest_sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "manifest hash"):
            reconcile_snapshots(bad, self.summary["iefa_ixus_correction"])

    def test_no_effective_dates_membership_or_signal_eligibility_are_created(self):
        crosswalk = self.summary["current_identity_role_crosswalk"]
        self.assertFalse(crosswalk["effective_dated_intervals_certified"])
        self.assertFalse(crosswalk["first_public_availability_certified"])
        self.assertFalse(crosswalk["historical_f80_membership_certified"])
        self.assertFalse(crosswalk["signal_eligible"])
        guard = self.summary["guardrails"]
        self.assertEqual(guard["ticker_effective_dates_inferred"], 0)
        self.assertFalse(guard["historical_f80_membership_inferred"])
        self.assertEqual(guard["signals_promoted"], 0)
        self.assertEqual(guard["paid_data_spend_usd"], 0)
        self.assertEqual(guard["baseline_status"], "FROZEN")

    def test_phase735_original_source_hashes_are_pinned(self):
        inputs = self.summary["source_inputs"]
        self.assertEqual(inputs["phase735_source_manifest_sha256"],
                         "b7b015710227c9cb9970ed7a468dd1451f816197dc49e178ee35de49207709b2")
        self.assertEqual(inputs["phase735_artifact_zip_sha256"],
                         "579d83c9ca85926b0118e39ce8101cf6618695e2bb5959fd6a09abf28f91355f")


if __name__ == "__main__":
    unittest.main()
