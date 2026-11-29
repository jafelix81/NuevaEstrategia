#!/usr/bin/env python3
"""Phase 705 — compare Pacer 13F primary XML filings with the SEC quarterly archive."""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import sys
import time
import zipfile
import xml.etree.ElementTree as ET
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from research.phase614_sec_13f_first_seen_capture import configure_sec_user_agent
from research.phase699_sec13f_value_regime_and_holdings_integrity import (
    DATASETS,
    cell,
    download_bytes,
    download_to_temp,
    find_index,
    find_member,
    local_name,
    parse_index_accepted,
)
from research.phase700_sec13f_cusip_checkdigit_audit import classify_cusip
from research.phase703_sec13f_cusip_mismatch_cluster_census import instrument_bucket
from research.phase704_sec13f_filer_cik_error_concentration import read_filing_index

TARGETS = [
    {
        "accession": "0000894189-26-017939",
        "filer_cik": "0001616667",
        "form": "13F-HR/A",
        "report_period": "2026-03-31",
        "index_url": "https://www.sec.gov/Archives/edgar/data/1616667/000089418926017939/0000894189-26-017939-index.htm",
        "primary_url": "https://www.sec.gov/Archives/edgar/data/1616667/000089418926017939/primary_doc.xml",
        "information_table_url": "https://www.sec.gov/Archives/edgar/data/1616667/000089418926017939/informationtable.xml",
    },
    {
        "accession": "0000894189-26-022265",
        "filer_cik": "0001616667",
        "form": "13F-HR",
        "report_period": "2026-06-30",
        "index_url": "https://www.sec.gov/Archives/edgar/data/1616667/000089418926022265/0000894189-26-022265-index.htm",
        "primary_url": "https://www.sec.gov/Archives/edgar/data/1616667/000089418926022265/primary_doc.xml",
        "information_table_url": "https://www.sec.gov/Archives/edgar/data/1616667/000089418926022265/information_table.xml",
    },
]


def norm(value: object) -> str:
    return " ".join(str(value or "").strip().upper().split())


def first_descendant(element: ET.Element | None, wanted: str) -> ET.Element | None:
    if element is None:
        return None
    wanted = wanted.lower()
    for node in element.iter():
        if node is not element and local_name(node.tag) == wanted:
            return node
    return None


def child_text(element: ET.Element | None, wanted: str) -> str:
    node = first_descendant(element, wanted)
    return (node.text or "").strip() if node is not None and node.text else ""


def parse_primary_metadata(body: bytes) -> dict:
    root = ET.fromstring(body)
    header = first_descendant(root, "headerData")
    filer_info = first_descendant(header, "filerInfo")
    filer = first_descendant(filer_info, "filer")
    credentials = first_descendant(filer, "credentials")
    cover = first_descendant(root, "coverPage")
    amendment_info = first_descendant(cover, "amendmentInfo")
    manager = first_descendant(cover, "filingManager")
    return {
        "submission_type": child_text(header, "submissionType").upper(),
        "filer_cik": norm(child_text(credentials, "cik")).zfill(10) if child_text(credentials, "cik") else "",
        "period_of_report": child_text(filer_info, "periodOfReport"),
        "filing_manager_name": child_text(manager, "name"),
        "report_calendar_or_quarter": child_text(cover, "reportCalendarOrQuarter"),
        "is_amendment": child_text(cover, "isAmendment"),
        "amendment_number": child_text(cover, "amendmentNo"),
        "amendment_type": child_text(amendment_info, "amendmentType").upper(),
    }


