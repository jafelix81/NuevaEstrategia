#!/usr/bin/env python3
"""Phase 704 — attribute SEC 13F CUSIP check-digit anomalies to actual filer CIKs.

The accession-number prefix is a submission-agent identifier in many filings;
it is not assumed to be the reporting manager. The SUBMISSION.CIK field is
used as the filer identity. All source CUSIPs remain unchanged.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import sys
import time
import zipfile
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from research.phase614_sec_13f_first_seen_capture import configure_sec_user_agent
from research.phase699_sec13f_value_regime_and_holdings_integrity import (
    DATASETS,
    cell,
    download_to_temp,
    find_index,
    find_member,
    parse_date,
)
from research.phase700_sec13f_cusip_checkdigit_audit import classify_cusip
from research.phase703_sec13f_cusip_mismatch_cluster_census import instrument_bucket

MAX_EXAMPLES = 3
MAX_TOP_FILERS = 100
MAX_TOP_CLUSTERS = 100


def normalize_cik(value: object) -> str | None:
    digits = "".join(ch for ch in str(value or "").strip() if ch.isdigit())
    if not digits or len(digits) > 10:
        return None
    return digits.zfill(10)


def accession_submitter_prefix(accession: object) -> str | None:
    raw = str(accession or "").strip()
    prefix = raw.split("-", 1)[0]
    return normalize_cik(prefix)


def read_filing_index(archive: zipfile.ZipFile) -> tuple[dict, dict]:
    member = find_member(archive.namelist(), "SUBMISSION")
    with archive.open(member) as raw:
        reader = csv.reader(
            io.TextIOWrapper(raw, encoding="utf-8-sig", errors="replace", newline=""),
            delimiter="\t",
        )
        header = [str(x).strip() for x in next(reader, [])]
        ix = {
            "accession": find_index(header, "ACCESSION_NUMBER"),
            "cik": find_index(header, "CIK"),
            "form": find_index(header, "SUBMISSIONTYPE"),
            "filing_date": find_index(header, "FILING_DATE"),
            "report_period": find_index(header, "PERIODOFREPORT", "PERIOD_OF_REPORT"),
        }
        missing = [key for key, value in ix.items() if value is None]
        if missing:
            raise ValueError("submission_required_columns_missing:" + ",".join(missing))
        filings = {}
        duplicates = 0
        for row in reader:
            accession = cell(row, ix["accession"])
            if not accession:
                continue
            if accession in filings:
                duplicates += 1
                continue
            filing_date = parse_date(cell(row, ix["filing_date"])).isoformat()
            report_period = parse_date(cell(row, ix["report_period"])).isoformat()
            filings[accession] = {
                "filer_cik": normalize_cik(cell(row, ix["cik"])),
                "filer_cik_as_filed": cell(row, ix["cik"]),
                "form": cell(row, ix["form"]).upper(),
                "filing_date": filing_date,
                "report_period": report_period,
                "submitter_prefix": accession_submitter_prefix(accession),
            }
    return filings, {"submission_unique_accessions": len(filings), "duplicate_submission_rows": duplicates}


def _new_filer(cik: str) -> dict:
    return {
        "filer_cik": cik,
        "mismatch_rows": 0,
        "accessions": set(),
        "cusips": set(),
        "clusters": set(),
        "submitter_prefix_matches": 0,
        "submitter_prefix_mismatches": 0,
        "filing_dates": set(),
        "report_periods": set(),
        "accession_stats": {},
    }


def _new_cluster(cusip: str, issuer: str, title: str, put_call: str) -> dict:
    return {
        "cusip_as_filed": cusip,
        "issuer_as_filed": issuer,
        "title_of_class_as_filed": title,
        "put_call_as_filed": put_call,
        "mismatch_rows": 0,
        "accessions": set(),
        "filer_ciks": set(),
        "report_periods": set(),
        "examples": [],
    }


def audit_records(records, filings: dict, *, submission_stats: dict | None = None) -> dict:
    """Single-pass, bounded attribution of non-option-like mismatches to filer CIK."""
    counts = Counter()
    bucket_counts = Counter()
    filers = {}
    clusters = {}
    submitter_prefix_rows = Counter()
    submitter_prefix_filers = defaultdict(set)
    unjoined_examples = []
    missing_cik_examples = []

    for row in records:
        counts["infotable_rows_seen"] += 1
        accession = str(row.get("accession") or "").strip()
        filing = filings.get(accession)
        if not accession or filing is None:
            counts["unjoined_accession_rows"] += 1
            if len(unjoined_examples) < 10:
                unjoined_examples.append(accession or "<blank>")
            continue

        raw_cusip = str(row.get("cusip") or "")
        status = classify_cusip(raw_cusip)["status"]
        bucket = instrument_bucket(raw_cusip, row.get("title"), row.get("put_call"))
        bucket_counts[f"{bucket}:{status}"] += 1
        if status != "CHECK_DIGIT_MISMATCH":
            continue
        counts["all_check_digit_mismatch_rows"] += 1
        if bucket != "NON_OPTION_LIKE":
            continue
        counts["non_option_like_mismatch_rows"] += 1

        filer_cik = filing.get("filer_cik")
        if not filer_cik:
            counts["missing_filer_cik_rows"] += 1
            if len(missing_cik_examples) < 10:
                missing_cik_examples.append({
                    "accession": accession,
                    "cusip_as_filed": raw_cusip,
                    "filer_cik_as_filed": filing.get("filer_cik_as_filed"),
                })
            continue

        filer = filers.setdefault(filer_cik, _new_filer(filer_cik))
        filer["mismatch_rows"] += 1
        filer["accessions"].add(accession)
        filer["cusips"].add(raw_cusip.strip().upper())
        filer["filing_dates"].add(filing.get("filing_date"))
        filer["report_periods"].add(filing.get("report_period"))
        acc_stat = filer["accession_stats"].setdefault(accession, {
            "accession": accession,
            "form": filing.get("form"),
            "filing_date": filing.get("filing_date"),
            "report_period": filing.get("report_period"),
            "mismatch_rows": 0,
            "cusips": set(),
        })
        acc_stat["mismatch_rows"] += 1
        acc_stat["cusips"].add(raw_cusip.strip().upper())

        prefix = filing.get("submitter_prefix") or accession_submitter_prefix(accession)
        if prefix:
            submitter_prefix_rows[prefix] += 1
            submitter_prefix_filers[prefix].add(filer_cik)
            if prefix == filer_cik:
                filer["submitter_prefix_matches"] += 1
            else:
                filer["submitter_prefix_mismatches"] += 1

        issuer = " ".join(str(row.get("issuer") or "").strip().upper().split()) or "<BLANK>"
        title = " ".join(str(row.get("title") or "").strip().upper().split()) or "<BLANK>"
        put_call = " ".join(str(row.get("put_call") or "").strip().upper().split()) or "<BLANK>"
        cusip = raw_cusip.strip().upper()
        key = (cusip, issuer, title, put_call)
        cluster = clusters.setdefault(key, _new_cluster(cusip, issuer, title, put_call))
        cluster["mismatch_rows"] += 1
        cluster["accessions"].add(accession)
        cluster["filer_ciks"].add(filer_cik)
        cluster["report_periods"].add(filing.get("report_period"))
        filer["clusters"].add(key)
        if len(cluster["examples"]) < MAX_EXAMPLES:
            cluster["examples"].append({
                "accession": accession,
                "filer_cik": filer_cik,
                "submitter_prefix": prefix,
                "submitter_prefix_matches_filer_cik": prefix == filer_cik,
                "filing_date": filing.get("filing_date"),
                "report_period": filing.get("report_period"),
                "cusip_as_filed": raw_cusip,
            })

    for key in ("infotable_rows_seen", "unjoined_accession_rows", "all_check_digit_mismatch_rows", "non_option_like_mismatch_rows", "missing_filer_cik_rows"):
        counts.setdefault(key, 0)
    total = counts["non_option_like_mismatch_rows"]
    filer_rows = []
    shares = []
    for cik, item in filers.items():
        share = item["mismatch_rows"] / total if total else 0.0
        shares.append(share)
        filer_rows.append({
            "filer_cik": cik,
            "mismatch_rows": item["mismatch_rows"],
            "share_of_non_option_mismatch_rows": round(share, 8),
            "distinct_accessions": len(item["accessions"]),
            "distinct_as_filed_cusips": len(item["cusips"]),
            "distinct_issuer_class_clusters": len(item["clusters"]),
            "submitter_prefix_matches_filer_cik_rows": item["submitter_prefix_matches"],
            "submitter_prefix_mismatches_filer_cik_rows": item["submitter_prefix_mismatches"],
            "filing_date_min": min(x for x in item["filing_dates"] if x) if any(item["filing_dates"]) else None,
            "filing_date_max": max(x for x in item["filing_dates"] if x) if any(item["filing_dates"]) else None,
            "report_periods": sorted(x for x in item["report_periods"] if x),
            "accession_breakdown": [
                {
                    "accession": acc["accession"],
                    "form": acc["form"],
                    "filing_date": acc["filing_date"],
                    "report_period": acc["report_period"],
                    "mismatch_rows": acc["mismatch_rows"],
                    "distinct_as_filed_cusips": len(acc["cusips"]),
                }
                for acc in sorted(item["accession_stats"].values(), key=lambda x: (x["filing_date"] or "", x["accession"]))
            ],
        })
    filer_rows.sort(key=lambda x: (-x["mismatch_rows"], x["filer_cik"]))

    cluster_rows = []
    cross_filer_row_count = 0
    cross_filer_cluster_count = 0
    for item in clusters.values():
        distinct_filers = len(item["filer_ciks"])
        if distinct_filers >= 2:
            cross_filer_cluster_count += 1
            cross_filer_row_count += item["mismatch_rows"]
        cluster_rows.append({
            **{k: v for k, v in item.items() if k not in {"accessions", "filer_ciks", "report_periods", "examples"}},
            "distinct_accessions": len(item["accessions"]),
            "distinct_filer_ciks": distinct_filers,
            "filer_ciks": sorted(item["filer_ciks"]),
            "report_periods": sorted(x for x in item["report_periods"] if x),
            "examples": item["examples"],
        })
    cluster_rows.sort(key=lambda x: (-x["distinct_filer_ciks"], -x["mismatch_rows"], x["cusip_as_filed"]))
    top_by_rows = sorted(cluster_rows, key=lambda x: (-x["mismatch_rows"], -x["distinct_filer_ciks"], x["cusip_as_filed"]))[:MAX_TOP_CLUSTERS]
    top_by_filers = cluster_rows[:MAX_TOP_CLUSTERS]

    shares.sort(reverse=True)
    hhi = sum(value * value for value in shares)
    prefix_rows = [
        {
            "accession_submitter_prefix": prefix,
            "mismatch_rows": n,
            "distinct_filer_ciks": len(submitter_prefix_filers[prefix]),
            "filer_ciks": sorted(submitter_prefix_filers[prefix])[:25],
        }
        for prefix, n in submitter_prefix_rows.most_common(25)
    ]
    prefix_matches = sum(x["submitter_prefix_matches_filer_cik_rows"] for x in filer_rows)
    prefix_mismatches = sum(x["submitter_prefix_mismatches_filer_cik_rows"] for x in filer_rows)
    result = {
        "status": "PASS_FILER_CIK_ATTRIBUTION" if counts["unjoined_accession_rows"] == 0 and counts["missing_filer_cik_rows"] == 0 else "REVIEW_FILER_CIK_ATTRIBUTION",
        "counts": dict(counts),
        "mismatch_rows_by_instrument_bucket_and_status": dict(sorted(bucket_counts.items())),
        "submission": submission_stats or {},
        "filer_count": len(filer_rows),
        "filer_concentration": {
            "hhi": round(hhi, 8),
            "effective_number_of_filers": round(1.0 / hhi, 4) if hhi > 0 else None,
            "top_1_filer_share": round(sum(shares[:1]), 8),
            "top_5_filer_share": round(sum(shares[:5]), 8),
            "top_10_filer_share": round(sum(shares[:10]), 8),
            "rows_in_clusters_spanning_multiple_filers": cross_filer_row_count,
            "share_of_rows_in_clusters_spanning_multiple_filers": round(cross_filer_row_count / total, 8) if total else 0.0,
            "clusters_spanning_multiple_filers": cross_filer_cluster_count,
        },
        "accession_prefix_vs_filer_cik": {
            "rows_where_prefix_equals_filer_cik": prefix_matches,
            "rows_where_prefix_differs_from_filer_cik": prefix_mismatches,
            "top_submitter_prefixes": prefix_rows,
        },
        "top_filers_by_mismatch_rows": filer_rows[:MAX_TOP_FILERS],
        "top_clusters_by_mismatch_rows": top_by_rows,
        "top_clusters_by_filer_diversity": top_by_filers,
        "controls": {
            "filer_identity_source": "SUBMISSION.CIK",
            "accession_prefix_used_as_filer_identity": False,
            "source_cusips_modified": False,
            "rows_dropped_for_cusip_mismatch": False,
            "positions_deduplicated": False,
            "candidate_cusips_applied": False,
            "security_master_created": False,
            "historical_f80_membership_verified": False,
            "public_availability_certified": False,
            "trading_signal_eligible": False,
            "f80_baseline_frozen": True,
        },
    }
    return result


def iter_infotable(archive: zipfile.ZipFile):
    member = find_member(archive.namelist(), "INFOTABLE")
    with archive.open(member) as raw:
        reader = csv.reader(
            io.TextIOWrapper(raw, encoding="utf-8-sig", errors="replace", newline=""),
            delimiter="\t",
        )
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
        for row in reader:
            if not row:
                continue
            yield {
                "accession": cell(row, ix["accession"]),
                "cusip": cell(row, ix["cusip"]),
                "issuer": cell(row, ix["issuer"]),
                "title": cell(row, ix["title"]),
                "put_call": cell(row, ix["put_call"]),
            }


def audit_dataset_zip(zip_path: Path, *, label: str, source_url: str, zip_bytes: int, zip_sha256: str) -> dict:
    with zipfile.ZipFile(zip_path) as archive:
        filings, submission_stats = read_filing_index(archive)
        result = audit_records(iter_infotable(archive), filings, submission_stats=submission_stats)
    result.update({
        "dataset": label,
        "source_url": source_url,
        "zip_bytes": zip_bytes,
        "zip_sha256": zip_sha256,
    })
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="phase704_output/summary.json")
    args = parser.parse_args()
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    user_agent = configure_sec_user_agent()
    result = {
        "phase": 704,
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "status": "UNKNOWN",
        "data_spend_usd": 0,
        "datasets": {},
        "controls": {
            "actual_filer_cik_from_submission_table": True,
            "accession_prefix_not_used_as_filer_identity": True,
            "source_cusips_modified": False,
            "trading_signal_eligible": False,
            "f80_baseline_frozen": True,
        },
    }
    for index, (label, url) in enumerate(DATASETS.items()):
        path = None
        try:
            path, size, digest = download_to_temp(url, user_agent)
            result["datasets"][label] = audit_dataset_zip(
                path, label=label, source_url=url, zip_bytes=size, zip_sha256=digest
            )
        except Exception as exc:
            result["datasets"][label] = {
                "dataset": label,
                "source_url": url,
                "status": "BLOCKED_OR_REVIEW",
                "error_type": type(exc).__name__,
                "error": str(exc)[:500],
            }
        finally:
            if path and path.exists():
                path.unlink()
        if index + 1 < len(DATASETS):
            time.sleep(1.0)

    statuses = [x.get("status") for x in result["datasets"].values()]
    if any(x == "BLOCKED_OR_REVIEW" for x in statuses):
        result["status"] = "BLOCKED_OR_REVIEW"
    elif any(x != "PASS_FILER_CIK_ATTRIBUTION" for x in statuses):
        result["status"] = "REVIEW_FILER_CIK_ATTRIBUTION"
    else:
        result["status"] = "COMPLETED_FILER_CIK_ATTRIBUTION"
    output.write_text(json.dumps(result, indent=2, sort_keys=True), encoding="utf-8")
    print(json.dumps(result, indent=2, sort_keys=True))
    return 1 if result["status"] == "BLOCKED_OR_REVIEW" else 0


if __name__ == "__main__":
    raise SystemExit(main())

# Bounded live SEC archive audit trigger; source values remain immutable.

# [run-sec-live] capture accession-level attribution details in the live artifact.
