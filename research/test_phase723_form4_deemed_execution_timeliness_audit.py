from __future__ import annotations

import unittest
import xml.etree.ElementTree as ET

from research import phase723_form4_deemed_execution_timeliness_audit as p


def xml_doc(rows: str) -> bytes:
    return f"""<ownershipDocument>
      <issuer><issuerCik>0000000001</issuerCik></issuer>
      <nonDerivativeTable>{rows}</nonDerivativeTable>
    </ownershipDocument>""".encode()


def row(date: str, *, deemed: str | None = None, timeliness: str | None = None,
        code: str = "P", acquired: str = "A", form_type: str = "4",
        swap: str = "0", ownership: str = "D", security: str = "Common Stock") -> str:
    deemed_xml = "" if deemed is None else f"<deemedExecutionDate><value>{deemed}</value></deemedExecutionDate>"
    timely_xml = "" if timeliness is None else f"<transactionTimeliness><value>{timeliness}</value></transactionTimeliness>"
    return f"""<nonDerivativeTransaction>
      <securityTitle><value>{security}</value></securityTitle>
      <transactionDate><value>{date}</value></transactionDate>
      {deemed_xml}{timely_xml}
      <transactionCoding><transactionFormType>{form_type}</transactionFormType><transactionCode>{code}</transactionCode><equitySwapInvolved>{swap}</equitySwapInvolved></transactionCoding>
      <transactionAmounts><transactionShares><value>999</value></transactionShares><transactionAcquiredDisposedCode><value>{acquired}</value></transactionAcquiredDisposedCode></transactionAmounts>
      <ownershipNature><directOrIndirectOwnership><value>{ownership}</value></directOrIndirectOwnership></ownershipNature>
    </nonDerivativeTransaction>"""


class Phase723Tests(unittest.TestCase):
    def test_future_row_with_absent_deemed_and_timeliness_fields(self):
        rows = p.extract_future_row_metadata(xml_doc(row("2020-03-30")), "2020-03-20")
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["deemed_execution_date_status"], "ABSENT")
        self.assertEqual(rows[0]["transaction_timeliness_status"], "ABSENT")
        self.assertEqual(rows[0]["transaction_timeliness_category"], "NOT_REPORTED")
        self.assertTrue(rows[0]["transaction_form_type_is_4"])

    def test_future_row_with_deemed_date_and_late_timeliness(self):
        rows = p.extract_future_row_metadata(
            xml_doc(row("2020-03-30", deemed="2020-03-31", timeliness="L", ownership="I", swap="1", security="Preferred Stock")),
            "2020-03-20",
        )
        self.assertEqual(rows[0]["deemed_execution_date_status"], "PRESENT_VALUE")
        self.assertEqual(rows[0]["deemed_execution_date_vs_transaction_date"], "AFTER")
        self.assertEqual(rows[0]["deemed_execution_date_vs_filing_date"], "AFTER")
        self.assertEqual(rows[0]["transaction_timeliness_category"], "LATE")
        self.assertEqual(rows[0]["equity_swap_category"], "YES")
        self.assertEqual(rows[0]["ownership_form"], "I")
        self.assertEqual(rows[0]["security_category"], "PREFERRED")

    def test_empty_deemed_date_is_distinct_from_absent(self):
        rows = p.extract_future_row_metadata(
            xml_doc(row("2020-03-30", deemed="")),
            "2020-03-20",
        )
        self.assertEqual(rows[0]["deemed_execution_date_status"], "PRESENT_EMPTY")

    def test_nonfuture_or_non_pa_rows_are_excluded(self):
        content = xml_doc(
            row("2020-03-19") +
            row("2020-03-30", code="S") +
            row("2020-03-30", acquired="D")
        )
        self.assertEqual(p.extract_future_row_metadata(content, "2020-03-20"), [])

    def test_timeliness_categories_are_conservative(self):
        self.assertEqual(p.timeliness_category(None), "NOT_REPORTED")
        self.assertEqual(p.timeliness_category("L"), "LATE")
        self.assertEqual(p.timeliness_category("E"), "EARLY")
        self.assertEqual(p.timeliness_category("X"), "OTHER_PRESENT")

    def test_equity_swap_and_security_categories(self):
        self.assertEqual(p.equity_swap_category("0"), "NO")
        self.assertEqual(p.equity_swap_category("1"), "YES")
        self.assertEqual(p.security_category("Common Stock, $0.01 par"), "COMMON_STOCK")
        self.assertEqual(p.security_category("Preferred Stock"), "PREFERRED")
        self.assertEqual(p.security_category(None), "UNKNOWN")

    def test_output_does_not_retain_raw_transaction_values(self):
        rows = p.extract_future_row_metadata(xml_doc(row("2020-03-30")), "2020-03-20")
        serialized = str(rows).lower()
        self.assertNotIn("2020-03-30", serialized)
        self.assertNotIn("999", serialized)
        self.assertNotIn("price", serialized)
        self.assertNotIn("footnote", serialized)


if __name__ == "__main__":
    unittest.main()
