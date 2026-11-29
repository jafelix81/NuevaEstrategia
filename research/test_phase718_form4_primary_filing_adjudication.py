from __future__ import annotations

import gzip
import io
import json
import unittest
import zipfile
import zlib
from collections import Counter

from research import phase718_form4_primary_filing_adjudication as p


ACCESSION = "0000123456-26-000001"
XML = b"""<?xml version="1.0" encoding="UTF-8"?>
<ownershipDocument>
  <issuer>
    <issuerCik>0000123456</issuerCik>
    <issuerName>Example Issuer</issuerName>
    <issuerTradingSymbol>XYZ</issuerTradingSymbol>
  </issuer>
  <reportingOwner><reportingOwnerId><rptOwnerCik>0000000001</rptOwnerCik></reportingOwnerId></reportingOwner>
  <nonDerivativeTable>
    <nonDerivativeTransaction>
      <securityTitle><value>Common Stock</value></securityTitle>
      <transactionDate><value>2026-01-02</value></transactionDate>
      <transactionCoding><transactionCode>P</transactionCode></transactionCoding>
      <transactionAmounts>
        <transactionShares><value>100</value><footnoteId id="F1"/></transactionShares>
        <transactionPricePerShare><value>10.00</value><footnoteId id="F2"/></transactionPricePerShare>
        <transactionAcquiredDisposedCode><value>A</value><footnoteId id="F3"/></transactionAcquiredDisposedCode>
      </transactionAmounts>
      <postTransactionAmounts><sharesOwnedFollowingTransaction><value>100</value></sharesOwnedFollowingTransaction></postTransactionAmounts>
      <ownershipNature><directOrIndirectOwnership><value>D</value></directOrIndirectOwnership></ownershipNature>
    </nonDerivativeTransaction>
  </nonDerivativeTable>
  <footnotes>
    <footnote id="F1">Shares purchased in the open market.</footnote>
    <footnote id="F2">Weighted average purchase price.</footnote>
  </footnotes>
  <remarks>Purchase disclosed after the transaction.</remarks>
</ownershipDocument>
"""


def make_zip(transaction_date: str = "02-JAN-2026") -> bytes:
    tables = {
        "SUBMISSION.tsv": (
            "ACCESSION_NUMBER\tDOCUMENT_TYPE\tFILING_DATE\tISSUERCIK\tISSUERNAME\tISSUERTRADINGSYMBOL\tAFF10B5ONE\n"
            f"{ACCESSION}\t4\t02-JAN-2026\t0000123456\tExample Issuer\tXYZ\t0\n"
        ),
        "REPORTINGOWNER.tsv": (
            "ACCESSION_NUMBER\tRPTOWNERCIK\n"
            f"{ACCESSION}\t0000000001\n"
        ),
        "NONDERIV_TRANS.tsv": (
            "ACCESSION_NUMBER\tNONDERIV_TRANS_SK\tTRANS_FORM_TYPE\tTRANS_CODE\tTRANS_ACQUIRED_DISP_CD\tTRANS_DATE\tTRANS_SHARES\tTRANS_PRICEPERSHARE\tSECURITY_TITLE\tDIRECT_INDIRECT_OWNERSHIP\tTRANS_SHARES_FN\tTRANS_PRICEPERSHARE_FN\tTRANS_ACQUIRED_DISP_CD_FN\n"
            f"{ACCESSION}\t1\t4\tP\tA\t{transaction_date}\t100\t10.00\tCommon Stock\tD\tF1\tF2\tF3\n"
        ),
        "FOOTNOTES.tsv": (
            "ACCESSION_NUMBER\tFOOTNOTE_ID\tFOOTNOTE_TXT\n"
            f"{ACCESSION}\tF1\tShares purchased in the open market.\n"
            f"{ACCESSION}\tF2\tWeighted average purchase price.\n"
            f"{ACCESSION}\tF3\tTransaction acquired.\n"
        ),
    }
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, value in tables.items():
            archive.writestr(name, value)
    return buffer.getvalue()


