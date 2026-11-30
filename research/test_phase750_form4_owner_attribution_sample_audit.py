import json
import unittest

from research.phase750_form4_owner_attribution_sample_audit import (
    EXPECTED_PHASE746_N,
    EXPECTED_POPULATION_N,
    TIME_BANDS,
    TARGET_PER_STRATUM,
    SEED,
    SEED_SHA256,
    EXPECTED_SEED_SHA256,
    SEC_V54_URL,
    parse_owner_and_transaction_breadth,
    select_nested_probability_sample,
    exact_hypergeom_equal_tail_bounds,
    design_estimate,
)

def form4_xml(owners, transaction_refs, footnotes):
    owner_xml = "".join(
        f"<reportingOwner><reportingOwnerId><rptOwnerCik>{cik}</rptOwnerCik><rptOwnerName>{name}</rptOwnerName></reportingOwnerId></reportingOwner>"
        for cik, name in owners
    )
    tx_xml = "".join(
        "<nonDerivativeTransaction><transactionDate><value>2020-01-02</value></transactionDate>"
        "<transactionAmounts><transactionShares><value>10</value>"
        + "".join(f'<footnoteId id="{fid}"/>' for fid in refs)
        + "</transactionShares></transactionAmounts></nonDerivativeTransaction>"
        for refs in transaction_refs
    )
    footnote_xml = "".join(f'<footnote id="{fid}">{text}</footnote>' for fid, text in footnotes.items())
    return (
        "<ownershipDocument><schemaVersion>5.5</schemaVersion>"
        + owner_xml
        + "<nonDerivativeTable>" + tx_xml + "</nonDerivativeTable>"
        + "<footnotes>" + footnote_xml + "</footnotes></ownershipDocument>"
    )

class Phase750SampleTests(unittest.TestCase):
    def test_seed_commitment_is_fixed(self):
        import hashlib
        self.assertEqual(hashlib.sha256(SEED.encode("ascii")).hexdigest(), SEED_SHA256)
        self.assertEqual(SEED_SHA256, EXPECTED_SEED_SHA256)

    def test_nested_sample_is_100_and_25_per_time_stratum(self):
        rows = []
        for band in TIME_BANDS:
            for i in range(EXPECTED_PHASE746_N[band]):
                rows.append({
                    "accession": f"0000000000-{band[-4:]}-{i:06d}",
                    "issuer_cik": "0000000001",
                    "filing_date": "02-JAN-2020",
                    "quarter": "2020Q1",
                    "sampling_stratum": band,
                    "sample_role": "POSITIVE_OPEN_MARKET_LEXICAL",
                    "primary_submission_url": f"https://www.sec.gov/Archives/edgar/data/1/000000000000000001/0000000000-{band[-4:]}-{i:06d}.txt",
                    "primary_submission_sha256": "a" * 64,
                    "same_sentence_positive_row_count": i % 2,
                    "sampling_rank_sha256": "b" * 64,
                })
        selected, design = select_nested_probability_sample({"primary_results": rows})
        self.assertEqual(len(selected), 100)
        self.assertEqual(len({x["accession"] for x in selected}), 100)
        self.assertEqual(design["selected_by_stratum"], {x: 25 for x in TIME_BANDS})
        for band in TIME_BANDS:
            group = [x for x in selected if x["sample_stratum"] == band]
            self.assertEqual(len(group), 25)
            self.assertAlmostEqual(group[0]["inclusion_probability"], 25 / EXPECTED_POPULATION_N[band])
            self.assertAlmostEqual(group[0]["sampling_weight"], EXPECTED_POPULATION_N[band] / 25)

    def test_single_owner_is_filing_grain_only(self):
        xml = form4_xml(
            [("0000000001", "Jane Doe")],
            [["F1"]],
            {"F1": "Jane Doe acquired shares in the open market."},
        )
        result = parse_owner_and_transaction_breadth(__import__("xml.etree.ElementTree", fromlist=["ElementTree"]).fromstring(xml))
        self.assertEqual(result["reporting_owner_count"], 1)
        self.assertEqual(result["single_owner_filing_grain_line_count"], 1)
        self.assertEqual(result["single_owner_identified_filing_grain_line_count"], 1)
        self.assertEqual(result["multi_owner_quarantined_line_count"], 0)
        self.assertFalse(result["owner_to_transaction_attribution_performed"])

    def test_multi_owner_exact_linked_footnote_is_candidate_not_assignment(self):
        xml = form4_xml(
            [("0000000001", "Jane Doe"), ("0000000002", "John Roe")],
            [["F1"]],
            {"F1": "Jane Doe acquired these shares for her own account."},
        )
        ET = __import__("xml.etree.ElementTree", fromlist=["ElementTree"])
        result = parse_owner_and_transaction_breadth(ET.fromstring(xml))
        self.assertEqual(result["reporting_owner_count"], 2)
        self.assertEqual(result["multi_owner_quarantined_line_count"], 1)
        self.assertEqual(result["multi_owner_unique_explicit_footnote_candidate_lines"], 1)
        self.assertFalse(result["owner_to_transaction_attribution_performed"])
        self.assertFalse(result["multi_owner_lines_admitted"])

    def test_unlinked_footnote_does_not_create_candidate(self):
        xml = form4_xml(
            [("0000000001", "Jane Doe"), ("0000000002", "John Roe")],
            [["F2"]],
            {"F1": "Jane Doe acquired these shares.", "F2": "Transaction detail without an owner name."},
        )
        ET = __import__("xml.etree.ElementTree", fromlist=["ElementTree"])
        result = parse_owner_and_transaction_breadth(ET.fromstring(xml))
        self.assertEqual(result["multi_owner_unique_explicit_footnote_candidate_lines"], 0)
        self.assertEqual(result["owner_name_mention_candidate_lines"], 0)

    def test_ambiguous_linked_footnote_stays_ambiguous(self):
        xml = form4_xml(
            [("0000000001", "Jane Doe"), ("0000000002", "John Roe")],
            [["F1"]],
            {"F1": "Jane Doe and John Roe jointly acquired these shares."},
        )
        ET = __import__("xml.etree.ElementTree", fromlist=["ElementTree"])
        result = parse_owner_and_transaction_breadth(ET.fromstring(xml))
        self.assertEqual(result["ambiguous_explicit_footnote_candidate_lines"], 1)
        self.assertEqual(result["multi_owner_unique_explicit_footnote_candidate_lines"], 0)

    def test_exact_cik_mention_is_candidate(self):
        xml = form4_xml(
            [("0000000001", "Jane Doe"), ("0000000002", "John Roe")],
            [["F1"]],
            {"F1": "Reporting owner CIK 0000000001 is the purchaser."},
        )
        ET = __import__("xml.etree.ElementTree", fromlist=["ElementTree"])
        result = parse_owner_and_transaction_breadth(ET.fromstring(xml))
        self.assertEqual(result["owner_cik_mention_candidate_lines"], 1)
        self.assertEqual(result["multi_owner_unique_explicit_footnote_candidate_lines"], 1)

    def test_owner_names_ciks_and_footnote_text_are_not_persisted(self):
        xml = form4_xml(
            [("0000000001", "Jane Doe"), ("0000000002", "John Roe")],
            [["F1"]],
            {"F1": "Jane Doe acquired shares."},
        )
        ET = __import__("xml.etree.ElementTree", fromlist=["ElementTree"])
        result = parse_owner_and_transaction_breadth(ET.fromstring(xml))
        rendered = json.dumps(result)
        for forbidden in ("Jane Doe", "John Roe", "0000000001", "0000000002", "acquired shares"):
            self.assertNotIn(forbidden, rendered)
        self.assertNotIn("reporting_owner_ciks", result)
        self.assertNotIn("owner_names", result)

