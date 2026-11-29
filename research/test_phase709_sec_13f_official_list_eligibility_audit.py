import unittest

from research.phase709_sec_13f_official_list_eligibility_audit import (
    audit_membership,
    parse_official_list,
)


def row(cusip="000182663", isin="GB0001826634"):
    return {
        "cusip_column_as_filed": cusip,
        "isin_observed": isin,
        "isin_country_prefix": isin[:2],
        "isin_nsin": isin[2:11],
        "isin_luhn_valid": "true",
    }


class Phase709OfficialListTests(unittest.TestCase):
    def test_parse_nine_character_ids_with_trailing_markers(self):
        text = (
            "B38564108*CMB.TECH NV SHS E\n"
            "G0250X149*AMCOR PLC COM NEW E\n"
            "G0250X909 AMCOR PLC CALL E\n"
        )
        self.assertEqual(
            parse_official_list(text),
            {"B38564108", "G0250X149", "G0250X909"},
        )

    def test_parser_ignores_headers_and_malformed_rows(self):
        text = "CUSIP ISSUER CLASS\nshort\nABCDEFGH! malformed\n"
        with self.assertRaisesRegex(ValueError, "no nine-character"):
            parse_official_list(text)

    def test_minimum_line_guard_rejects_truncated_list(self):
        text = "B38564108*CMB.TECH NV SHS E\n"
        with self.assertRaisesRegex(ValueError, "appears incomplete"):
            parse_official_list(text, min_lines=100)

    def test_exact_membership_and_absence_counts(self):
        rows = [row(), row("000201836", "GB0002018363")]
        lists = {
            "2026Q1": {"000182663"},
            "2026Q2": set(),
            "2026Q3": {"000201836"},
        }
        result = audit_membership(rows, lists, expected_unique_ids=None)
        self.assertEqual(result["official_list_membership"]["2026Q1"]["present_count"], 1)
        self.assertEqual(result["official_list_membership"]["2026Q1"]["absent_count"], 1)
        self.assertEqual(result["official_list_membership"]["2026Q2"]["present_count"], 0)
        self.assertEqual(result["official_list_membership"]["2026Q3"]["present_count"], 1)
        self.assertEqual(
            result["disposition"],
            "MIXED_OFFICIAL_LIST_MEMBERSHIP_REQUIRES_REVIEW",
        )

    def test_duplicate_issuer_class_rows_deduplicate_to_unique_ids(self):
        rows = [row(), row()]
        result = audit_membership(rows, {
            "2026Q1": set(), "2026Q2": set(), "2026Q3": set()
        }, expected_unique_ids=None)
        self.assertEqual(result["cohort"]["crosswalk_csv_rows"], 2)
        self.assertEqual(result["cohort"]["unique_as_filed_identifiers"], 1)

    def test_absent_from_both_report_quarter_lists_is_quarantined(self):
        result = audit_membership([row()], {
            "2026Q1": set(), "2026Q2": set(), "2026Q3": {"000182663"}
        }, expected_unique_ids=None)
        self.assertEqual(
            result["disposition"],
            "NOT_ON_2026Q1_Q2_OFFICIAL_LIST_QUARANTINE",
        )

    def test_missing_quarter_list_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "missing official list"):
            audit_membership([row()], {"2026Q1": set()}, expected_unique_ids=None)

    def test_one_identifier_cannot_map_to_two_isins(self):
        with self.assertRaisesRegex(ValueError, "one as-filed identifier maps to multiple ISINs"):
            audit_membership(
                [row(), row("000182663", "IE0001826639")],
                {"2026Q1": set(), "2026Q2": set(), "2026Q3": set()},
                expected_unique_ids=None,
            )

    def test_no_source_mutation_or_signal_authorized(self):
        result = audit_membership([row()], {
            "2026Q1": set(), "2026Q2": set(), "2026Q3": set()
        }, expected_unique_ids=None)
        self.assertFalse(result["controls"]["source_values_modified"])
        self.assertFalse(result["controls"]["cusip_repairs_applied"])
        self.assertFalse(result["controls"]["signal_eligible"])
        self.assertTrue(result["controls"]["f80_baseline_frozen"])
        self.assertEqual(result["controls"]["data_spend_usd"], 0)


if __name__ == "__main__":
    unittest.main()
