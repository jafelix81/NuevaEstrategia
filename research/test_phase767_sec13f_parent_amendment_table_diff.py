import unittest
from research.phase767_sec13f_parent_amendment_table_diff import compare_rows,parse_summary_page,value_relation,audit_info_table_xml

def row(cusip="123456789",value="100",shares="10",issuer="ACME",title="COM",put_call="",share_type="SH",discretion="SOLE",other="",sole="10",shared="0",none="0",figi=""):
    return {"cusip":cusip,"value":value,"shares":shares,"issuer":issuer,"title":title,"put_call":put_call,
      "share_type":share_type,"investment_discretion":discretion,"other_manager":other,
      "voting_sole":sole,"voting_shared":shared,"voting_none":none,"figi":figi}

class Phase767Tests(unittest.TestCase):
    def test_summary_totals_are_read_from_summary_page(self):
        xml=b"<edgarSubmission><coverPage/><summaryPage><tableEntryTotal>2</tableEntryTotal><tableValueTotal>500</tableValueTotal></summaryPage></edgarSubmission>"
        self.assertEqual(parse_summary_page(xml),{"entry_total":2,"value_total":500})
    def test_summary_totals_missing_is_not_silently_read_from_cover(self):
        xml=b"<edgarSubmission><coverPage><tableEntryTotal>99</tableEntryTotal></coverPage><summaryPage/></edgarSubmission>"
        self.assertEqual(parse_summary_page(xml),{"entry_total":None,"value_total":None})
    def test_value_unit_relation_detects_thousands_without_rescaling(self):
        self.assertEqual(value_relation([{"value":"100"},{"value":"200"}],300),(300,"MATCH_1X"))
        self.assertEqual(value_relation([{"value":"100"},{"value":"200"}],300000),(300,"MATCH_X1000"))
        self.assertEqual(value_relation([{"value":"100"},{"value":"200"}],301),(300,"MATCH_1X_ROUNDING_1"))
    def test_restatement_exact_unchanged_row(self):
        s,d=compare_rows([row()],[row()],"RESTATEMENT","A","P")
        self.assertEqual(s["unchanged_keys"],1);self.assertEqual(d[0]["classification"],"RESTATEMENT_UNCHANGED_KEY")
    def test_restatement_changed_value_is_not_a_new_position(self):
        s,d=compare_rows([row(value="100")],[row(value="120")],"RESTATEMENT","A","P")
        self.assertEqual(s["changed_keys"],1);self.assertEqual(s["child_only_keys"],0)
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

    def test_new_holdings_parent_only_rows_are_not_mislabeled_as_overlap(self):
        s,d=compare_rows([row(cusip="111111111")],[row(cusip="222222222")],"NEW HOLDINGS","A","P")
        classes={x["classification"] for x in d}
        self.assertIn("NEW_HOLDINGS_PARENT_ONLY",classes)
        self.assertNotIn("NEW_HOLDINGS_KEY_OVERLAP",classes)
        self.assertEqual(s["overlap_keys"],0)
        self.assertEqual(s["pair_disposition"],"NEW_HOLDINGS_ADDITIVE_CANDIDATE")

    def test_entry_total_mismatch_overrides_pair_disposition(self):
        from research.phase767_sec13f_parent_amendment_table_diff import final_pair_disposition
        self.assertEqual(final_pair_disposition("RESTATEMENT_REPLACEMENT_DIFF_COMPLETE","QUARANTINE_ENTRY_TOTAL_MISMATCH"),
                         "PAIR_ENTRY_TOTAL_MISMATCH_QUARANTINE")
        self.assertEqual(final_pair_disposition("NEW_HOLDINGS_ADDITIVE_CANDIDATE","PASS"),
                         "NEW_HOLDINGS_ADDITIVE_CANDIDATE")
    def test_new_holdings_duplicate_child_key_is_quarantined(self):
        s,d=compare_rows([row(cusip="111111111")],[row(cusip="222222222"),row(cusip="222222222",value="101")],"NEW HOLDINGS","A","P")
        self.assertEqual(s["child_duplicate_keys"],1);self.assertEqual(s["pair_disposition"],"NEW_HOLDINGS_ADDITIVE_QUARANTINE")
    def test_duplicate_restatement_key_is_not_greedily_paired(self):
        s,d=compare_rows([row(),row(value="101")],[row(),row(value="102")],"RESTATEMENT","A","P")
        self.assertEqual(s["ambiguous_duplicate_keys"],1)
        self.assertEqual(d[0]["classification"],"RESTATEMENT_DUPLICATE_KEY_AMBIGUOUS")
    def test_info_table_nodes_without_identity_are_quarantined_not_counted_as_rows(self):
        xml=b"<informationTable><infoTable><nameOfIssuer>ACME</nameOfIssuer><titleOfClass>COM</titleOfClass><cusip>123456789</cusip><value>100</value><sshPrnamt>10</sshPrnamt><sshPrnamtType>SH</sshPrnamtType></infoTable><infoTable><value>340</value><sshPrnamt>5</sshPrnamt><sshPrnamtType>SH</sshPrnamtType></infoTable></informationTable>"
        audit=audit_info_table_xml(xml)
        self.assertEqual(audit["raw_info_table_nodes"],2)
        self.assertEqual(audit["parser_rows"],1)
        self.assertEqual(audit["omitted_nodes"],1)
        self.assertEqual(audit["omitted_value_sum"],340)
    def test_raw_cusip_is_not_auto_mapped(self):
        s,d=compare_rows([row(cusip="123456789")],[row(cusip="123456780")],"RESTATEMENT","A","P")
        self.assertEqual(s["parent_only_keys"],1);self.assertEqual(s["child_only_keys"],1)

if __name__=="__main__":unittest.main()
