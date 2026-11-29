import csv
from collections import Counter
import hashlib
import json
import unittest
from pathlib import Path

from research.phase708_nport_isin_nsin_crosswalk import (
    build_crosswalk,
    isin_is_valid_luhn,
)


def match(isins, issuer="DIPLOMA PLC"):
    return {
        "issuer_names": [issuer],
        "isins": list(isins),
        "filing_dates": ["2023-11-06"],
        "series_ids": ["S000000001"],
        "issuer_leis": ["2138008OGI7VYG8FGR19"],
        "rows": 1,
    }


def cluster(cusip="000182663", issuer="DIPLOMA PLC",
            title="COMMON STOCK - FOREIGN", isins=("GB0001826634",),
            nport_issuer=None):
    return {
        "cusip_as_filed": cusip,
        "issuer_as_filed": issuer,
        "title_of_class_as_filed": title,
        "row_count": 1,
        "matches": {
            "ISSUER_ONLY_CLASS_DIFF": match(
                isins, issuer=nport_issuer if nport_issuer is not None else issuer
            ),
        },
    }


def summary(clusters_by_snapshot=None):
    clusters_by_snapshot = clusters_by_snapshot or {}
    return {
        "phase": 707,
        "status": "PASS_NPORT_CROSS_SOURCE_FEASIBILITY_PILOT",
        "pacer_target": {
            "pacer_non_option_mismatch_rows": 1,
            "pacer_distinct_as_filed_cusips": 1,
            "pacer_distinct_issuer_class_clusters": 1,
        },
        "snapshots": [
            {
                "snapshot_label": label,
                "clusters": clusters_by_snapshot.get(label, []),
            }
            for label in ("2019Q4", "2023Q4", "2026Q3")
        ],
    }


