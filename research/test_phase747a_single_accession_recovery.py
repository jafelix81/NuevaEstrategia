import unittest
from research.phase747a_single_accession_recovery import (
    TARGET_ACCESSION, EXPECTED_TARGET_SUBMISSION_SHA256, merge_recovery, summarize
)

ROLES = [
    ("POSITIVE_OPEN_MARKET_LEXICAL", 300),
    ("CONTROL_BUY_WITHOUT_VENUE", 120),
    ("CONTROL_PRIVATE_PURCHASE", 100),
    ("CONTROL_MIXED_AMBIGUOUS", 100),
]

def make_prior():
    rows=[]
    n=0
    for role,count in ROLES:
        for j in range(count):
            n+=1
            target = role=="POSITIVE_OPEN_MARKET_LEXICAL" and j==0
            acc = TARGET_ACCESSION if target else f"0000000000-26-{n:06d}"
            digest = EXPECTED_TARGET_SUBMISSION_SHA256 if target else f"{n:064x}"
            row={
                "accession":acc,"sample_role":role,"expected_submission_sha256":digest,
                "expected_xml_sha256":"0"*64,"http_status":502 if target else 200,
                "attempts":3 if target else 1,"header_status":"HTTP_ERROR" if target else "PASS_SAME_DATE",
                "response_sha256":None if target else digest,
                "acceptance_clock_bucket":None if target else "REGULAR_HOURS",
                "daily_bar_signal_open_wait_minutes":None if target else 120.0,
                "conservative_daily_bar_entry_open_at_utc":None if target else "2026-01-02T14:30:00Z",
            }
            rows.append(row)
    return {
        "phase":747,"status":"QUARANTINE_OR_PARTIAL_PHASE747",
        "source":{"phase746_manifest_sha256":"722b7241aca21eb53f7ec4987318c31372955e40b6701a3d91e6e5134e92cb52"},
        "calendar_audit":{"status":"PASS"},"filings":rows,
        "controls":{"f80_baseline_frozen":True,"data_spend_usd":0}
    }

def make_recovery(status="PASS_SAME_DATE", http=200, digest=EXPECTED_TARGET_SUBMISSION_SHA256):
    return {
        "accession":TARGET_ACCESSION,"sample_role":"POSITIVE_OPEN_MARKET_LEXICAL",
        "expected_submission_sha256":EXPECTED_TARGET_SUBMISSION_SHA256,
        "expected_xml_sha256":"0"*64,"http_status":http,"attempts":1,
        "header_status":status,"response_sha256":digest,
        "acceptance_clock_bucket":"AFTER_HOURS" if status=="PASS_SAME_DATE" else None,
        "daily_bar_signal_open_wait_minutes":240.0 if status=="PASS_SAME_DATE" else None,
        "conservative_daily_bar_entry_open_at_utc":"2026-01-05T14:30:00Z" if status=="PASS_SAME_DATE" else None,
    }

class RecoveryTests(unittest.TestCase):
    def test_one_success_completes_620_without_refetching_others(self):
        prior=make_prior()
        out=merge_recovery(prior,make_recovery())
        self.assertEqual(out["status"],"PASS_PHASE747_ACCEPTANCE_AND_XNYS_MAPPING")
        self.assertEqual(out["coverage"]["retrieved_submissions"],620)
        self.assertEqual(out["coverage"]["submission_hash_matches"],620)
        self.assertEqual(out["coverage"]["acceptance_headers_passed"],620)
        self.assertEqual(out["coverage"]["mapped_daily_bar_entry_clocks"],620)
        self.assertEqual(out["recovery"]["scope"],"one accession only; no full-sample re-fetch")
        self.assertEqual(out["filings"][0]["prior_attempt"]["http_status"],502)

    def test_repeated_http_error_remains_quarantined(self):
        out=merge_recovery(make_prior(),make_recovery("HTTP_ERROR",502,None))
        self.assertEqual(out["status"],"QUARANTINE_OR_PARTIAL_PHASE747")
        self.assertEqual(out["coverage"]["retrieved_submissions"],619)
        self.assertEqual(out["coverage"]["acceptance_headers_passed"],619)

    def test_hash_mismatch_does_not_complete(self):
        out=merge_recovery(make_prior(),make_recovery("SUBMISSION_HASH_MISMATCH",200,"f"*64))
        self.assertEqual(out["status"],"QUARANTINE_OR_PARTIAL_PHASE747")
        self.assertEqual(out["coverage"]["submission_hash_matches"],619)

    def test_wrong_accession_rejected(self):
        with self.assertRaises(ValueError):
            merge_recovery(make_prior(),dict(make_recovery(),accession="0000000000-26-999999"))

    def test_wrong_role_rejected(self):
        with self.assertRaises(ValueError):
            merge_recovery(make_prior(),dict(make_recovery(),sample_role="CONTROL_PRIVATE_PURCHASE"))

    def test_duplicate_target_rejected(self):
        prior=make_prior()
        prior["filings"].append(dict(prior["filings"][0]))
        with self.assertRaises(ValueError):
            merge_recovery(prior,make_recovery())

    def test_summary_counts_are_exact(self):
        out=summarize(make_prior()["filings"])
        self.assertEqual(out["selected_accessions"],620)
        self.assertEqual(out["retrieved_submissions"],619)
        self.assertEqual(out["acceptance_headers_passed"],619)

if __name__=="__main__":
    unittest.main()
