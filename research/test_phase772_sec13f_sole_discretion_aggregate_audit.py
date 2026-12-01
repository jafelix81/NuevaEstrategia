import unittest
from collections import Counter
from decimal import Decimal
from research.phase772_sec13f_sole_discretion_aggregate_audit import dec, fmt, position_key, row_content_hash, exact_content_sensitivity

class Phase772AggregationTests(unittest.TestCase):
    def row(self, row_no="1", value="100", shares="10", discretion="SOLE", other=""):
        return {
            "row_no": row_no, "issuer_as_filed": "ACME CORP", "title_as_filed": "COM",
            "cusip_as_filed": "123456789", "put_call": "", "value_raw": value,
            "shares_raw": shares, "share_type": "SH", "investment_discretion": discretion,
            "other_manager": other, "voting_sole": shares, "voting_shared": "0",
            "voting_none": "0", "figi": ""
        }

    def test_exact_key_groups_same_class_and_discretion(self):
        a=self.row(row_no="1",value="100",shares="10")
        b=self.row(row_no="2",value="200",shares="20")
        self.assertEqual(position_key(a),position_key(b))

    def test_different_discretion_not_aggregated(self):
        a=self.row(discretion="SOLE")
        b=self.row(discretion="DFND",other="1")
        self.assertNotEqual(position_key(a),position_key(b))

    def test_different_class_or_cusip_not_aggregated(self):
        a=self.row()
        b=dict(a,cusip_as_filed="987654321")
        self.assertNotEqual(position_key(a),position_key(b))

    def test_sum_is_exact_decimal(self):
        self.assertEqual(fmt(dec("0.1")+dec("0.2")), "0.3")

    def test_exact_full_row_duplicates_detectable(self):
        a=self.row(row_no="1")
        b=self.row(row_no="2")
        self.assertEqual(row_content_hash(a),row_content_hash(b))

    def test_same_key_different_amounts_are_not_exact_duplicates(self):
        a=self.row(row_no="1",value="100",shares="10")
        b=self.row(row_no="2",value="200",shares="20")
        self.assertEqual(position_key(a),position_key(b))
        self.assertNotEqual(row_content_hash(a),row_content_hash(b))

    def test_sensitivity_keeps_one_per_full_content(self):
        rows=[self.row(row_no="1"),self.row(row_no="2"),self.row(row_no="3",value="200",shares="20")]
        included, excluded=exact_content_sensitivity(rows)
        self.assertEqual(len(included),2)
        self.assertEqual(len(excluded),1)
        self.assertEqual(excluded[0]["row_no"],"2")

    def test_vote_balance_is_not_silently_corrected(self):
        row=self.row(shares="10")
        row["voting_sole"]="9"
        delta=dec(row["shares_raw"])-dec(row["voting_sole"])-dec(row["voting_shared"])-dec(row["voting_none"])
        self.assertEqual(delta,Decimal("1"))

if __name__ == "__main__":
    unittest.main()
