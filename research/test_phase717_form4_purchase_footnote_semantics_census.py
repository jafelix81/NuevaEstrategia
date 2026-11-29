import unittest

from research.phase717_form4_purchase_footnote_semantics_census import (
    classify_footnote_mention_bucket,
    classify_footnote_texts,
    extract_row_footnote_refs,
    normalize_aff10b5one,
    split_footnote_refs,
    summarize_candidates,
)


class Phase717Tests(unittest.TestCase):
    def test_split_footnote_tokens(self):
        self.assertEqual(split_footnote_refs("F1, F2;F3  F4"), ["F1", "F2", "F3", "F4"])

    def test_extract_field_specific_footnote_references(self):
        row = {
            "TRANS_PRICEPERSHARE_FN": "F1,F2",
            "TRANS_SHARES_FN": "F3",
            "TRANS_CODE": "P",
        }
        self.assertEqual(
            extract_row_footnote_refs(row),
            [
                ("TRANS_PRICEPERSHARE_FN", "F1"),
                ("TRANS_PRICEPERSHARE_FN", "F2"),
                ("TRANS_SHARES_FN", "F3"),
            ],
        )

    def test_open_market_is_only_a_text_mention(self):
        flags = classify_footnote_texts(["Shares were purchased in the open market."])
        self.assertTrue(flags["open_market_mention"])
        self.assertEqual(classify_footnote_mention_bucket(True, flags), "OPEN_MARKET_MENTION_ONLY")

    def test_private_placement_mention(self):
        flags = classify_footnote_texts(["Acquired in a private placement."])
        self.assertTrue(flags["private_purchase_or_placement_mention"])
        self.assertEqual(classify_footnote_mention_bucket(True, flags), "PRIVATE_MENTION_ONLY")

    def test_conflicting_open_and_private_mentions_are_not_resolved(self):
        flags = classify_footnote_texts(["Open market purchase; private transaction also described."])
        self.assertEqual(
            classify_footnote_mention_bucket(True, flags),
            "BOTH_OPEN_MARKET_AND_PRIVATE_MENTIONS",
        )

    def test_non_target_context_is_separate(self):
        flags = classify_footnote_texts(["Shares held by a family trust for tax withholding."])
        self.assertTrue(flags["trust_mention"])
        self.assertTrue(flags["tax_or_withholding_mention"])
        self.assertEqual(classify_footnote_mention_bucket(True, flags), "OTHER_CONTEXT_MENTION")

    def test_no_footnote_reference_is_not_a_discretionary_label(self):
        flags = classify_footnote_texts([])
        self.assertEqual(classify_footnote_mention_bucket(False, flags), "NO_FOOTNOTE_REFERENCE")

    def test_aff10b5one_missing_blank_and_false_are_distinct(self):
        self.assertEqual(normalize_aff10b5one("", False), "ABSENT_SCHEMA")
        self.assertEqual(normalize_aff10b5one("", True), "BLANK_UNKNOWN")
        self.assertEqual(normalize_aff10b5one("false", True), "FALSE")
        self.assertEqual(normalize_aff10b5one("true", True), "TRUE")

    def test_multi_owner_rows_remain_at_filing_grain(self):
        rows = [{
            "accession": "A1", "issuer_cik": "1", "issuer_symbol": "ABC",
            "filing_date": "2026-01-03", "transaction_date": "2026-01-02",
            "aff10b5one": "false", "direct_indirect": "D",
            "shares": "100", "price": "10", "refs": [],
        }]
        result = summarize_candidates(rows, {"A1": 2}, {}, set(), True)
        self.assertEqual(result["form4_accessions_by_reporting_owner_row_count"]["MULTIPLE_OWNER_ROWS"], 1)
        self.assertEqual(result["rows_by_context"]["owner:MULTIPLE_OWNER_ROWS"], 1)
        self.assertTrue(result["interpretation"]["multi_owner_rows_are_not_attributed_to_individual_owners"])

    def test_unresolved_and_ambiguous_footnotes_are_separate(self):
        rows = [{
            "accession": "A1", "issuer_cik": "1", "issuer_symbol": "ABC",
            "filing_date": "2026-01-03", "transaction_date": "2026-01-02",
            "aff10b5one": "", "direct_indirect": "I",
            "shares": "100", "price": "10",
            "refs": [("TRANS_SHARES_FN", "F1"), ("TRANS_PRICEPERSHARE_FN", "F2")],
        }]
        result = summarize_candidates(
            rows, {"A1": 1}, {("A1", "F1"): "open market"}, {("A1", "F2")}, True
        )
        integrity = result["footnote_reference_integrity"]
        self.assertEqual(integrity["resolved_pairs"], 1)
        self.assertEqual(integrity["ambiguous_duplicate_pairs"], 1)
        self.assertEqual(integrity["unresolved_pairs"], 0)
        self.assertEqual(result["rows_by_context"]["footnote_coverage:HAS_AMBIGUOUS_REFERENCE"], 1)

    def test_missing_footnote_text_is_unresolved(self):
        rows = [{
            "accession": "A1", "issuer_cik": "1", "issuer_symbol": "ABC",
            "filing_date": "2026-01-03", "transaction_date": "2026-01-02",
            "aff10b5one": "", "direct_indirect": "D",
            "shares": "100", "price": "10",
            "refs": [("TRANS_SHARES_FN", "F9")],
        }]
        result = summarize_candidates(rows, {"A1": 1}, {}, set(), True)
        self.assertEqual(result["footnote_reference_integrity"]["unresolved_pairs"], 1)
        self.assertEqual(result["rows_by_context"]["footnote_coverage:PARTIAL_OR_UNRESOLVED"], 1)

    def test_10b5_footnote_mention_does_not_override_filing_flag(self):
        flags = classify_footnote_texts(["The transaction was made under a Rule 10b5-1 plan."])
        self.assertTrue(flags["rule_10b5_1_mention"])
        self.assertEqual(normalize_aff10b5one("false", True), "FALSE")

    def test_transaction_row_accession_grain_is_counted_once(self):
        rows = [
            {"accession":"A1","issuer_cik":"1","issuer_symbol":"ABC","filing_date":"2026-01-03","transaction_date":"2026-01-02","aff10b5one":"false","direct_indirect":"D","shares":"10","price":"1","refs":[]},
            {"accession":"A1","issuer_cik":"1","issuer_symbol":"ABC","filing_date":"2026-01-03","transaction_date":"2026-01-02","aff10b5one":"false","direct_indirect":"D","shares":"20","price":"1","refs":[]},
        ]
        result = summarize_candidates(rows, {"A1":1}, {}, set(), True)
        self.assertEqual(result["candidate_rows"], 2)
        self.assertEqual(result["candidate_accessions"], 1)
        self.assertEqual(result["accession_transaction_row_count_distribution"], {"2":1})

    def test_future_transaction_date_is_flagged_not_dropped(self):
        rows = [{
            "accession":"A1","issuer_cik":"1","issuer_symbol":"ABC",
            "filing_date":"2026-01-03","transaction_date":"2026-01-04",
            "aff10b5one":"false","direct_indirect":"D","shares":"10","price":"1","refs":[],
        }]
        result = summarize_candidates(rows, {"A1":1}, {}, set(), True)
        self.assertEqual(result["rows_by_context"]["transaction_date_relation:AFTER_FILING_DATE"], 1)

    def test_footnote_field_paths_are_not_collapsed(self):
        rows = [{
            "accession":"A1","issuer_cik":"1","issuer_symbol":"ABC",
            "filing_date":"2026-01-03","transaction_date":"2026-01-02",
            "aff10b5one":"false","direct_indirect":"D","shares":"10","price":"1",
            "refs":[("TRANS_SHARES_FN","F1"),("TRANS_PRICEPERSHARE_FN","F1")],
        }]
        result = summarize_candidates(rows, {"A1":1}, {("A1","F1"):"trust"}, set(), True)
        self.assertEqual(result["rows_by_context"]["footnote_field_reference_occurrences"], 2)
        self.assertEqual(result["rows_by_context"]["footnote_distinct_ids_per_row"], 1)
        self.assertEqual(result["footnote_reference_integrity"]["distinct_accession_footnote_pairs"], 1)


if __name__ == "__main__":
    unittest.main()