class Phase708IsinNsinTests(unittest.TestCase):
    def test_valid_non_us_isin_luhn(self):
        self.assertTrue(isin_is_valid_luhn("GB0001826634"))
        self.assertTrue(isin_is_valid_luhn("IE0001826639"))

    def test_invalid_isin_check_digit_rejected(self):
        self.assertFalse(isin_is_valid_luhn("GB0001826635"))

    def test_isin_shape_required(self):
        self.assertFalse(isin_is_valid_luhn("GB000182663"))
        self.assertFalse(isin_is_valid_luhn("1B0001826634"))

    def test_exact_nsin_and_issuer_match_is_retained(self):
        result = build_crosswalk(summary({"2026Q3": [cluster()]}))
        self.assertEqual(result["cohort"]["crosswalk_unique_identifiers"], 1)
        row = result["crosswalk"][0]
        self.assertEqual(row["cusip_column_as_filed"], "000182663")
        self.assertEqual(row["isin_observed"], "GB0001826634")
        self.assertEqual(row["isin_nsin"], "000182663")
        self.assertEqual(row["snapshots"], ["2026Q3"])

    def test_us_isin_prefix_not_treated_as_non_us_nsin(self):
        result = build_crosswalk(summary({
            "2026Q3": [cluster(isins=("US0001826637",))]
        }))
        self.assertEqual(result["cohort"]["crosswalk_unique_identifiers"], 0)

    def test_exact_nsin_component_required(self):
        result = build_crosswalk(summary({
            "2026Q3": [cluster(isins=("GB0001826642",))]
        }))
        self.assertEqual(result["cohort"]["crosswalk_unique_identifiers"], 0)

    def test_exact_normalized_issuer_required(self):
        result = build_crosswalk(summary({
            "2026Q3": [cluster(issuer="DIPLOMA PLC", nport_issuer="OTHER PLC")]
        }))
        self.assertEqual(result["cohort"]["crosswalk_unique_identifiers"], 0)

    def test_issuer_title_taxonomy_does_not_need_to_match_13f_class(self):
        result = build_crosswalk(summary({
            "2026Q3": [cluster(title="COMMON STOCK - FOREIGN")]
        }))
        self.assertEqual(result["cohort"]["crosswalk_unique_identifiers"], 1)

    def test_same_isin_preserves_distinct_13f_title_variants(self):
        result = build_crosswalk(summary({
            "2026Q3": [
                cluster(title="COMMON STOCK - FOREIGN US"),
                cluster(title="COMMON STOCK - FOREIGN US$"),
            ]
        }))
        self.assertEqual(result["cohort"]["crosswalk_issuer_class_clusters"], 2)
        self.assertEqual(len(result["crosswalk"]), 2)
        self.assertEqual(len(result["duplicate_title_variant_identifiers"]), 1)
        self.assertEqual(
            result["duplicate_title_variant_identifiers"][0]["title_variants"],
            ["COMMON STOCK - FOREIGN US", "COMMON STOCK - FOREIGN US$"],
        )

    def test_multiple_isins_for_one_cluster_are_quarantined(self):
        with self.assertRaisesRegex(ValueError, "conflicting ISIN evidence"):
            build_crosswalk(summary({
                "2026Q3": [cluster(isins=("GB0001826634", "IE0001826639"))]
            }))

    def test_one_as_filed_value_cannot_map_to_two_isins_across_snapshots(self):
        with self.assertRaisesRegex(ValueError, "conflicting ISIN evidence|multiple ISINs"):
            build_crosswalk(summary({
                "2019Q4": [cluster(isins=("GB0001826634",))],
                "2026Q3": [cluster(isins=("IE0001826639",))],
            }))

    def test_snapshot_persistence_is_counted_by_unique_identifier(self):
        result = build_crosswalk(summary({
            "2019Q4": [cluster()],
            "2023Q4": [cluster()],
            "2026Q3": [cluster()],
        }))
        self.assertEqual(
            result["persistence_counts_unique_identifiers_by_number_of_snapshots"],
            {"3": 1},
        )

    def test_no_source_repair_or_signal_is_authorized(self):
        result = build_crosswalk(summary({"2026Q3": [cluster()]}))
        self.assertFalse(result["controls"]["original_13f_column3_values_modified"])
        self.assertFalse(result["controls"]["check_digit_only_candidates_applied"])
        self.assertFalse(result["controls"]["signal_eligible"])
        self.assertTrue(result["controls"]["f80_baseline_frozen"])
        self.assertEqual(result["controls"]["data_spend_usd"], 0)

    def test_three_expected_snapshots_are_required(self):
        incomplete = {
            "phase": 707,
            "status": "PASS_NPORT_CROSS_SOURCE_FEASIBILITY_PILOT",
            "pacer_target": {},
            "snapshots": [{"snapshot_label": "2026Q3", "clusters": []}],
        }
        with self.assertRaisesRegex(ValueError, "three expected snapshots"):
            build_crosswalk(incomplete)

    def test_committed_crosswalk_csv_hash_matches_manifest(self):
        root = Path(__file__).parent
        manifest = json.loads(
            (root / "phase708_nport_isin_nsin_pacer_crosswalk_2026-11-29.json").read_text()
        )
        csv_path = root / "phase708_pacer_isin_nsin_crosswalk_2026-11-29.csv"
        actual = hashlib.sha256(csv_path.read_bytes()).hexdigest()
        self.assertEqual(
            actual,
            manifest["crosswalk_csv_sha256"],
            "actual CSV SHA-256: " + actual,
        )

    def test_committed_csv_rows_have_exact_nsin_and_valid_non_us_isin(self):
        root = Path(__file__).parent
        csv_path = root / "phase708_pacer_isin_nsin_crosswalk_2026-11-29.csv"
        with csv_path.open(newline="", encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
        self.assertEqual(len(rows), 64)
        ids = {}
        countries = {}
        snapshots_by_id = {}
        row_totals = Counter()
        for row in rows:
            original = row["cusip_column_as_filed"]
            isin = row["isin_observed"]
            self.assertEqual(original, row["isin_nsin"])
            self.assertNotEqual(row["isin_country_prefix"], "US")
            self.assertEqual(row["isin_luhn_valid"], "true")
            self.assertTrue(isin_is_valid_luhn(isin))
            if original in ids:
                self.assertEqual(ids[original], isin)
            else:
                ids[original] = isin
                countries[original] = row["isin_country_prefix"]
                snapshots_by_id[original] = set(row["snapshots"].split(" | "))
            for label in ("2019Q4", "2023Q4", "2026Q3"):
                row_totals[label] += int(row[f"pacer_rows_{label}"])
        self.assertEqual(len(ids), 62)
        self.assertEqual(len(set(ids.values())), 62)
        self.assertEqual(
            dict(Counter(countries.values())),
            {"GB": 56, "IE": 3, "JE": 2, "IM": 1},
        )
        self.assertEqual(
            dict(Counter(len(value) for value in snapshots_by_id.values())),
            {3: 51, 2: 5, 1: 6},
        )
        self.assertEqual(
            dict(row_totals),
            {"2019Q4": 92, "2023Q4": 102, "2026Q3": 114},
        )

    def test_committed_summary_counts_and_persistence(self):
        root = Path(__file__).parent
        manifest = json.loads(
            (root / "phase708_nport_isin_nsin_pacer_crosswalk_2026-11-29.json").read_text()
        )
        self.assertEqual(manifest["nport_cross_source_matches"]["unique_as_filed_values"], 62)
        self.assertEqual(manifest["nport_cross_source_matches"]["issuer_class_clusters"], 64)
        self.assertEqual(manifest["nport_cross_source_matches"]["pacer_rows_2026Q3"], 114)
        self.assertEqual(manifest["unresolved_after_nsin_screen"]["unique_as_filed_values"], 970)
        self.assertEqual(
            manifest["persistence_counts_unique_identifiers_by_number_of_snapshots"],
            {"1": 6, "2": 5, "3": 51},
        )


if __name__ == "__main__":
    unittest.main()
