import unittest
from research.phase771_sec13f_row_content_hash_audit import (
    row_content_hash, row_payload, legacy_phase765_hash, legacy_phase768_external_hash
)

class Phase771RowHashTests(unittest.TestCase):
    def base(self):
        return {
            "issuer_as_filed": "ACME CORP",
            "title_as_filed": "COM",
            "cusip_as_filed": "123456789",
            "put_call": "",
            "value_raw": "1000",
            "shares_raw": "25",
            "share_type": "SH",
            "investment_discretion": "SOLE",
            "other_manager": "",
            "voting_sole": "25",
            "voting_shared": "0",
            "voting_none": "0",
            "figi": "",
        }

    def test_hash_is_deterministic(self):
        row = self.base()
        self.assertEqual(row_content_hash(row), row_content_hash(dict(row)))

    def test_value_changes_hash(self):
        row = self.base()
        changed = dict(row, value_raw="1001")
        self.assertNotEqual(row_content_hash(row), row_content_hash(changed))

    def test_shares_changes_hash(self):
        row = self.base()
        changed = dict(row, shares_raw="26")
        self.assertNotEqual(row_content_hash(row), row_content_hash(changed))

    def test_source_aliases_produce_same_hash(self):
        raw = self.base()
        normalized = {
            "issuer": raw["issuer_as_filed"], "title": raw["title_as_filed"],
            "cusip": raw["cusip_as_filed"], "put_call": raw["put_call"],
            "value": raw["value_raw"], "shares": raw["shares_raw"],
            "share_type": raw["share_type"], "investment_discretion": raw["investment_discretion"],
            "other_manager": raw["other_manager"], "voting_sole": raw["voting_sole"],
            "voting_shared": raw["voting_shared"], "voting_none": raw["voting_none"],
            "figi": raw["figi"],
        }
        self.assertEqual(row_content_hash(raw), row_content_hash(normalized))

    def test_cusip_and_put_call_are_canonicalized(self):
        row = self.base()
        row["cusip_as_filed"] = "123456789"
        row["put_call"] = "call"
        other = dict(row, cusip_as_filed="123456789", put_call="CALL")
        self.assertEqual(row_content_hash(row), row_content_hash(other))

    def test_legacy_external_hash_omits_value_and_shares(self):
        row = self.base()
        changed = dict(row, value_raw="9999", shares_raw="999")
        self.assertEqual(legacy_phase768_external_hash(row), legacy_phase768_external_hash(changed))
        self.assertNotEqual(row_content_hash(row), row_content_hash(changed))

    def test_legacy_phase765_hash_includes_value_and_shares(self):
        row = self.base()
        changed = dict(row, value_raw="9999", shares_raw="999")
        self.assertNotEqual(legacy_phase765_hash(row), legacy_phase765_hash(changed))

    def test_payload_contains_all_thirteen_fields(self):
        self.assertEqual(
            set(row_payload(self.base())),
            {"issuer", "title", "cusip", "put_call", "value", "shares", "share_type",
             "investment_discretion", "other_manager", "voting_sole", "voting_shared",
             "voting_none", "figi"}
        )

if __name__ == "__main__":
    unittest.main()
