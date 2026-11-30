import unittest

from research.phase752_form4_semantic_owner_review_packet import (
    owner_labels_in_text,
    redact_footnote_text,
    redact_leak_check,
    relevant_excerpt,
)

class Phase752RedactionTests(unittest.TestCase):
    def setUp(self):
        self.owners = [
            {
                "name_raw": "Alexandra Example",
                "name_norm": "alexandra example",
                "cik": "0000123456",
            },
            {
                "name_raw": "Robert Sample",
                "name_norm": "robert sample",
                "cik": "0000654321",
            },
        ]

    def test_full_owner_name_and_cik_are_replaced(self):
        raw = "Alexandra Example (CIK 0000123456) is the direct holder."
        redacted = redact_footnote_text(raw, self.owners)
        self.assertIn("OWNER_1", redacted)
        self.assertNotIn("Alexandra Example".casefold(), redacted)
        self.assertNotIn("0000123456", redacted)
        self.assertTrue(redact_leak_check(redacted, self.owners))

    def test_owner_last_name_is_not_left_in_trust_name(self):
        raw = "Alexandra Example is trustee of the Example Family Trust."
        redacted = redact_footnote_text(raw, self.owners)
        self.assertNotIn("example", redacted)
        self.assertIn("family trust", redacted)

    def test_reversed_owner_name_order_is_detected(self):
        raw = "Example, Alexandra, as trustee, holds the securities."
        self.assertEqual(owner_labels_in_text(raw, self.owners), ["OWNER_1"])

    def test_cik_match_is_detected(self):
        raw = "Reporting person CIK 0000654321 has voting power."
        self.assertEqual(owner_labels_in_text(raw, self.owners), ["OWNER_2"])

    def test_role_phrases_are_preserved(self):
        raw = "The shares are directly held by Alexandra Example as trustee for the benefit of a family trust."
        redacted = redact_footnote_text(raw, self.owners)
        self.assertIn("directly held by", redacted)
        self.assertIn("trustee", redacted)
        self.assertIn("for the benefit of", redacted)
        self.assertIn("family trust", redacted)

    def test_price_quantity_and_percent_are_removed(self):
        raw = "The person purchased 120 shares for $1,234.50, representing 5.2%."
        redacted = redact_footnote_text(raw, self.owners)
        self.assertNotIn("$1,234.50", redacted)
        self.assertNotIn("120 shares", redacted)
        self.assertNotIn("5.2%", redacted)
        self.assertIn("[amount]", redacted)
        self.assertIn("[quantity]", redacted)
        self.assertIn("[percent]", redacted)

    def test_person_email_phone_and_address_are_removed(self):
        raw = "Contact Dr. Jane Doe at jane@example.com or 212-555-1212 at 10 Main Street."
        redacted = redact_footnote_text(raw, self.owners)
        self.assertNotIn("jane doe", redacted)
        self.assertNotIn("jane@example.com", redacted)
        self.assertNotIn("212-555-1212", redacted)
        self.assertNotIn("10 main street", redacted)

    def test_relevant_excerpt_keeps_owner_and_relation(self):
        raw = "Alexandra Example purchased the securities. She is the general partner of the trust."
        item = relevant_excerpt(raw, self.owners)
        self.assertTrue(item["redaction_pass"])
        self.assertIn("OWNER_1", item["text"])
        self.assertIn("general partner", item["text"])

    def test_other_proper_names_are_masked(self):
        raw = "The securities are held by John Smith for the benefit of the family trust."
        redacted = redact_footnote_text(raw, self.owners)
        self.assertNotIn("john smith", redacted)
        self.assertIn("[entity]", redacted)
        self.assertIn("family trust", redacted)

if __name__ == "__main__":
    unittest.main()
