import unittest
from research.phase768_sec13f_quarter_state_reconstruction import (
    transition_state,duplicate_key_count,version_integrity,key_for,select_list_quarter,list_membership,row_content_hash
)

def row(cusip,value="100",shares="10",issuer="ACME"):
    return {"issuer":issuer,"title":"COM","cusip":cusip,"put_call":"",
      "value":value,"shares":shares,"share_type":"SH","investment_discretion":"SOLE",
      "other_manager":"","voting_sole":"10","voting_shared":"0","voting_none":"0","figi":""}

class Phase768Tests(unittest.TestCase):
    def test_restatement_replaces_entire_prior_state(self):
        old=[row("111111111"),row("222222222")]
        new=[row("333333333")]
        state,status,reason=transition_state(old,"CLEAN",new,"RESTATEMENT",
            "RESTATEMENT_REPLACEMENT_DIFF_COMPLETE",True)
        self.assertEqual(state,new)
        self.assertEqual(status,"CLEAN")
        self.assertEqual(reason,"RESTATEMENT_FULL_REPLACEMENT")

    def test_restatement_duplicate_keys_are_preserved_and_quarantined(self):
        child=[row("111111111"),row("111111111","200")]
        state,status,reason=transition_state([],"CLEAN",child,"RESTATEMENT",
            "RESTATEMENT_REPLACEMENT_WITH_DUPLICATE_KEY_QUARANTINE",True)
        self.assertEqual(len(state),2)
        self.assertEqual(status,"QUARANTINED_RESTATEMENT_DUPLICATE_KEYS")
        self.assertEqual(duplicate_key_count(state),1)

    def test_restatement_entry_mismatch_is_quarantined(self):
        child=[row("111111111")]
        state,status,_=transition_state([],"UNKNOWN_BASELINE",child,"RESTATEMENT",
            "PAIR_ENTRY_TOTAL_MISMATCH_QUARANTINE",False)
        self.assertEqual(state,child)
        self.assertEqual(status,"QUARANTINED_RESTATEMENT_ENTRY_TOTAL")

    def test_new_holdings_appends_only_to_clean_nonoverlapping_state(self):
        base=[row("111111111")]
        delta=[row("222222222")]
        state,status,reason=transition_state(base,"CLEAN",delta,"NEW HOLDINGS",
            "NEW_HOLDINGS_ADDITIVE_CANDIDATE",True)
        self.assertEqual(len(state),2)
        self.assertEqual(status,"CLEAN")
        self.assertEqual(reason,"NEW_HOLDINGS_ADDITIVE")

    def test_new_holdings_checks_cumulative_state_not_only_immediate_parent(self):
        cumulative=[row("111111111"),row("222222222")]
        delta=[row("222222222","999")]
        state,status,reason=transition_state(cumulative,"CLEAN",delta,"NEW HOLDINGS",
            "NEW_HOLDINGS_ADDITIVE_CANDIDATE",True)
        self.assertEqual(len(state),2)
        self.assertEqual(status,"QUARANTINED_NEW_HOLDINGS_OVERLAP")
        self.assertEqual(reason,"NEW_HOLDINGS_OVERLAP_WITH_CUMULATIVE_STATE")

    def test_new_holdings_cannot_create_state_without_clean_baseline(self):
        delta=[row("222222222")]
        state,status,reason=transition_state([],"UNKNOWN_BASELINE",delta,"NEW HOLDINGS",
            "NEW_HOLDINGS_ADDITIVE_CANDIDATE",True)
        self.assertEqual(state,[])
        self.assertEqual(status,"UNKNOWN_BASELINE")
        self.assertEqual(reason,"NEW_HOLDINGS_BASELINE_NOT_CLEAN")

    def test_new_holdings_child_duplicates_are_quarantined(self):
        base=[row("111111111")]
        delta=[row("222222222"),row("222222222","200")]
        state,status,_=transition_state(base,"CLEAN",delta,"NEW HOLDINGS",
            "NEW_HOLDINGS_ADDITIVE_CANDIDATE",True)
        self.assertEqual(state,base)
        self.assertEqual(status,"QUARANTINED_NEW_HOLDINGS")

    def test_entry_mismatch_root_is_not_clean(self):
        v={"rows":[row("111111111")],"entry_total_match":False}
        self.assertEqual(version_integrity(v),"QUARANTINED_ENTRY_TOTAL_MISMATCH")

    def test_duplicate_position_keys_are_not_deduplicated(self):
        rows=[row("111111111"),row("111111111","200")]
        self.assertEqual(len(rows),2)
        self.assertEqual(duplicate_key_count(rows),1)
        self.assertEqual(key_for(rows[0]),key_for(rows[1]))


    def test_filing_date_snapshot_uses_latest_current_as_of_not_after_filing(self):
        meta={"2025Q2":{"current_as_of":"2025-06-30"},"2025Q3":{"current_as_of":"2025-09-30"},
              "2025Q4":{"current_as_of":"2025-12-31"}}
        q,clock=select_list_quarter("2025-11-05",meta)
        self.assertEqual(q,"2025Q3")
        self.assertEqual(clock,"CURRENT_AS_OF_SNAPSHOT_PUBLICATION_NOT_CERTIFIED")

    def test_filing_date_before_first_snapshot_is_not_backfilled(self):
        meta={"2023Q1":{"current_as_of":"2023-03-31"}}
        q,clock=select_list_quarter("2023-02-01",meta)
        self.assertEqual(q,"")
        self.assertEqual(clock,"NO_PRIOR_CURRENT_AS_OF_SNAPSHOT")

    def test_snapshot_membership_is_exact_within_selected_list(self):
        lists={"2025Q3":{"111111111":[{"status":"","issuer":"ACME CORP","description":"COM"}]}}
        result=list_membership("111111111","2025Q3",lists)
        self.assertEqual(result["filing_date_list_quarter"],"2025Q3")
        self.assertEqual(result["filing_date_list_issuer"],"ACME CORP")
        self.assertEqual(result["filing_date_list_clock_status"],
            "CURRENT_AS_OF_SNAPSHOT_PUBLICATION_NOT_CERTIFIED")

    def test_row_content_hash_changes_when_value_or_shares_change(self):
        base={"issuer_as_filed":"ACME","title_as_filed":"COM","cusip_as_filed":"123456789",
              "put_call":"","value_raw":"100","shares_raw":"10","share_type":"SH",
              "investment_discretion":"SOLE","other_manager":"","voting_sole":"10",
              "voting_shared":"0","voting_none":"0","figi":""}
        self.assertNotEqual(row_content_hash(base),row_content_hash(dict(base,value_raw="101")))
        self.assertNotEqual(row_content_hash(base),row_content_hash(dict(base,shares_raw="11")))

if __name__=="__main__":unittest.main()
