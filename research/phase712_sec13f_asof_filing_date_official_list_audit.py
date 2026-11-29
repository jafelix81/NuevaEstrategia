#!/usr/bin/env python3
"""Phase 712 — SEC 13F Official List membership as of filing date.

This corrects a temporal weakness in report-quarter-only eligibility screens.
Rule 13f-1(c) allows reliance on the most recent Official List published by the
Commission. For late amendments, the latest list at the filing date can differ
from the list edition named for the original report period.

The audit preserves every as-filed CUSIP and performs no identity repair.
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
from datetime import date, datetime, timezone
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

OFFICIAL_LISTS = {
    "2025Q4": {
        "url": "https://www.sec.gov/files/investment/13flist2025q4.txt",
        "min_lines": 10_000,
        "current_as_of": "2025-12-31",
        "conservative_effective_from": "2026-01-01",
    },
    "2026Q1": {
        "url": "https://www.sec.gov/files/investment/13flist2026q1.txt",
        "min_lines": 20_000,
        "current_as_of": "2026-03-31",
        "conservative_effective_from": "2026-04-01",
    },
    "2026Q2": {
        "url": "https://www.sec.gov/files/investment/13flist2026q2-txt.txt",
        "min_lines": 20_000,
        "current_as_of": "2026-06-30",
        # Use the new list from the next calendar day. The PDF run time is
        # intraday and the bulk SUBMISSION table exposes filing date, not
        # acceptance time; this avoids assuming same-day ordering.
        "conservative_effective_from": "2026-07-01",
    },
}
ASOF_WINDOWS = (
    (date(2026, 4, 1), date(2026, 6, 30), "2026Q1"),
    (date(2026, 7, 1), date(2026, 9, 30), "2026Q2"),
)
MAX_EXAMPLES = 12


def parse_official_list(text: str, min_lines: int) -> set[str]:
    lines = text.splitlines()
    if len(lines) < min_lines:
        raise ValueError(f"official_list_appears_incomplete:{len(lines)}")
    ids = set()
    for line in lines:
        if len(line) < 9:
            continue
        candidate = line[:9].strip().upper()
        if re.fullmatch(r"[A-Z0-9]{9}", candidate):
            ids.add(candidate)
    if len(ids) < min_lines * 0.70:
        raise ValueError(f"official_list_unique_id_count_too_low:{len(ids)}")
    return ids


def download_official_list(label: str, user_agent: str) -> tuple[set[str], dict]:
    meta = OFFICIAL_LISTS[label]
    request = Request(meta["url"], headers={
        "User-Agent": user_agent,
        "Accept": "text/plain,*/*;q=0.8",
    })
    with urlopen(request, timeout=45) as response:
        if getattr(response, "status", 200) != 200:
            raise RuntimeError(f"{label}_official_list_http_{response.status}")
        raw = response.read()
    text = raw.decode("utf-8-sig", errors="replace")
    ids = parse_official_list(text, meta["min_lines"])
    return ids, {
        "url": meta["url"],
        "bytes": len(raw),
        "lines": len(text.splitlines()),
        "unique_ids": len(ids),
        "sha256": hashlib.sha256(raw).hexdigest(),
        "current_as_of": meta["current_as_of"],
        "conservative_effective_from": meta["conservative_effective_from"],
    }


def latest_list_for_filing_date(value: object) -> str:
    raw = str(value or "").strip()
    try:
        filing_day = date.fromisoformat(raw[:10])
    except ValueError as exc:
        raise ValueError(f"invalid_or_missing_filing_date:{raw or '<blank>'}") from exc
    for start, end, label in ASOF_WINDOWS:
        if start <= filing_day <= end:
            return label
    raise ValueError(f"filing_date_outside_official_list_coverage:{filing_day.isoformat()}")


def report_period_list_version(value: object) -> str | None:
    raw = str(value or "").strip()
    try:
        period = date.fromisoformat(raw[:10])
    except ValueError:
        return None
    label = f"{period.year}Q{((period.month - 1) // 3) + 1}"
    return label if label in OFFICIAL_LISTS else None


def asof_membership(cusip_as_filed: object, filing_date: object, lists: dict[str, set[str]]) -> tuple[str, str]:
    """Exact membership only; never repair or fuzzy-match an as-filed value."""
    version = latest_list_for_filing_date(filing_date)
    if version not in lists:
        raise ValueError(f"missing_official_list_version:{version}")
    cusip = str(cusip_as_filed or "").strip().upper()
    if not re.fullmatch(r"[A-Z0-9]{9}", cusip):
        raise ValueError(f"invalid_as_filed_cusip:{cusip or '<blank>'}")
    return version, ("LISTED_AS_FILED" if cusip in lists[version] else "NOT_LISTED_AS_FILED")


def collect_and_adjudicate(zip_path: Path, lists: dict[str, set[str]]) -> dict:
    counts = Counter()
    by_asof = defaultdict(Counter)
    by_report_quarter = defaultdict(Counter)
    clusters = {}
    version_differences = Counter()
    report_period_comparable_rows = 0
    report_period_not_listed_rows = 0
    report_period_listed_rows = 0
    asof_reclassified_to_listed_rows = 0
    asof_reclassified_to_not_listed_rows = 0
    examples = []

    with zipfile.ZipFile(zip_path) as archive:
        filings, submission_meta = read_filing_index(archive)
        member = find_member(archive.namelist(), "INFOTABLE")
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
                if str(filing.get("form") or "").upper() not in {"13F-HR", "13F-HR/A"}:
                    continue
                cusip = cell(row, ix["cusip"]).strip().upper()
                if classify_cusip(cusip)["status"] != "CHECK_DIGIT_MISMATCH":
                    continue
                title = cell(row, ix["title"])
                put_call = cell(row, ix["put_call"])
                if instrument_bucket(cusip, title, put_call) != "NON_OPTION_LIKE":
                    counts["excluded_non_nonoption_mismatch_rows"] += 1
                    continue

                filing_date = str(filing.get("filing_date") or "").strip()
                version, membership = asof_membership(cusip, filing_date, lists)
                report_period = str(filing.get("report_period") or "").strip()
                report_version = report_period_list_version(report_period)
                report_membership = None
                if report_version:
                    if report_version not in lists:
                        raise ValueError(f"missing_report_period_list:{report_version}")
                    report_membership = (
                        "LISTED_AS_FILED" if cusip in lists[report_version]
                        else "NOT_LISTED_AS_FILED"
                    )
                    report_period_comparable_rows += 1
                    if report_membership == "LISTED_AS_FILED":
                        report_period_listed_rows += 1
                    else:
                        report_period_not_listed_rows += 1
                    if report_version != version:
                        version_differences["rows"] += 1
                        version_differences[f"{report_version}_to_{version}"] += 1
                    if report_membership != membership:
                        if membership == "LISTED_AS_FILED":
                            asof_reclassified_to_listed_rows += 1
                        else:
                            asof_reclassified_to_not_listed_rows += 1

                report_quarter = (
                    f"{date.fromisoformat(report_period[:10]).year}Q"
                    f"{((date.fromisoformat(report_period[:10]).month - 1) // 3) + 1}"
                    if report_period else "UNKNOWN"
                )
                counts["non_option_like_check_digit_mismatch_rows"] += 1
                counts["rows_with_asof_list"] += 1
                counts[membership.lower() + "_rows"] += 1
                by_asof[version]["rows"] += 1
                by_asof[version][membership.lower() + "_rows"] += 1
                by_asof[version]["unique_cusips"].add(cusip) if isinstance(by_asof[version].get("unique_cusips"), set) else None
                by_report_quarter[report_quarter]["rows"] += 1
                by_report_quarter[report_quarter][membership.lower() + "_rows"] += 1

                issuer = " ".join(cell(row, ix["issuer"]).upper().split()) or "<BLANK>"
                title_norm = " ".join(title.upper().split()) or "<BLANK>"
                put_call_norm = " ".join(put_call.upper().split()) or "<BLANK>"
                key = (accession, cusip, issuer, title_norm, put_call_norm)
                item = clusters.setdefault(key, {
                    "accession": accession,
                    "filer_cik": str(filing.get("filer_cik") or "").strip(),
                    "filing_date": filing_date,
                    "report_period": report_period,
                    "report_quarter": report_quarter,
                    "official_list_asof_filing_date": version,
                    "official_list_membership_asof_filing_date": membership,
                    "official_list_report_period_version": report_version,
                    "official_list_membership_report_period": report_membership,
                    "cusip_as_filed": cusip,
                    "issuer_as_filed": issuer,
                    "title_of_class_as_filed": title_norm,
                    "put_call_as_filed": put_call_norm,
                    "row_count": 0,
                })
                item["row_count"] += 1
                if len(examples) < MAX_EXAMPLES:
                    examples.append({
                        "accession": accession,
                        "filing_date": filing_date,
                        "report_period": report_period,
                        "filer_cik": item["filer_cik"],
                        "cusip_as_filed": cusip,
                        "issuer_as_filed": issuer,
                        "title_of_class_as_filed": title_norm,
                        "asof_list": version,
                        "asof_membership": membership,
                        "report_period_list": report_version,
                        "report_period_membership": report_membership,
                    })

    if counts["unjoined_accession_rows"]:
        raise ValueError(f"unjoined_infotable_rows:{counts['unjoined_accession_rows']}")
    if counts["non_option_like_check_digit_mismatch_rows"] == 0:
        raise ValueError("no_target_mismatch_rows_found")

    for item in by_asof.values():
        item["unique_cusips"] = len(item.get("unique_cusips", set()))
    for item in by_report_quarter.values():
        pass

    all_clusters = list(clusters.values())
    all_clusters.sort(key=lambda x: (
        x["filing_date"], x["filer_cik"], x["accession"], x["cusip_as_filed"],
        x["issuer_as_filed"], x["title_of_class_as_filed"],
    ))
    counts["unique_as_filed_cusips"] = len({x["cusip_as_filed"] for x in all_clusters})
    counts["accessions_with_target_rows"] = len({x["accession"] for x in all_clusters})
    counts["distinct_filers"] = len({x["filer_cik"] for x in all_clusters if x["filer_cik"]})
    counts["accession_security_clusters"] = len(all_clusters)

    return {
        "submission": submission_meta,
        "counts": dict(counts),
        "by_asof_list": {
            version: {
                "rows": values["rows"],
                "listed_as_filed_rows": values["listed_as_filed_rows"],
                "not_listed_as_filed_rows": values["not_listed_as_filed_rows"],
                "unique_cusips": values["unique_cusips"],
            }
            for version, values in sorted(by_asof.items())
        },
        "by_report_quarter": {
            quarter: dict(values) for quarter, values in sorted(by_report_quarter.items())
        },
        "comparison": {
            "rows_with_report_period_list_comparable": report_period_comparable_rows,
            "report_period_listed_rows": report_period_listed_rows,
            "report_period_not_listed_rows": report_period_not_listed_rows,
            "rows_where_asof_list_version_differs": version_differences["rows"],
            "version_transition_rows": {
                key: value for key, value in sorted(version_differences.items()) if key != "rows"
            },
            "rows_reclassified_to_listed_by_asof_rule": asof_reclassified_to_listed_rows,
            "rows_reclassified_to_not_listed_by_asof_rule": asof_reclassified_to_not_listed_rows,
        },
        "examples": examples,
        "all_clusters": all_clusters,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="phase712_output/summary.json")
    args = parser.parse_args()
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    result = {
        "phase": 712,
        "status": "UNKNOWN",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "sources": {},
        "cohort": {},
        "by_asof_list": {},
        "by_report_quarter": {},
        "comparison": {},
        "examples": [],
        "controls": {
            "latest_official_list_selected_by_filing_date": True,
            "same_day_list_boundary_uses_prior_version_conservatively": True,
            "source_cusips_preserved": True,
            "cusip_repairs": False,
            "adr_substitution": False,
            "fuzzy_matching": False,
            "rows_dropped": False,
            "historical_f80_membership": False,
            "pit_availability_certified": False,
            "signal_eligible": False,
            "alpha_tested": False,
            "oos_tested": False,
            "bootstrap_loo": False,
            "holdout_used": False,
            "production_changed": False,
            "data_spend_usd": 0,
            "f80_baseline_frozen": True,
        },
        "error": None,
    }
    temp_paths = []
    try:
        user_agent = configure_sec_user_agent()
        zip_path, zip_bytes, zip_sha = download_to_temp(
            DATASETS["2026_jun_jul_aug"], user_agent
        )
        temp_paths.append(zip_path)
        result["sources"]["form13f"] = {
            "url": DATASETS["2026_jun_jul_aug"],
            "bytes": zip_bytes,
            "sha256": zip_sha,
        }
        lists = {}
        for label in OFFICIAL_LISTS:
            lists[label], list_meta = download_official_list(label, user_agent)
            result["sources"][label] = list_meta
            time.sleep(0.5)
        audited = collect_and_adjudicate(zip_path, lists)
        result["cohort"] = audited["counts"]
        result["by_asof_list"] = audited["by_asof_list"]
        result["by_report_quarter"] = audited["by_report_quarter"]
        result["comparison"] = audited["comparison"]
        result["examples"] = audited["examples"]
        result["all_clusters"] = audited["all_clusters"]
        result["status"] = "PASS_ASOF_FILING_DATE_OFFICIAL_LIST_AUDIT"
    except Exception as exc:
        result["status"] = "BLOCKED_OR_REVIEW"
        result["error"] = f"{type(exc).__name__}:{str(exc)[:700]}"
    finally:
        for path in temp_paths:
            path.unlink(missing_ok=True)
    output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "phase": result["phase"],
        "status": result["status"],
        "cohort": result.get("cohort", {}),
        "by_asof_list": result.get("by_asof_list", {}),
        "comparison": result.get("comparison", {}),
        "controls": result["controls"],
        "error": result.get("error"),
    }, indent=2, sort_keys=True))
    return 0 if result["status"] == "PASS_ASOF_FILING_DATE_OFFICIAL_LIST_AUDIT" else 1


if __name__ == "__main__":
    raise SystemExit(main())
