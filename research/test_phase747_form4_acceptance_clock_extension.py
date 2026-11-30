import unittest
from datetime import date
import exchange_calendars as xcals
import pandas as pd
from research.phase747_form4_acceptance_clock_extension import (
    validate_url, parse_header, federal_holidays, is_sec_business_day, next_sec_business_day, normalize_sample_filing_date, PASS
)
from research.phase716_form4_xnys_availability_clock import map_acceptance_to_xnys

CAL=xcals.get_calendar("XNYS",start="2001-01-01",end="2027-12-31")
def rec(fd="2026-08-26"):
    return {"accession":"0000320193-26-000058","issuer_cik":"0000320193","filing_date":fd,
    "primary_submission_url":"https://www.sec.gov/Archives/edgar/data/320193/000032019326000058/0000320193-26-000058.txt"}
def hdr(filed="20260826",accepted="20260826150000",form="4",acc="0000320193-26-000058",change=None):
    if change is None:
        change=filed
    change_line=f"DATE AS OF CHANGE: {change}\n" if change else ""
    return f"ACCESSION NUMBER: {acc}\nCONFORMED SUBMISSION TYPE: {form}\nFILED AS OF DATE: {filed}\n{change_line}<ACCEPTANCE-DATETIME>{accepted}\n"


class UrlTests(unittest.TestCase):
    def test_valid(self): validate_url(rec())
    def test_wrong_host(self):
        x=rec(); x["primary_submission_url"]=x["primary_submission_url"].replace("www.sec.gov","example.com")
        with self.assertRaises(ValueError): validate_url(x)
    def test_wrong_cik(self):
        x=rec(); x["primary_submission_url"]=x["primary_submission_url"].replace("/320193/","/320194/")
        with self.assertRaises(ValueError): validate_url(x)
    def test_wrong_accession(self):
        x=rec(); x["primary_submission_url"]=x["primary_submission_url"].replace("000032019326000058","000032019326000059")
        with self.assertRaises(ValueError): validate_url(x)