def parse_information_table(body: bytes) -> list[dict]:
    root = ET.fromstring(body)
    rows = []
    for node in root.iter():
        if local_name(node.tag) != "infotable":
            continue
        direct = {local_name(child.tag): child for child in list(node)}
        shares = direct.get("shrsorprnamt")
        voting = direct.get("votingauthority")
        row = {
            "cusip": child_text(node, "cusip"),
            "issuer": child_text(node, "nameofissuer"),
            "title": child_text(node, "titleofclass"),
            "value": child_text(node, "value"),
            "amount": child_text(shares, "sshprnamt"),
            "amount_type": child_text(shares, "sshprnamttype"),
            "put_call": child_text(node, "putcall"),
            "discretion": child_text(node, "investmentdiscretion"),
            "other_manager": child_text(node, "othermanager"),
            "vote_sole": child_text(voting, "sole"),
            "vote_shared": child_text(voting, "shared"),
            "vote_none": child_text(voting, "none"),
        }
        rows.append(row)
    return rows


def identity_key(row: dict) -> tuple:
    return tuple(norm(row.get(k)) for k in ("cusip", "issuer", "title", "put_call"))


def full_key(row: dict) -> tuple:
    return tuple(norm(row.get(k)) for k in (
        "cusip", "issuer", "title", "value", "amount", "amount_type",
        "put_call", "discretion", "other_manager", "vote_sole", "vote_shared", "vote_none",
    ))


def classify_rows(rows: list[dict]) -> dict:
    status_counts = Counter()
    bucket_counts = Counter()
    cusips = set()
    for row in rows:
        cusip = row.get("cusip", "")
        status = classify_cusip(cusip)["status"]
        bucket = instrument_bucket(cusip, row.get("title"), row.get("put_call"))
        status_counts[status] += 1
        bucket_counts[f"{bucket}:{status}"] += 1
        if norm(cusip):
            cusips.add(norm(cusip))
    non_option_mismatch = sum(
        count for key, count in bucket_counts.items()
        if key == "NON_OPTION_LIKE:CHECK_DIGIT_MISMATCH"
    )
    return {
        "rows": len(rows),
        "unique_as_filed_cusips": len(cusips),
        "check_digit_mismatch_rows": status_counts["CHECK_DIGIT_MISMATCH"],
        "non_option_like_mismatch_rows": non_option_mismatch,
        "cusip_status_counts": dict(sorted(status_counts.items())),
        "instrument_bucket_status_counts": dict(sorted(bucket_counts.items())),
    }


def read_bulk_target_rows(zip_path: Path, targets: list[dict]) -> tuple[dict, dict]:
    target_map = {item["accession"]: item for item in targets}
    counters = {item["accession"]: {"identity": Counter(), "full": Counter(), "rows": 0} for item in targets}
    with zipfile.ZipFile(zip_path) as archive:
        filings, submission_stats = read_filing_index(archive)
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
                "issuer": find_index(header, "NAMEOFISSUER"),
                "title": find_index(header, "TITLEOFCLASS"),
                "value": find_index(header, "VALUE"),
                "amount": find_index(header, "SSHPRNAMT"),
                "amount_type": find_index(header, "SSHPRNAMTTYPE"),
                "put_call": find_index(header, "PUTCALL"),
                "discretion": find_index(header, "INVESTMENTDISCRETION"),
                "other_manager": find_index(header, "OTHERMANAGER"),
                "vote_sole": find_index(header, "VOTING_AUTH_SOLE"),
                "vote_shared": find_index(header, "VOTING_AUTH_SHARED"),
                "vote_none": find_index(header, "VOTING_AUTH_NONE"),
            }
            required = ("accession", "cusip", "issuer", "title", "value", "amount", "amount_type", "put_call", "discretion")
            missing = [key for key in required if ix[key] is None]
            if missing:
                raise ValueError("bulk_required_columns_missing:" + ",".join(missing))
            for row in reader:
                accession = cell(row, ix["accession"])
                if accession not in target_map:
                    continue
                data = {
                    "cusip": cell(row, ix["cusip"]),
                    "issuer": cell(row, ix["issuer"]),
                    "title": cell(row, ix["title"]),
                    "value": cell(row, ix["value"]),
                    "amount": cell(row, ix["amount"]),
                    "amount_type": cell(row, ix["amount_type"]),
                    "put_call": cell(row, ix["put_call"]),
                    "discretion": cell(row, ix["discretion"]),
                    "other_manager": cell(row, ix["other_manager"]),
                    "vote_sole": cell(row, ix["vote_sole"]),
                    "vote_shared": cell(row, ix["vote_shared"]),
                    "vote_none": cell(row, ix["vote_none"]),
                }
                counters[accession]["identity"][identity_key(data)] += 1
                counters[accession]["full"][full_key(data)] += 1
                counters[accession]["rows"] += 1
    return counters, filings


