import unittest
from research.phase766_sec13f_parent_history_audit import candidate_prefilter, sequence_compatible

class Phase766Tests(unittest.TestCase):
    def setUp(self):
        self.current={"accession":"0001778131-26-000023","filing_date":"2026-11-27",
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
    def test_amendment_one_requires_original(self):
        original={"is_amendment":False,"amendment_no":None}
        amend={"is_amendment":True,"amendment_no":1}
        self.assertTrue(sequence_compatible("1",original,"13F-HR"))
        self.assertFalse(sequence_compatible("1",amend,"13F-HR/A"))
    def test_amendment_three_requires_amendment_two(self):
        prior={"is_amendment":True,"amendment_no":2}
        wrong={"is_amendment":True,"amendment_no":1}
        self.assertTrue(sequence_compatible("3",prior,"13F-HR/A"))
        self.assertFalse(sequence_compatible("3",wrong,"13F-HR/A"))

if __name__=="__main__": unittest.main()
