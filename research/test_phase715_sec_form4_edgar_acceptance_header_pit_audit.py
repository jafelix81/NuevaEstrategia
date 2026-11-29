import csv
import io
import unittest
import zipfile

from research import phase713_sec_form4_bulk_six_quarter_audit as p713
from research.phase715_sec_form4_edgar_acceptance_header_pit_audit import (
    deterministic_sample, extract_candidates, normalize_date, parse_acceptance_header,
    summarize, validate_result,
)


def _tsv(headers, rows):
    out = io.StringIO(newline="")
    writer = csv.DictWriter(out, fieldnames=headers, delimiter="\t", lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow(row)
    return out.getvalue().encode("utf-8")


def _archive():
    submission_headers = [
        "ACCESSION_NUMBER", "DOCUMENT_TYPE", "ISSUERCIK", "ISSUERTRADINGSYMBOL", "FILING_DATE"
    ]
    submission_rows = [
        {"ACCESSION_NUMBER":"0000000001-26-000001","DOCUMENT_TYPE":"4","ISSUERCIK":"0000000001","ISSUERTRADINGSYMBOL":"AAA","FILING_DATE":"27-NOV-2026"},
        {"ACCESSION_NUMBER":"0000000002-26-000002","DOCUMENT_TYPE":"4/A","ISSUERCIK":"0000000002","ISSUERTRADINGSYMBOL":"BBB","FILING_DATE":"27-NOV-2026"},
        {"ACCESSION_NUMBER":"0000000003-26-000003","DOCUMENT_TYPE":"4","ISSUERCIK":"0000000003","ISSUERTRADINGSYMBOL":"CCC","FILING_DATE":"27-NOV-2026"},
    ]
    tx_headers = [
        "ACCESSION_NUMBER","TRANS_FORM_TYPE","TRANS_CODE","TRANS_ACQUIRED_DISP_CD","TRANS_DATE"
    ]
    tx_rows = [
        {"ACCESSION_NUMBER":"0000000001-26-000001","TRANS_FORM_TYPE":"4","TRANS_CODE":"P","TRANS_ACQUIRED_DISP_CD":"A","TRANS_DATE":"26-NOV-2026"},
        {"ACCESSION_NUMBER":"0000000001-26-000001","TRANS_FORM_TYPE":"4","TRANS_CODE":"P","TRANS_ACQUIRED_DISP_CD":"A","TRANS_DATE":"26-NOV-2026"},
        {"ACCESSION_NUMBER":"0000000001-26-000001","TRANS_FORM_TYPE":"4","TRANS_CODE":"P","TRANS_ACQUIRED_DISP_CD":"D","TRANS_DATE":"26-NOV-2026"},
        {"ACCESSION_NUMBER":"0000000002-26-000002","TRANS_FORM_TYPE":"4","TRANS_CODE":"P","TRANS_ACQUIRED_DISP_CD":"A","TRANS_DATE":"26-NOV-2026"},
        {"ACCESSION_NUMBER":"0000000003-26-000003","TRANS_FORM_TYPE":"4","TRANS_CODE":"P","TRANS_ACQUIRED_DISP_CD":"A","TRANS_DATE":"26-NOV-2026"},
    ]
    data = io.BytesIO()
    with zipfile.ZipFile(data, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("SUBMISSION.tsv", _tsv(submission_headers, submission_rows))
        z.writestr("NONDERIV_TRANS.tsv", _tsv(tx_headers, tx_rows))
    return data.getvalue()


class Phase715Tests(unittest.TestCase):
    def test_date_normalization(self):
        self.assertEqual(normalize_date("27-NOV-2026"), "2026-11-27")
        self.assertEqual(normalize_date("2026-11-27"), "2026-11-27")
        self.assertIsNone(normalize_date("not-a-date"))

    def test_acceptance_header_parses_and_converts_eastern_to_utc(self):
        header = """ACCESSION NUMBER: 0000320193-26-000058
CONFORMED SUBMISSION TYPE: 4
FILED AS OF DATE: 20261127
<ACCEPTANCE-DATETIME>20261127162233
"""
        result = parse_acceptance_header(header, "0000320193-26-000058", "2026-11-27")
        self.assertEqual(result["header_status"], "PASS")
        self.assertTrue(result["acceptance_datetime_et"].startswith("2026-11-27T16:22:33-05:00"))
        self.assertEqual(result["acceptance_datetime_utc"], "2026-11-27T21:22:33Z")
        self.assertEqual(result["acceptance_clock_bucket"], "AFTER_HOURS_CLOCK")


    def test_acceptance_header_supports_colon_delimited_legacy_fixture(self):
        header = """ACCESSION NUMBER: 0000320193-26-000058
CONFORMED SUBMISSION TYPE: 4
FILED AS OF DATE: 20261127
ACCEPTANCE-DATETIME: 20261127162233
"""
        result = parse_acceptance_header(header, "0000320193-26-000058", "2026-11-27")
        self.assertEqual(result["header_status"], "PASS")

    def test_accession_mismatch_fails_closed(self):
        header = """ACCESSION NUMBER: 0000320193-26-000059
CONFORMED SUBMISSION TYPE: 4
FILED AS OF DATE: 20261127
ACCEPTANCE-DATETIME: 20261127162233
"""
        result = parse_acceptance_header(header, "0000320193-26-000058", "2026-11-27")
        self.assertEqual(result["header_status"], "HEADER_MISMATCH_OR_INVALID")

    def test_form_type_mismatch_fails_closed(self):
        header = """ACCESSION NUMBER: 0000320193-26-000058
CONFORMED SUBMISSION TYPE: 4/A
FILED AS OF DATE: 20261127
ACCEPTANCE-DATETIME: 20261127162233
"""
        result = parse_acceptance_header(header, "0000320193-26-000058", "2026-11-27")
        self.assertEqual(result["header_status"], "HEADER_MISMATCH_OR_INVALID")

    def test_filed_date_mismatch_fails_closed(self):
        header = """ACCESSION NUMBER: 0000320193-26-000058
CONFORMED SUBMISSION TYPE: 4
FILED AS OF DATE: 20261128
ACCEPTANCE-DATETIME: 20261127162233
"""
        result = parse_acceptance_header(header, "0000320193-26-000058", "2026-11-27")
        self.assertEqual(result["header_status"], "HEADER_MISMATCH_OR_INVALID")

    def test_missing_acceptance_timestamp_is_not_misclassified_as_header_mismatch(self):
        header = """ACCESSION NUMBER: 0000320193-26-000058
CONFORMED SUBMISSION TYPE: 4
FILED AS OF DATE: 20261127
"""
        result = parse_acceptance_header(header, "0000320193-26-000058", "2026-11-27")
        self.assertEqual(result["header_status"], "MISSING_OR_INVALID_ACCEPTANCE_DATETIME")

    def test_deterministic_sample_is_one_per_symbol_and_bounded(self):
        candidates = [
            {"accession_number":f"A{i}","symbol":symbol}
            for i, symbol in enumerate(["AAA","AAA","BBB","CCC","DDD"])
        ]
        first = deterministic_sample(candidates, "2026Q3", 3)
        second = deterministic_sample(candidates, "2026Q3", 3)
        self.assertEqual(first, second)
        self.assertLessEqual(len(first), 3)
        self.assertEqual(len({x["symbol"] for x in first}), len(first))

    def test_extract_candidates_uses_original_form4_and_p_a_only(self):
        result = extract_candidates("2026Q3", _archive(), {"AAA","BBB","CCC"})
        self.assertEqual(result["candidate_accessions"], 2)
        self.assertEqual(result["candidate_p_a_rows"], 3)
        self.assertEqual(len(result["sampled_accessions"]), 2)
        aaa = next(x for x in result["sampled_accessions"] if x["symbol"] == "AAA")
        self.assertEqual(aaa["p_a_rows"], 2)
        self.assertEqual(aaa["transaction_date_min"], "2026-11-26")

    def test_summary_does_not_claim_first_public_availability(self):
        q = [{"quarter":q,"candidate_accessions":0,"sampled_accessions":[]} for q in p713.SAMPLE_URLS]
        result = summarize(q, [])
        self.assertEqual(result["status"], "PARTIAL_SAMPLE_ACCEPTANCE_HEADER_AUDIT")
        self.assertFalse(result["controls"]["first_public_receipt_certified"])
        self.assertFalse(result["controls"]["acceptance_time_assumed_to_equal_first_public_time"])

    def test_no_signal_or_production_admission(self):
        result = {
            "phase":715,
            "quarters":[{"quarter":q} for q in p713.SAMPLE_URLS],
            "sampling":{"sampled_accessions":0},
            "filings":[],
            "controls":{
                "first_public_receipt_certified":False,
                "acceptance_time_assumed_to_equal_first_public_time":False,
                "next_xnys_session_open_computed":False,
                "historical_f80_membership_verified":False,
                "security_class_identity_verified":False,
                "transaction_owner_attribution_certified":False,
                "p_code_treated_as_open_market_proof":False,
                "returns_tested":False,"alpha_tested":False,
                "chronological_oos_tested":False,"bootstrap_loo_tested":False,
                "holdout_used":False,"signal_promoted":False,"production_changed":False,
                "f80_baseline_frozen":True,"data_spend_usd":0,
            },
        }
        validate_result(result)


if __name__ == "__main__":
    unittest.main()