def audit_one_target(target: dict, user_agent: str, bulk: dict, filing: dict) -> dict:
    primary = download_bytes(target["primary_url"], user_agent)
    info_xml = download_bytes(target["information_table_url"], user_agent)
    index_html = download_bytes(target["index_url"], user_agent)
    metadata = parse_primary_metadata(primary)
    raw_rows = parse_information_table(info_xml)
    raw_identity = Counter(identity_key(row) for row in raw_rows)
    raw_full = Counter(full_key(row) for row in raw_rows)
    raw_classification = classify_rows(raw_rows)
    bulk_stats = classify_bulk_counter(bulk["identity"])
    identity_equal = raw_identity == bulk["identity"]
    full_equal = raw_full == bulk["full"]
    filer_cik_match = metadata["filer_cik"] == target["filer_cik"] == filing.get("filer_cik")
    period = metadata["period_of_report"]
    period_norm = period
    if len(period) == 10 and period[2] == "-":
        period_norm = f"{period[6:10]}-{period[0:2]}-{period[3:5]}"
    period_match = period_norm == target["report_period"] == filing.get("report_period")
    form_match = metadata["submission_type"] == target["form"] == filing.get("form")
    accepted = parse_index_accepted(index_html)
    if not (filer_cik_match and period_match and form_match and identity_equal):
        status = "REVIEW_PRIMARY_BULK_MISMATCH"
    elif full_equal:
        status = "PASS_EXACT_IDENTITY_AND_FULL_ROW_MATCH"
    else:
        status = "PASS_IDENTITY_MATCH_REVIEW_NON_IDENTITY_FIELDS"
    return {
        "status": status,
        "accession": target["accession"],
        "filer_cik": metadata["filer_cik"],
        "filer_cik_match_bulk_and_expected": filer_cik_match,
        "filing_manager_name": metadata["filing_manager_name"],
        "submission_type": metadata["submission_type"],
        "form_match_bulk_and_expected": form_match,
        "report_period": period_norm,
        "report_period_match_bulk_and_expected": period_match,
        "filing_date_bulk": filing.get("filing_date"),
        "accepted_et_from_sec_index": accepted,
        "amendment": {
            "is_amendment": metadata["is_amendment"],
            "amendment_number": metadata["amendment_number"],
            "amendment_type": metadata["amendment_type"] or "NOT_PRESENT",
        },
        "raw_primary_doc_sha256": hashlib.sha256(primary).hexdigest(),
        "raw_information_table_sha256": hashlib.sha256(info_xml).hexdigest(),
        "raw_information_table": raw_classification,
        "bulk_quarterly_dataset": {
            "rows": bulk["rows"],
            "unique_as_filed_cusips": bulk_stats["unique_as_filed_cusips"],
            "check_digit_mismatch_rows": bulk_stats["check_digit_mismatch_rows"],
            "non_option_like_mismatch_rows": bulk_stats["non_option_like_mismatch_rows"],
        },
        "identity_multiset_exact_match": identity_equal,
        "full_row_multiset_exact_match": full_equal,
        "raw_vs_bulk_row_count_equal": len(raw_rows) == bulk["rows"],
        "raw_vs_bulk_identity_hash": hashlib.sha256(repr(sorted(raw_identity.items())).encode()).hexdigest(),
        "bulk_identity_hash": hashlib.sha256(repr(sorted(bulk["identity"].items())).encode()).hexdigest(),
    }


