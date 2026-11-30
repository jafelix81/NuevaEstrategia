from __future__ import annotations
import unittest
from research.phase525_form144_form4_crosswalk import build_crosswalk

def fixtures(owner_count="1", owner_status="SINGLE_REPORTING_OWNER_FILING_GRAIN_ONLY", owner_cik="0000000002", owner_name="Doe Jane"):
    f144 = [
        {"parse_status":"parsed","detail_section":"securities_information","accession":"144-A","issuer_cik":"0000000001","issuer_name":"Example Inc","filer_cik":"0000000002","seller_name":"JANE DOE","approx_sale_date_iso":"2026-11-19","proposed_units_numeric":"100","security_class":"Common","aggregate_market_value_numeric":"500","submission_acceptance_utc":"2026-11-19T20:00:00Z","first_seen_interval_upper_bound_utc":"2026-11-19T22:00:00Z"},
        {"parse_status":"parsed","detail_section":"securities_sold_in_past_3_months","accession":"144-A","issuer_cik":"0000000001","issuer_name":"Example Inc","filer_cik":"0000000002","seller_name":"JANE DOE","prior_sale_seller":"JANE DOE","prior_sale_date_iso":"2026-11-18","prior_sale_amount_numeric":"50","prior_sale_gross_proceeds_numeric":"200","security_class":"Common","submission_acceptance_utc":"2026-11-19T20:00:00Z","first_seen_interval_upper_bound_utc":"2026-11-19T22:00:00Z"},
    ]
    f4 = [
        {"detail_type":"transaction_row","parse_status":"parsed","accession":"4-A","issuer_cik":"0000000001","issuer_name":"Example Inc","table_type":"non_derivative","transaction_date":"2026-11-19","transaction_code":"S","acquired_disposed_code":"D","shares_numeric":"100","price_per_share_numeric":"5","security_title":"Common Stock","row_index":"1","footnote_flags_json":"{}","acceptance_datetime_utc":"2026-11-20T01:00:00Z","first_seen_interval_upper_bound_utc":"2026-11-20T02:00:00Z"},
        {"detail_type":"transaction_row","parse_status":"parsed","accession":"4-A","issuer_cik":"0000000001","issuer_name":"Example Inc","table_type":"non_derivative","transaction_date":"2026-11-18","transaction_code":"S","acquired_disposed_code":"D","shares_numeric":"50","price_per_share_numeric":"4","security_title":"Common Stock","row_index":"2","footnote_flags_json":"{}","acceptance_datetime_utc":"2026-11-20T01:00:00Z","first_seen_interval_upper_bound_utc":"2026-11-20T02:00:00Z"},
    ]
    owners = [{"accession":"4-A","reporting_owner_count":owner_count,"owner_cik":owner_cik,"owner_name":owner_name,"line_owner_link_status":owner_status,"parse_status":"parsed","remarks_flags_json":'{"exercise_price_payment_mention":true,"tax_planning_mention":true}'}]
    return f144, f4, owners

