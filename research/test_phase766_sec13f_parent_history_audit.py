import unittest
from research.phase766_sec13f_parent_history_audit import candidate_prefilter, sequence_compatible

class Phase766Tests(unittest.TestCase):
    def setUp(self):
        self.current={"accession":"0001778131-26-000023","filing_date":"2026-11-27",
                      "acceptance_utc":"2026-11-27T12:03:47Z",
                      "report_period":"2026-09-30","amendment_no":"1"}
    def test_blank_report_date_is_not_false_negative(self):
        row={"accession":"0001778131-26-000008","form":"13F-HR",
             "filingDate":"2026-10-22","reportDate":""}
        self.assertTrue(candidate_prefilter(row,self.current))
    def test_wrong_report_date_is_prefiltered(self):
        row={"accession":"0001778131-26-000007","form":"13F-HR",
             "filingDate":"2026-08-10","reportDate":"2026-06-30"}
        self.assertFalse(candidate_prefilter(row,self.current))
    def test_later_filing_is_not_parent(self):
        row={"accession":"0001778131-26-000024","form":"13F-HR/A",
             "filingDate":"2026-11-30","reportDate":"2026-09-30"}
        self.assertFalse(candidate_prefilter(row,self.current))
    def test_same_day_earlier_acceptance_is_candidate(self):
        row={"accession":"0001778131-26-000008","form":"13F-HR",
             "filingDate":"2026-11-27","acceptanceDateTime":"2026-11-27T12:00:00.000Z",
             "reportDate":"2026-09-30"}
        self.assertTrue(candidate_prefilter(row,self.current))
    def test_same_day_later_acceptance_is_not_candidate(self):
        row={"accession":"0001778131-26-000024","form":"13F-HR/A",
             "filingDate":"2026-11-27","acceptanceDateTime":"2026-11-27T12:10:00Z",
             "reportDate":"2026-09-30"}
        self.assertFalse(candidate_prefilter(row,self.current))
    def test_row_non_parent_gate_requires_all_three_conditions(self):
        from research.phase766_sec13f_parent_history_audit import row_non_parent_gate
        good={"safe_after_upper_bound":"True","official_list_status":"LISTED_CURRENT","cusip_check_digit":"CHECK_DIGIT_MATCH"}
        deleted={**good,"official_list_status":"DELETED_AS_OF_LIST"}
        bad_cusip={**good,"cusip_check_digit":"CHECK_DIGIT_MISMATCH"}
        self.assertTrue(row_non_parent_gate(good))
        self.assertFalse(row_non_parent_gate(deleted))
        self.assertFalse(row_non_parent_gate(bad_cusip))
    def test_amendment_one_requires_original(self):
        original={"is_amendment":False,"amendment_no":None}
        absent_flag={"is_amendment":None,"amendment_no":None}
        amend={"is_amendment":True,"amendment_no":1}
        self.assertTrue(sequence_compatible("1",original,"13F-HR"))
        self.assertTrue(sequence_compatible("1",absent_flag,"13F-HR"))
        self.assertFalse(sequence_compatible("1",amend,"13F-HR/A"))
    def test_original_form_without_is_amendment_flag_is_accepted(self):
        absent_flag={"is_amendment":None,"amendment_no":None}
        self.assertTrue(sequence_compatible("1",absent_flag,"13F-HR"))
    def test_amendment_three_requires_amendment_two(self):
        prior={"is_amendment":True,"amendment_no":2}
        wrong={"is_amendment":True,"amendment_no":1}
        self.assertTrue(sequence_compatible("3",prior,"13F-HR/A"))
        self.assertFalse(sequence_compatible("3",wrong,"13F-HR/A"))

if __name__=="__main__": unittest.main()
