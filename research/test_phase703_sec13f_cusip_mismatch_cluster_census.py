import unittest

from research.phase703_sec13f_cusip_mismatch_cluster_census import (
    audit_records,
    corrected_check_digit_candidate,
    instrument_bucket,
)


def filing_map(*accessions):
    return {
        accession: {
            "filing_date": "2026-08-01",
            "report_period": "2026-06-30",
        }
        for accession in accessions
    }


def row(cusip, accession="a1", issuer="EDWARDS LIFESCIENCES CORP",
        title="Common", put_call=""):
    return {
        "cusip": cusip,
        "accession": accession,
        "issuer": issuer,
        "title": title,
        "put_call": put_call,
    }


class Phase703ClusterCensusTests(unittest.TestCase):
    def test_check_digit_candidate_is_diagnostic_and_source_is_unchanged(self):
        source = row("28176E109")
        original = dict(source)
        self.assertEqual(corrected_check_digit_candidate(source["cusip"]), "28176E108")
        result = audit_records(lambda: iter([source]), filing_map("a1"))
        self.assertEqual(source, original)
        cluster = result["all_clusters"][0]
        self.assertEqual(cluster["candidate_cusip_check_digit_only_not_applied"], "28176E108")
        self.assertEqual(cluster["cusip_as_filed_normalized_key"], "28176E109")
        self.assertFalse(result["controls"]["candidate_cusip_applied"])

    def test_exact_valid_candidate_support_is_counted_but_not_applied(self):
        records = [
            row("28176E109", "bad1"),
            row("28176E108", "good1"),
        ]
        result = audit_records(lambda: iter(records), filing_map("bad1", "good1"))
        cluster = result["all_clusters"][0]
        self.assertEqual(cluster["valid_candidate_exact_issuer_class_rows_in_archive"], 1)
        self.assertEqual(cluster["valid_candidate_exact_issuer_class_accessions_in_archive"], 1)
        self.assertEqual(
            cluster["candidate_status"],
            "EXACT_ISSUER_CLASS_SUPPORT_WITHIN_ARCHIVE",
        )
        self.assertFalse(result["controls"]["candidate_cusip_applied"])

    def test_candidate_used_only_under_another_issuer_is_not_adjudicated(self):
        records = [
            row("28176E109", "bad1", "EDWARDS LIFESCIENCES CORP"),
            row("28176E108", "other1", "UNRELATED ISSUER"),
        ]
        result = audit_records(lambda: iter(records), filing_map("bad1", "other1"))
        self.assertEqual(
            result["all_clusters"][0]["candidate_status"],
            "CANDIDATE_USED_ONLY_UNDER_OTHER_ISSUER",
        )

    def test_exact_support_with_other_issuer_collision_is_flagged(self):
        records = [
            row("28176E109", "bad1", "EDWARDS LIFESCIENCES CORP"),
            row("28176E108", "good1", "EDWARDS LIFESCIENCES CORP"),
            row("28176E108", "other1", "UNRELATED ISSUER"),
        ]
        result = audit_records(lambda: iter(records), filing_map("bad1", "good1", "other1"))
        self.assertEqual(
            result["all_clusters"][0]["candidate_status"],
            "EXACT_SUPPORT_WITH_OTHER_ISSUER_COLLISION",
        )

    def test_explicit_option_mismatch_is_excluded_from_non_option_clusters(self):
        records = [row("28176E109", "a1", "EDWARDS LIFESCIENCES CORP", "CALL", "Call")]
        result = audit_records(lambda: iter(records), filing_map("a1"))
        self.assertEqual(result["unique_non_option_like_issuer_class_clusters"], 0)
        self.assertEqual(result["mismatch_rows_by_instrument_bucket"]["OPTION_MARKED_EXPLICIT:CHECK_DIGIT_MISMATCH"], 1)

    def test_unclassified_9x_issue_code_is_not_assigned_option_semantics(self):
        self.assertEqual(instrument_bucket("ABCDEF901", "Common", ""), "ISSUE_CODE_9X_UNCLASSIFIED")

    def test_repeated_clusters_are_ranked_by_distinct_accessions(self):
        records = [
            row("28176E109", "a1", "EDWARDS LIFESCIENCES CORP"),
            row("28176E109", "a2", "EDWARDS LIFESCIENCES CORP"),
            row("87612E109", "b1", "TARGET CORP"),
        ]
        result = audit_records(lambda: iter(records), filing_map("a1", "a2", "b1"))
        self.assertEqual(result["clusters_repeated_in_multiple_rows"], 1)
        self.assertEqual(result["clusters_spanning_multiple_accessions"], 1)
        self.assertEqual(result["top_clusters"][0]["distinct_accessions"], 2)

    def test_missing_or_unjoined_accession_forces_review(self):
        records = [row("28176E109", "", "EDWARDS LIFESCIENCES CORP")]
        result = audit_records(lambda: iter(records), filing_map())
        self.assertEqual(result["unjoined_accession_rows"], 1)
        self.assertEqual(result["status"], "REVIEW_UNJOINED_ACCESSIONS")

    def test_no_internal_candidate_support_remains_quarantined(self):
        result = audit_records(
            lambda: iter([row("74251V109", "a1", "PRINCIPAL FINANCIAL GROUP")]),
            filing_map("a1"),
        )
        self.assertEqual(
            result["all_clusters"][0]["candidate_status"],
            "NO_INTERNAL_CANDIDATE_SUPPORT",
        )
        self.assertEqual(result["all_clusters"][0]["disposition"], "CHECK_DIGIT_CANDIDATE_ONLY_QUARANTINE_AS_FILED_SOURCE")
        self.assertFalse(result["controls"]["trading_signal_eligible"])


if __name__ == "__main__":
    unittest.main()
