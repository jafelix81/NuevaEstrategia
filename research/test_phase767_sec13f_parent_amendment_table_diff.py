import unittest
from research.phase767_sec13f_parent_amendment_table_diff import compare_rows

def row(cusip="123456789",value="100",shares="10",issuer="ACME",title="COM",put_call="",share_type="SH",discretion="SOLE",other="",sole="10",shared="0",none="0",figi=""):
    return {"cusip":cusip,"value":value,"shares":shares,"issuer":issuer,"title":title,"put_call":put_call,
      "share_type":share_type,"investment_discretion":discretion,"other_manager":other,
      "voting_sole":sole,"voting_shared":shared,"voting_none":none,"figi":figi}

class Phase767Tests(unittest.TestCase):
    def test_restatement_exact_unchanged_row(self):
        s,d=compare_rows([row()],[row()],"RESTATEMENT","A","P")
        self.assertEqual(s["unchanged_keys"],1)
        self.assertEqual(d[0]["classification"],"RESTATEMENT_UNCHANGED_KEY")
    def test_restatement_changed_value_is_not_a_new_position(self):
        s,d=compare_rows([row(value="100")],[row(value="120")],"RESTATEMENT","A","P")
        self.assertEqual(s["changed_keys"],1)
        self.assertEqual(s["child_only_keys"],0)
        self.assertIn("value",d[0]["changed_fields"])
    def test_restatement_added_and_removed_keys(self):
        s,d=compare_rows([row(cusip="111111111")],[row(cusip="222222222")],"RESTATEMENT","A","P")
        self.assertEqual(s["parent_only_keys"],1);self.assertEqual(s["child_only_keys"],1)
    def test_new_holdings_without_overlap_is_additive_candidate(self):
        s,d=compare_rows([row(cusip="111111111")],[row(cusip="222222222")],"NEW HOLDINGS","A","P")
        self.assertEqual(s["new_holdings_additive_candidate_keys"],1)
        self.assertEqual(s["pair_disposition"],"NEW_HOLDINGS_ADDITIVE_CANDIDATE")
    def test_new_holdings_parent_key_overlap_is_quarantined(self):
        s,d=compare_rows([row(value="100")],[row(value="120")],"NEW HOLDINGS","A","P")
        self.assertEqual(s["new_holdings_overlap_keys"],1)
        self.assertEqual(s["pair_disposition"],"NEW_HOLDINGS_ADDITIVE_QUARANTINE")
    def test_new_holdings_duplicate_child_key_is_quarantined(self):
        s,d=compare_rows([row(cusip="111111111")],[row(cusip="222222222"),row(cusip="222222222",value="101")],"NEW HOLDINGS","A","P")
        self.assertEqual(s["child_duplicate_keys"],1)
        self.assertEqual(s["pair_disposition"],"NEW_HOLDINGS_ADDITIVE_QUARANTINE")
    def test_duplicate_restatement_key_is_not_greedily_paired(self):
        s,d=compare_rows([row(),row(value="101")],[row(),row(value="102")],"RESTATEMENT","A","P")
        self.assertEqual(s["ambiguous_duplicate_keys"],1)
        self.assertEqual(d[0]["classification"],"RESTATEMENT_DUPLICATE_KEY_AMBIGUOUS")
    def test_raw_cusip_is_not_auto_mapped(self):
        s,d=compare_rows([row(cusip="123456789")],[row(cusip="123456780")],"RESTATEMENT","A","P")
        self.assertEqual(s["parent_only_keys"],1);self.assertEqual(s["child_only_keys"],1)

if __name__=="__main__": unittest.main()
