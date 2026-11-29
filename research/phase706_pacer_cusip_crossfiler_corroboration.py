#!/usr/bin/env python3
"""Phase 706 — cross-filer corroboration census for Pacer 13F CUSIP candidates.

This is a data-quality audit only. A check-digit candidate is not a correction.
The same SEC quarterly archives are used for corroboration, so results are not
independent issuer identity proof and must not be promoted to a security master.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import sys
import time
import zipfile
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from research.phase614_sec_13f_first_seen_capture import configure_sec_user_agent
from research.phase699_sec13f_value_regime_and_holdings_integrity import (
    DATASETS, cell, download_to_temp, find_index, find_member,
)
from research.phase700_sec13f_cusip_checkdigit_audit import (
    classify_cusip, expected_cusip_check_digit,
)
from research.phase703_sec13f_cusip_mismatch_cluster_census import instrument_bucket
from research.phase704_sec13f_filer_cik_error_concentration import read_filing_index

PACER_CIK = "0001616667"
PACER_ACCESSIONS = {
    "0000894189-26-017939",
    "0000894189-26-022265",
}
SOURCE_LABELS = ("2018_q1", "2026_jun_jul_aug")
MAX_EXAMPLES = 5


def norm(value: object) -> str:
    return " ".join(str(value or "").strip().upper().split()) or "<BLANK>"


def check_digit_candidate(raw_cusip: object) -> str | None:
    """Return a check-digit-only candidate for a 9-character mismatch."""
    raw = str(raw_cusip or "").strip().upper()
    if classify_cusip(raw)["status"] != "CHECK_DIGIT_MISMATCH":
        return None
    expected = expected_cusip_check_digit(raw)
    if expected is None:
        return None
    return raw[:8] + str(expected)


def _new_group() -> dict:
    return {"rows": 0, "accessions": set(), "filers": set(), "filing_dates": set(), "report_periods": set()}


def _add_group(groups: dict, key: tuple, accession: str, filing: dict) -> None:
    item = groups.setdefault(key, _new_group())
    item["rows"] += 1
    item["accessions"].add(accession)
    if filing.get("filer_cik"):
        item["filers"].add(filing["filer_cik"])
    if filing.get("filing_date"):
        item["filing_dates"].add(filing["filing_date"])
    if filing.get("report_period"):
        item["report_periods"].add(filing["report_period"])


def read_infotable_header(reader) -> dict:
    header = [str(x).strip() for x in next(reader, [])]
    ix = {
        "accession": find_index(header, "ACCESSION_NUMBER"),
        "cusip": find_index(header, "CUSIP"),
        "issuer": find_index(header, "NAMEOFISSUER", "NAME_OF_ISSUER"),
        "title": find_index(header, "TITLEOFCLASS", "TITLE_OF_CLASS"),
        "put_call": find_index(header, "PUTCALL", "PUT_CALL"),
    }
    missing = [key for key, value in ix.items() if value is None]
    if missing:
        raise ValueError("infotable_required_columns_missing:" + ",".join(missing))
    return ix


def collect_pacer_targets(zip_path: Path) -> tuple[dict, dict]:
    targets = {}
    accession_rows = defaultdict(int)
    accession_cusips = defaultdict(set)
    with zipfile.ZipFile(zip_path) as archive:
        filings, submission_stats = read_filing_index(archive)
        member = find_member(archive.namelist(), "INFOTABLE")
        with archive.open(member) as raw:
            reader = csv.reader(io.TextIOWrapper(raw, encoding="utf-8-sig", errors="replace", newline=""), delimiter="\t")
            ix = read_infotable_header(reader)
            for row in reader:
                accession = cell(row, ix["accession"])
                if accession not in PACER_ACCESSIONS:
                    continue
                filing = filings.get(accession)
                if not filing or filing.get("filer_cik") != PACER_CIK:
                    raise ValueError("pacer_accession_filer_identity_mismatch:" + accession)
                cusip = cell(row, ix["cusip"]).strip().upper()
                issuer = norm(cell(row, ix["issuer"]))
                title = norm(cell(row, ix["title"]))
                put_call = norm(cell(row, ix["put_call"]))
                if classify_cusip(cusip)["status"] != "CHECK_DIGIT_MISMATCH":
                    continue
                if instrument_bucket(cusip, title, put_call) != "NON_OPTION_LIKE":
                    continue
                candidate = check_digit_candidate(cusip)
                if not candidate:
                    continue
                key = (cusip, issuer, title, put_call)
                item = targets.setdefault(key, {
                    "cusip_as_filed": cusip,
                    "candidate_check_digit_only": candidate,
                    "issuer_as_filed": issuer,
                    "title_of_class_as_filed": title,
                    "put_call_as_filed": put_call,
                    "report_periods": set(),
                    "row_count": 0,
                    "accessions": set(),
                    "filing_dates": set(),
                })
                item["row_count"] += 1
                item["accessions"].add(accession)
                item["filing_dates"].add(filing["filing_date"])
                item["report_periods"].add(filing["report_period"])
                accession_rows[accession] += 1
                accession_cusips[accession].add(cusip)
    if set(accession_rows) != PACER_ACCESSIONS:
        raise ValueError("pacer_target_accession_set_incomplete")
    if accession_rows["0000894189-26-017939"] != 868 or accession_rows["0000894189-26-022265"] != 970:
        raise ValueError("pacer_target_row_count_drift")
    if len({key[0] for key in targets}) != 1032 or len(targets) != 1038:
        raise ValueError("pacer_target_identity_count_drift")
    meta = {
        "submission": submission_stats,
        "pacer_rows_by_accession": dict(sorted(accession_rows.items())),
        "pacer_distinct_cusips_by_accession": {k: len(v) for k, v in sorted(accession_cusips.items())},
        "pacer_non_option_mismatch_rows": sum(accession_rows.values()),
        "pacer_distinct_as_filed_cusips": len({key[0] for key in targets}),
        "pacer_distinct_issuer_class_clusters": len(targets),
    }
    return targets, meta


def scan_other_filers(zip_path: Path, candidate_set: set[str], original_set: set[str]) -> dict:
    groups = {}
    counts = {"rows_seen": 0, "unjoined_rows": 0, "missing_filer_cik_rows": 0, "candidate_or_original_hits": 0}
    with zipfile.ZipFile(zip_path) as archive:
        filings, _ = read_filing_index(archive)
        member = find_member(archive.namelist(), "INFOTABLE")
        with archive.open(member) as raw:
            reader = csv.reader(io.TextIOWrapper(raw, encoding="utf-8-sig", errors="replace", newline=""), delimiter="\t")
            ix = read_infotable_header(reader)
            for row in reader:
                counts["rows_seen"] += 1
                accession = cell(row, ix["accession"])
                filing = filings.get(accession)
                if not filing:
                    counts["unjoined_rows"] += 1
                    continue
                filer_cik = filing.get("filer_cik")
                if not filer_cik:
                    counts["missing_filer_cik_rows"] += 1
                    continue
                if filer_cik == PACER_CIK:
                    continue
                cusip = cell(row, ix["cusip"]).strip().upper()
                if cusip not in candidate_set and cusip not in original_set:
                    continue
                issuer = norm(cell(row, ix["issuer"]))
                title = norm(cell(row, ix["title"]))
                put_call = norm(cell(row, ix["put_call"]))
                if instrument_bucket(cusip, title, put_call) != "NON_OPTION_LIKE":
                    continue
                counts["candidate_or_original_hits"] += 1
                key = (cusip, issuer, title, put_call, filing["report_period"])
                _add_group(groups, key, accession, filing)
    return {"groups": groups, "counts": counts}


def _aggregate(items: list[tuple[tuple, dict]]) -> dict:
    rows = 0
    accessions, filers, periods, issuers, titles = set(), set(), set(), set(), set()
    examples = []
    for key, value in items:
        rows += value["rows"]
        accessions.update(value["accessions"])
        filers.update(value["filers"])
        periods.update(value["report_periods"])
        issuers.add(key[1])
        titles.add(key[2])
        if len(examples) < MAX_EXAMPLES:
            examples.append({
                "issuer": key[1], "title": key[2], "put_call": key[3],
                "report_period": key[4], "rows": value["rows"],
                "accessions": sorted(value["accessions"])[:3],
                "filer_ciks": sorted(value["filers"])[:5],
            })
    return {
        "rows": rows,
        "distinct_accessions": len(accessions),
        "distinct_other_filer_ciks": len(filers),
        "report_periods": sorted(periods),
        "issuer_labels": sorted(issuers)[:MAX_EXAMPLES],
        "title_labels": sorted(titles)[:MAX_EXAMPLES],
        "examples": examples,
    }


def summarize_cusip_matches(groups: dict, cusip: str, target: dict) -> dict:
    relevant = [(key, value) for key, value in groups.items() if key[0] == cusip]
    exact = [
        (key, value) for key, value in relevant
        if key[1] == target["issuer_as_filed"]
        and key[2] == target["title_of_class_as_filed"]
        and key[3] == target["put_call_as_filed"]
    ]
    target_periods = set(target.get("report_periods") or [])
    same_period_exact = [(key, value) for key, value in exact if key[4] in target_periods]
    same_issuer_other_class = [
        (key, value) for key, value in relevant
        if key[1] == target["issuer_as_filed"] and key[2] != target["title_of_class_as_filed"]
    ]
    different_issuer = [
        (key, value) for key, value in relevant
        if key[1] != target["issuer_as_filed"]
    ]
    return {
        "all_other_filer_matches": _aggregate(relevant),
        "exact_issuer_class_any_period": _aggregate(exact),
        "exact_issuer_class_same_report_period": _aggregate(same_period_exact),
        "same_issuer_different_class": _aggregate(same_issuer_other_class),
        "different_issuer_label": _aggregate(different_issuer),
        "non_exact_issuer_class_group_count": len(relevant) - len(exact),
    }


def evidence_class(candidate_2026: dict) -> str:
    same_period = candidate_2026["exact_issuer_class_same_report_period"]["rows"]
    exact_any = candidate_2026["exact_issuer_class_any_period"]["rows"]
    same_issuer_other_class = candidate_2026["same_issuer_different_class"]["rows"]
    other_issuer = candidate_2026["different_issuer_label"]["rows"]
    if same_period and (same_issuer_other_class or other_issuer):
        return "SAME_PERIOD_EXACT_SUPPORT_WITH_CONFLICTS"
    if same_period:
        return "SAME_PERIOD_EXACT_SUPPORT_NO_OBSERVED_CONFLICT"
    if exact_any:
        return "CROSS_PERIOD_EXACT_SUPPORT_ONLY"
    if same_issuer_other_class:
        return "SAME_ISSUER_DIFFERENT_CLASS_ONLY"
    if other_issuer:
        return "OTHER_ISSUER_LABEL_ONLY"
    if candidate_2026["all_other_filer_matches"]["rows"]:
        return "CANDIDATE_MATCH_WITH_UNRESOLVED_IDENTITY"
    return "NO_2026_CROSS_FILER_SUPPORT"


def build_cluster_results(targets: dict, scans: dict) -> list[dict]:
    output = []
    for key, target in sorted(targets.items()):
        candidate = target["candidate_check_digit_only"]
        original = target["cusip_as_filed"]
        c2026 = summarize_cusip_matches(scans["2026_jun_jul_aug"]["groups"], candidate, target)
        c2018 = summarize_cusip_matches(scans["2018_q1"]["groups"], candidate, target)
        o2026 = summarize_cusip_matches(scans["2026_jun_jul_aug"]["groups"], original, target)
        o2018 = summarize_cusip_matches(scans["2018_q1"]["groups"], original, target)
        output.append({
            **target,
            "accessions": sorted(target["accessions"]),
            "filing_dates": sorted(target["filing_dates"]),
            "report_periods": sorted(target["report_periods"]),
            "candidate_cross_filer_2026": c2026,
            "candidate_cross_filer_2018": c2018,
            "as_filed_cross_filer_2026": o2026,
            "as_filed_cross_filer_2018": o2018,
            "evidence_class_2026": evidence_class(c2026),
        })
    return output


def summarize_results(clusters: list[dict], source_meta: dict, scan_meta: dict) -> dict:
    counts = defaultdict(int)
    for item in clusters:
        counts[item["evidence_class_2026"]] += 1
    same_period_supported = [x for x in clusters if x["candidate_cross_filer_2026"]["exact_issuer_class_same_report_period"]["rows"] > 0]
    conflict_candidates = [x for x in clusters if x["candidate_cross_filer_2026"]["different_issuer_label"]["rows"] > 0 or x["candidate_cross_filer_2026"]["same_issuer_different_class"]["rows"] > 0]
    original_supported = [x for x in clusters if x["as_filed_cross_filer_2026"]["exact_issuer_class_same_report_period"]["rows"] > 0]
    ranked = sorted(
        clusters,
        key=lambda x: (
            -x["candidate_cross_filer_2026"]["exact_issuer_class_same_report_period"]["distinct_other_filer_ciks"],
            -x["candidate_cross_filer_2026"]["exact_issuer_class_same_report_period"]["rows"],
            x["cusip_as_filed"],
        ),
    )
    return {
        "pacer_target": source_meta,
        "sources": source_meta,
        "cross_filer_scan": scan_meta,
        "cluster_count": len(clusters),
        "evidence_class_counts": dict(sorted(counts.items())),
        "candidate_clusters_with_same_period_exact_support": len(same_period_supported),
        "candidate_cusips_with_same_period_exact_support": len({x["candidate_check_digit_only"] for x in same_period_supported}),
        "candidate_clusters_with_any_issuer_or_class_conflict": len(conflict_candidates),
        "as_filed_clusters_with_same_period_exact_support": len(original_supported),
        "top_25_candidate_support": [
            {
                "cusip_as_filed": x["cusip_as_filed"],
                "candidate": x["candidate_check_digit_only"],
                "issuer": x["issuer_as_filed"],
                "title": x["title_of_class_as_filed"],
                "report_periods": x["report_periods"],
                "support": x["candidate_cross_filer_2026"]["exact_issuer_class_same_report_period"],
                "evidence_class": x["evidence_class_2026"],
            }
            for x in ranked[:25]
        ],
        "controls": {
            "source_cusips_modified": False,
            "candidate_cusips_applied": False,
            "rows_dropped": False,
            "rows_deduplicated": False,
            "filer_identity_from_submission_cik": True,
            "accession_prefix_used_as_filer_identity": False,
            "cross_filer_support_is_independent_identity_proof": False,
            "historical_security_master_created": False,
            "historical_f80_membership_verified": False,
            "pit_availability_certified": False,
            "trading_signal_eligible": False,
            "holdout_used": False,
            "f80_baseline_frozen": True,
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="phase706_output/summary.json")
    args = parser.parse_args()
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    user_agent = configure_sec_user_agent()
    paths, source_meta = {}, {}
    result = {
        "phase": 706,
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "status": "UNKNOWN",
        "data_spend_usd": 0,
        "sources": {},
        "summary": {},
        "clusters": [],
    }
    try:
        for label in SOURCE_LABELS:
            path, size, digest = download_to_temp(DATASETS[label], user_agent)
            paths[label] = path
            source_meta[label] = {"url": DATASETS[label], "bytes": size, "sha256": digest}
            time.sleep(1.0)
        targets, pacer_meta = collect_pacer_targets(paths["2026_jun_jul_aug"])
        candidate_set = {x["candidate_check_digit_only"] for x in targets.values()}
        original_set = {x["cusip_as_filed"] for x in targets.values()}
        scans = {}
        scan_meta = {}
        for label in SOURCE_LABELS:
            scan = scan_other_filers(paths[label], candidate_set, original_set)
            scans[label] = scan
            scan_meta[label] = scan["counts"]
        clusters = build_cluster_results(targets, scans)
        result["sources"] = source_meta
        result["summary"] = summarize_results(clusters, pacer_meta, scan_meta)
        result["clusters"] = clusters
        result["status"] = "PASS_BOUNDED_CROSS_FILER_CENSUS"
    except Exception as exc:
        result["status"] = "BLOCKED_OR_REVIEW"
        result["error_type"] = type(exc).__name__
        result["error"] = str(exc)[:500]
    finally:
        for path in paths.values():
            if path.exists():
                path.unlink()
    output.write_text(json.dumps(result, indent=2, sort_keys=True), encoding="utf-8")
    print(json.dumps(result, indent=2, sort_keys=True))
    return 1 if result["status"] != "PASS_BOUNDED_CROSS_FILER_CENSUS" else 0


if __name__ == "__main__":
    raise SystemExit(main())

# [run-sec-live] scan Pacer check-digit-only candidates against other SEC 13F filers.
