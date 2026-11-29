import unittest

from research.phase707_nport_pacer_independent_cusip_audit import (
    classify_target_match,
    evidence_class,
    normalize_label,
    select_latest_by_series,
)


class Phase707NportCrossSourceTests(unittest.TestCase):
    def setUp(self):
        self.target = {
            "cusip_as_filed": "75513E105",
            "candidate_check_digit_only": "75513E101",
            "issuer_as_filed": "RTX Corporation",
            "title_of_class_as_filed": "COM",
        }

    def test_normalization_is_deterministic_not_fuzzy(self):
        self.assertEqual(normalize_label("RTX Corporation, Inc."), "RTX CORPORATION INC")
        self.assertNotEqual(normalize_label("RTX Corporation"), normalize_label("Raytheon Technologies"))

    def test_original_cusip_exact_issuer_title(self):
        self.assertEqual(
            classify_target_match(self.target, "75513E105", "RTX Corporation", "COM"),
            "ORIGINAL_CUSIP_EXACT_ISSUER_TITLE",
        )

    def test_candidate_requires_exact_issuer_and_title(self):
        self.assertEqual(
            classify_target_match(self.target, "75513E101", "RTX Corporation", "COM"),
            "CANDIDATE_CUSIP_EXACT_ISSUER_TITLE",
        )
        self.assertEqual(
            classify_target_match(self.target, "75513E101", "RTX Corporation", "COMMON STOCK"),
            "CANDIDATE_CUSIP_ISSUER_ONLY_CLASS_DIFF",
        )

    def test_issuer_title_match_with_different_cusip_is_not_cusip_confirmation(self):
        self.assertEqual(
            classify_target_match(self.target, "999999999", "RTX Corporation", "COM"),
            "ISSUER_TITLE_EXACT_DIFFERENT_CUSIP",
        )

    def test_cusip_issuer_conflict_is_explicit(self):
        self.assertEqual(
            classify_target_match(self.target, "75513E105", "Other Issuer", "COM"),
            "ORIGINAL_CUSIP_ISSUER_CONFLICT",
        )

    def test_latest_filing_per_series_respects_pre_filtered_pit_candidates(self):
        selected = select_latest_by_series([
            {"series_id": "S1", "filing_date": "2026-08-01", "accession": "A1"},
            {"series_id": "S1", "filing_date": "2026-08-03", "accession": "A2"},
            {"series_id": "S2", "filing_date": "2026-08-02", "accession": "B1"},
        ])
        self.assertEqual(selected["S1"]["accession"], "A2")
        self.assertEqual(selected["S2"]["accession"], "B1")

    def test_evidence_class_prioritizes_exact_original_over_weaker_matches(self):
        empty = {"rows": 0}
        matches = {
            "ORIGINAL_CUSIP_EXACT_ISSUER_TITLE": {"rows": 1},
            "CANDIDATE_CUSIP_EXACT_ISSUER_TITLE": empty,
            "ISSUER_TITLE_EXACT_DIFFERENT_CUSIP": {"rows": 3},
            "ORIGINAL_CUSIP_ISSUER_ONLY_CLASS_DIFF": empty,
            "CANDIDATE_CUSIP_ISSUER_ONLY_CLASS_DIFF": empty,
            "ORIGINAL_CUSIP_ISSUER_CONFLICT": empty,
            "CANDIDATE_CUSIP_ISSUER_CONFLICT": empty,
            "ISSUER_ONLY_CLASS_DIFF": empty,
        }
        self.assertEqual(evidence_class(matches), "ORIGINAL_CUSIP_AND_ISSUER_TITLE_CORROBORATED")


if __name__ == "__main__":
    unittest.main()
