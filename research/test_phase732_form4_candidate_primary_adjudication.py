import unittest
from pathlib import Path

from research.phase732_form4_candidate_primary_adjudication import build_manifest


class Phase732CandidateAdjudicationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = build_manifest(Path(__file__).resolve().parents[1])
        cls.by_ticker = {x["ticker"]: x for x in cls.result["candidates"]}

    def test_immutable_input_vintage(self):
        self.assertEqual(self.result["source_commit"], "7a1bd51ce4690f75c22c26917e9124a6d36804b9")
        self.assertEqual(len(self.result["inputs"]), 4)
        self.assertEqual(self.result["cohort"]["static_335_tickers"], 335)

    def test_bounded_cohort_counts(self):
        self.assertEqual(self.result["cohort"]["transaction_rows"], 12)
        self.assertEqual(self.result["cohort"]["unique_accessions"], 7)
        self.assertEqual(self.result["cohort"]["issuer_clusters"], 3)
        self.assertEqual(self.result["cohort"]["issuer_date_clusters"], 5)

    def test_acon_is_only_public_market_text_candidate(self):
        acon = self.by_ticker["ACON"]
        self.assertEqual(acon["transaction_rows"], 2)
        self.assertEqual(acon["reporting_owner_rows"], 2)
        self.assertEqual(acon["issuer_date_clusters"], 1)
        self.assertEqual(acon["reported_shares"], "10596")
        self.assertEqual(acon["shares_times_reported_price_usd"], "13284.84")
        self.assertEqual(acon["public_market_text_references"], 2)
        self.assertEqual(acon["venue_classification"], "ISSUER_REPORTED_PUBLIC_MARKET_PURCHASE_TEXT")
        self.assertTrue(acon["primary_documents_reviewed"])

    def test_hos_weighted_average_note_does_not_prove_venue(self):
        hos = self.by_ticker["HOS"]
        self.assertEqual(hos["transaction_rows"], 2)
        self.assertEqual(hos["reported_shares"], "249300")
        self.assertEqual(hos["shares_times_reported_price_usd"], "1246655.20")
        self.assertEqual(hos["public_market_text_references"], 0)
        self.assertEqual(hos["weighted_average_price_references"], 2)
        self.assertEqual(hos["venue_classification"], "WEIGHTED_AVERAGE_PRICE_ONLY_VENUE_UNRESOLVED")

    def test_pre_remains_venue_unresolved(self):
        pre = self.by_ticker["PRE"]
        self.assertEqual(pre["transaction_rows"], 8)
        self.assertEqual(pre["accessions"], [
            "0001628280-26-075614",
            "0001628280-26-075886",
            "0001628280-26-075888",
        ])
        self.assertEqual(pre["issuer_date_clusters"], 3)
        self.assertEqual(pre["reported_shares"], "127435")
        self.assertEqual(pre["shares_times_reported_price_usd"], "1264440.00")
        self.assertEqual(pre["resolved_footnote_references"], 0)
        self.assertFalse(pre["primary_documents_reviewed"])

    def test_all_rows_remain_ineligible(self):
        self.assertFalse(self.result["cohort"]["all_rows_public_availability_certified"])
        self.assertFalse(self.result["cohort"]["all_rows_signal_eligible"])
        for candidate in self.result["candidates"]:
            self.assertTrue(candidate["all_rows_public_availability_uncertified"])
            self.assertTrue(candidate["all_rows_research_and_signal_ineligible"])

    def test_all_candidates_are_outside_static_335(self):
        self.assertEqual(self.result["cohort"]["tickers_outside_static_335"], ["ACON", "HOS", "PRE"])
        self.assertTrue(all(x["outside_static_335"] for x in self.result["candidates"]))

    def test_transaction_semantics_are_consistent(self):
        for candidate in self.result["candidates"]:
            self.assertTrue(candidate["all_direct"])
            self.assertTrue(candidate["all_code_p_acquired"])
            self.assertTrue(candidate["all_filing_level_10b5_flags_false"])
            self.assertEqual(candidate["reporting_owner_rows"], len(candidate["accessions"]))

    def test_conservative_first_seen_bounds_are_preserved(self):
        acon = self.by_ticker["ACON"]
        self.assertEqual(
            acon["availability_intervals"][0]["first_seen_upper_bound_utc"],
            "2026-11-24T05:22:13Z",
        )
        pre = self.by_ticker["PRE"]
        self.assertEqual(
            pre["availability_intervals"][0]["first_seen_upper_bound_utc"],
            "2026-11-24T17:53:15Z",
        )
        self.assertEqual(
            pre["availability_intervals"][1]["first_seen_upper_bound_utc"],
            "2026-11-25T22:37:40Z",
        )

    def test_no_performance_or_production_test_was_run(self):
        controls = self.result["controls"]
        self.assertFalse(controls["return_data_read"])
        self.assertFalse(controls["alpha_test_authorized"])
        self.assertFalse(controls["oos_tested"])
        self.assertFalse(controls["bootstrap_loo"])
        self.assertFalse(controls["holdout_used"])
        self.assertFalse(controls["production_changed"])
        self.assertTrue(controls["f80_baseline_frozen"])
        self.assertEqual(controls["data_spend_usd"], 0)


if __name__ == "__main__":
    unittest.main()
