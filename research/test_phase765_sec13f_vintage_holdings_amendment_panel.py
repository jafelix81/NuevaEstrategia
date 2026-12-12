import unittest
from research.phase765_sec13f_vintage_holdings_amendment_panel import parse_cover,parse_table,list_status,value_check,panel_ok,safe_path
class Phase765Tests(unittest.TestCase):
 def test_cover(self):
  x=b"<edgarSubmission><headerData><submissionType>13F-HR/A</submissionType><filerInfo><filer><credentials><cik>1234567890</cik></credentials></filer><periodOfReport>2026-09-30</periodOfReport></filerInfo></headerData><formData><coverPage><filingManager><name>Test Manager</name></filingManager><form13FFileNumber>028-12345</form13FFileNumber><reportCalendarOrQuarter>2026-09-30</reportCalendarOrQuarter><isAmendment>true</isAmendment><amendmentNo>1</amendmentNo><amendmentType>RESTATEMENT</amendmentType></coverPage><summaryPage><tableEntryTotal>1</tableEntryTotal><tableValueTotal>1000</tableValueTotal></summaryPage></formData></edgarSubmission>"
  r=parse_cover(x);self.assertEqual(r["form"],"13F-HR/A");self.assertEqual(r["amendment_type"],"RESTATEMENT");self.assertEqual(r["file_number"],"028-12345")
  self.assertTrue(r["summary_page_present"]);self.assertEqual(r["entry_total"],1);self.assertEqual(r["entry_total_raw"],"1")
  self.assertEqual(r["value_total"],1000);self.assertEqual(r["value_total_raw"],"1000")
 def test_cover_totals_are_not_read_from_cover_page(self):
  x=b"<edgarSubmission><headerData><submissionType>13F-HR</submissionType><filerInfo><filer><credentials><cik>1234567890</cik></credentials></filer><periodOfReport>2026-09-30</periodOfReport></filerInfo></headerData><formData><coverPage><filingManager><name>Test Manager</name></filingManager><form13FFileNumber>028-12345</form13FFileNumber><tableEntryTotal>99</tableEntryTotal><tableValueTotal>999999</tableValueTotal></coverPage></formData></edgarSubmission>"
  r=parse_cover(x);self.assertFalse(r["summary_page_present"]);self.assertIsNone(r["entry_total"]);self.assertIsNone(r["value_total"])
 def test_table(self):
  x=b"<informationTable><infoTable><nameOfIssuer>ACME</nameOfIssuer><titleOfClass>COM</titleOfClass><cusip>000000001</cusip><value>12345</value><shrsOrPrnAmt><sshPrnamt>500</sshPrnamt><sshPrnamtType>SH</sshPrnamtType></shrsOrPrnAmt><votingAuthority><Sole>500</Sole></votingAuthority></infoTable></informationTable>"
  r=parse_table(x);self.assertEqual(len(r),1);self.assertEqual(r[0]["value"],"12345");self.assertEqual(r[0]["shares"],"500")
 def test_list_status(self):
  self.assertEqual(list_status([]),"NOT_LISTED_AS_FILED");self.assertEqual(list_status([{"status":"*D*"}]),"DELETED_AS_OF_LIST")
  self.assertEqual(list_status([{"status":"*A*"},{"status":"*D*"}]),"LIST_STATUS_CONFLICT")
 def test_value_units_are_diagnostic(self):
  self.assertEqual(value_check([{"value":"10"},{"value":"20"}],30),(30,"MATCH_1X"))
  self.assertEqual(value_check([{"value":"10"},{"value":"20"}],30000),(30,"MATCH_X1000"))
  self.assertEqual(value_check([{"value":"10"},{"value":"20"}],31)[1],"NO_EXACT_MATCH")
  self.assertEqual(value_check([{"value":"10"},{"value":"20"}],None)[1],"MISSING_COVER_TOTAL")
  self.assertEqual(value_check([{"value":"10"},{"value":"20"}],None,"bad")[1],"NONINTEGER_COVER_TOTAL")
  self.assertEqual(value_check([{"value":"10"},{"value":""}],30)[1],"MISSING_OR_NONINTEGER_TABLE_VALUE")
 def test_panel_gate(self):
  self.assertTrue(panel_ok(True,True,"LISTED_CURRENT","CHECK_DIGIT_MATCH",False,"ROOT_ORIGINAL",""))
  self.assertFalse(panel_ok(True,True,"LISTED_CURRENT","CHECK_DIGIT_MATCH",True,"NO_MATCHING_PRIOR_FILING_CANDIDATE","RESTATEMENT"))
  self.assertFalse(panel_ok(True,True,"NOT_LISTED_AS_FILED","CHECK_DIGIT_MATCH",False,"ROOT_ORIGINAL",""))
 def test_safe_path(self):
  with self.assertRaises(ValueError):safe_path("../primary_doc.xml")
if __name__=="__main__":unittest.main()