class Phase750StatisticsTests(unittest.TestCase):
    def test_zero_event_exact_bound_is_not_degenerate(self):
        lower, upper = exact_hypergeom_equal_tail_bounds(100, 10, 0, 0.05)
        self.assertEqual(lower, 0)
        self.assertGreater(upper, 0)
        self.assertLess(upper, 100)

    def test_all_success_exact_bound_is_not_degenerate(self):
        lower, upper = exact_hypergeom_equal_tail_bounds(100, 10, 10, 0.05)
        self.assertGreater(lower, 0)
        self.assertLess(lower, 100)
        self.assertEqual(upper, 100)

    def test_exact_bounds_contain_observed_sample_success_count(self):
        for x in range(11):
            lower, upper = exact_hypergeom_equal_tail_bounds(100, 10, x, 0.05)
            self.assertGreaterEqual(lower, 0)
            self.assertLessEqual(upper, 100)
            self.assertLessEqual(lower, upper)

    def test_design_estimate_uses_exact_finite_population_bounds(self):
        rows = []
        for band in TIME_BANDS:
            for i in range(TARGET_PER_STRATUM):
                rows.append({"sample_stratum": band, "single_owner_filing_grain": True})
        result = design_estimate(rows, "single_owner_filing_grain")
        self.assertEqual(result["design_weighted_estimate"], 1.0)
        self.assertLess(result["exact_finite_population_95pct_bonferroni_lower_bound"], 1.0)
        self.assertEqual(result["exact_finite_population_95pct_bonferroni_upper_bound"], 1.0)
        self.assertEqual(result["missing_count"], 0)

    def test_nonresponse_uses_lower_and_upper_outcome_assignments(self):
        rows = []
        for band in TIME_BANDS:
            for i in range(TARGET_PER_STRATUM):
                rows.append({"sample_stratum": band, "single_owner_filing_grain": True if i < 10 else None})
        result = design_estimate(rows, "single_owner_filing_grain")
        self.assertIsNone(result["design_weighted_estimate"])
        self.assertEqual(result["missing_count"], 60)
        self.assertLessEqual(
            result["exact_finite_population_95pct_bonferroni_lower_bound"],
            result["exact_finite_population_95pct_bonferroni_upper_bound"],
        )

    def test_v54_uses_official_current_link_target(self):
        self.assertEqual(
            SEC_V54_URL,
            "https://www.sec.gov/files/edgar/filer-information/specifications/ownershipxmltechspec-v5-4.zip",
        )

if __name__ == "__main__":
    unittest.main()
