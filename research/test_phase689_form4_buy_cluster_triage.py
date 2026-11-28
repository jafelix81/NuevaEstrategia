from __future__ import annotations

import unittest

from research.phase689_form4_buy_cluster_triage import build_audit, parse_flags


def tx(accession: str, ticker: str, xml: str, submission: str, **overrides):
    row = {
        "detail_type": "transaction_row",
        "parse_status": "parsed",
        "table_type": "non_derivative",
        "transaction_code": "P",
        "acquired_disposed_code": "A",
        "accession": accession,
        "issuer_cik": "0000000001",
        "issuer_name": "Example Corp",
        "issuer_trading_symbol_normalized": ticker,
        "transaction_date": "2026-11-20",
        "shares_numeric": "1000",
        "price_per_share_numeric": "5.00",
        "direct_indirect": "D",
        "nature_of_ownership": "",
        "first_seen_interval_upper_bound_utc": "2026-11-24T05:00:00Z",
        "first_seen_at_utc": "2026-11-24T05:00:00Z",
        "acceptance_datetime_utc": "2026-11-23T12:00:00Z",
        "is_amendment": "False",
        "xml_sha256": xml,
        "submission_sha256": submission,
        "footnote_flags_json": "{}",
        "public_availability_certified": "False",
        "research_observation_eligible": "False",
        "signal_eligible": "False",
    }
    row.update(overrides)
    return row


def owner(accession: str, cik: str, name: str, xml: str, submission: str, **overrides):
    row = {
        "accession": accession,
        "reporting_owner_count": "1",
        "owner_cik": cik,
        "owner_name": name,
        "is_director": "true",
        "is_officer": "false",
        "is_ten_percent_owner": "false",
        "officer_title": "",
        "line_owner_link_status": "SINGLE_REPORTING_OWNER_FILING_GRAIN_ONLY",
        "source_xml_sha256": xml,
        "submission_sha256": submission,
        "remarks_flags_json": "{}",
        "parse_status": "parsed",
    }
    row.update(overrides)
    return row


class Phase689Tests(unittest.TestCase):
    def test_false_string_flags_are_not_truthy(self):
        self.assertEqual(parse_flags('{"trust_mention":"false","rule_10b5_1_mention":false}'), {})

    def test_two_single_owner_accessions_create_descriptive_candidate_only(self):
        tx_rows = [
            tx("A1", "PRE", "X1", "S1"),
            tx("A2", "PRE", "X2", "S2"),
        ]
        owner_rows = [
            owner("A1", "1", "Owner One", "X1", "S1"),
            owner("A2", "2", "Owner Two", "X2", "S2"),
        ]
        summary, clusters, _ = build_audit(tx_rows, owner_rows, set())
        group = clusters[0]
        self.assertEqual(group["candidate_tier"], "MULTI_REPORTING_PERSON_DIRECT_UNFLAGGED_CANDIDATE")
        self.assertEqual(group["distinct_single_owner_ciks"], 2)
        self.assertEqual(summary["availability_and_eligibility"]["signal_eligible_rows"], 0)
        self.assertFalse(summary["decision"]["signal_promoted"])

    def test_indirect_trust_purchase_is_not_clean_candidate(self):
        tx_rows = [
            tx("A1", "UPST", "X1", "S1", direct_indirect="I",
               nature_of_ownership="by trust",
               footnote_flags_json='{"trust_mention":true}'),
            tx("A2", "UPST", "X2", "S2", direct_indirect="I",
               nature_of_ownership="by trust",
               footnote_flags_json='{"trust_mention":true}'),
        ]
        owner_rows = [
            owner("A1", "1", "Owner One", "X1", "S1"),
            owner("A2", "2", "Owner Two", "X2", "S2"),
        ]
        _, clusters, _ = build_audit(tx_rows, owner_rows, {"UPST"})
        self.assertEqual(clusters[0]["candidate_tier"], "MULTI_REPORTING_PERSON_MIXED_OR_CONTEXT")
        self.assertEqual(clusters[0]["static_335_overlap_rows"], 2)

    def test_multi_owner_filing_is_quarantined(self):
        tx_rows = [tx("A1", "MODD", "X1", "S1")]
        owner_rows = [
            owner("A1", "1", "Owner One", "X1", "S1",
                  reporting_owner_count="2",
                  line_owner_link_status="MULTI_OWNER_FILING_GRAIN_ONLY_NO_LINE_LINK"),
            owner("A1", "2", "Owner Two", "X1", "S1",
                  reporting_owner_count="2",
                  line_owner_link_status="MULTI_OWNER_FILING_GRAIN_ONLY_NO_LINE_LINK"),
        ]
        _, clusters, _ = build_audit(tx_rows, owner_rows, set())
        self.assertEqual(clusters[0]["candidate_tier"], "QUARANTINE_OWNER_IDENTITY")

    def test_missing_owner_sidecar_is_quarantined(self):
        _, clusters, _ = build_audit([tx("A1", "API", "X1", "S1")], [], set())
        self.assertEqual(clusters[0]["candidate_tier"], "QUARANTINE_OWNER_IDENTITY")

    def test_old_transaction_date_is_quarantined(self):
        row = tx(
            "A1", "SHMD", "X1", "S1",
            transaction_date="2006-11-25",
            first_seen_interval_upper_bound_utc="2026-11-25T13:05:25Z",
        )
        owner_rows = [owner("A1", "1", "Owner One", "X1", "S1")]
        _, clusters, _ = build_audit([row], owner_rows, set())
        self.assertEqual(clusters[0]["candidate_tier"], "QUARANTINE_DATE_OR_SYMBOL_ANOMALY")

    def test_static_universe_overlap_counts_rows_and_tickers(self):
        tx_rows = [
            tx("A1", "TEAM", "X1", "S1"),
            tx("A1", "TEAM", "X1", "S1"),
            tx("A2", "UPST", "X2", "S2"),
        ]
        owner_rows = [
            owner("A1", "1", "Owner One", "X1", "S1"),
            owner("A2", "2", "Owner Two", "X2", "S2"),
        ]
        summary, _, _ = build_audit(tx_rows, owner_rows, {"TEAM", "UPST"})
        self.assertEqual(summary["static_335_overlap"]["rows"], 3)
        self.assertEqual(summary["static_335_overlap"]["tickers"], ["TEAM", "UPST"])

    def test_purchase_screen_never_promotes_signal(self):
        tx_rows = [tx("A1", "PRE", "X1", "S1")]
        owner_rows = [owner("A1", "1", "Owner One", "X1", "S1")]
        summary, _, _ = build_audit(tx_rows, owner_rows, set())
        self.assertFalse(summary["decision"]["signal_promoted"])
        self.assertFalse(summary["decision"]["alpha_test_authorized"])
        self.assertFalse(summary["decision"]["holdout_opened"])


if __name__ == "__main__":
    unittest.main()