class HeaderTests(unittest.TestCase):
    def test_phase746_day_month_name_filing_date_normalizes_and_passes(self):
        x=parse_header(hdr("20090331","20090331101759"),rec("31-MAR-2009"),CAL)
        self.assertEqual(normalize_sample_filing_date("31-MAR-2009"),"2009-03-31")
        self.assertEqual(normalize_sample_filing_date("20090331"),"2009-03-31")
        self.assertEqual(x["sample_filing_date_iso"],"2009-03-31")
        self.assertTrue(x["filed_date_match"])
        self.assertEqual(x["header_status"],"PASS_SAME_DATE")

    def test_iso_sample_filing_date_remains_supported(self):
        self.assertEqual(normalize_sample_filing_date("2026-08-26"),"2026-08-26")
        x=parse_header(hdr(),rec("2026-08-26"),CAL)
        self.assertEqual(x["header_status"],"PASS_SAME_DATE")

    def test_invalid_sample_filing_date_fails_closed(self):
        self.assertIsNone(normalize_sample_filing_date("31/03/2009"))
        x=parse_header(hdr("20090331","20090331101759"),rec("31/03/2009"),CAL)
        self.assertEqual(x["header_status"],"HEADER_MISMATCH_OR_INVALID")

    def test_same_date(self):
        x=parse_header(hdr(),rec(),CAL)
        self.assertEqual(x["header_status"],"PASS_SAME_DATE")
        self.assertEqual(x["acceptance_datetime_utc"],"2026-08-26T19:00:00Z")
        self.assertIn(x["header_status"],PASS)
    def test_previous_date_after_10pm_is_quarantined_not_inferred_from_commencement(self):
        x=parse_header(hdr("20260827","20260826221500"),rec("2026-08-27"),CAL)
        self.assertEqual(x["header_status"],"ACCEPTANCE_FILED_DATE_MISMATCH_UNRESOLVED")
        self.assertIn("TRANSMISSION_COMMENCEMENT_UNOBSERVED",x["acceptance_filed_date_rule"])
    def test_friday_to_monday_acceptance_filed_date_mismatch_is_quarantined(self):
        x=parse_header(hdr("20260831","20260828221500"),rec("2026-08-31"),CAL)
        self.assertEqual(x["header_status"],"ACCEPTANCE_FILED_DATE_MISMATCH_UNRESOLVED")
    def test_same_date_good_friday_is_sec_business_day(self):
        x=parse_header(hdr("20260403","20260403150000"),rec("2026-04-03"),CAL)
        self.assertEqual(x["header_status"],"PASS_SAME_DATE")
    def test_weekend_same_date_is_rejected(self):
        x=parse_header(hdr("20260829","20260829150000"),rec("2026-08-29"),CAL)
        self.assertEqual(x["header_status"],"HEADER_MISMATCH_OR_INVALID")
    def test_good_friday_is_sec_but_not_xnys_and_mismatch_is_quarantined(self):
        x=parse_header(hdr("20260403","20260402221500"),rec("2026-04-03"),CAL)
        self.assertEqual(x["header_status"],"ACCEPTANCE_FILED_DATE_MISMATCH_UNRESOLVED")
        self.assertFalse(CAL.is_session(pd.Timestamp("2026-04-03")))
    def test_special_federal_closures_are_not_sec_business_days(self):
        h=federal_holidays()
        for d in (date(2007,1,2),date(2018,12,5),date(2018,12,24),date(2019,12,24),date(2020,12,24),date(2021,6,18),date(2021,12,24),date(2021,12,31),date(2024,12,24),date(2025,1,9),date(2025,12,24),date(2025,12,26)):
            self.assertFalse(is_sec_business_day(d,h))
    def test_special_edgar_closure_rollovers(self):
        h=federal_holidays()
        self.assertEqual(next_sec_business_day(date(2018,12,21),h).isoformat(),"2018-12-26")
        self.assertEqual(next_sec_business_day(date(2019,12,23),h).isoformat(),"2019-12-26")
        self.assertEqual(next_sec_business_day(date(2020,12,23),h).isoformat(),"2020-12-28")
        self.assertEqual(next_sec_business_day(date(2021,6,17),h).isoformat(),"2021-06-21")
        self.assertEqual(next_sec_business_day(date(2025,12,23),h).isoformat(),"2025-12-29")
    def test_federal_holiday_rolls(self):
        self.assertEqual(next_sec_business_day(date(2026,7,2),federal_holidays()).isoformat(),"2026-07-06")
    def test_exactly_10pm_on_filed_date_passes_inclusive_rule(self):
        x=parse_header(hdr("20260826","20260826220000"),rec("2026-08-26"),CAL)
        self.assertEqual(x["header_status"],"PASS_SAME_DATE")

    def test_after_10pm_on_filed_date_is_quarantined(self):
        x=parse_header(hdr("20260826","20260826221500"),rec("2026-08-26"),CAL)
        self.assertEqual(x["header_status"],"ACCEPTANCE_OUTSIDE_EDGAR_HOURS")

    def test_date_as_of_change_mismatch_is_quarantined(self):
        x=parse_header(hdr("20260826","20260826150000",change="20260827"),rec("2026-08-26"),CAL)
        self.assertEqual(x["header_status"],"DATE_AS_OF_CHANGE_MISMATCH")

    def test_missing_optional_date_as_of_change_means_no_pac_indicated(self):
        x=parse_header(hdr("20260826","20260826150000",change=""),rec("2026-08-26"),CAL)
        self.assertEqual(x["header_status"],"PASS_SAME_DATE")
        self.assertEqual(x["date_as_of_change_status"],"NOT_REPORTED_OPTIONAL_FIELD")

    def test_sgml_date_of_filing_date_change_tag_is_parsed(self):
        text="ACCESSION NUMBER: 0000320193-26-000058\nCONFORMED SUBMISSION TYPE: 4\nFILED AS OF DATE: 20260826\n<DATE-OF-FILING-DATE-CHANGE>20260826\n<ACCEPTANCE-DATETIME>20260826150000\n"
        x=parse_header(text,rec("2026-08-26"),CAL)
        self.assertEqual(x["header_status"],"PASS_SAME_DATE")
        self.assertEqual(x["date_as_of_change_status"],"MATCH")

    def test_invalid_date_as_of_change_is_quarantined(self):
        x=parse_header(hdr("20260826","20260826150000",change="not-a-date"),rec("2026-08-26"),CAL)
        self.assertEqual(x["header_status"],"MISSING_OR_INVALID_DATE_AS_OF_CHANGE")
    def test_before_10pm_mismatch_fails(self):
        x=parse_header(hdr("20260827","20260826215959"),rec("2026-08-27"),CAL)
        self.assertEqual(x["header_status"],"ACCEPTANCE_FILED_DATE_MISMATCH_UNRESOLVED")
    def test_weekend_acceptance_fails(self):
        x=parse_header(hdr("20260831","20260829221500"),rec("2026-08-31"),CAL)
        self.assertEqual(x["header_status"],"HEADER_MISMATCH_OR_INVALID")
    def test_wrong_form_or_accession_fails(self):
        self.assertEqual(parse_header(hdr(form="4/A"),rec(),CAL)["header_status"],"HEADER_MISMATCH_OR_INVALID")
        self.assertEqual(parse_header(hdr(acc="0000320193-26-000059"),rec(),CAL)["header_status"],"HEADER_MISMATCH_OR_INVALID")
    def test_missing_acceptance_fails(self):
        self.assertEqual(parse_header(hdr(accepted="bad"),rec(),CAL)["header_status"],"MISSING_OR_INVALID_ACCEPTANCE_DATETIME")

class ClockTests(unittest.TestCase):
    def test_after_hours_daily_bar_entry_is_later(self):
        x=map_acceptance_to_xnys("2026-08-26T22:15:00-04:00",CAL)
        self.assertEqual(x["event_only_next_xnys_open_session"],"2026-08-27")
        self.assertEqual(x["daily_bar_signal_next_xnys_open_session"],"2026-08-28")
    def test_premarket_daily_bar_waits_for_next_day(self):
        x=map_acceptance_to_xnys("2026-08-26T08:00:00-04:00",CAL)
        self.assertEqual(x["event_only_next_xnys_open_session"],"2026-08-26")
        self.assertEqual(x["daily_bar_signal_next_xnys_open_session"],"2026-08-27")

if __name__=="__main__": unittest.main()
