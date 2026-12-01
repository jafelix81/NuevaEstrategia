import json
import unittest
from fractions import Fraction

from research.phase762_sec13f_corporate_action_crosswalk import (
    OUTPUT,
    build_crosswalk,
    expected_cusip_check_digit,
    preview_pre_action_share_basis,
)


class Phase762CorporateActionCrosswalkTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = build_crosswalk()
        cls.rows = {row["raw_as_filed_cusip"]: row for row in cls.data["crosswalk_rows"]}

    def test_six_bounded_identity_or_successor_relationships(self):
        self.assertEqual(len(self.rows), 6)
        self.assertEqual(
            set(self.rows),
            {"73935A104", "040413106", "46489V104", "512807108", "30231G102", "48208B203"},
        )

    def test_exact_share_factors_are_rational(self):
        expected = {
            "73935A104": Fraction(1, 1),
            "040413106": Fraction(4, 1),
            "46489V104": Fraction(1, 10),
            "512807108": Fraction(10, 1),
            "30231G102": Fraction(1, 1),
            "48208B203": Fraction(1, 75),
        }
        for old_cusip, ratio in expected.items():
            payload = self.rows[old_cusip]["new_shares_per_old_share"]
            self.assertEqual(Fraction(payload["numerator"], payload["denominator"]), ratio)

    def test_every_crosswalk_identifier_has_a_valid_check_digit(self):
        for row in self.rows.values():
            for key in ("raw_as_filed_cusip", "successor_cusip"):
                cusip = row[key]
                self.assertEqual(expected_cusip_check_digit(cusip), int(cusip[-1]))
            self.assertEqual(row["raw_cusip_check_digit"]["status"], "MATCH")
            self.assertEqual(row["successor_cusip_check_digit"]["status"], "MATCH")

    def test_reportability_is_not_inherited_from_successor(self):
        for row in self.rows.values():
            self.assertIn(
                row["raw_as_filed_2026q3_official_list_status"],
                {"OFF_LIST", "OFF_LIST_OR_DELETED", "DELETED_AS_OF_LIST"},
            )
            self.assertIn(
                row["successor_2026q3_official_list_status"],
                {"LISTED", "ADDED_AS_OF_LIST"},
            )
            self.assertFalse(row["signal_eligible"])

    def test_raw_rows_are_immutable_and_no_alias_is_applied(self):
        for row in self.rows.values():
            self.assertTrue(row["raw_as_filed_preserved"])
            self.assertFalse(row["mapping_applied"])
            self.assertFalse(row["automatic_mapping_allowed"])
            self.assertFalse(row["row_dropped"])

    def test_arista_successor_alias_remains_manual_review_only(self):
        row = self.rows["040413106"]
        self.assertFalse(row["issuer_explicitly_published_old_new_cusip_pair"])
        self.assertEqual(row["identity_link_status"], "CORROBORATED_NOT_ISSUER_EXPLICIT_PAIR")

    def test_exxon_is_a_legal_entity_boundary_not_same_security_continuity(self):
        row = self.rows["30231G102"]
        self.assertEqual(row["relationship_type"], "LEGAL_ENTITY_SUCCESSOR_SHARE_EXCHANGE")
        self.assertTrue(row["legal_entity_change"])
        self.assertFalse(row["same_security_continuity"])
        self.assertEqual(row["new_shares_per_old_share"], {"numerator": 1, "denominator": 1})

    def test_all_2026q3_raw_rows_postdate_their_effective_event(self):
        for row in self.rows.values():
            self.assertGreaterEqual("2026-09-30", row["effective_at"][:10])
            self.assertFalse(row["source_public_availability_certified"])

    def test_synthetic_split_arithmetic_preserves_market_value(self):
        for row in self.rows.values():
            if not row["share_basis_preview_only"]:
                continue
            factor = row["new_shares_per_old_share"]
            denominator = factor["denominator"]
            old_shares = str(denominator * 7)
            old_price = "123.45"
            new_shares, new_price = preview_pre_action_share_basis(old_shares, old_price, factor)
            old_value = Fraction(old_shares) * Fraction(old_price)
            new_value = new_shares * new_price
            self.assertEqual(old_value, new_value)

    def test_malformed_and_unresolved_candidates_are_excluded_not_mapped(self):
        excluded = self.data["excluded_candidate_rows"]
        raw_ids = {row["raw_as_filed_cusip"] for row in excluded}
        self.assertEqual(raw_ids, {"003073108", "075513105", "089417113", "21925H100", "108913831"})
        for row in excluded:
            self.assertFalse(row["mapping_applied"])
            self.assertFalse(row["signal_eligible"])

    def test_committed_json_matches_rebuilt_source_evidence(self):
        committed = json.loads(OUTPUT.read_text(encoding="utf-8"))
        self.assertEqual(committed, self.data)

    def test_no_alpha_or_production_claims(self):
        self.assertFalse(self.data["controls"]["holdings_features_created"])
        self.assertFalse(self.data["controls"]["returns_tested"])
        self.assertFalse(self.data["controls"]["alpha_tested"])
        self.assertFalse(self.data["controls"]["chronological_oos"])
        self.assertFalse(self.data["controls"]["strategy_or_production_changed"])
        self.assertEqual(self.data["controls"]["data_spend_usd"], 0)


if __name__ == "__main__":
    unittest.main()
