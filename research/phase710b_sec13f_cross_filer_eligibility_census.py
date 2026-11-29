#!/usr/bin/env python3
# Bounded SEC public-source retrieval runs only on an explicitly marked push.
# The live workflow is gated by the [run-sec-live] commit-message marker.
# Report-quarter eligibility is always checked against the matching quarterly list.
"""Phase 710 — cross-filer SEC 13F reportability and N-PORT NSIN census.

Public SEC data-quality audit only. The report-period-matched Official List is
an eligibility gate; the N-PORT ISIN/NSIN join is an identity clue, not a
CUSIP repair, security master, PIT trading signal, or alpha test.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import re
import sys
import time
import zipfile
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from research.phase614_sec_13f_first_seen_capture import configure_sec_user_agent
from research.phase699_sec13f_value_regime_and_holdings_integrity import (
    DATASETS, cell, download_to_temp, find_member,
)
from research.phase700_sec13f_cusip_checkdigit_audit import classify_cusip
from research.phase703_sec13f_cusip_mismatch_cluster_census import instrument_bucket
from research.phase704_sec13f_filer_cik_error_concentration import read_filing_index
from research.phase706_pacer_cusip_crossfiler_corroboration import read_infotable_header

from research.phase707_nport_pacer_independent_cusip_audit import (
    iter_tsv, normalize_label, select_snapshot_filings,
)
from research.phase708_nport_isin_nsin_crosswalk import isin_is_valid_luhn

OFFICIAL_LISTS = {
    "2025Q4": "https://www.sec.gov/files/investment/13flist2025q4.txt",
    "2026Q1": "https://www.sec.gov/files/investment/13flist2026q1.txt",
    "2026Q2": "https://www.sec.gov/files/investment/13flist2026q2-txt.txt",
}
NPORT_URL = "https://www.sec.gov/files/dera/data/form-n-port-data-sets/2026q3_nport.zip"
NPORT_REPORT_DATE = "2026-06-30"
NPORT_CUTOFF_DAYS = 75
MIN_OFFICIAL_LIST_LINES_BY_QUARTER = {
    "2025Q4": 10_000,
    "2026Q1": 20_000,
    "2026Q2": 20_000,
}
PACER_CIK = "0001616667"
MAX_EXAMPLES = 5


def report_quarter_label(report_period: object) -> str:
    raw = str(report_period or "").strip()
    parsed = datetime.strptime(raw, "%Y-%m-%d").date()
    return f"{parsed.year}Q{((parsed.month - 1) // 3) + 1}"


def parse_official_list(text: str, min_lines: int = 0) -> set[str]:
    lines = text.splitlines()
    if len(lines) < min_lines:
        raise ValueError(f"official_list_appears_incomplete:{len(lines)}")
    result = set()
    for line in lines:
        if len(line) < 9:
            continue
        candidate = line[:9].strip().upper()
        if re.fullmatch(r"[A-Z0-9]{9}", candidate):
            result.add(candidate)
    if not result:
        raise ValueError("official_list_contains_no_nine_character_ids")
    return result


def download_official_list(label: str, url: str, user_agent: str) -> tuple[set[str], dict]:
    request = Request(url, headers={
        "User-Agent": user_agent,
        "Accept": "text/plain,*/*;q=0.8",
    })
    with urlopen(request, timeout=45) as response:
        if getattr(response, "status", 200) != 200:
            raise RuntimeError(f"{label}_official_list_http_{response.status}")
        raw = response.read()
    text = raw.decode("utf-8-sig", errors="replace")
    parsed = parse_official_list(text, MIN_OFFICIAL_LIST_LINES_BY_QUARTER[label])
    return parsed, {
        "url": url,
        "bytes": len(raw),
        "lines": len(text.splitlines()),
        "unique_ids": len(parsed),
        "sha256": hashlib.sha256(raw).hexdigest(),
    }


def collect_cross_filer_targets(zip_path: Path) -> tuple[list[dict], dict]:
    """Extract all non-option-like check-digit mismatches from 2026 13F rows."""
    with zipfile.ZipFile(zip_path) as archive:
        filings, submission_meta = read_filing_index(archive)
        member = find_member(archive.namelist(), "INFOTABLE")
        groups = {}
        counts = Counter()
        by_filer = defaultdict(Counter)
        unsupported_mismatch_by_quarter = Counter()
        with archive.open(member) as raw:
            reader = csv.reader(
                io.TextIOWrapper(raw, encoding="utf-8-sig", errors="replace", newline=""),
                delimiter="\t",
            )
            ix = read_infotable_header(reader)
            for row in reader:
                if not row:
                    continue
                counts["infotable_rows_seen"] += 1
                accession = cell(row, ix["accession"])
                filing = filings.get(accession)
                if filing is None:
                    counts["unjoined_accession_rows"] += 1
                    continue
                form = str(filing.get("form") or "").upper()
                if form not in {"13F-HR", "13F-HR/A"}:
                    counts["non_holding_form_rows"] += 1
                    continue
                report_period = str(filing.get("report_period") or "")
                quarter = report_quarter_label(report_period)
                if quarter not in OFFICIAL_LISTS:
                    counts["rows_outside_supported_report_quarters"] += 1
                raw_cusip = cell(row, ix["cusip"]).strip().upper()
                status = classify_cusip(raw_cusip)["status"]
                if status != "CHECK_DIGIT_MISMATCH":
                    continue
                title = cell(row, ix["title"])
                put_call = cell(row, ix["put_call"])
                bucket = instrument_bucket(raw_cusip, title, put_call)
                if bucket != "NON_OPTION_LIKE":
                    counts[f"excluded_{bucket.lower()}_mismatch_rows"] += 1
                    continue
                counts["non_option_like_mismatch_rows"] += 1
                if quarter not in OFFICIAL_LISTS:
                    counts["mismatch_rows_outside_supported_report_quarters"] += 1
                    unsupported_mismatch_by_quarter[quarter] += 1
                    continue
                filer_cik = str(filing.get("filer_cik") or "").strip()
                if not filer_cik:
                    counts["missing_filer_cik_rows"] += 1
                    continue
                issuer = " ".join(cell(row, ix["issuer"]).upper().split()) or "<BLANK>"
                title_norm = " ".join(title.upper().split()) or "<BLANK>"
                put_call_norm = " ".join(put_call.upper().split()) or "<BLANK>"
                key = (filer_cik, report_period, raw_cusip, issuer, title_norm, put_call_norm)
                item = groups.setdefault(key, {
                    "filer_cik": filer_cik,
                    "report_period": report_period,
                    "report_quarter": quarter,
                    "cusip_as_filed": raw_cusip,
                    "issuer_as_filed": issuer,
                    "title_of_class_as_filed": title_norm,
                    "put_call_as_filed": put_call_norm,
                    "row_count": 0,
                    "accessions": set(),
                    "filing_dates": set(),
                })
                item["row_count"] += 1
                item["accessions"].add(accession)
                item["filing_dates"].add(str(filing.get("filing_date") or ""))
                by_filer[filer_cik][quarter] += 1

    targets = []
    for item in groups.values():
        targets.append({
            **item,
            "accessions": sorted(item["accessions"]),
            "filing_dates": sorted(x for x in item["filing_dates"] if x),
        })
    targets.sort(key=lambda x: (
        x["report_period"], x["filer_cik"], x["cusip_as_filed"],
        x["issuer_as_filed"], x["title_of_class_as_filed"],
    ))
    counts["target_clusters"] = len(targets)
    counts["distinct_filers"] = len({x["filer_cik"] for x in targets})
    counts["distinct_as_filed_ids_by_quarter_2025Q4"] = len({
        x["cusip_as_filed"] for x in targets if x["report_quarter"] == "2025Q4"
    })
    counts["distinct_as_filed_ids_by_quarter_Q1"] = len({
        x["cusip_as_filed"] for x in targets if x["report_quarter"] == "2026Q1"
    })
    counts["distinct_as_filed_ids_by_quarter_Q2"] = len({
        x["cusip_as_filed"] for x in targets if x["report_quarter"] == "2026Q2"
    })
    counts["pacer_rows"] = sum(x["row_count"] for x in targets if x["filer_cik"] == PACER_CIK)
    counts["pacer_clusters"] = sum(1 for x in targets if x["filer_cik"] == PACER_CIK)
    if counts["unjoined_accession_rows"] != 0 or counts["missing_filer_cik_rows"] != 0:
        raise ValueError("13f_accession_or_filer_identity_join_incomplete")
    return targets, {
        "submission": submission_meta,
        "counts": dict(counts),
        "unsupported_mismatch_by_quarter": dict(sorted(unsupported_mismatch_by_quarter.items())),
        "filer_rows": [
            {
                "filer_cik": cik,
                "mismatch_rows_by_quarter": dict(sorted(q.items())),
                "total_mismatch_rows": sum(q.values()),
            }
            for cik, q in sorted(by_filer.items(), key=lambda x: (-sum(x[1].values()), x[0]))
        ],
    }


def audit_reportability(targets: list[dict], official_lists: dict[str, set[str]]) -> dict:
    for item in targets:
        quarter = item["report_quarter"]
        if quarter not in official_lists:
            raise ValueError(f"missing_official_list_for_report_quarter:{quarter}")
    by_quarter = {}
    annotated = []
    for quarter in sorted(official_lists):
        cohort = [x for x in targets if x["report_quarter"] == quarter]
        ids = sorted({x["cusip_as_filed"] for x in cohort})
        listed = set(ids).intersection(official_lists[quarter])
        absent = set(ids).difference(official_lists[quarter])
        rows_listed = sum(x["row_count"] for x in cohort if x["cusip_as_filed"] in listed)
        rows_absent = sum(x["row_count"] for x in cohort if x["cusip_as_filed"] in absent)
        by_quarter[quarter] = {
            "report_periods": sorted({x["report_period"] for x in cohort}),
            "clusters": len(cohort),
            "distinct_filers": len({x["filer_cik"] for x in cohort}),
            "distinct_as_filed_ids": len(ids),
            "listed_ids": len(listed),
            "not_listed_ids": len(absent),
            "rows": sum(x["row_count"] for x in cohort),
            "rows_with_listed_ids": rows_listed,
            "rows_with_not_listed_ids": rows_absent,
            "official_list_unique_ids": len(official_lists[quarter]),
        }
    for item in targets:
        membership = (
            "LISTED_AS_FILED"
            if item["cusip_as_filed"] in official_lists[item["report_quarter"]]
            else "NOT_LISTED_AS_FILED"
        )
        annotated.append({**item, "official_list_membership": membership})
    return {"by_report_quarter": by_quarter, "targets": annotated}


def scan_nport_nsin(zip_path: Path, targets: list[dict]) -> dict:
    """Find exact issuer + valid non-US ISIN NSIN matches; identity only, not a PIT signal."""
    q2_targets = [x for x in targets if x["report_quarter"] == "2026Q2"]
    target_meta = defaultdict(lambda: {
        "filers": set(), "rows": 0, "clusters": 0, "listed_as_filed": False,
    })
    for item in q2_targets:
        key = (normalize_label(item["issuer_as_filed"]), item["cusip_as_filed"])
        if not key[0] or key[0] == "<BLANK>":
            continue
        target_meta[key]["filers"].add(item["filer_cik"])
        target_meta[key]["rows"] += item["row_count"]
        target_meta[key]["clusters"] += 1
        target_meta[key]["listed_as_filed"] = (
            target_meta[key]["listed_as_filed"]
            or item.get("official_list_membership") == "LISTED_AS_FILED"
        )
    target_keys = set(target_meta)
    target_issuers = {issuer for issuer, _ in target_keys}
    if not target_keys:
        return {
            "report_date": NPORT_REPORT_DATE, "status": "NO_Q2_TARGETS",
            "target_keys": 0, "matched_keys": 0, "matches": [],
        }

    with zipfile.ZipFile(zip_path) as archive:
        selected, selection_meta = select_snapshot_filings(
            archive, NPORT_REPORT_DATE, NPORT_CUTOFF_DAYS
        )
        selected_accessions = set(selected)
        holding_meta = {}
        collision_ids = set()
        counts = Counter()
        for holding in iter_tsv(archive, "FUND_REPORTED_HOLDING"):
            accession = str(holding.get("ACCESSION_NUMBER") or "").strip()
            if accession not in selected_accessions:
                continue
            counts["selected_holding_rows"] += 1
            if str(holding.get("ASSET_CAT") or "").strip().upper() != "EC":
                continue
            if str(holding.get("PAYOFF_PROFILE") or "").strip().upper() not in {"", "LONG"}:
                continue
            issuer = normalize_label(holding.get("ISSUER_NAME"))
            if issuer not in target_issuers:
                continue
            holding_id = str(holding.get("HOLDING_ID") or "").strip()
            if not holding_id:
                counts["target_issuer_holding_without_id"] += 1
                continue
            value = {
                "issuer": issuer,
                "accession": accession,
                "series_id": str(selected[accession].get("series_id") or ""),
                "registrant_cik": str(selected[accession].get("registrant_cik") or ""),
                "filing_date": str(selected[accession].get("filing_date") or ""),
                "report_date": str(selected[accession].get("report_date") or ""),
                "nport_issuer_title": str(holding.get("ISSUER_TITLE") or ""),
                "nport_cusip": str(holding.get("ISSUER_CUSIP") or "").strip().upper(),
                "issuer_lei": str(holding.get("ISSUER_LEI") or "").strip().upper(),
            }
            old = holding_meta.get(holding_id)
            if old and old["accession"] != accession:
                collision_ids.add(holding_id)
                counts["holding_id_cross_accession_collision"] += 1
                continue
            holding_meta[holding_id] = value
            counts["target_issuer_equity_long_holdings"] += 1

        evidence = defaultdict(lambda: {
            "isins": set(), "series_ids": set(), "registrant_ciks": set(),
            "accessions": set(), "filing_dates": set(), "issuer_titles": set(),
            "nport_cusips": set(), "issuer_leis": set(), "example_isins": [],
        })
        for identifier in iter_tsv(archive, "IDENTIFIERS"):
            holding_id = str(identifier.get("HOLDING_ID") or "").strip()
            if not holding_id or holding_id in collision_ids:
                continue
            holding = holding_meta.get(holding_id)
            if not holding:
                continue
            counts["target_issuer_identifier_rows"] += 1
            isin = str(identifier.get("IDENTIFIER_ISIN") or "").strip().upper()
            if not isin or isin[:2] == "US" or not isin_is_valid_luhn(isin):
                continue
            nsin = isin[2:11]
            key = (holding["issuer"], nsin)
            if key not in target_keys:
                continue
            item = evidence[key]
            item["isins"].add(isin)
            item["series_ids"].add(holding["series_id"])
            item["registrant_ciks"].add(holding["registrant_cik"])
            item["accessions"].add(holding["accession"])
            item["filing_dates"].add(holding["filing_date"])
            item["issuer_titles"].add(holding["nport_issuer_title"])
            item["nport_cusips"].add(holding["nport_cusip"])
            item["issuer_leis"].add(holding["issuer_lei"])
            if len(item["example_isins"]) < MAX_EXAMPLES and isin not in item["example_isins"]:
                item["example_isins"].append(isin)
            counts["exact_issuer_nsin_matches"] += 1

    matches = []
    for issuer, cusip in sorted(target_keys):
        item = evidence.get((issuer, cusip))
        if not item:
            continue
        meta = target_meta[(issuer, cusip)]
        matches.append({
            "issuer_normalized": issuer,
            "cusip_as_filed": cusip,
            "filers": sorted(meta["filers"]),
            "distinct_filer_count": len(meta["filers"]),
            "13f_row_count": meta["rows"],
            "13f_cluster_count": meta["clusters"],
            "listed_as_filed_in_2026q2": meta["listed_as_filed"],
            "isin_count": len(item["isins"]),
            "isins": sorted(item["isins"]),
            "registrant_cik_count": len(item["registrant_ciks"]),
            "registrant_ciks": sorted(item["registrant_ciks"])[:25],
            "series_count": len(item["series_ids"]),
            "series_ids": sorted(item["series_ids"])[:25],
            "accession_count": len(item["accessions"]),
            "filing_date_range": [
                min(item["filing_dates"]), max(item["filing_dates"])
            ] if item["filing_dates"] else [],
            "nport_issuer_titles": sorted(item["issuer_titles"])[:10],
            "nport_cusips": sorted(item["nport_cusips"])[:10],
            "issuer_leis": sorted(item["issuer_leis"])[:10],
            "example_isins": item["example_isins"],
            "identity_disposition": (
                "SINGLE_NON_US_ISIN_NSIN_CANDIDATE"
                if len(item["isins"]) == 1
                else "CONFLICTING_NON_US_ISIN_CANDIDATES"
            ),
        })
    return {
        "report_date": NPORT_REPORT_DATE,
        "knowledge_cutoff_date": "2026-09-13",
        "cutoff_rule": "latest NPORT-P/P-A by series with filing_date <= report_date + 75 days",
        "status": "IDENTITY_SCREEN_ONLY_NOT_PIT_CERTIFIED",
        "selection": selection_meta,
        "counts": dict(counts),
        "target_keys": len(target_keys),
        "matched_keys": len(matches),
        "matched_distinct_cusips": len({x["cusip_as_filed"] for x in matches}),
        "matched_filer_count": len({cik for x in matches for cik in x["filers"]}),
        "matches": matches,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="phase710_output/summary.json")
    args = parser.parse_args()
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    result = {
        "phase": 710,
        "status": "UNKNOWN",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "controls": {
            "source_values_modified": False,
            "cusip_repairs_applied": False,
            "adr_substitutions_applied": False,
            "fuzzy_issuer_matching": False,
            "report_period_matched_official_list": True,
            "historical_f80_membership_verified": False,
            "pit_availability_certified": False,
            "signal_eligible": False,
            "returns_or_alpha_tested": False,
            "bootstrap_or_loo": False,
            "holdout_used": False,
            "f80_baseline_frozen": True,
            "data_spend_usd": 0,
        },
        "sources": {}, "cohort": {}, "reportability": {}, "nport_nsin_crosswalk": {},
    }
    paths = {}
    try:
        user_agent = configure_sec_user_agent()
        p13f_path, p13f_size, p13f_sha = download_to_temp(
            DATASETS["2026_jun_jul_aug"], user_agent
        )
        paths["13f"] = p13f_path
        targets, cohort_meta = collect_cross_filer_targets(p13f_path)
        result["cohort"] = cohort_meta
        result["sources"]["13f_2026_jun_aug"] = {
            "url": DATASETS["2026_jun_jul_aug"], "bytes": p13f_size, "sha256": p13f_sha,
        }
        official_lists = {}
        list_meta = {}
        for quarter, url in OFFICIAL_LISTS.items():
            official_lists[quarter], list_meta[quarter] = download_official_list(
                quarter, url, user_agent
            )
            time.sleep(0.5)
        result["sources"]["official_lists"] = list_meta
        reportability = audit_reportability(targets, official_lists)
        result["reportability"] = {
            "by_report_quarter": reportability["by_report_quarter"],
            "controls": {
                "each_target_uses_its_own_report_quarter_list": True,
                "cross_quarter_substitution": False,
                "missing_list_defaults_to_eligible": False,
            },
        }
        nport_path, nport_size, nport_sha = download_to_temp(NPORT_URL, user_agent)
        paths["nport"] = nport_path
        result["sources"]["nport_2026q3"] = {
            "url": NPORT_URL, "bytes": nport_size, "sha256": nport_sha,
        }
        result["nport_nsin_crosswalk"] = scan_nport_nsin(nport_path, reportability["targets"])
        result["status"] = "PASS_CROSS_FILER_13F_ELIGIBILITY_AND_NPORT_IDENTITY_CENSUS"
    except Exception as exc:
        result["status"] = "BLOCKED_OR_REVIEW"
        result["error_type"] = type(exc).__name__
        result["error"] = str(exc)[:500]
    finally:
        for path in paths.values():
            if path.exists():
                path.unlink()
    output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    compact = {
        "phase": result["phase"], "status": result["status"],
        "cohort_counts": result.get("cohort", {}).get("counts", {}),
        "reportability": result.get("reportability", {}).get("by_report_quarter", {}),
        "nport_nsin": {
            key: value for key, value in result.get("nport_nsin_crosswalk", {}).items()
            if key not in {"matches"}
        },
        "sources": result["sources"], "controls": result["controls"],
        "data_spend_usd": 0,
    }
    print(json.dumps(compact, indent=2, sort_keys=True))
    return 0 if result["status"] == "PASS_CROSS_FILER_13F_ELIGIBILITY_AND_NPORT_IDENTITY_CENSUS" else 1


if __name__ == "__main__":
    raise SystemExit(main())

# Bounded live SEC retrieval was requested after offline regression passed.