def classify_bulk_counter(identity_counter: Counter) -> dict:
    # Classification is based on each distinct identity tuple's frequency.
    statuses = Counter()
    buckets = Counter()
    unique_cusips = set()
    for key, count in identity_counter.items():
        cusip, issuer, title, put_call = key
        status = classify_cusip(cusip)["status"]
        bucket = instrument_bucket(cusip, title, put_call)
        statuses[status] += count
        buckets[f"{bucket}:{status}"] += count
        if cusip:
            unique_cusips.add(cusip)
    return {
        "unique_as_filed_cusips": len(unique_cusips),
        "check_digit_mismatch_rows": statuses["CHECK_DIGIT_MISMATCH"],
        "non_option_like_mismatch_rows": buckets["NON_OPTION_LIKE:CHECK_DIGIT_MISMATCH"],
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="phase705_output/summary.json")
    args = parser.parse_args()
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    user_agent = configure_sec_user_agent()
    source_url = DATASETS["2026_jun_jul_aug"]
    archive_path = None
    result = {
        "phase": 705,
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "status": "UNKNOWN",
        "data_spend_usd": 0,
        "quarterly_archive": {},
        "filings": {},
        "controls": {
            "source_cusips_modified": False,
            "rows_dropped": False,
            "rows_deduplicated": False,
            "candidate_cusips_applied": False,
            "raw_xml_is_primary_source": True,
            "identity_crosscheck_required": True,
            "trading_signal_eligible": False,
            "f80_baseline_frozen": True,
        },
    }
    try:
        archive_path, size, digest = download_to_temp(source_url, user_agent)
        bulk_counters, filings = read_bulk_target_rows(archive_path, TARGETS)
        result["quarterly_archive"] = {
            "source_url": source_url,
            "zip_bytes": size,
            "zip_sha256": digest,
            "target_accessions_found": sum(1 for item in TARGETS if item["accession"] in filings),
        }
        for index, target in enumerate(TARGETS):
            filing = filings.get(target["accession"])
            if filing is None:
                result["filings"][target["accession"]] = {"status": "MISSING_FROM_QUARTERLY_ARCHIVE"}
                continue
            result["filings"][target["accession"]] = audit_one_target(
                target, user_agent, bulk_counters[target["accession"]], filing
            )
            if index + 1 < len(TARGETS):
                time.sleep(1.0)
        statuses = [x.get("status") for x in result["filings"].values()]
        if all(x == "PASS_EXACT_IDENTITY_AND_FULL_ROW_MATCH" for x in statuses):
            result["status"] = "PASS_RAW_XML_EXACT_MATCH"
        elif all(x in {"PASS_EXACT_IDENTITY_AND_FULL_ROW_MATCH", "PASS_IDENTITY_MATCH_REVIEW_NON_IDENTITY_FIELDS"} for x in statuses):
            result["status"] = "PASS_RAW_XML_IDENTITY_MATCH"
        else:
            result["status"] = "REVIEW_RAW_XML_CROSSCHECK"
    except Exception as exc:
        result["status"] = "BLOCKED_OR_REVIEW"
        result["error_type"] = type(exc).__name__
        result["error"] = str(exc)[:500]
    finally:
        if archive_path and archive_path.exists():
            archive_path.unlink()
    output.write_text(json.dumps(result, indent=2, sort_keys=True), encoding="utf-8")
    print(json.dumps(result, indent=2, sort_keys=True))
    return 1 if result["status"] in {"BLOCKED_OR_REVIEW", "REVIEW_RAW_XML_CROSSCHECK"} else 0


if __name__ == "__main__":
    raise SystemExit(main())

# [run-sec-live] compare Pacer primary XMLs with the exact SEC quarterly rows.