class Phase525CrosswalkTests(unittest.TestCase):
    def test_exact_proposed_and_prior_sales_match_by_issuer_owner_date_quantity(self):
        f144, f4, owners = fixtures()
        rows, summary = build_crosswalk(f144, f4, owners)
        self.assertEqual(len(rows), 2)
        self.assertEqual(summary["matched_proposed_sales"], 1)
        self.assertEqual(summary["matched_prior_sales"], 1)
        proposed = next(x for x in rows if x["form144_event_role"] == "PROPOSED_SALE")
        self.assertEqual(proposed["availability_relation"], "FORM144_ACCEPTED_BEFORE_FORM4_ACCEPTANCE_EXECUTION_TIME_UNKNOWN")
        self.assertEqual(proposed["economic_context_class"], "EXERCISE_OR_TAX_CONTEXT_MENTIONED")
        self.assertFalse(proposed["signal_eligible"])

    def test_form144a_is_not_counted_as_a_new_proposed_sale(self):
        f144, f4, owners = fixtures()
        f144[0]["form"] = "144/A"
        rows, summary = build_crosswalk(f144, f4, owners)
        self.assertEqual(summary["matched_proposed_sales"], 0)
        self.assertEqual(summary["matched_prior_sales"], 1)

    def test_multi_owner_filing_is_quarantined(self):
        f144, f4, owners = fixtures("2", "MULTI_OWNER_FILING_GRAIN_ONLY_NO_LINE_LINK")
        rows, summary = build_crosswalk(f144, f4, owners)
        self.assertEqual(rows, [])
        self.assertEqual(summary["multi_owner_accessions_quarantined"], 1)

    def test_wrong_owner_cik_does_not_match(self):
        f144, f4, owners = fixtures(owner_cik="0000000003")
        rows, _ = build_crosswalk(f144, f4, owners)
        self.assertEqual(rows, [])

    def test_wrong_owner_name_does_not_match(self):
        f144, f4, owners = fixtures(owner_name="Someone Else")
        rows, _ = build_crosswalk(f144, f4, owners)
        self.assertEqual(rows, [])

    def test_ambiguous_transaction_candidates_are_quarantined(self):
        f144, f4, owners = fixtures()
        f4.append(dict(f4[0], accession="4-B", row_index="1"))
        owners.append(dict(owners[0], accession="4-B"))
        rows, summary = build_crosswalk(f144, f4, owners)
        self.assertEqual(summary["ambiguous_form144_events_quarantined"], 1)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["form144_event_role"], "PRIOR_SALE_HISTORY")

    def test_split_form4_sale_rows_aggregate_to_form144_quantity_and_gross_value(self):
        f144, f4, owners = fixtures()
        f4[0]["shares_numeric"] = "40"
        f4[0]["price_per_share_numeric"] = "4"
        f4.insert(1, dict(f4[0], row_index="3", shares_numeric="60", price_per_share_numeric="6"))
        rows, summary = build_crosswalk(f144, f4, owners)
        proposed = next(x for x in rows if x["form144_event_role"] == "PROPOSED_SALE")
        self.assertEqual(proposed["shares"], "100")
        self.assertEqual(proposed["form4_calculated_gross_value"], "520")
        self.assertEqual(proposed["form4_transaction_row_count"], 2)
        self.assertEqual(proposed["form4_table_type"], "non_derivative")
        self.assertEqual(proposed["form4_transaction_row_indices"], '["1","3"]')
        self.assertEqual(summary["form4_split_sale_groups"], 1)
        self.assertFalse(proposed["signal_eligible"])

    def test_different_form4_transaction_tables_are_not_aggregated(self):
        f144, f4, owners = fixtures()
        f4[0]["shares_numeric"] = "40"
        f4[0]["price_per_share_numeric"] = "4"
        f4.insert(1, dict(
            f4[0],
            row_index="3",
            table_type="derivative",
            shares_numeric="60",
            price_per_share_numeric="6",
        ))
        rows, summary = build_crosswalk(f144, f4, owners)
        self.assertEqual(summary["matched_proposed_sales"], 0)
        self.assertFalse(any(x["form144_event_role"] == "PROPOSED_SALE" for x in rows))

    def test_transaction_footnote_10b5_flag_is_merged_into_context(self):
        f144, f4, owners = fixtures()
        owners[0]["remarks_flags_json"] = "{}"
        f4[0]["footnote_flags_json"] = '{"rule_10b5_1_mention":true}'
        rows, _ = build_crosswalk(f144, f4, owners)
        proposed = next(x for x in rows if x["form144_event_role"] == "PROPOSED_SALE")
        self.assertEqual(proposed["economic_context_class"], "RULE_10B5_1_MENTIONED")
        self.assertEqual(
            proposed["form4_transaction_footnote_flags_json"],
            '{"rule_10b5_1_mention":true}',
        )
        self.assertEqual(
            proposed["form4_combined_context_flags_json"],
            '{"rule_10b5_1_mention":true}',
        )

    def test_anet_2026_11_25_split_sale_reconciles_with_single_owner_sidecar(self):
        f144 = [{
            "parse_status": "parsed",
            "form": "144",
            "detail_section": "securities_information",
            "accession": "0001959173-26-008303",
            "issuer_cik": "0001596532",
            "issuer_name": "Arista Networks, Inc.",
            "filer_cik": "0001605809",
            "seller_name": "Ullal Jayshree",
            "approx_sale_date_iso": "2026-11-25",
            "proposed_units_numeric": "13811",
            "security_class": "Common Stock",
            "aggregate_market_value_numeric": "2182626.91",
            "submission_acceptance_utc": "2026-11-25T15:15:24Z",
            "first_seen_interval_upper_bound_utc": "2026-11-25T20:14:35Z",
            "plan_adoption_dates_json": '["11/14/2025"]',
        }]
        quantities = [3810, 4266, 3347, 2058, 330]
        prices = ["156.7725", "157.6951", "158.6183", "159.7418", "160.4606"]
        f4 = [{
            "detail_type": "transaction_row",
            "parse_status": "parsed",
            "accession": "0001596532-26-000299",
            "issuer_cik": "0001596532",
            "issuer_name": "Arista Networks, Inc.",
            "table_type": "non_derivative",
            "row_index": str(index),
            "transaction_date": "2026-11-25",
            "transaction_code": "S",
            "acquired_disposed_code": "D",
            "shares_numeric": str(quantity),
            "price_per_share_numeric": price,
            "security_title": "Common Stock",
            "footnote_flags_json": '{"rule_10b5_1_mention":true}',
            "acceptance_datetime_utc": "2026-11-27T20:40:30Z",
            "first_seen_interval_upper_bound_utc": "2026-11-28T02:45:07Z",
        } for index, (quantity, price) in enumerate(zip(quantities, prices), start=1)]
        owners = [{
            "accession": "0001596532-26-000299",
            "reporting_owner_count": "1",
            "owner_cik": "0001605809",
            "owner_name": "Ullal Jayshree",
            "line_owner_link_status": "SINGLE_REPORTING_OWNER_FILING_GRAIN_ONLY",
            "parse_status": "parsed",
            "remarks_flags_json": "{}",
        }]
        rows, summary = build_crosswalk(f144, f4, owners)
        self.assertEqual(summary["matched_proposed_sales"], 1)
        match = rows[0]
        self.assertEqual(match["shares"], "13811")
        self.assertEqual(match["form4_transaction_row_count"], 5)
        self.assertEqual(match["form4_calculated_gross_value"], "2182626.5941")
        self.assertEqual(match["value_difference"], "0.3159")
        self.assertEqual(match["economic_context_class"], "RULE_10B5_1_MENTIONED")
        self.assertTrue(match["form144_10b5_plan_date_present"])
        self.assertEqual(match["availability_relation"], "FORM144_ACCEPTED_BEFORE_FORM4_ACCEPTANCE_EXECUTION_TIME_UNKNOWN")
        self.assertFalse(match["signal_eligible"])
        self.assertFalse(match["historical_f80_membership_verified"])

    def test_life360_2026_11_24_split_sale_reconciles_as_compensation_context(self):
        f144 = [{
            "parse_status": "parsed",
            "form": "144",
            "detail_section": "securities_information",
            "accession": "0001959173-26-008283",
            "issuer_cik": "0001581760",
            "issuer_name": "Life360, Inc.",
            "filer_cik": "0001932498",
            "seller_name": "Hulls Chris",
            "approx_sale_date_iso": "2026-11-24",
            "proposed_units_numeric": "130000",
            "security_class": "Common",
            "aggregate_market_value_numeric": "5299406.98",
            "submission_acceptance_utc": "2026-11-24T21:16:58Z",
            "first_seen_interval_upper_bound_utc": "2026-11-25T01:08:13Z",
            "plan_adoption_dates_json": "[]",
        }]
        f4 = [
            {
                "detail_type": "transaction_row",
                "parse_status": "parsed",
                "accession": "0001581760-26-000191",
                "issuer_cik": "0001581760",
                "issuer_name": "Life360, Inc.",
                "table_type": "non_derivative",
                "row_index": "2",
                "transaction_date": "2026-11-24",
                "transaction_code": "S",
                "acquired_disposed_code": "D",
                "shares_numeric": "104517",
                "price_per_share_numeric": "40.61",
                "security_title": "Common Stock",
                "footnote_flags_json": '{"compensation_or_vesting_mention":true}',
                "acceptance_datetime_utc": "2026-11-25T23:19:19Z",
                "first_seen_interval_upper_bound_utc": "2026-11-26T05:08:30Z",
            },
            {
                "detail_type": "transaction_row",
                "parse_status": "parsed",
                "accession": "0001581760-26-000191",
                "issuer_cik": "0001581760",
                "issuer_name": "Life360, Inc.",
                "table_type": "non_derivative",
                "row_index": "3",
                "transaction_date": "2026-11-24",
                "transaction_code": "S",
                "acquired_disposed_code": "D",
                "shares_numeric": "25483",
                "price_per_share_numeric": "41.56",
                "security_title": "Common Stock",
                "footnote_flags_json": '{"compensation_or_vesting_mention":true}',
                "acceptance_datetime_utc": "2026-11-25T23:19:19Z",
                "first_seen_interval_upper_bound_utc": "2026-11-26T05:08:30Z",
            },
        ]
        owners = [{
            "accession": "0001581760-26-000191",
            "reporting_owner_count": "1",
            "owner_cik": "0001932498",
            "owner_name": "Hulls Chris",
            "line_owner_link_status": "SINGLE_REPORTING_OWNER_FILING_GRAIN_ONLY",
            "parse_status": "parsed",
            "remarks_flags_json": "{}",
        }]
        rows, summary = build_crosswalk(f144, f4, owners)
        self.assertEqual(summary["matched_proposed_sales"], 1)
        match = rows[0]
        self.assertEqual(match["shares"], "130000")
        self.assertEqual(match["form4_transaction_row_count"], 2)
        self.assertEqual(match["form4_calculated_gross_value"], "5303508.85")
        self.assertEqual(match["value_difference"], "-4101.87")
        self.assertEqual(match["economic_context_class"], "COMPENSATION_OR_VESTING_CONTEXT_MENTIONED")
        self.assertFalse(match["form144_10b5_plan_date_present"])
        self.assertFalse(match["signal_eligible"])

    def test_option_cashless_context_is_not_misclassified_as_open_market(self):
        f144, f4, owners = fixtures()
        owners[0]["remarks_flags_json"] = "{}"
        f4[0]["footnote_flags_json"] = '{"option_or_cashless_mention":true}'
        rows, _ = build_crosswalk(f144, f4, owners)
        proposed = next(x for x in rows if x["form144_event_role"] == "PROPOSED_SALE")
        self.assertEqual(proposed["economic_context_class"], "OPTION_OR_CASHLESS_CONTEXT_MENTIONED")

    def test_form144_dedicated_plan_date_is_preserved_and_classified(self):
        f144, f4, owners = fixtures()
        f144[0]["plan_adoption_dates_json"] = '["11/14/2025"]'
        f144[1]["plan_adoption_dates_json"] = '["11/14/2025"]'
        owners[0]["remarks_flags_json"] = "{}"
        f4[0]["footnote_flags_json"] = "{}"
        rows, _ = build_crosswalk(f144, f4, owners)
        proposed = next(x for x in rows if x["form144_event_role"] == "PROPOSED_SALE")
        self.assertEqual(proposed["form144_plan_adoption_dates_json"], '["11/14/2025"]')
        self.assertTrue(proposed["form144_10b5_plan_date_present"])
        self.assertEqual(proposed["economic_context_class"], "RULE_10B5_1_MENTIONED")
        prior = next(x for x in rows if x["form144_event_role"] == "PRIOR_SALE_HISTORY")
        self.assertEqual(prior["form144_plan_adoption_dates_json"], "[]")
        self.assertFalse(prior["form144_10b5_plan_date_present"])

    def test_one_form4_transaction_cannot_be_reused_for_two_form144_rows(self):
        f144, f4, owners = fixtures()
        f144.append(dict(f144[0], accession="144-B"))
        rows, summary = build_crosswalk(f144, f4, owners)
        self.assertEqual(summary["ambiguous_transaction_reuse_quarantined"], 1)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["form144_event_role"], "PRIOR_SALE_HISTORY")

    def test_missing_form144_acceptance_is_counted_separately(self):
        f144, f4, owners = fixtures()
        f144[0]["submission_acceptance_utc"] = ""
        rows, summary = build_crosswalk(f144, f4, owners)
        audit = summary["acceptance_clock_audit"]
        self.assertEqual(audit["proposed_sale_rows"], 1)
        self.assertEqual(audit["missing_form144_acceptance_rows"], 1)
        self.assertEqual(audit["missing_form144_acceptance_accessions"], ["144-A"])
        self.assertEqual(audit["missing_form4_acceptance_rows"], 0)
        self.assertEqual(audit["unresolved_acceptance_clock_rows"], 1)
        proposed = next(x for x in rows if x["form144_event_role"] == "PROPOSED_SALE")
        self.assertEqual(proposed["availability_relation"], "ACCEPTANCE_CLOCK_UNRESOLVED")

    def test_acceptance_reconciliation_recovers_missing_form144_clock_without_signal_promotion(self):
        f144, f4, owners = fixtures()
        f144[0]["submission_acceptance_utc"] = ""
        reconciliation = [{
            "accession": "144-A",
            "acceptance_utc": "2026-11-19T20:00:00Z",
            "acceptance_source": "SEC_filing_detail_index",
            "first_seen_at_utc": "2026-11-19T22:00:00Z",
            "public_availability_certified": "False",
            "signal_eligible": "False",
            "reconciliation_run_id": "123",
        }]
        rows, summary = build_crosswalk(f144, f4, owners, reconciliation)
        proposed = next(x for x in rows if x["form144_event_role"] == "PROPOSED_SALE")
        self.assertEqual(proposed["form144_acceptance_utc"], "2026-11-19T20:00:00Z")
        self.assertEqual(proposed["form144_acceptance_source"], "SEC_filing_detail_index")
        self.assertEqual(proposed["form144_acceptance_reconciliation_run_id"], "123")
        self.assertTrue(proposed["form144_acceptance_recovered_from_reconciliation"])
        self.assertEqual(proposed["form144_public_availability_certified"], "False")
        self.assertEqual(proposed["availability_relation"], "FORM144_ACCEPTED_BEFORE_FORM4_ACCEPTANCE_EXECUTION_TIME_UNKNOWN")
        self.assertFalse(proposed["signal_eligible"])
        self.assertEqual(summary["acceptance_clock_audit"]["missing_form144_acceptance_rows"], 0)
        self.assertEqual(summary["acceptance_clock_audit"]["unresolved_acceptance_clock_rows"], 0)
        self.assertEqual(summary["acceptance_reconciliation"]["form144_sale_events_acceptance_recovered"], 1)
        self.assertEqual(summary["acceptance_reconciliation"]["public_availability_certified_sale_events"], 0)
        self.assertEqual(summary["acceptance_reconciliation"]["signal_eligible_reconciliation_accessions"], 0)

    def test_conflicting_form144_acceptance_reconciliation_fails_closed(self):
        f144, f4, owners = fixtures()
        reconciliation = [{
            "accession": "144-A",
            "acceptance_utc": "2026-11-19T21:00:00Z",
            "acceptance_source": "SEC_filing_detail_index",
            "first_seen_at_utc": "2026-11-19T22:00:00Z",
        }]
        with self.assertRaisesRegex(ValueError, "acceptance_reconciliation_conflict"):
            build_crosswalk(f144, f4, owners, reconciliation)

    def test_duplicate_form144_acceptance_reconciliation_accession_fails_closed(self):
        f144, f4, owners = fixtures()
        reconciliation = [{
            "accession": "144-A",
            "acceptance_utc": "2026-11-19T20:00:00Z",
            "acceptance_source": "SEC_filing_detail_index",
            "first_seen_at_utc": "2026-11-19T22:00:00Z",
        }]
        with self.assertRaisesRegex(ValueError, "duplicate_acceptance_reconciliation_accession"):
            build_crosswalk(f144, f4, owners, reconciliation + reconciliation)

    def test_missing_form4_acceptance_is_counted_separately(self):
        f144, f4, owners = fixtures()
        f4[0]["acceptance_datetime_utc"] = ""
        rows, summary = build_crosswalk(f144, f4, owners)
        audit = summary["acceptance_clock_audit"]
        self.assertEqual(audit["missing_form144_acceptance_rows"], 0)
        self.assertEqual(audit["missing_form4_acceptance_rows"], 1)
        self.assertEqual(audit["missing_form4_acceptance_accessions"], ["4-A"])
        self.assertEqual(audit["unresolved_acceptance_clock_rows"], 1)
        proposed = next(x for x in rows if x["form144_event_role"] == "PROPOSED_SALE")
        self.assertEqual(proposed["availability_relation"], "ACCEPTANCE_CLOCK_UNRESOLVED")

    def test_no_owner_sidecar_cannot_create_a_match(self):
        f144, f4, _ = fixtures()
        rows, summary = build_crosswalk(f144, f4, [])
        self.assertEqual(rows, [])
        self.assertEqual(summary["signal_eligible_matches"], 0)

if __name__ == "__main__":
    unittest.main()
