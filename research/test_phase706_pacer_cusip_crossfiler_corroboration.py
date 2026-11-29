import unittest

from research.phase706_pacer_cusip_crossfiler_corroboration import (
    check_digit_candidate,
    evidence_class,
    norm,
    summarize_cusip_matches,
)


class Phase706PacerCrossFilerTests(unittest.TestCase):
    def test_check_digit_candidate_is_diagnostic_only(self):
        self.assertEqual(check_digit_candidate("75513E105"), "75513E101")
        self.assertIsNone(check_digit_candidate("75513E101"))
        self.assertIsNone(check_digit_candidate("BAD"))

    def test_normalization_does_not_change_source_identifier(self):
        source = " 75513e105 "
        self.assertEqual(norm(source), "75513E105")
        self.assertEqual(source, " 75513e105 ")

    def test_same_period_exact_support_is_separated_from_conflicts(self):
        target = {
            "issuer_as_filed": "RTX CORPORATION",
            "title_of_class_as_filed": "COM",
            "put_call_as_filed": "<BLANK>",
            "report_periods": {"2026-06-30"},
        }
        groups = {
            ("75513E101", "RTX CORPORATION", "COM", "<BLANK>", "2026-06-30"): {
                "rows": 4, "accessions": {"a1", "a2"}, "filers": {"c1", "c2"},
                "filing_dates": {"2026-08-01"}, "report_periods": {"2026-06-30"},
            },
            ("75513E101", "OTHER ISSUER", "COM", "<BLANK>", "2026-06-30"): {
                "rows": 2, "accessions": {"a3"}, "filers": {"c3"},
                "filing_dates": {"2026-08-02"}, "report_periods": {"2026-06-30"},
            },
        }
        result = summarize_cusip_matches(groups, "75513E101", target)
        self.assertEqual(result["exact_issuer_class_same_report_period"]["rows"], 4)
        self.assertEqual(result["different_issuer_label"]["rows"], 2)
        self.assertEqual(evidence_class(result), "SAME_PERIOD_EXACT_SUPPORT_WITH_CONFLICTS")

    def test_cross_period_support_is_not_same_period_support(self):
        target = {
            "issuer_as_filed": "TARGET CORP",
            "title_of_class_as_filed": "COM",
            "put_call_as_filed": "<BLANK>",
            "report_periods": {"2026-06-30"},
        }
        groups = {
            ("87612E106", "TARGET CORP", "COM", "<BLANK>", "2017-12-31"): {
                "rows": 3, "accessions": {"a1"}, "filers": {"c1"},
                "filing_dates": {"2018-02-01"}, "report_periods": {"2017-12-31"},
            }
        }
        result = summarize_cusip_matches(groups, "87612E106", target)
        self.assertEqual(result["exact_issuer_class_any_period"]["rows"], 3)
        self.assertEqual(result["exact_issuer_class_same_report_period"]["rows"], 0)
        self.assertEqual(evidence_class(result), "CROSS_PERIOD_EXACT_SUPPORT_ONLY")

    def test_no_support_is_explicit(self):
        target = {
            "issuer_as_filed": "EDWARDS LIFESCIENCES",
            "title_of_class_as_filed": "COM",
            "put_call_as_filed": "<BLANK>",
            "report_periods": {"2026-03-31"},
        }
        result = summarize_cusip_matches({}, "28176E108", target)
        self.assertEqual(evidence_class(result), "NO_2026_CROSS_FILER_SUPPORT")


if __name__ == "__main__":
    unittest.main()
