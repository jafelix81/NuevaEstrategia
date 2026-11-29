#!/usr/bin/env python3
"""Phase 708 — identify non-US ISIN NSIN matches in the Phase 707 N-PORT pilot.

This is an offline, deterministic transformation of the Phase 707 summary
artifact. It does not alter 13F source values or create a security master.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

SNAPSHOT_REPORT_DATES = {
    "2019Q4": "2019-09-30",
    "2023Q4": "2023-09-30",
    "2026Q3": "2026-06-30",
}
PHASE707_ARTIFACT_ID = 15305791684
PHASE707_ARTIFACT_ZIP_SHA256 = "b717566a1100e5de176463761cd7460487eed0acc843c1e9781baab3cb687d2a"
EXPECTED_SUMMARY_SHA256 = "1854cab97a9864a856e768149af05584450575f2b4161870b859d5b4028c31ca"


def normalize_label(value: object) -> str:
    return " ".join(re.sub(r"[^A-Z0-9]+", " ", str(value or "").upper()).split())


def isin_is_valid_luhn(value: object) -> bool:
    """Validate ISO 6166 shape and its modulus-10/Luhn check digit."""
    isin = str(value or "").strip().upper()
    if len(isin) != 12 or not isin[:2].isalpha() or not isin[-1].isdigit():
        return False
    if not isin[2:11].isalnum():
        return False
    expanded = "".join(
        str(ord(ch) - 55) if ch.isalpha() else ch for ch in isin[:-1]
    ) + isin[-1]
    total = 0
    parity = len(expanded) % 2
    for index, char in enumerate(expanded):
        digit = int(char)
        if index % 2 == parity:
            digit *= 2
            if digit > 9:
                digit -= 9
        total += digit
    return total % 10 == 0


def _cluster_nsin_evidence(cluster: dict) -> list[dict]:
    """Return only exact issuer + non-US ISIN NSIN matches for one 13F cluster."""
    original = str(cluster.get("cusip_as_filed") or "").strip().upper()
    issuer = normalize_label(cluster.get("issuer_as_filed"))
    if not original or not issuer:
        return []

    evidence = []
    for match_type, match in (cluster.get("matches") or {}).items():
        issuer_names = {normalize_label(x) for x in match.get("issuer_names", [])}
        if issuer not in issuer_names:
            continue
        for raw_isin in match.get("isins", []):
            isin = str(raw_isin or "").strip().upper()
            if not isin_is_valid_luhn(isin):
                continue
            if isin[:2] == "US":
                continue
            nsin = isin[2:11]
            if nsin != original:
                continue
            evidence.append({
                "isin": isin,
                "match_type": match_type,
                "match": match,
            })
    return evidence


def build_crosswalk(summary: dict) -> dict:
    if summary.get("phase") != 707:
        raise ValueError("input is not a Phase 707 summary")
    if summary.get("status") != "PASS_NPORT_CROSS_SOURCE_FEASIBILITY_PILOT":
        raise ValueError("Phase 707 source pilot did not pass")
    snapshots = summary.get("snapshots") or []
    if {x.get("snapshot_label") for x in snapshots} != set(SNAPSHOT_REPORT_DATES):
        raise ValueError("Phase 707 summary must contain the three expected snapshots")

    grouped = {}
    snapshot_unique = defaultdict(set)
    snapshot_clusters = Counter()
    snapshot_rows = Counter()
    conflict_values = []

    for snapshot in snapshots:
        label = snapshot["snapshot_label"]
        for cluster in snapshot.get("clusters", []):
            evidence = _cluster_nsin_evidence(cluster)
            if not evidence:
                continue
            isins = {x["isin"] for x in evidence}
            if len(isins) != 1:
                conflict_values.append({
                    "snapshot": label,
                    "cusip_column_as_filed": cluster.get("cusip_as_filed"),
                    "isins": sorted(isins),
                })
                continue
            isin = next(iter(isins))
            original = str(cluster["cusip_as_filed"]).strip().upper()
            issuer = str(cluster["issuer_as_filed"]).strip()
            title = str(cluster.get("title_of_class_as_filed") or "").strip()
            key = (original, normalize_label(issuer), title)
            record = grouped.setdefault(key, {
                "cusip_column_as_filed": original,
                "issuer_as_filed": issuer,
                "title_of_class_variants": [],
                "isin_observed": isin,
                "isin_country_prefix": isin[:2],
                "isin_nsin": isin[2:11],
                "isin_check_digit": isin[-1],
                "isin_luhn_valid": True,
                "snapshots": [],
                "pacer_13f_rows_by_snapshot": {},
                "issuer_class_clusters_by_snapshot": {},
                "nport_filing_dates_by_snapshot": defaultdict(set),
                "nport_series_ids_by_snapshot": defaultdict(set),
                "nport_issuer_leis": set(),
                "evidence_types_by_snapshot": defaultdict(set),
            })
            if record["isin_observed"] != isin:
                conflict_values.append({
                    "snapshot": label,
                    "cusip_column_as_filed": original,
                    "isins": sorted({record["isin_observed"], isin}),
                })
                continue

            record["title_of_class_variants"].append(title)
            record["snapshots"].append(label)
            record["pacer_13f_rows_by_snapshot"][label] = (
                record["pacer_13f_rows_by_snapshot"].get(label, 0)
                + int(cluster.get("row_count") or 0)
            )
            record["issuer_class_clusters_by_snapshot"][label] = (
                record["issuer_class_clusters_by_snapshot"].get(label, 0) + 1
            )
            snapshot_unique[label].add(original)
            snapshot_clusters[label] += 1
            snapshot_rows[label] += int(cluster.get("row_count") or 0)
            for item in evidence:
                match = item["match"]
                record["evidence_types_by_snapshot"][label].add(item["match_type"])
                record["nport_filing_dates_by_snapshot"][label].update(
                    str(x) for x in match.get("filing_dates", []) if x
                )
                record["nport_series_ids_by_snapshot"][label].update(
                    str(x) for x in match.get("series_ids", []) if x
                )
                record["nport_issuer_leis"].update(
                    str(x).upper() for x in match.get("issuer_leis", [])
                    if re.fullmatch(r"[A-Z0-9]{20}", str(x).upper())
                )

    if conflict_values:
        raise ValueError(f"conflicting ISIN evidence: {conflict_values[:3]}")

    crosswalk = []
    for record in grouped.values():
        crosswalk.append({
            "cusip_column_as_filed": record["cusip_column_as_filed"],
            "issuer_as_filed": record["issuer_as_filed"],
            "title_of_class_variants": sorted(set(record["title_of_class_variants"])),
            "isin_observed": record["isin_observed"],
            "isin_country_prefix": record["isin_country_prefix"],
            "isin_nsin": record["isin_nsin"],
            "isin_check_digit": record["isin_check_digit"],
            "isin_luhn_valid": record["isin_luhn_valid"],
            "snapshots": sorted(set(record["snapshots"])),
            "pacer_13f_rows_by_snapshot": dict(sorted(record["pacer_13f_rows_by_snapshot"].items())),
            "issuer_class_clusters_by_snapshot": dict(sorted(record["issuer_class_clusters_by_snapshot"].items())),
            "nport_filing_date_range_by_snapshot": {
                label: [min(values), max(values)]
                for label, values in sorted(record["nport_filing_dates_by_snapshot"].items())
                if values
            },
            "nport_series_count_by_snapshot": {
                label: len(values)
                for label, values in sorted(record["nport_series_ids_by_snapshot"].items())
            },
            "nport_issuer_leis": sorted(record["nport_issuer_leis"]),
            "evidence_types_by_snapshot": {
                label: sorted(values)
                for label, values in sorted(record["evidence_types_by_snapshot"].items())
            },
        })
    crosswalk.sort(key=lambda x: (
        x["isin_country_prefix"], x["issuer_as_filed"], x["cusip_column_as_filed"]
    ))

    # A single as-filed value must not point to multiple ISINs across classes.
    isins_by_original = defaultdict(set)
    titles_by_original = defaultdict(set)
    issuer_by_original = {}
    for row in crosswalk:
        original = row["cusip_column_as_filed"]
        isins_by_original[original].add(row["isin_observed"])
        titles_by_original[original].update(row["title_of_class_variants"])
        issuer_by_original[original] = row["issuer_as_filed"]
    conflicting_originals = {
        key: sorted(value) for key, value in isins_by_original.items() if len(value) != 1
    }
    if conflicting_originals:
        raise ValueError(f"one 13F value maps to multiple ISINs: {conflicting_originals}")

    pacer = summary.get("pacer_target") or {}
    total_ids = int(pacer.get("pacer_distinct_as_filed_cusips") or 0)
    total_clusters = int(pacer.get("pacer_distinct_issuer_class_clusters") or 0)
    total_rows = int(pacer.get("pacer_non_option_mismatch_rows") or 0)
    matched_ids = len(isins_by_original)
    matched_clusters_2026 = snapshot_clusters["2026Q3"]
    matched_rows_2026 = snapshot_rows["2026Q3"]

    unique_country_counts = Counter()
    persistence_counts = Counter()
    for original, isin_set in isins_by_original.items():
        isin = next(iter(isin_set))
        unique_country_counts[isin[:2]] += 1
        observed = set()
        for row in crosswalk:
            if row["cusip_column_as_filed"] == original:
                observed.update(row["snapshots"])
        persistence_counts[len(observed)] += 1

    snapshot_summary = [
        {
            "snapshot": label,
            "report_date": SNAPSHOT_REPORT_DATES[label],
            "unique_identifiers": len(snapshot_unique[label]),
            "issuer_class_clusters": snapshot_clusters[label],
            "pacer_13f_rows": snapshot_rows[label],
        }
        for label in ("2019Q4", "2023Q4", "2026Q3")
    ]
    duplicate_title_variants = [
        {
            "cusip_column_as_filed": original,
            "issuer": issuer_by_original[original],
            "title_variants": sorted(titles),
            "isin": next(iter(isins_by_original[original])),
        }
        for original, titles in sorted(titles_by_original.items())
        if len(titles) > 1
    ]

    return {
        "phase": 708,
        "status": "PASS_ISIN_NSIN_CROSSWALK_CANDIDATES",
        "generated_from": {
            "phase707_artifact_id": PHASE707_ARTIFACT_ID,
            "phase707_artifact_zip_sha256": PHASE707_ARTIFACT_ZIP_SHA256,
        },
        "cohort": {
            "pacer_non_option_mismatch_rows": total_rows,
            "distinct_as_filed_identifiers": total_ids,
            "issuer_class_clusters": total_clusters,
            "crosswalk_unique_identifiers": matched_ids,
            "crosswalk_issuer_class_clusters": matched_clusters_2026,
            "crosswalk_pacer_rows_2026Q3": matched_rows_2026,
            "unresolved_unique_identifiers": total_ids - matched_ids,
            "unresolved_issuer_class_clusters_2026Q3": total_clusters - matched_clusters_2026,
            "unresolved_pacer_rows_2026Q3": total_rows - matched_rows_2026,
        },
        "country_counts_unique_identifiers": dict(sorted(unique_country_counts.items())),
        "persistence_counts_unique_identifiers_by_number_of_snapshots": {
            str(key): value for key, value in sorted(persistence_counts.items())
        },
        "snapshot_summary": snapshot_summary,
        "duplicate_title_variant_identifiers": duplicate_title_variants,
        "controls": {
            "original_13f_column3_values_modified": False,
            "check_digit_only_candidates_applied": False,
            "fuzzy_name_matching": False,
            "current_ticker_mapping_used": False,
            "historical_f80_membership_verified": False,
            "pit_availability_certified": False,
            "signal_eligible": False,
            "returns_or_alpha_tested": False,
            "bootstrap_or_loo": False,
            "holdout_used": False,
            "f80_baseline_frozen": True,
            "data_spend_usd": 0,
        },
        "interpretation": (
            "For 62 unique Pacer as-filed 13F column-3 values, the 9-character "
            "value exactly equals the NSIN component (ISIN[2:11]) of a valid "
            "non-US ISIN observed in an SEC N-PORT holding with an exact "
            "normalized issuer-name match. This is a strong alternative-identifier "
            "cross-source candidate, not proof that the 13F field is a valid CUSIP "
            "or a complete security-master mapping."
        ),
        "crosswalk": crosswalk,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, help="Phase 707 summary.json")
    parser.add_argument("--output", required=True, help="Phase 708 crosswalk JSON")
    parser.add_argument("--expected-sha256", default=EXPECTED_SUMMARY_SHA256)
    args = parser.parse_args()

    source = Path(args.input).read_bytes()
    digest = hashlib.sha256(source).hexdigest()
    expected = args.expected_sha256
    if expected and digest.lower() != expected.lower():
        raise SystemExit(f"input SHA-256 mismatch: {digest}")
    summary = json.loads(source)
    result = build_crosswalk(summary)
    result["generated_from"]["phase707_summary_sha256"] = digest
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    Path(args.output).write_text(
        json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(json.dumps({
        "phase": result["phase"],
        "status": result["status"],
        "cohort": result["cohort"],
        "country_counts_unique_identifiers": result["country_counts_unique_identifiers"],
        "persistence_counts_unique_identifiers_by_number_of_snapshots":
            result["persistence_counts_unique_identifiers_by_number_of_snapshots"],
        "snapshot_summary": result["snapshot_summary"],
        "phase707_summary_sha256": digest,
        "data_spend_usd": 0,
    }, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
