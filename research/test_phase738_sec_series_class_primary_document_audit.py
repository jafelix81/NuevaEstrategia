from __future__ import annotations
import json
import unittest
from research.phase738_sec_series_class_primary_document_audit import (
    ACCESSIONS, accession_urls, adjudicate_iefa_crosswalk, body_identity_match,
    classify_xlre_pre_effective, compact_accession, parse_header, parse_index_json,
    target_header_observations,
)

class Phase738PrimaryDocumentAuditTests(unittest.TestCase):
    def test_accession_validation_and_urls(self):
        self.assertEqual(compact_accession("0001193125-10-229629"),"000119312510229629")
        urls=accession_urls("0001100663","0001193125-10-229629")
        self.assertTrue(urls["index_json"].endswith("/000119312510229629/index.json"))
        self.assertTrue(urls["header_sgml"].endswith("/0001193125-10-229629.hdr.sgml"))
        with self.assertRaises(ValueError): compact_accession("bad-accession")

    def test_parse_header_acceptance_and_nested_class(self):
        raw=b"""<SEC-HEADER><ACCESSION-NUMBER>0001193125-24-085612
        <CONFORMED-SUBMISSION-TYPE>N-CSRS<FILED-AS-OF-DATE>20240403
        <ACCEPTANCE-DATETIME>20240403101429<SERIES-AND-CLASSES-CONTRACTS-DATA>
        <ENTRY><CIK>0001100663<SERIES><SERIES-ID>S000038930
        <SERIES-NAME>iShares Core MSCI EAFE ETF<CLASS-CONTRACT>
        <CLASS-CONTRACT-ID>C000119715<CLASS-CONTRACT-NAME>iShares Core MSCI EAFE ETF
        <TICKER-SYMBOL>IEFA</CLASS-CONTRACT></SERIES></ENTRY></SEC-HEADER>"""
        parsed=parse_header(raw,"0001193125-24-085612","0001100663")
        self.assertTrue(parsed["accession_matches_expected"])
        self.assertEqual(parsed["acceptance_datetime_raw"],"20240403101429")
        self.assertEqual(len(parsed["series_class_records"]),1)
        self.assertEqual(parsed["series_class_records"][0]["class_id"],"C000119715")
        self.assertEqual(parsed["series_class_records"][0]["ticker"],"IEFA")

    def test_actual_sec_owner_cik_and_class_ticker_tags(self):
        raw=b"""<SEC-HEADER><ACCESSION-NUMBER>0001193125-25-237066
        <SERIES><OWNER-CIK>0001100663<SERIES-ID>S000038930
        <SERIES-NAME>iShares Core MSCI EAFE ETF
        <CLASS-CONTRACT><CLASS-CONTRACT-ID>C000119715
        <CLASS-CONTRACT-NAME>iShares Core MSCI EAFE ETF
        <CLASS-CONTRACT-TICKER-SYMBOL>IEFA</CLASS-CONTRACT></SERIES></SEC-HEADER>"""
        parsed=parse_header(raw,"0001193125-25-237066","0001100663")
        row=parsed["series_class_records"][0]
        self.assertEqual(row["cik"],"0001100663")
        self.assertEqual(row["series_id"],"S000038930")
        self.assertEqual(row["class_id"],"C000119715")
        self.assertEqual(row["ticker"],"IEFA")

    def test_header_accession_mismatch_is_not_accepted(self):
        raw=b"<ACCESSION-NUMBER>0001193125-25-000001<ACCEPTANCE-DATETIME>20250101120000"
        parsed=parse_header(raw,"0001193125-25-000002","0001100663")
        self.assertFalse(parsed["accession_matches_expected"])

    def test_blank_header_ticker_is_preserved_as_unknown(self):
        raw=b"""<ENTRY><CIK>0001174610<SERIES><SERIES-ID>S000073908
        <CLASS-CONTRACT><CLASS-CONTRACT-ID>C000231184
        <CLASS-CONTRACT-NAME>ProShares Bitcoin Strategy ETF</CLASS-CONTRACT></SERIES></ENTRY>"""
        parsed=parse_header(raw,"0001683863-22-005107","0001174610")
        row=parsed["series_class_records"][0]
        self.assertEqual(row["class_id"],"C000231184")
        self.assertEqual(row["ticker"],"")

    def test_index_json_selects_form_document_first(self):
        payload={"directory":{"item":[{"name":"image.jpg","type":"GRAPHIC","size":"100"},{"name":"prospectus.htm","type":"497K","size":"2000"},{"name":"instance.xml","type":"EX-101.INS","size":"500"}]}}
        docs=parse_index_json(json.dumps(payload).encode(),"497K")
        self.assertEqual(docs[0]["name"],"prospectus.htm")
        self.assertEqual(len(docs),2)

    def test_body_match_requires_ticker_and_name_nearby(self):
        text="proshares bitcoin strategy etf (bito) is listed on nyse arca."
        self.assertTrue(body_identity_match(text,"BITO",["bitcoin strategy etf"])["same_context_match"])
        far="bito "+"x"*5000+"bitcoin strategy etf"
        self.assertFalse(body_identity_match(far,"BITO",["bitcoin strategy etf"])["same_context_match"])

    def test_iefa_ixus_correction_requires_both_pairs(self):
        rows=[
            {"ticker_target":"IEFA","series_id":"S000038930","accession":"a"},
            {"ticker_target":"IXUS","series_id":"S000038931","accession":"a"},
            {"ticker_target":"IEFA","series_id":"S000038930","accession":"b"},
            {"ticker_target":"IXUS","series_id":"S000038931","accession":"b"},
        ]
        result=adjudicate_iefa_crosswalk(rows)
        self.assertEqual(result["independent_accessions_with_both_pairs"],2)
        self.assertTrue(result["phase735_iefa_expected_series_id_was_misassigned_to_ixus"])

    def test_iefa_correction_not_promoted_from_unpaired_row(self):
        result=adjudicate_iefa_crosswalk([{"ticker_target":"IEFA","series_id":"S000038930","accession":"a"}])
        self.assertFalse(result["phase735_iefa_expected_series_id_was_misassigned_to_ixus"])

    def test_iefa_correction_requires_independent_2025_iefa_confirmation(self):
        rows=[
            {"ticker_target":"IEFA","series_id":"S000038930","accession":"2024"},
            {"ticker_target":"IXUS","series_id":"S000038931","accession":"2024"},
            {"ticker_target":"IEFA","series_id":"S000038930","accession":"2025"},
        ]
        result=adjudicate_iefa_crosswalk(rows)
        self.assertEqual(result["iefa_accessions_supporting_pair"],2)
        self.assertEqual(result["ixus_accessions_supporting_pair"],1)
        self.assertTrue(result["phase735_iefa_expected_series_id_was_misassigned_to_ixus"])

    def test_xlre_pre_effective_flags(self):
        flags=classify_xlre_pre_effective("subject to completion; 75 days after filing pursuant to rule 485(a)(2).","XLRE_pre_effective_2015")
        self.assertTrue(flags["subject_to_completion_language"])
        self.assertTrue(flags["rule_485a_75_days_language"])
        self.assertTrue(flags["is_pre_effective_candidate_by_role"])

    def test_bounded_cohort_is_deterministic(self):
        self.assertEqual(len(ACCESSIONS),11)
        self.assertEqual(len({x["accession"] for x in ACCESSIONS}),11)

    def test_acceptance_is_not_first_seen(self):
        parsed=parse_header(b"<ACCEPTANCE-DATETIME>20240403101429","0001193125-24-085612","0001100663")
        self.assertEqual(parsed["acceptance_clock_status"],"OFFSET_FREE_SEC_ACCEPTANCE_CLOCK")
        self.assertNotIn("first_seen_public_availability",parsed)

    def test_target_header_observation_keeps_ticker_separate(self):
        header={"series_class_records":[{"cik":"0001174610","series_id":"S000073908","series_name":"ProShares Bitcoin Strategy ETF","class_id":"C000231184","class_name":"ProShares Bitcoin Strategy ETF","ticker":""}]}
        rows=target_header_observations(header)
        self.assertEqual(len(rows),1)
        self.assertEqual(rows[0]["ticker_target"],"BITO")
        self.assertIsNone(rows[0]["header_ticker"])
        self.assertTrue(rows[0]["series_id_matches_current_primary_crosswalk"])
        self.assertFalse(rows[0]["header_ticker_matches_target"])

if __name__=="__main__":
    unittest.main()
