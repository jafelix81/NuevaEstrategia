import json
import unittest
from research.phase744_cftc_tff_release_exception_ledger import DEFAULT_MANIFEST, validate_manifest

class Phase744ReleaseLedgerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.payload=json.loads(DEFAULT_MANIFEST.read_text(encoding="utf-8"))
        cls.by_id={e["event_id"]:e for e in cls.payload["events"]}

    def test_manifest_passes_and_has_28_events(self):
        result=validate_manifest(self.payload)
        self.assertEqual(result["status"],"PASS")
        self.assertEqual(result["event_count"],29)

    def test_prelaunch_backfill_is_not_backdated(self):
        b=self.payload["prelaunch_backfill"]
        self.assertEqual(b["first_documented_historical_backfill_publication_date"],"2010-12-03")
        self.assertEqual(b["earliest_conservative_use_date"],"2010-12-06")
        self.assertFalse(b["signal_eligible"])

    def test_normal_friday_schedule_is_not_an_actual_pit_clock(self):
        self.assertFalse(self.payload["normal_schedule"]["pit_usable_as_actual"])

    def test_2014_tff_combined_availability_is_explicit_but_date_only(self):
        e=self.by_id["2014-tff-combined-report-available"]
        self.assertEqual(e["scope_code"],"TFF_EXPLICIT")
        self.assertEqual(e["documented_publication_date"],"2014-04-28")
        self.assertFalse(e["first_public_timestamp_certified"])

    def test_non_tff_soybean_correction_is_not_propagated(self):
        self.assertEqual(self.by_id["2014-soybean-options-correction-excluded"]["scope_code"],"NON_TFF_EXPLICIT")

    def test_legacy_concentration_error_does_not_contaminate_tff(self):
        self.assertEqual(self.by_id["2018-legacy-concentration-correction-excluded"]["scope_code"],"TFF_EXPLICIT_UNAFFECTED")

    def test_ion_catchup_preserves_seven_late_vintages(self):
        vintages=self.by_id["2023-ion-catchup"]["report_vintages"]
        self.assertEqual(len(vintages),7)
        for v in vintages:
            self.assertGreater(v["documented_publication_date"],v["normal_publish_date"])

    def test_2025_shutdown_schedule_is_not_mislabeled_actual(self):
        vintages=self.by_id["2025-shutdown-catchup"]["report_vintages"]
        self.assertEqual(len(vintages),13)
        self.assertTrue(all(v.get("documented_publication_date") is None for v in vintages))

    def test_semiweekly_plan_does_not_change_tff_cadence(self):
        e=self.by_id["2026-semiweekly-cot-plan"]
        self.assertEqual(e["scope_code"],"COT_GENERAL_TFF_UNCONFIRMED")
        self.assertIsNone(e.get("documented_publication_date"))

    def test_november_30_release_is_not_marked_published_at_cutoff(self):
        self.assertIsNone(self.by_id["2026-november-30-holiday-scheduled-release"].get("documented_publication_date"))

    def test_no_event_is_signal_eligible_or_exact_pit_certified(self):
        for e in self.payload["events"]:
            self.assertFalse(e["signal_eligible"],e["event_id"])
            self.assertFalse(e["first_public_timestamp_certified"],e["event_id"])

    def test_event_ids_are_unique(self):
        ids=[e["event_id"] for e in self.payload["events"]]
        self.assertEqual(len(ids),len(set(ids)))

    def test_every_event_uses_official_cftc_sources(self):
        for e in self.payload["events"]:
            self.assertTrue(e["source_urls"])
            self.assertTrue(all("cftc.gov" in u for u in e["source_urls"]))

    def test_ion_catchup_is_not_assumed_tff_specific(self):
        self.assertEqual(self.by_id["2023-ion-catchup"]["scope_code"],"COT_GENERAL_TFF_UNCONFIRMED")

    def test_global_no_go_and_baseline_freeze_are_preserved(self):
        d=self.payload["global_disposition"]
        self.assertFalse(d["historical_backtest_allowed"])
        self.assertFalse(d["historical_pit_panel_created"])
        self.assertEqual(d["signals_promoted"],0)
        self.assertEqual(d["baseline_status"],"FROZEN")

if __name__=="__main__":
    unittest.main()
