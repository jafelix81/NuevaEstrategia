#!/usr/bin/env python3
"""Phase 707 — independent SEC N-PORT cross-source identifier feasibility pilot.

No ticker universe, return data, signal or production code is used. The Pacer
13F cohort is regenerated from the official 2026 Jun-Aug 13F archive using
SUBMISSION.CIK. N-PORT holdings are selected by report date and a conservative
filing-date cutoff, then matched by CUSIP and exact normalized issuer/title.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import re
import sys
import time
import zipfile
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from research.phase614_sec_13f_first_seen_capture import configure_sec_user_agent
from research.phase699_sec13f_value_regime_and_holdings_integrity import (
    DATASETS as SEC_13F_DATASETS,
    download_to_temp,
    find_member,
)
from research.phase706_pacer_cusip_crossfiler_corroboration import collect_pacer_targets

NPORT_SNAPSHOTS = {
    "2019Q4": {
        "url": "https://www.sec.gov/files/dera/data/form-n-port-data-sets/2019q4_nport.zip",
        "report_date": "2019-09-30",
    },
    "2023Q4": {
        "url": "https://www.sec.gov/files/dera/data/form-n-port-data-sets/2023q4_nport.zip",
        "report_date": "2023-09-30",
    },
    "2026Q3": {
        "url": "https://www.sec.gov/files/dera/data/form-n-port-data-sets/2026q3_nport.zip",
        "report_date": "2026-06-30",
    },
}
NPORT_CUTOFF_DAYS = 75
MAX_EXAMPLES = 3


def parse_date(value: object) -> date | None:
    raw = str(value or "").strip()
    for fmt in ("%Y-%m-%d", "%d-%b-%Y", "%m/%d/%Y"):
        try:
            return datetime.strptime(raw, fmt).date()
        except ValueError:
            pass
    return None


def normalize_label(value: object) -> str:
    raw = str(value or "").upper().strip()
    return " ".join(re.sub(r"[^A-Z0-9]+", " ", raw).split())


def normalize_cusip(value: object) -> str:
    return str(value or "").strip().upper()


def classify_target_match(target: dict, nport_cusip: str, issuer_name: str, issuer_title: str) -> str | None:
    """Classify one N-PORT row against one Pacer cluster; never fuzzy-match."""
    cusip = normalize_cusip(nport_cusip)
    issuer = normalize_label(issuer_name)
    title = normalize_label(issuer_title)
    target_issuer = normalize_label(target["issuer_as_filed"])
    target_title = normalize_label(target["title_of_class_as_filed"])
    original = normalize_cusip(target["cusip_as_filed"])
    candidate = normalize_cusip(target["candidate_check_digit_only"])
    exact_issuer_title = issuer == target_issuer and title == target_title
    exact_issuer = issuer == target_issuer
    if cusip == original:
        if exact_issuer_title:
            return "ORIGINAL_CUSIP_EXACT_ISSUER_TITLE"
        if exact_issuer:
            return "ORIGINAL_CUSIP_ISSUER_ONLY_CLASS_DIFF"
        return "ORIGINAL_CUSIP_ISSUER_CONFLICT"
    if cusip == candidate:
        if exact_issuer_title:
            return "CANDIDATE_CUSIP_EXACT_ISSUER_TITLE"
        if exact_issuer:
            return "CANDIDATE_CUSIP_ISSUER_ONLY_CLASS_DIFF"
        return "CANDIDATE_CUSIP_ISSUER_CONFLICT"
    if exact_issuer_title:
        return "ISSUER_TITLE_EXACT_DIFFERENT_CUSIP"
    if exact_issuer:
        return "ISSUER_ONLY_CLASS_DIFF"
    return None


def select_latest_by_series(candidates: list[dict]) -> dict:
    """Select latest filing date/accession per series, with callers pre-filtering PIT cutoff."""
    selected = {}
    for item in candidates:
        series_id = str(item.get("series_id") or "").strip()
        filing_date = parse_date(item.get("filing_date"))
        accession = str(item.get("accession") or "").strip()
        if not series_id or not filing_date or not accession:
            continue
        old = selected.get(series_id)
        key = (filing_date, accession)
        if old is None or key > old["_sort_key"]:
            selected[series_id] = {**item, "_sort_key": key}
    for value in selected.values():
        value.pop("_sort_key", None)
    return selected


def iter_tsv(archive: zipfile.ZipFile, stem: str):
    member = find_member(archive.namelist(), stem)
    with archive.open(member) as raw:
        reader = csv.DictReader(
            io.TextIOWrapper(raw, encoding="utf-8-sig", errors="replace", newline=""),
            delimiter="\t",
        )
        yield from reader


def build_target_indexes(targets: dict) -> tuple[dict, dict, dict, dict]:
    target_rows = {}
    by_original = defaultdict(list)
    by_candidate = defaultdict(list)
    by_issuer = defaultdict(list)
    by_issuer_title = defaultdict(list)
    for i, (_, source) in enumerate(sorted(targets.items()), start=1):
        target_id = f"P{i:04d}"
        target = {
            **source,
            "target_id": target_id,
            "report_periods": sorted(source["report_periods"]),
            "accessions": sorted(source["accessions"]),
            "filing_dates": sorted(source["filing_dates"]),
        }
        target_rows[target_id] = target
        by_original[target["cusip_as_filed"]].append(target_id)
        by_candidate[target["candidate_check_digit_only"]].append(target_id)
        issuer = normalize_label(target["issuer_as_filed"])
        title = normalize_label(target["title_of_class_as_filed"])
        by_issuer[issuer].append(target_id)
        by_issuer_title[(issuer, title)].append(target_id)
    return target_rows, by_original, by_candidate, (by_issuer, by_issuer_title)


def _new_match_record(target_id: str, match_type: str, holding: dict, filing: dict) -> dict:
    return {
        "target_id": target_id,
        "match_type": match_type,
        "accession": filing["accession"],
        "filing_date": filing["filing_date"],
        "report_date": filing["report_date"],
        "sub_type": filing["sub_type"],
        "series_id": filing["series_id"],
        "series_name": filing["series_name"],
        "registrant_cik": filing["registrant_cik"],
        "registrant_name": filing["registrant_name"],
        "holding_id": str(holding.get("HOLDING_ID") or "").strip(),
        "nport_cusip": normalize_cusip(holding.get("ISSUER_CUSIP")),
        "nport_issuer_name": str(holding.get("ISSUER_NAME") or "").strip(),
        "nport_issuer_title": str(holding.get("ISSUER_TITLE") or "").strip(),
        "nport_issuer_lei": str(holding.get("ISSUER_LEI") or "").strip(),
        "isins": set(),
        "tickers": set(),
    }


def select_snapshot_filings(archive: zipfile.ZipFile, report_date: str, cutoff_days: int) -> tuple[dict, dict]:
    target_date = parse_date(report_date)
    cutoff = target_date + timedelta(days=cutoff_days)
    submissions = {}
    for row in iter_tsv(archive, "SUBMISSION"):
        accession = str(row.get("ACCESSION_NUMBER") or "").strip()
        report = parse_date(row.get("REPORT_DATE"))
        filing = parse_date(row.get("FILING_DATE"))
        sub_type = str(row.get("SUB_TYPE") or "").strip().upper()
        if report != target_date or not filing or filing > cutoff:
            continue
        if sub_type not in {"NPORT-P", "NPORT-P/A"}:
            continue
        submissions[accession] = {
            "accession": accession,
            "report_date": report.isoformat(),
            "filing_date": filing.isoformat(),
            "sub_type": sub_type,
        }
    series_info = {}
    for row in iter_tsv(archive, "FUND_REPORTED_INFO"):
        accession = str(row.get("ACCESSION_NUMBER") or "").strip()
        if accession not in submissions:
            continue
        series_info[accession] = {
            "series_id": str(row.get("SERIES_ID") or "").strip(),
            "series_name": str(row.get("SERIES_NAME") or "").strip(),
        }
    registrants = {}
    for row in iter_tsv(archive, "REGISTRANT"):
        accession = str(row.get("ACCESSION_NUMBER") or "").strip()
        if accession not in submissions:
            continue
        registrants[accession] = {
            "registrant_cik": str(row.get("CIK") or "").strip().zfill(10),
            "registrant_name": str(row.get("REGISTRANT_NAME") or "").strip(),
        }
    candidates = []
    diagnostics = Counter()
    for accession, sub in submissions.items():
        info = series_info.get(accession, {})
        registrant = registrants.get(accession, {})
        if not info.get("series_id"):
            diagnostics["submission_without_series_id"] += 1
            continue
        if not registrant.get("registrant_cik"):
            diagnostics["submission_without_registrant_cik"] += 1
        candidates.append({
            **sub,
            **info,
            **registrant,
        })
    selected = select_latest_by_series(candidates)
    selected_accessions = {x["accession"] for x in selected.values()}
    by_accession = {x["accession"]: x for x in selected.values()}
    meta = {
        "report_date": target_date.isoformat(),
        "knowledge_cutoff_date": cutoff.isoformat(),
        "cutoff_rule": f"FILING_DATE <= REPORT_DATE + {cutoff_days} calendar days",
        "candidate_submission_count": len(submissions),
        "selected_series_count": len(selected),
        "selected_accession_count": len(selected_accessions),
        "selected_accessions": len(selected_accessions),
        "selected_sub_type_counts": dict(Counter(x["sub_type"] for x in selected.values())),
        "diagnostics": dict(diagnostics),
    }
    return by_accession, meta


def scan_snapshot(
    zip_path: Path,
    snapshot_label: str,
    report_date: str,
    target_rows: dict,
    by_original: dict,
    by_candidate: dict,
    issuer_indexes: tuple,
) -> dict:
    by_issuer, by_issuer_title = issuer_indexes
    records_by_target = defaultdict(list)
    records_by_holding = defaultdict(list)
    holding_id_accession = {}
    counts = Counter()
    with zipfile.ZipFile(zip_path) as archive:
        selected, selection_meta = select_snapshot_filings(archive, report_date, NPORT_CUTOFF_DAYS)
        selected_accessions = set(selected)
        for holding in iter_tsv(archive, "FUND_REPORTED_HOLDING"):
            accession = str(holding.get("ACCESSION_NUMBER") or "").strip()
            if accession not in selected_accessions:
                continue
            counts["selected_holding_rows"] += 1
            asset_cat = str(holding.get("ASSET_CAT") or "").strip().upper()
            payoff = str(holding.get("PAYOFF_PROFILE") or "").strip().upper()
            if asset_cat != "EC" or payoff not in {"", "LONG"}:
                continue
            counts["equity_long_rows"] += 1
            cusip = normalize_cusip(holding.get("ISSUER_CUSIP"))
            if not cusip or cusip in {"N/A", "000000000"}:
                counts["equity_long_rows_without_cusip"] += 1
            issuer = normalize_label(holding.get("ISSUER_NAME"))
            title = normalize_label(holding.get("ISSUER_TITLE"))
            if not cusip and not issuer:
                continue
            matched = {}
            for target_id in by_original.get(cusip, []):
                target = target_rows[target_id]
                matched[target_id] = classify_target_match(
                    target, cusip, holding.get("ISSUER_NAME"), holding.get("ISSUER_TITLE")
                )
            for target_id in by_candidate.get(cusip, []):
                target = target_rows[target_id]
                matched[target_id] = classify_target_match(
                    target, cusip, holding.get("ISSUER_NAME"), holding.get("ISSUER_TITLE")
                )
            for target_id in by_issuer_title.get((issuer, title), []):
                if target_id not in matched:
                    target = target_rows[target_id]
                    matched[target_id] = classify_target_match(
                        target, cusip, holding.get("ISSUER_NAME"), holding.get("ISSUER_TITLE")
                    )
            for target_id in by_issuer.get(issuer, []):
                if target_id not in matched:
                    target = target_rows[target_id]
                    match_type = classify_target_match(
                        target, cusip, holding.get("ISSUER_NAME"), holding.get("ISSUER_TITLE")
                    )
                    if match_type:
                        matched[target_id] = match_type
            for target_id, match_type in matched.items():
                if not match_type:
                    continue
                filing = selected[accession]
                record = _new_match_record(target_id, match_type, holding, filing)
                records_by_target[target_id].append(record)
                hold_id = record["holding_id"]
                if hold_id:
                    old_accession = holding_id_accession.get(hold_id)
                    if old_accession and old_accession != accession:
                        counts["holding_id_cross_accession_collision"] += 1
                    else:
                        holding_id_accession[hold_id] = accession
                        records_by_holding.setdefault(hold_id, []).append(record)
                counts["target_match_rows"] += 1
        # Add ISIN/ticker identifiers only for the matched holdings.
        for identifier in iter_tsv(archive, "IDENTIFIERS"):
            holding_id = str(identifier.get("HOLDING_ID") or "").strip()
            if holding_id not in records_by_holding:
                continue
            isin = str(identifier.get("IDENTIFIER_ISIN") or "").strip().upper()
            ticker = str(identifier.get("IDENTIFIER_TICKER") or "").strip().upper()
            for record in records_by_holding[holding_id]:
                if isin:
                    record["isins"].add(isin)
                if ticker:
                    record["tickers"].add(ticker)
                counts["matched_identifier_rows"] += 1
    return {
        "snapshot_label": snapshot_label,
        "selection": selection_meta,
        "counts": dict(counts),
        "records_by_target": records_by_target,
    }


def summarize_records(records: list[dict]) -> dict:
    accessions = {x["accession"] for x in records}
    series = {x["series_id"] for x in records if x["series_id"]}
    registrants = {x["registrant_cik"] for x in records if x["registrant_cik"]}
    report_dates = {x["report_date"] for x in records}
    filing_dates = {x["filing_date"] for x in records}
    nport_cusips = {x["nport_cusip"] for x in records if x["nport_cusip"]}
    issuer_names = {normalize_label(x["nport_issuer_name"]) for x in records if x["nport_issuer_name"]}
    issuer_titles = {normalize_label(x["nport_issuer_title"]) for x in records if x["nport_issuer_title"]}
    leis = {x["nport_issuer_lei"] for x in records if x["nport_issuer_lei"]}
    isins = set().union(*(x["isins"] for x in records)) if records else set()
    tickers = set().union(*(x["tickers"] for x in records)) if records else set()
    examples = []
    for x in sorted(records, key=lambda r: (r["filing_date"], r["accession"], r["holding_id"]))[:MAX_EXAMPLES]:
        examples.append({
            "accession": x["accession"],
            "filing_date": x["filing_date"],
            "report_date": x["report_date"],
            "sub_type": x["sub_type"],
            "series_id": x["series_id"],
            "series_name": x["series_name"],
            "registrant_cik": x["registrant_cik"],
            "registrant_name": x["registrant_name"],
            "nport_cusip": x["nport_cusip"],
            "nport_issuer_name": x["nport_issuer_name"],
            "nport_issuer_title": x["nport_issuer_title"],
            "nport_issuer_lei": x["nport_issuer_lei"],
            "isins": sorted(x["isins"]),
            "tickers": sorted(x["tickers"]),
        })
    return {
        "rows": len(records),
        "distinct_accessions": len(accessions),
        "distinct_series_ids": len(series),
        "distinct_registrant_ciks": len(registrants),
        "report_dates": sorted(report_dates),
        "filing_dates": sorted(filing_dates),
        "nport_cusips": sorted(nport_cusips),
        "issuer_names": sorted(issuer_names),
        "issuer_titles": sorted(issuer_titles),
        "issuer_leis": sorted(leis),
        "isins": sorted(isins),
        "tickers": sorted(tickers),
        "examples": examples,
    }


def evidence_class(matches: dict) -> str:
    if matches["ORIGINAL_CUSIP_EXACT_ISSUER_TITLE"]["rows"]:
        return "ORIGINAL_CUSIP_AND_ISSUER_TITLE_CORROBORATED"
    if matches["CANDIDATE_CUSIP_EXACT_ISSUER_TITLE"]["rows"]:
        return "CHECK_DIGIT_CANDIDATE_AND_ISSUER_TITLE_CORROBORATED"
    if matches["ISSUER_TITLE_EXACT_DIFFERENT_CUSIP"]["rows"]:
        return "ISSUER_TITLE_MATCH_WITH_DIFFERENT_CUSIP"
    if matches["ORIGINAL_CUSIP_ISSUER_ONLY_CLASS_DIFF"]["rows"] or matches["CANDIDATE_CUSIP_ISSUER_ONLY_CLASS_DIFF"]["rows"]:
        return "CUSIP_MATCH_ISSUER_EXACT_CLASS_DIFF"
    if matches["ORIGINAL_CUSIP_ISSUER_CONFLICT"]["rows"] or matches["CANDIDATE_CUSIP_ISSUER_CONFLICT"]["rows"]:
        return "CUSIP_MATCH_ISSUER_CONFLICT"
    if matches["ISSUER_ONLY_CLASS_DIFF"]["rows"]:
        return "ISSUER_ONLY_CLASS_DIFF"
    return "NO_NPORT_CROSS_SOURCE_MATCH"


MATCH_TYPES = (
    "ORIGINAL_CUSIP_EXACT_ISSUER_TITLE",
    "CANDIDATE_CUSIP_EXACT_ISSUER_TITLE",
    "ORIGINAL_CUSIP_ISSUER_ONLY_CLASS_DIFF",
    "CANDIDATE_CUSIP_ISSUER_ONLY_CLASS_DIFF",
    "ORIGINAL_CUSIP_ISSUER_CONFLICT",
    "CANDIDATE_CUSIP_ISSUER_CONFLICT",
    "ISSUER_TITLE_EXACT_DIFFERENT_CUSIP",
    "ISSUER_ONLY_CLASS_DIFF",
)


def build_snapshot_output(snapshot_result: dict, target_rows: dict) -> dict:
    records_by_target = snapshot_result["records_by_target"]
    cluster_results = []
    evidence_counts = Counter()
    for target_id, target in target_rows.items():
        records = records_by_target.get(target_id, [])
        by_type = defaultdict(list)
        for record in records:
            by_type[record["match_type"]].append(record)
        summaries = {kind: summarize_records(by_type.get(kind, [])) for kind in MATCH_TYPES}
        classification = evidence_class(summaries)
        evidence_counts[classification] += 1
        cluster_results.append({
            "target_id": target_id,
            "cusip_as_filed": target["cusip_as_filed"],
            "candidate_check_digit_only": target["candidate_check_digit_only"],
            "issuer_as_filed": target["issuer_as_filed"],
            "title_of_class_as_filed": target["title_of_class_as_filed"],
            "report_periods": target["report_periods"],
            "row_count": target["row_count"],
            "matches": summaries,
            "evidence_class": classification,
        })
    unique_original = {
        x["cusip_as_filed"] for x in cluster_results
        if x["matches"]["ORIGINAL_CUSIP_EXACT_ISSUER_TITLE"]["rows"]
    }
    unique_candidate = {
        x["candidate_check_digit_only"] for x in cluster_results
        if x["matches"]["CANDIDATE_CUSIP_EXACT_ISSUER_TITLE"]["rows"]
    }
    any_match = [x for x in cluster_results if x["evidence_class"] != "NO_NPORT_CROSS_SOURCE_MATCH"]
    return {
        "snapshot_label": snapshot_result["snapshot_label"],
        "selection": snapshot_result["selection"],
        "counts": snapshot_result["counts"],
        "cluster_count": len(cluster_results),
        "evidence_class_counts": dict(sorted(evidence_counts.items())),
        "clusters_with_any_nport_match": len(any_match),
        "original_cusips_with_exact_issuer_title": len(unique_original),
        "candidate_cusips_with_exact_issuer_title": len(unique_candidate),
        "clusters": cluster_results,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="phase707_output/summary.json")
    args = parser.parse_args()
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    result = {
        "phase": 707,
        "status": "UNKNOWN",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "data_spend_usd": 0,
        "pit_status": "FILING_DATE_ONLY; acceptance timestamp and quarterly data-set publication clock not certified",
        "interpretation": "Independent SEC N-PORT cross-source identity feasibility only; no signal or alpha test",
        "sources": {},
        "pacer_target": {},
        "snapshots": [],
        "controls": {
            "source_cusips_modified": False,
            "candidate_cusips_applied": False,
            "fuzzy_name_matching": False,
            "current_ticker_mapping_used": False,
            "frozen_universe_used": False,
            "historical_f80_membership_verified": False,
            "pit_availability_certified": False,
            "signal_eligible": False,
            "returns_or_alpha_tested": False,
            "bootstrap_or_loo": False,
            "holdout_used": False,
            "f80_baseline_frozen": True,
        },
    }
    paths = {}
    try:
        user_agent = configure_sec_user_agent()
        p13f_path, p13f_size, p13f_sha = download_to_temp(
            SEC_13F_DATASETS["2026_jun_jul_aug"], user_agent
        )
        paths["pacer_13f_2026"] = p13f_path
        targets, pacer_meta = collect_pacer_targets(p13f_path)
        result["pacer_target"] = pacer_meta
        target_rows, by_original, by_candidate, issuer_indexes = build_target_indexes(targets)
        result["pacer_target"]["cluster_count"] = len(target_rows)
        result["pacer_target"]["distinct_candidates"] = len(by_candidate)
        result["sources"]["pacer_13f_2026"] = {
            "url": SEC_13F_DATASETS["2026_jun_jul_aug"],
            "bytes": p13f_size,
            "sha256": p13f_sha,
        }
        for label, spec in NPORT_SNAPSHOTS.items():
            path, size, digest = download_to_temp(spec["url"], user_agent)
            paths[label] = path
            scan = scan_snapshot(
                path, label, spec["report_date"], target_rows,
                by_original, by_candidate, issuer_indexes,
            )
            result["sources"][label] = {
                "url": spec["url"], "bytes": size, "sha256": digest,
            }
            result["snapshots"].append(build_snapshot_output(scan, target_rows))
            time.sleep(1.0)
        result["status"] = "PASS_NPORT_CROSS_SOURCE_FEASIBILITY_PILOT"
    except Exception as exc:
        result["status"] = "BLOCKED_OR_REVIEW"
        result["error_type"] = type(exc).__name__
        result["error"] = str(exc)[:500]
    finally:
        for path in paths.values():
            if path.exists():
                path.unlink()
    output.write_text(json.dumps(result, indent=2, sort_keys=True), encoding="utf-8")
    compact = {
        "phase": 707,
        "status": result["status"],
        "pacer_target": result["pacer_target"],
        "snapshots": [
            {
                "label": x["snapshot_label"],
                "selection": x["selection"],
                "counts": x["counts"],
                "cluster_count": x["cluster_count"],
                "evidence_class_counts": x["evidence_class_counts"],
                "clusters_with_any_nport_match": x["clusters_with_any_nport_match"],
                "original_cusips_with_exact_issuer_title": x["original_cusips_with_exact_issuer_title"],
                "candidate_cusips_with_exact_issuer_title": x["candidate_cusips_with_exact_issuer_title"],
            }
            for x in result["snapshots"]
        ],
        "sources": result["sources"],
        "controls": result["controls"],
        "pit_status": result["pit_status"],
        "data_spend_usd": 0,
    }
    print(json.dumps(compact, indent=2, sort_keys=True))
    return 1 if result["status"] != "PASS_NPORT_CROSS_SOURCE_FEASIBILITY_PILOT" else 0


if __name__ == "__main__":
    raise SystemExit(main())