class Phase718Tests(unittest.TestCase):
    def test_accession_url_uses_issuer_cik_and_canonical_filename(self):
        self.assertEqual(
            p.accession_submission_url(ACCESSION),
            "https://www.sec.gov/Archives/edgar/data/123456/000012345626000001/0000123456-26-000001.txt",
        )

    def test_submission_url_uses_issuer_cik_when_prefix_differs(self):
        url = p.accession_submission_url("0000999999-26-000001", "0000123456")
        self.assertEqual(
            url,
            "https://www.sec.gov/Archives/edgar/data/123456/000099999926000001/0000999999-26-000001.txt",
        )

    def test_invalid_accession_rejected(self):
        with self.assertRaises(ValueError):
            p.accession_submission_url("bad")

    def test_http_body_identity_is_unchanged(self):
        payload = b"<ownershipDocument/>"
        self.assertEqual(p.decode_http_body(payload, None), payload)
        self.assertEqual(p.decode_http_body(payload, "identity"), payload)

    def test_http_body_gzip_is_decompressed(self):
        payload = b"<ownershipDocument/>"
        self.assertEqual(p.decode_http_body(gzip.compress(payload), "gzip"), payload)

    def test_http_body_zlib_deflate_is_decompressed(self):
        payload = b"<ownershipDocument/>"
        self.assertEqual(p.decode_http_body(zlib.compress(payload), "deflate"), payload)

    def test_http_body_raw_deflate_is_decompressed(self):
        payload = b"<ownershipDocument/>"
        compressor = zlib.compressobj(wbits=-zlib.MAX_WBITS)
        encoded = compressor.compress(payload) + compressor.flush()
        self.assertEqual(p.decode_http_body(encoded, "deflate"), payload)

    def test_unsupported_http_content_encoding_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "unsupported_http_content_encoding"):
            p.decode_http_body(b"payload", "br")

    def test_http_body_multiple_encodings_are_decoded_in_reverse_order(self):
        payload = b"<ownershipDocument/>"
        encoded = zlib.compress(gzip.compress(payload))
        self.assertEqual(p.decode_http_body(encoded, "gzip, deflate"), payload)

    def test_bulk_xml_fingerprint_equivalence(self):
        bulk = {
            "TRANS_DATE": "02-JAN-2026", "TRANS_CODE": "P",
            "TRANS_ACQUIRED_DISP_CD": "A", "TRANS_SHARES": "100.000",
            "TRANS_PRICEPERSHARE": "$10.00", "SECURITY_TITLE": "Common Stock",
            "DIRECT_INDIRECT_OWNERSHIP": "D",
        }
        xml = {
            "transaction_date": "2026-01-02", "transaction_code": "P",
            "acquired_disposed": "A", "shares": "100",
            "price": "10", "security_title": "Common Stock",
            "direct_indirect": "D",
        }
        self.assertEqual(p.row_fingerprint(bulk, "bulk"), p.row_fingerprint(xml, "xml"))

    def test_bucket_rules_are_mentions_only_and_mutually_exclusive(self):
        self.assertEqual(
            p.bucket_from_flags(True, {"open_market_mention": True, "private_purchase_or_placement_mention": True}),
            "BOTH_OPEN_MARKET_AND_PRIVATE",
        )
        self.assertEqual(
            p.bucket_from_flags(True, {"open_market_mention": True, "private_purchase_or_placement_mention": False}),
            "OPEN_MARKET_ONLY",
        )
        self.assertEqual(
            p.bucket_from_flags(True, {"open_market_mention": False, "private_purchase_or_placement_mention": False, "trust_mention": True}),
            "OTHER_CONTEXT_MENTION",
        )
        self.assertEqual(p.bucket_from_flags(True, {}), "REFERENCED_NO_TARGET_KEYWORD")
        self.assertEqual(p.bucket_from_flags(False, {}), "NO_FOOTNOTE_REFERENCE")

    def test_xml_reference_field_mapping(self):
        root = p.ET.fromstring(XML)
        row = p.direct_children(p.direct_child(root, "nonDerivativeTable"), "nonDerivativeTransaction")[0]
        refs = p.extract_xml_refs(row)
        self.assertEqual(
            {(x["bulk_field"], x["footnote_id"]) for x in refs},
            {("TRANS_SHARES_FN", "F1"), ("TRANS_PRICEPERSHARE_FN", "F2"), ("TRANS_ACQUIRED_DISP_CD_FN", "F3")},
        )
        self.assertTrue(all(x["bulk_field"] != "UNMAPPED_XML_FIELD" for x in refs))

    def test_primary_xml_parser_preserves_transaction_vs_context_mentions(self):
        parsed = p.parse_ownership_xml(XML)
        self.assertEqual(parsed["issuer_cik"], "0000123456")
        self.assertEqual(parsed["issuer_symbol"], "XYZ")
        self.assertEqual(parsed["owner_count"], 1)
        self.assertEqual(parsed["p_a_row_count"], 1)
        self.assertTrue(parsed["transaction_field_flags"]["open_market_mention"])
        self.assertFalse(parsed["context_field_flags"].get("open_market_mention", False))
        self.assertFalse(parsed["remarks_flags"].get("open_market_mention", False))
        self.assertFalse(parsed["footnote_text_persisted"])
        self.assertFalse(parsed["remarks_text_persisted"])
        self.assertNotIn("Shares purchased in the open market.", str(parsed))

    def test_transactioncoding_container_footnote_is_xml_only_transaction_field(self):
        raw = XML.replace(
            b"<transactionCode>P</transactionCode>",
            b"<transactionCode>P</transactionCode><footnoteId id=\"F5\"/>",
        ).replace(
            b"Shares purchased in the open market.",
            b"Ordinary transaction detail.",
        ).replace(
            b"<footnote id=\"F1\">",
            b"<footnote id=\"F5\">Open market purchase.\n</footnote><footnote id=\"F1\">",
        )
        parsed = p.parse_ownership_xml(raw)
        self.assertEqual(
            parsed["xml_only_field_reference_counter"].get("XML_ONLY_FIELD:TRANSACTION_CODING"),
            1,
        )
        self.assertEqual(parsed["unmapped_xml_field_reference_counter"], {})
        self.assertTrue(parsed["transaction_field_flags"]["open_market_mention"])
        self.assertFalse(parsed["context_field_flags"]["open_market_mention"])

    def test_footnote_field_mismatch_diagnostics_omit_footnote_ids(self):
        fingerprint = ("2026-01-02", "P", "A", "100", "10", "COMMON STOCK", "D")
        candidate = {
            "bulk_rows": [{"fingerprint": fingerprint, "normalized_fields": {}}],
            "bulk_ref_counter": Counter({
                (fingerprint, "TRANS_SHARES_FN", "F1"): 1,
                (fingerprint, "TRANS_PRICEPERSHARE_FN", "F2"): 1,
            }),
            "bulk_ref_field_id_counter": Counter({
                ("TRANS_SHARES_FN", "F1"): 1,
                ("TRANS_PRICEPERSHARE_FN", "F2"): 1,
            }),
            "bulk_after_filing_rows": 0, "filing_date": "2026-01-01",
            "bulk_bucket": "OTHER_CONTEXT_MENTION", "bulk_pa_rows": 1,
            "owner_count": 1, "aff10b5one": "FALSE",
            "issuer_cik": "0000123456", "issuer_symbol": "XYZ",
        }
        primary = {
            "p_a_rows": [{"fingerprint": fingerprint, "normalized_fields": {},
                          "transaction_date": "2026-01-02"}],
            "bulk_field_reference_counter": Counter({
                (fingerprint, "TRANS_SHARES_FN", "F1"): 1,
                (fingerprint, "TRANS_PRICEPERSHARE_FN", "F3"): 1,
            }),
            "bulk_field_reference_field_id_counter": Counter({
                ("TRANS_SHARES_FN", "F1"): 1,
                ("TRANS_PRICEPERSHARE_FN", "F3"): 1,
            }),
            "xml_only_field_reference_counter": Counter(),
            "unmapped_xml_field_reference_counter": Counter(),
            "all_flags": {}, "transaction_field_flags": {}, "context_field_flags": {},
            "remarks_flags": {}, "issuer_cik": "0000123456", "issuer_symbol": "XYZ",
            "owner_count": 1, "aff10b5one": "FALSE", "unique_footnote_text_hashes": [],
        }
        result = p.compare_primary_to_bulk(candidate, primary)
        self.assertEqual(result["bulk_xml_footnote_reference_field_id_mismatch_fields"], ["TRANS_PRICEPERSHARE_FN"])
        self.assertEqual(
            result["bulk_xml_footnote_reference_field_id_mismatch_counts"]["TRANS_PRICEPERSHARE_FN"],
            {
                "bulk_reference_instances": 1,
                "xml_reference_instances": 1,
                "bulk_extra_reference_instances": 1,
                "xml_extra_reference_instances": 1,
            },
        )
        serialized = json.dumps(result)
        self.assertNotIn("F2", serialized)
        self.assertNotIn("F3", serialized)

    def test_numeric_precision_diagnostics_use_non_numeric_key_groups(self):
        key = {
            "transaction_date": "2026-01-02", "transaction_code": "P",
            "acquired_disposed": "A", "security_title": "COMMON STOCK",
            "direct_indirect": "D",
        }
        bulk_rows = [
            {"normalized_fields": {**key, "price": "10.1234", "shares": "100.123"}},
            {"normalized_fields": {**key, "price": "11.5678", "shares": "200.123"}},
        ]
        xml_rows = [
            {"normalized_fields": {**key, "price": "10.12", "shares": "100.12"}},
            {"normalized_fields": {**key, "price": "11.57", "shares": "200.12"}},
        ]
        result = p.numeric_precision_diagnostics(bulk_rows, xml_rows)
        self.assertTrue(result["non_numeric_key_multiset_match"])
        self.assertEqual(result["groups_compared"], 1)
        self.assertEqual(result["price_group_mismatches"], 1)
        self.assertEqual(result["price_rounding_group_matches_by_dp"]["2"], 1)
        self.assertEqual(result["shares_group_mismatches"], 1)
        self.assertEqual(result["shares_rounding_group_matches_by_dp"]["2"], 1)
        self.assertEqual(result["price_sorted_abs_diff_summary"]["count"], 2)
        self.assertNotIn("10.1234", json.dumps(result))

    def test_xml_only_transaction_code_footnote_is_separated_from_bulk_columns(self):
        raw = XML.replace(
            b"<transactionCode>P</transactionCode>",
            b"<transactionCode><value>P</value><footnoteId id=\"F4\"/></transactionCode>",
        ).replace(
            b"<footnote id=\"F1\">",
            b"<footnote id=\"F4\">Open market purchase.\n</footnote><footnote id=\"F1\">",
        )
        parsed = p.parse_ownership_xml(raw)
        self.assertEqual(
            parsed["xml_only_field_reference_counter"].get("XML_ONLY_FIELD:TRANSACTION_CODE"),
            1,
        )
        self.assertEqual(parsed["unmapped_xml_field_reference_counter"], {})
        self.assertNotIn(
            ("XML_ONLY_FIELD:TRANSACTION_CODE", "F4"),
            parsed["bulk_field_reference_field_id_counter"],
        )
        self.assertTrue(parsed["transaction_field_flags"]["open_market_mention"])

    def test_field_level_diagnostics_identify_only_mismatched_field(self):
        base = {
            "transaction_date": "2026-01-02", "transaction_code": "P",
            "acquired_disposed": "A", "shares": "100", "price": "10",
            "security_title": "COMMON STOCK", "direct_indirect": "D",
        }
        bulk = {**base}
        xml = {**base, "price": "11"}
        candidate = {
            "bulk_rows": [{"fingerprint": tuple(base.values()), "normalized_fields": base}],
            "bulk_ref_counter": Counter(),
            "bulk_ref_field_id_counter": Counter(),
            "bulk_after_filing_rows": 0, "filing_date": "2026-01-01",
            "bulk_bucket": "NO_FOOTNOTE_REFERENCE", "bulk_pa_rows": 1,
            "owner_count": 1, "aff10b5one": "FALSE",
            "issuer_cik": "0000123456", "issuer_symbol": "XYZ",
        }
        primary = {
            "p_a_rows": [{"fingerprint": tuple(xml.values()), "normalized_fields": xml,
                          "transaction_date": "2026-01-02"}],
            "bulk_field_reference_counter": Counter(),
            "bulk_field_reference_field_id_counter": Counter(),
            "xml_only_field_reference_counter": Counter(),
            "unmapped_xml_field_reference_counter": Counter(),
            "all_flags": {}, "transaction_field_flags": {}, "context_field_flags": {},
            "remarks_flags": {}, "issuer_cik": "0000123456", "issuer_symbol": "XYZ",
            "owner_count": 1, "aff10b5one": "FALSE", "unique_footnote_text_hashes": [],
        }
        result = p.compare_primary_to_bulk(candidate, primary)
        self.assertEqual(result["bulk_xml_field_mismatch_names"], ["price"])
        self.assertFalse(result["all_individual_field_multisets_match"])

    def test_after_filing_date_confirmation_is_independent_of_row_identity(self):
        candidate = {
            "bulk_rows": [{"fingerprint": ("bulk",), "normalized_fields": {}}],
            "bulk_ref_counter": Counter(),
            "bulk_ref_field_id_counter": Counter(),
            "bulk_after_filing_rows": 1, "filing_date": "2026-01-01",
            "bulk_bucket": "NO_FOOTNOTE_REFERENCE", "bulk_pa_rows": 1,
            "owner_count": 1, "aff10b5one": "FALSE",
            "issuer_cik": "0000123456", "issuer_symbol": "XYZ",
        }
        primary = {
            "p_a_rows": [{"fingerprint": ("xml",), "normalized_fields": {},
                          "transaction_date": "2026-01-02"}],
            "bulk_field_reference_counter": Counter(),
            "bulk_field_reference_field_id_counter": Counter(),
            "xml_only_field_reference_counter": Counter(),
            "unmapped_xml_field_reference_counter": Counter(),
            "all_flags": {}, "transaction_field_flags": {}, "context_field_flags": {},
            "remarks_flags": {}, "issuer_cik": "0000123456", "issuer_symbol": "XYZ",
            "owner_count": 1, "aff10b5one": "FALSE", "unique_footnote_text_hashes": [],
        }
        result = p.compare_primary_to_bulk(candidate, primary)
        self.assertTrue(result["after_filing_date_count_match"])
        self.assertTrue(result["after_filing_anomaly_confirmed_in_primary_xml"])
        self.assertFalse(result["after_filing_row_identity_reconciled"])

    def test_bulk_archive_candidate_builder_and_date_anomaly(self):
        candidates = p.build_accession_candidates("2026Q1", make_zip())
        self.assertEqual(list(candidates), [ACCESSION])
        item = candidates[ACCESSION]
        self.assertEqual(item["bulk_pa_rows"], 1)
        self.assertEqual(item["bulk_bucket"], "OPEN_MARKET_ONLY")
        self.assertEqual(item["owner_count"], 1)
        self.assertEqual(item["bulk_after_filing_rows"], 0)
        self.assertEqual(item["bulk_unresolved_or_ambiguous_footnote_refs"], 0)

    def test_bulk_builder_flags_after_filing_date(self):
        payload = make_zip("03-JAN-2026")
        candidates = p.build_accession_candidates("2026Q1", payload)
        self.assertEqual(candidates[ACCESSION]["bulk_after_filing_rows"], 1)

    def test_deterministic_sample_is_stable_and_unique(self):
        base = {
            "accession": ACCESSION, "quarter": "2026Q1", "owner_count": 1,
            "aff10b5one": "FALSE", "bulk_bucket": "OPEN_MARKET_ONLY",
            "bulk_after_filing_rows": 0, "sample_reasons": [],
        }
        candidates = {"2026Q3": {ACCESSION: {**base, "quarter": "2026Q3"}}}
        first = p.select_sample(candidates)
        second = p.select_sample(candidates)
        self.assertEqual(first, second)
        self.assertEqual(len(first), 1)
        self.assertIn("OPEN_MARKET_ONLY", first[0]["sample_reasons"])

    def test_anomaly_reason_can_overlap_primary_stratum(self):
        base = {
            "accession": ACCESSION, "quarter": "2026Q1", "owner_count": 1,
            "aff10b5one": "FALSE", "bulk_bucket": "OPEN_MARKET_ONLY",
            "bulk_after_filing_rows": 1, "sample_reasons": [],
        }
        selected = p.select_sample({"2026Q3": {ACCESSION: {**base, "quarter": "2026Q3"}}})
        self.assertEqual(len(selected), 1)
        self.assertIn("OPEN_MARKET_ONLY", selected[0]["sample_reasons"])
        self.assertIn("AFTER_FILING_DATE", selected[0]["sample_reasons"])

    def test_validation_rejects_duplicate_accessions(self):
        result = {
            "phase": 718, "source": {"quarter_count": len(p.SAMPLE_QUARTERS)},
            "sample": [{"accession": ACCESSION}, {"accession": ACCESSION}],
            "controls": {
                "p_code_treated_as_open_market_proof": False,
                "footnote_mentions_treated_as_truth_or_polarity": False,
                "remarks_mentions_treated_as_truth_or_polarity": False,
                "transaction_date_used_as_public_availability": False,
                "acceptance_datetime_treated_as_exact_first_public_receipt": False,
                "multi_owner_transactions_attributed_to_individual_owner": False,
                "historical_f80_membership_inferred_from_current_symbol": False,
                "returns_tested": False, "alpha_tested": False,
                "chronological_oos_tested": False, "bootstrap_loo_tested": False,
                "holdout_used": False, "signal_promoted": False,
                "production_changed": False, "f80_baseline_frozen": True,
                "data_spend_usd": 0,
            },
        }
        with self.assertRaises(ValueError):
            p.validate_result(result)

    def test_validation_rejects_raw_footnote_text(self):
        result = {
            "phase": 718, "source": {"quarter_count": len(p.SAMPLE_QUARTERS)},
            "sample": [{"accession": ACCESSION, "footnote_text": "private text"}],
            "controls": {
                "p_code_treated_as_open_market_proof": False,
                "footnote_mentions_treated_as_truth_or_polarity": False,
                "remarks_mentions_treated_as_truth_or_polarity": False,
                "transaction_date_used_as_public_availability": False,
                "acceptance_datetime_treated_as_exact_first_public_receipt": False,
                "multi_owner_transactions_attributed_to_individual_owner": False,
                "historical_f80_membership_inferred_from_current_symbol": False,
                "returns_tested": False, "alpha_tested": False,
                "chronological_oos_tested": False, "bootstrap_loo_tested": False,
                "holdout_used": False, "signal_promoted": False,
                "production_changed": False, "f80_baseline_frozen": True,
                "data_spend_usd": 0,
            },
        }
        # The validator guards explicit raw-text field names, not arbitrary prose.
        result["sample"][0].pop("footnote_text")
        result["sample"][0]["footnote_text"] = "private text"
        with self.assertRaises(ValueError):
            p.validate_result(result)

    def test_primary_comparison_reports_source_confirmation_not_alpha(self):
        fingerprint = ("2026-01-02", "P", "A", "100", "10", "COMMON STOCK", "D")
        candidate = {
            "bulk_rows": [{"fingerprint": fingerprint}],
            "bulk_ref_counter": Counter({(fingerprint, "TRANS_SHARES_FN", "F1"): 1}),
            "bulk_after_filing_rows": 1,
            "filing_date": "2026-01-01",
            "bulk_bucket": "OPEN_MARKET_ONLY",
            "bulk_pa_rows": 1,
            "owner_count": 1,
            "aff10b5one": "FALSE",
            "issuer_cik": "0000123456",
            "issuer_symbol": "XYZ",
        }
        primary = {
            "p_a_rows": [{
                "fingerprint": fingerprint,
                "transaction_date": "2026-01-02",
            }],
            "bulk_field_reference_counter": Counter({(fingerprint, "TRANS_SHARES_FN", "F1"): 1}),
            "all_flags": {"open_market_mention": True},
            "transaction_field_flags": {"open_market_mention": True},
            "context_field_flags": {},
            "remarks_flags": {},
            "issuer_cik": "0000123456",
            "issuer_symbol": "XYZ",
            "owner_count": 1,
            "aff10b5one": "FALSE",
            "unique_footnote_text_hashes": [],
        }
        result = p.compare_primary_to_bulk(candidate, primary)
        self.assertTrue(result["bulk_xml_row_fingerprint_multiset_match"])
        self.assertTrue(result["bulk_xml_footnote_reference_multiset_match"])
        self.assertTrue(result["after_filing_anomaly_confirmed_in_primary_xml"])
        self.assertTrue(result["primary_xml_open_market_transaction_field_mention"])
        self.assertNotIn("alpha", json.dumps(result).lower())


if __name__ == "__main__":
    unittest.main()
