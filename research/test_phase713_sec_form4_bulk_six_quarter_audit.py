import io
import csv
import unittest
import zipfile

from research.phase713_sec_form4_bulk_six_quarter_audit import (
    PHASE271_BASELINE, SAMPLE_URLS, TABLE_KEYS, audit_archive_bytes,
    normalize_aff10b5one, validate_result,
)

def _tsv(headers, rows):
    out = io.StringIO(newline="")
    writer = csv.DictWriter(out, fieldnames=headers, delimiter="\t", lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow(row)
    return out.getvalue().encode("utf-8")

def _zip_bytes(submission_headers=None, submission_rows=None, owner_rows=None, trans_rows=None, footnote_rows=None, signature_rows=None):
    submission_headers = submission_headers or [
        "ACCESSION_NUMBER","FILING_DATE","PERIOD_OF_REPORT","DATE_OF_ORIG_SUB",
        "DOCUMENT_TYPE","ISSUERCIK","ISSUERNAME","ISSUERTRADINGSYMBOL","AFF10B5ONE",
    ]
    submission_rows = submission_rows if submission_rows is not None else [
        {"ACCESSION_NUMBER":"a1","FILING_DATE":"01-JUN-2026","PERIOD_OF_REPORT":"31-MAY-2026","DOCUMENT_TYPE":"4","ISSUERCIK":"1","ISSUERNAME":"A","ISSUERTRADINGSYMBOL":"ABC","AFF10B5ONE":"0"},
        {"ACCESSION_NUMBER":"a2","FILING_DATE":"02-JUN-2026","PERIOD_OF_REPORT":"01-JUN-2026","DOCUMENT_TYPE":"4","ISSUERCIK":"2","ISSUERNAME":"B","ISSUERTRADINGSYMBOL":"XYZ","AFF10B5ONE":""},
        {"ACCESSION_NUMBER":"a3","FILING_DATE":"03-JUN-2026","PERIOD_OF_REPORT":"02-JUN-2026","DOCUMENT_TYPE":"4/A","ISSUERCIK":"3","ISSUERNAME":"C","ISSUERTRADINGSYMBOL":"ABC","AFF10B5ONE":"1"},
    ]
    owner_rows = owner_rows if owner_rows is not None else [
        {"ACCESSION_NUMBER":"a1","RPTOWNERCIK":"10"},
        {"ACCESSION_NUMBER":"a1","RPTOWNERCIK":"11"},
    ]
    trans_headers = [
        "ACCESSION_NUMBER","NONDERIV_TRANS_SK","SECURITY_TITLE","TRANS_DATE","TRANS_FORM_TYPE",
        "TRANS_CODE","TRANS_ACQUIRED_DISP_CD","DIRECT_INDIRECT_OWNERSHIP","TRANS_SHARES",
        "TRANS_PRICEPERSHARE","TRANS_CODE_FN",
    ]
    trans_rows = trans_rows if trans_rows is not None else [
        {"ACCESSION_NUMBER":"a1","NONDERIV_TRANS_SK":"1","SECURITY_TITLE":"Common Stock","TRANS_DATE":"01-JUN-2026","TRANS_FORM_TYPE":"4","TRANS_CODE":"P","TRANS_ACQUIRED_DISP_CD":"A","DIRECT_INDIRECT_OWNERSHIP":"D","TRANS_SHARES":"100","TRANS_PRICEPERSHARE":"10","TRANS_CODE_FN":"F1"},
        {"ACCESSION_NUMBER":"a1","NONDERIV_TRANS_SK":"2","SECURITY_TITLE":"Common Stock","TRANS_DATE":"01-JUN-2026","TRANS_FORM_TYPE":"4","TRANS_CODE":"P","TRANS_ACQUIRED_DISP_CD":"D","DIRECT_INDIRECT_OWNERSHIP":"D","TRANS_SHARES":"50","TRANS_PRICEPERSHARE":"10","TRANS_CODE_FN":""},
        {"ACCESSION_NUMBER":"a2","NONDERIV_TRANS_SK":"1","SECURITY_TITLE":"Common Stock","TRANS_DATE":"02-JUN-2026","TRANS_FORM_TYPE":"4","TRANS_CODE":"P","TRANS_ACQUIRED_DISP_CD":"A","DIRECT_INDIRECT_OWNERSHIP":"D","TRANS_SHARES":"20","TRANS_PRICEPERSHARE":"","TRANS_CODE_FN":"F2"},
        {"ACCESSION_NUMBER":"a3","NONDERIV_TRANS_SK":"1","SECURITY_TITLE":"Common Stock","TRANS_DATE":"03-JUN-2026","TRANS_FORM_TYPE":"4","TRANS_CODE":"P","TRANS_ACQUIRED_DISP_CD":"A","DIRECT_INDIRECT_OWNERSHIP":"D","TRANS_SHARES":"10","TRANS_PRICEPERSHARE":"3","TRANS_CODE_FN":""},
    ]
    footnote_rows = footnote_rows if footnote_rows is not None else [
        {"ACCESSION_NUMBER":"a1","FOOTNOTE_ID":"F1","FOOTNOTE_TXT":"Open market purchase."},
    ]
    signature_rows = signature_rows if signature_rows is not None else []
    payload = io.BytesIO()
    with zipfile.ZipFile(payload, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("SUBMISSION.tsv", _tsv(submission_headers, submission_rows))
        zf.writestr("REPORTINGOWNER.tsv", _tsv(["ACCESSION_NUMBER","RPTOWNERCIK"], owner_rows))
        zf.writestr("NONDERIV_TRANS.tsv", _tsv(trans_headers, trans_rows))
        zf.writestr("FOOTNOTES.tsv", _tsv(["ACCESSION_NUMBER","FOOTNOTE_ID","FOOTNOTE_TXT"], footnote_rows))
        zf.writestr("OWNER_SIGNATURE.tsv", _tsv(["ACCESSION_NUMBER","OWNERSIGNATURENAME","OWNERSIGNATUREDATE"], signature_rows))
    return payload.getvalue()

class Phase713Tests(unittest.TestCase):
    def test_six_quarter_sample_and_endpoints(self):
        self.assertEqual(list(SAMPLE_URLS), ["2006Q1","2012Q1","2023Q1","2023Q2","2025Q3","2026Q3"])
        self.assertEqual(PHASE271_BASELINE, {"2012Q1":6702,"2026Q3":5007})

    def test_documented_eight_table_primary_keys(self):
        self.assertEqual(len(TABLE_KEYS), 8)
        self.assertEqual(TABLE_KEYS["NONDERIV_TRANS"], ("ACCESSION_NUMBER","NONDERIV_TRANS_SK"))

    def test_broad_original_form4_p_a_cohort_and_static_symbol_overlap(self):
        result = audit_archive_bytes("2026Q3", _zip_bytes(), {"ABC"})
        tx = result["transactions"]
        self.assertEqual(result["integrity"]["status"], "PASS_CORE_COHORT_INTEGRITY_AUXILIARY_WARNINGS")
        self.assertEqual(tx["original_form4_table1_p_a_rows"], 2)
        self.assertEqual(tx["original_form4_table1_p_a_accessions"], 2)
        self.assertEqual(tx["original_form4_table1_p_a_rows_with_static_f80_exact_symbol"], 1)
        self.assertEqual(tx["candidate_accessions_with_multiple_owners"], 1)
        self.assertEqual(tx["candidate_accessions_without_owner_row"], 1)
        self.assertEqual(tx["form4a_p_a_rows_excluded_from_primary_cohort"], 1)
        self.assertEqual(tx["candidate_footnote_references_resolved"], 1)
        self.assertEqual(tx["candidate_footnote_references_unresolved"], 1)

    def test_aff10b5one_missing_is_unknown_not_false(self):
        self.assertEqual(normalize_aff10b5one("", False), "ABSENT_SCHEMA")
        self.assertEqual(normalize_aff10b5one("", True), "BLANK_UNKNOWN")
        self.assertEqual(normalize_aff10b5one("0", True), "FALSE")
        self.assertEqual(normalize_aff10b5one("1", True), "TRUE")

    def test_absent_aff10b5one_schema_is_not_promoted_to_false(self):
        headers = ["ACCESSION_NUMBER","FILING_DATE","PERIOD_OF_REPORT","DOCUMENT_TYPE","ISSUERCIK","ISSUERNAME","ISSUERTRADINGSYMBOL"]
        rows = [{"ACCESSION_NUMBER":"a1","FILING_DATE":"01-JAN-2012","PERIOD_OF_REPORT":"31-DEC-2011","DOCUMENT_TYPE":"4","ISSUERCIK":"1","ISSUERNAME":"A","ISSUERTRADINGSYMBOL":"ABC"}]
        trans = [{"ACCESSION_NUMBER":"a1","NONDERIV_TRANS_SK":"1","SECURITY_TITLE":"Common Stock","TRANS_DATE":"01-JAN-2012","TRANS_FORM_TYPE":"4","TRANS_CODE":"P","TRANS_ACQUIRED_DISP_CD":"A","DIRECT_INDIRECT_OWNERSHIP":"D","TRANS_SHARES":"1","TRANS_PRICEPERSHARE":"1","TRANS_CODE_FN":""}]
        result = audit_archive_bytes("2012Q1", _zip_bytes(headers, rows, [], trans, []), {"ABC"})
        self.assertEqual(result["submission"]["aff10b5one_schema"], "ABSENT")
        self.assertEqual(result["submission"]["aff10b5one_candidate_accessions"], {"ABSENT_SCHEMA":1})

    def test_duplicate_primary_key_quarantines_archive(self):
        rows = [
            {"ACCESSION_NUMBER":"a1","FILING_DATE":"01-JUN-2026","PERIOD_OF_REPORT":"31-MAY-2026","DOCUMENT_TYPE":"4","ISSUERCIK":"1","ISSUERNAME":"A","ISSUERTRADINGSYMBOL":"ABC","AFF10B5ONE":"0"},
            {"ACCESSION_NUMBER":"a1","FILING_DATE":"01-JUN-2026","PERIOD_OF_REPORT":"31-MAY-2026","DOCUMENT_TYPE":"4","ISSUERCIK":"1","ISSUERNAME":"A","ISSUERTRADINGSYMBOL":"ABC","AFF10B5ONE":"0"},
        ]
        result = audit_archive_bytes("2026Q3", _zip_bytes(submission_rows=rows), {"ABC"})
        self.assertTrue(result["integrity"]["status"].startswith("QUARANTINE"))
        self.assertGreater(result["tables"]["SUBMISSION"]["duplicate_primary_keys"], 0)

    def test_orphan_transaction_accession_quarantines_archive(self):
        trans = [{"ACCESSION_NUMBER":"orphan","NONDERIV_TRANS_SK":"1","SECURITY_TITLE":"Common Stock","TRANS_DATE":"01-JUN-2026","TRANS_FORM_TYPE":"4","TRANS_CODE":"P","TRANS_ACQUIRED_DISP_CD":"A","DIRECT_INDIRECT_OWNERSHIP":"D","TRANS_SHARES":"1","TRANS_PRICEPERSHARE":"1","TRANS_CODE_FN":""}]
        result = audit_archive_bytes("2026Q3", _zip_bytes(trans_rows=trans), {"ABC"})
        self.assertGreater(result["tables"]["NONDERIV_TRANS"]["orphan_accession_rows"], 0)
        self.assertTrue(result["integrity"]["status"].startswith("QUARANTINE"))

    def test_owner_signature_duplicate_keys_are_auxiliary_not_core_failure(self):
        signatures = [
            {"ACCESSION_NUMBER":"a1","OWNERSIGNATURENAME":"Same Signer","OWNERSIGNATUREDATE":"01-JUN-2026"},
            {"ACCESSION_NUMBER":"a1","OWNERSIGNATURENAME":"Same Signer","OWNERSIGNATUREDATE":"02-JUN-2026"},
        ]
        result = audit_archive_bytes("2026Q3", _zip_bytes(signature_rows=signatures), {"ABC"})
        self.assertEqual(result["integrity"]["status"], "PASS_CORE_COHORT_INTEGRITY_AUXILIARY_WARNINGS")
        self.assertTrue(result["integrity"]["core_table_keys_unique"])
        self.assertEqual(result["tables"]["OWNER_SIGNATURE"]["duplicate_primary_keys"], 1)
        self.assertEqual(result["tables"]["OWNER_SIGNATURE"]["duplicate_accessions"], 1)
        self.assertEqual(result["tables"]["OWNER_SIGNATURE"]["duplicate_keys_with_multiple_signature_dates"], 1)
        self.assertTrue(any("duplicate_primary_keys:OWNER_SIGNATURE" in x for x in result["integrity"]["warnings"]))

    def test_p_code_is_not_open_market_proof(self):
        result = audit_archive_bytes("2026Q3", _zip_bytes(), {"ABC"})
        self.assertIn("P means open-market OR private", result["transactions"]["cohort_definition"])
        self.assertFalse(result["integrity"].get("signal_eligible", False))

    def test_no_return_or_signal_admission(self):
        result = {
            "phase":713, "quarters":[{}, {}, {}, {}, {}, {}],
            "controls":{
                "owner_attribution_certified":False,"acceptance_datetime_joined":False,
                "first_public_receipt_certified":False,"historical_f80_membership_verified":False,
                "security_class_identity_verified":False,"p_code_treated_as_open_market_proof":False,
                "returns_tested":False,"alpha_tested":False,"chronological_oos_tested":False,
                "bootstrap_loo_tested":False,"holdout_used":False,"signal_promoted":False,
                "production_changed":False,"f80_baseline_frozen":True,"data_spend_usd":0,
            },
        }
        validate_result(result)

if __name__ == "__main__":
    unittest.main()
