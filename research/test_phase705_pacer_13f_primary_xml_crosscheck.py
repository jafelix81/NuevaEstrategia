import unittest

from research.phase705_pacer_13f_primary_xml_crosscheck import (
    classify_rows,
    full_key,
    identity_key,
    parse_information_table,
    parse_primary_metadata,
)


class Phase705PacerPrimaryXmlTests(unittest.TestCase):
    def test_parse_primary_metadata_and_amendment_type(self):
        xml = b"""<?xml version="1.0"?>
        <edgarSubmission xmlns="http://www.sec.gov/edgar/thirteenffiler">
          <headerData><submissionType>13F-HR/A</submissionType>
            <filerInfo><filer><credentials><cik>0001616667</cik></credentials></filer>
              <periodOfReport>03-31-2026</periodOfReport></filerInfo>
          </headerData>
          <formData><coverPage><reportCalendarOrQuarter>03-31-2026</reportCalendarOrQuarter>
            <isAmendment>true</isAmendment><amendmentNo>1</amendmentNo>
            <amendmentInfo><amendmentType>NEW HOLDINGS</amendmentType></amendmentInfo>
            <filingManager><name>Pacer Advisors, Inc.</name></filingManager>
          </coverPage></formData>
        </edgarSubmission>"""
        result = parse_primary_metadata(xml)
        self.assertEqual(result["filer_cik"], "0001616667")
        self.assertEqual(result["submission_type"], "13F-HR/A")
        self.assertEqual(result["period_of_report"], "03-31-2026")
        self.assertEqual(result["amendment_type"], "NEW HOLDINGS")
        self.assertEqual(result["filing_manager_name"], "Pacer Advisors, Inc.")

    def test_parse_information_table_identity_and_full_fields(self):
        xml = b"""<?xml version="1.0"?>
        <informationTable xmlns="http://www.sec.gov/edgar/document/thirteenf/informationtable">
          <infoTable><nameOfIssuer>RTX CORP</nameOfIssuer><titleOfClass>COM</titleOfClass>
            <cusip>75513E105</cusip><value>100</value>
            <shrsOrPrnAmt><sshPrnamt>200</sshPrnamt><sshPrnamtType>SH</sshPrnamtType></shrsOrPrnAmt>
            <putCall></putCall><investmentDiscretion>SOLE</investmentDiscretion>
            <otherManager></otherManager><votingAuthority><Sole>200</Sole><Shared>0</Shared><None>0</None></votingAuthority>
          </infoTable>
        </informationTable>"""
        rows = parse_information_table(xml)
        self.assertEqual(len(rows), 1)
        self.assertEqual(identity_key(rows[0]), ("75513E105", "RTX CORP", "COM", ""))
        self.assertEqual(full_key(rows[0])[4], "200")

    def test_cusip_mismatch_is_not_repaired(self):
        rows = [{"cusip":"75513E105","issuer":"RTX CORP","title":"COM","put_call":""}]
        result = classify_rows(rows)
        self.assertEqual(result["rows"], 1)
        self.assertEqual(result["check_digit_mismatch_rows"], 1)
        self.assertEqual(result["non_option_like_mismatch_rows"], 1)
        self.assertEqual(rows[0]["cusip"], "75513E105")

    def test_option_marked_mismatch_not_in_non_option_cohort(self):
        rows = [{"cusip":"75513E105","issuer":"RTX CORP","title":"CALL","put_call":"PUT"}]
        result = classify_rows(rows)
        self.assertEqual(result["check_digit_mismatch_rows"], 1)
        self.assertEqual(result["non_option_like_mismatch_rows"], 0)


if __name__ == "__main__":
    unittest.main()
