#!/usr/bin/env python3
"""Phase 699 — SEC 13F filing-date value regime and full-quarter holdings integrity.

This is a source-integrity audit only. It preserves all VALUE fields as filed,
uses the legal filing-date regime as metadata, and never rescales holdings.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import os
import re
import shutil
import sqlite3
import tempfile
import time
import urllib.request
import zipfile
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from datetime import date, datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
import sys
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from research.phase614_sec_13f_first_seen_capture import configure_sec_user_agent

CUTOFF = date(2023, 1, 3)
DATASETS = {
    "2018_q1": "https://www.sec.gov/files/structureddata/data/form-13f-data-sets/2018q1_form13f.zip",
    "2026_jun_jul_aug": "https://www.sec.gov/files/datastandardsinnovation/data/form-13f-data-sets/01jun2026-31aug2026_form13f.zip",
}
AMS = {
    "accession": "0001717977-26-000005",
    "filing_date": "2026-11-27",
    "report_period": "2026-09-30",
    "information_table_url": "https://www.sec.gov/Archives/edgar/data/1717977/000171797726000005/FILEAMS09302026V1.xml",
    "cover_page_url": "https://www.sec.gov/Archives/edgar/data/1717977/000171797726000005/xslForm13F_X02/primary_doc.xml",
    "prior_empirical_scale_factor": 1000,
    "prior_price_screen_rows": 15,
    "prior_price_screen_source": "Phase 680 retrospective same-report-date secondary-price reconciliation",
}

HOLDING_FORMS = {"13F-HR", "13F-HR/A"}
NOTICE_FORMS = {"13F-NT", "13F-NT/A"}
REQUIRED_INFO = {
    "ACCESSION_NUMBER", "INFOTABLE_SK", "CUSIP", "VALUE", "SSHPRNAMT",
    "SSHPRNAMTTYPE", "PUTCALL", "INVESTMENTDISCRETION",
    "VOTING_AUTH_SOLE", "VOTING_AUTH_SHARED", "VOTING_AUTH_NONE",
}


def norm(value: object) -> str:
    return re.sub(r"[^A-Z0-9]", "", str(value or "").upper())


def find_member(names: list[str], table: str) -> str:
    target = norm(table) + "TSV"
    matches = [name for name in names if norm(Path(name).name) == target]
    if len(matches) != 1:
        raise ValueError(f"expected_one_{table}_tsv_found_{len(matches)}")
    return matches[0]


def find_index(header: list[str], *candidates: str) -> int | None:
    positions = {norm(x): i for i, x in enumerate(header)}
    for candidate in candidates:
        if norm(candidate) in positions:
            return positions[norm(candidate)]
    return None


def cell(row: list[str], index: int | None) -> str:
    return str(row[index] or "").strip() if index is not None and index < len(row) else ""


def parse_date(value: object) -> date:
    raw = str(value or "").strip()
    for fmt in ("%Y-%m-%d", "%d-%b-%Y", "%d-%B-%Y", "%m/%d/%Y"):
        try:
            return datetime.strptime(raw.upper(), fmt).date()
        except ValueError:
            pass
    raise ValueError(f"invalid_filing_date:{raw or '<blank>'}")


def required_value_unit(filing_date: object) -> str:
    """The filing date, not the report period, selects the SEC rounding regime."""
    return "USD_THOUSANDS" if parse_date(filing_date) < CUTOFF else "USD_NEAREST_DOLLAR"


def classify_empirical_scale_candidate(filing_date: object, scale_factor: int | None) -> dict:
    """Adjudicate a retrospective price-ratio candidate against the filing-date rule.

    This never changes the source value. A factor of 1,000 on a post-2023 filing
    is an as-filed anomaly candidate, not a permitted legacy convention.
    """
    regime = required_value_unit(filing_date)
    expected_factor = 1000 if regime == "USD_THOUSANDS" else 1
    if scale_factor not in (1, 1000):
        status = "UNRESOLVED_NO_VALID_EMPIRICAL_SCALE"
    elif scale_factor == expected_factor:
        status = "EMPIRICAL_SCALE_CONSISTENT_WITH_FILING_DATE_RULE"
    elif scale_factor == 1000 and expected_factor == 1:
        status = "POST_2023_AS_FILED_1000X_ANOMALY_CANDIDATE"
    else:
        status = "PRE_2023_AS_FILED_1X_ANOMALY_CANDIDATE"
    return {
        "filing_date": parse_date(filing_date).isoformat(),
        "required_value_unit": regime,
        "expected_price_ratio_factor": expected_factor,
        "empirical_scale_factor_candidate": scale_factor,
        "status": status,
        "normalization_applied": False,
        "trading_signal_eligible": False,
    }


def parse_decimal(value: object) -> Decimal | None:
    raw = str(value or "").strip().replace(",", "")
    if not raw:
        return None
    try:
        parsed = Decimal(raw)
    except (InvalidOperation, TypeError, ValueError):
        return None
    return parsed if parsed.is_finite() else None


def read_small_table(archive: zipfile.ZipFile, member: str) -> tuple[list[str], list[list[str]]]:
    with archive.open(member) as raw:
        reader = csv.reader(
            io.TextIOWrapper(raw, encoding="utf-8-sig", errors="replace", newline=""),
            delimiter="\t",
        )
        header = [str(x).strip() for x in next(reader, [])]
        rows = [row for row in reader if row]
    return header, rows


def download_to_temp(url: str, user_agent: str) -> tuple[Path, int, str]:
    last_error = None
    for attempt in range(3):
        path = None
        try:
            request = urllib.request.Request(
                url,
                headers={"User-Agent": user_agent, "Accept": "application/zip, application/octet-stream;q=0.9, */*;q=0.8"},
            )
            with urllib.request.urlopen(request, timeout=120) as response:
                with tempfile.NamedTemporaryFile(prefix="phase699_13f_", suffix=".zip", delete=False) as target:
                    path = Path(target.name)
                    digest = hashlib.sha256()
                    total = 0
                    while True:
                        chunk = response.read(1024 * 1024)
                        if not chunk:
                            break
                        target.write(chunk)
                        digest.update(chunk)
                        total += len(chunk)
            if total == 0:
                raise ValueError("empty_sec_dataset_zip")
            return path, total, digest.hexdigest()
        except Exception as exc:
            last_error = exc
            if path and path.exists():
                path.unlink()
            if attempt < 2:
                time.sleep(2 ** attempt)
    raise RuntimeError(f"sec_dataset_download_failed:{type(last_error).__name__}:{last_error}")


def download_bytes(url: str, user_agent: str) -> bytes:
    last_error = None
    for attempt in range(3):
        try:
            request = urllib.request.Request(
                url,
                headers={"User-Agent": user_agent, "Accept": "application/xml, text/xml;q=0.9, */*;q=0.8"},
            )
            with urllib.request.urlopen(request, timeout=60) as response:
                body = response.read()
            if not body:
                raise ValueError("empty_sec_xml")
            return body
        except Exception as exc:
            last_error = exc
            if attempt < 2:
                time.sleep(2 ** attempt)
    raise RuntimeError(f"sec_xml_download_failed:{type(last_error).__name__}:{last_error}")


def local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1].lower()


def first_xml_text(root: ET.Element, wanted: str) -> str | None:
    wanted = wanted.lower()
    for element in root.iter():
        if local_name(element.tag) == wanted and element.text and element.text.strip():
            return element.text.strip()
    return None


def child_xml_text(root: ET.Element, wanted: str) -> str | None:
    wanted = wanted.lower()
    for element in root.iter():
        if element is root:
            continue
        if local_name(element.tag) == wanted and element.text and element.text.strip():
            return element.text.strip()
    return None


def audit_ams_raw_xml(info_bytes: bytes, cover_bytes: bytes) -> dict:
    info_root = ET.fromstring(info_bytes)
    cover_root = ET.fromstring(cover_bytes)
    rows = [element for element in info_root.iter() if local_name(element.tag) == "infotable"]
    values = []
    first_row = None
    for row in rows:
        raw_value = child_xml_text(row, "value")
        raw_shares = child_xml_text(row, "sshprnamt")
        value = parse_decimal(raw_value)
        if value is None:
            raise ValueError("ams_raw_xml_invalid_value")
        values.append(value)
        if first_row is None:
            first_row = {
                "cusip": child_xml_text(row, "cusip"),
                "title_of_class": child_xml_text(row, "titleofclass"),
                "raw_value": raw_value,
                "raw_shares": raw_shares,
            }
    entry_total = parse_decimal(first_xml_text(cover_root, "tableentrytotal"))
    value_total = parse_decimal(first_xml_text(cover_root, "tablevaluetotal"))
    period = first_xml_text(cover_root, "periodofreport")
    raw_sum = sum(values, Decimal(0))
    return {
        "accession": AMS["accession"],
        "filing_date": AMS["filing_date"],
        "report_period": period or AMS["report_period"],
        "information_table_rows": len(rows),
        "information_table_raw_value_sum": str(raw_sum),
        "cover_page_entry_total": str(entry_total) if entry_total is not None else None,
        "cover_page_raw_value_total": str(value_total) if value_total is not None else None,
        "entry_total_match": entry_total == Decimal(len(rows)) if entry_total is not None else False,
        "raw_value_sum_matches_cover_total": raw_sum == value_total if value_total is not None else False,
        "first_raw_row": first_row,
        "information_table_xml_bytes": len(info_bytes),
        "information_table_xml_sha256": hashlib.sha256(info_bytes).hexdigest(),
        "cover_page_xml_bytes": len(cover_bytes),
        "cover_page_xml_sha256": hashlib.sha256(cover_bytes).hexdigest(),
        "prior_empirical_price_screen": {
            "rows": AMS["prior_price_screen_rows"],
            "scale_factor_candidate": AMS["prior_empirical_scale_factor"],
            "source": AMS["prior_price_screen_source"],
            "limitations": "Retrospective secondary-price screen; not a production price panel.",
        },
        "unit_adjudication": classify_empirical_scale_candidate(
            AMS["filing_date"], AMS["prior_empirical_scale_factor"]
        ),
        "source_values_normalized": False,
    }


def audit_dataset_zip(zip_path: Path, *, label: str, source_url: str,
                      zip_bytes: int | None = None, zip_sha256: str | None = None) -> dict:
    with zipfile.ZipFile(zip_path) as archive:
        names = archive.namelist()
        members = {key: find_member(names, key) for key in ("SUBMISSION", "SUMMARYPAGE", "INFOTABLE")}
        sub_header, sub_rows = read_small_table(archive, members["SUBMISSION"])
        summary_header, summary_rows = read_small_table(archive, members["SUMMARYPAGE"])
        sub_ix = {
            "accession": find_index(sub_header, "ACCESSION_NUMBER"),
            "form": find_index(sub_header, "SUBMISSIONTYPE"),
            "filing_date": find_index(sub_header, "FILING_DATE"),
            "report_period": find_index(sub_header, "PERIODOFREPORT"),
            "cik": find_index(sub_header, "CIK"),
        }
        sum_ix = {
            "accession": find_index(summary_header, "ACCESSION_NUMBER"),
            "entries": find_index(summary_header, "TABLEENTRYTOTAL"),
            "value": find_index(summary_header, "TABLEVALUETOTAL"),
        }
        if any(v is None for v in sub_ix.values()):
            raise ValueError("submission_required_columns_missing")
        if any(v is None for v in sum_ix.values()):
            raise ValueError("summarypage_value_columns_missing")

        filings = {}
        duplicate_submission_rows = 0
        for row in sub_rows:
            accession = cell(row, sub_ix["accession"])
            if not accession:
                continue
            if accession in filings:
                duplicate_submission_rows += 1
                continue
            filing_date = parse_date(cell(row, sub_ix["filing_date"]))
            filings[accession] = {
                "form": cell(row, sub_ix["form"]).upper(),
                "filing_date": filing_date.isoformat(),
                "report_period": parse_date(cell(row, sub_ix["report_period"])).isoformat(),
                "cik": cell(row, sub_ix["cik"]),
                "value_unit_regime": required_value_unit(filing_date),
            }

        summaries = {}
        duplicate_summary_rows = 0
        for row in summary_rows:
            accession = cell(row, sum_ix["accession"])
            if not accession:
                continue
            if accession in summaries:
                duplicate_summary_rows += 1
                continue
            summaries[accession] = {
                "table_entry_total": cell(row, sum_ix["entries"]),
                "table_value_total": cell(row, sum_ix["value"]),
            }

        info_member = members["INFOTABLE"]
        info_header = []
        row_counts = Counter()
        raw_value_sums = defaultdict(Decimal)
        field_quality = Counter()
        amount_type_counts = Counter()
        put_call_counts = Counter()
        discretion_counts = Counter()
        orphan_rows = notice_rows = duplicate_line_keys = missing_line_keys = 0
        info_ix = {}
        sqlite_path = None
        connection = None
        try:
            with tempfile.NamedTemporaryFile(prefix="phase699_keys_", suffix=".sqlite", delete=False) as temp:
                sqlite_path = temp.name
            connection = sqlite3.connect(sqlite_path)
            connection.execute("PRAGMA journal_mode=OFF")
            connection.execute("PRAGMA synchronous=OFF")
            connection.execute("PRAGMA temp_store=MEMORY")
            connection.execute(
                "CREATE TABLE seen (accession TEXT NOT NULL, line_key TEXT NOT NULL, "
                "PRIMARY KEY(accession,line_key)) WITHOUT ROWID"
            )
            with archive.open(info_member) as raw:
                reader = csv.reader(
                    io.TextIOWrapper(raw, encoding="utf-8-sig", errors="replace", newline=""),
                    delimiter="\t",
                )
                info_header = [str(x).strip() for x in next(reader, [])]
                info_ix = {
                    "accession": find_index(info_header, "ACCESSION_NUMBER"),
                    "line": find_index(info_header, "INFOTABLE_SK"),
                    "cusip": find_index(info_header, "CUSIP"),
                    "value": find_index(info_header, "VALUE"),
                    "amount": find_index(info_header, "SSHPRNAMT"),
                    "amount_type": find_index(info_header, "SSHPRNAMTTYPE"),
                    "put_call": find_index(info_header, "PUTCALL"),
                    "discretion": find_index(info_header, "INVESTMENTDISCRETION"),
                    "other_manager": find_index(info_header, "OTHERMANAGER"),
                    "vote_sole": find_index(info_header, "VOTING_AUTH_SOLE"),
                    "vote_shared": find_index(info_header, "VOTING_AUTH_SHARED"),
                    "vote_none": find_index(info_header, "VOTING_AUTH_NONE"),
                    "figi": find_index(info_header, "FIGI"),
                }
                missing_columns = [key for key in REQUIRED_INFO if find_index(info_header, key) is None]
                if missing_columns:
                    raise ValueError("infotable_required_columns_missing:" + ",".join(sorted(missing_columns)))

                for ordinal, row in enumerate(reader, start=1):
                    if not row:
                        continue
                    accession = cell(row, info_ix["accession"])
                    line_key = cell(row, info_ix["line"])
                    if not accession or accession not in filings:
                        orphan_rows += 1
                    else:
                        row_counts[accession] += 1
                        if filings[accession]["form"] in NOTICE_FORMS:
                            notice_rows += 1
                    if not line_key:
                        missing_line_keys += 1
                    elif accession:
                        cursor = connection.execute(
                            "INSERT OR IGNORE INTO seen(accession,line_key) VALUES (?,?)",
                            (accession, line_key),
                        )
                        if cursor.rowcount == 0:
                            duplicate_line_keys += 1

                    value = parse_decimal(cell(row, info_ix["value"]))
                    if value is None or value < 0:
                        field_quality["invalid_or_negative_value"] += 1
                    elif accession in filings:
                        raw_value_sums[accession] += value

                    cusip = cell(row, info_ix["cusip"])
                    if not cusip:
                        field_quality["missing_cusip"] += 1
                    elif len(cusip) != 9:
                        field_quality["non_nine_character_cusip"] += 1

                    amount = parse_decimal(cell(row, info_ix["amount"]))
                    if amount is None or amount < 0:
                        field_quality["invalid_or_negative_amount"] += 1

                    amount_type = cell(row, info_ix["amount_type"]).upper()
                    amount_type_counts[amount_type or "<blank>"] += 1
                    if amount_type not in {"SH", "PRN"}:
                        field_quality["invalid_amount_type"] += 1

                    put_call = cell(row, info_ix["put_call"]).upper()
                    put_call_counts[put_call or "<blank>"] += 1
                    if put_call not in {"", "PUT", "CALL"}:
                        field_quality["invalid_put_call"] += 1

                    discretion = cell(row, info_ix["discretion"]).upper()
                    discretion_counts[discretion or "<blank>"] += 1
                    if discretion not in {"SOLE", "DFND", "OTR"}:
                        field_quality["invalid_investment_discretion"] += 1

                    for key in ("vote_sole", "vote_shared", "vote_none"):
                        vote = parse_decimal(cell(row, info_ix[key]))
                        if vote is None or vote < 0:
                            field_quality["invalid_or_negative_" + key] += 1

                    if info_ix["figi"] is not None and cell(row, info_ix["figi"]):
                        field_quality["rows_with_figi"] += 1
                    field_quality["rows_seen"] += 1
                    if ordinal % 25000 == 0:
                        connection.commit()
                connection.commit()
        finally:
            if connection is not None:
                connection.close()
            if sqlite_path and os.path.exists(sqlite_path):
                os.unlink(sqlite_path)

        reconciliation = Counter()
        mismatch_examples = []
        regime_stats = {}
        for accession, filing in filings.items():
            form = filing["form"]
            if form in NOTICE_FORMS:
                if row_counts.get(accession, 0):
                    reconciliation["notice_accessions_with_infotable_rows"] += 1
                continue
            if form not in HOLDING_FORMS:
                reconciliation["other_submission_types"] += 1
                continue
            summary = summaries.get(accession)
            if summary is None:
                reconciliation["missing_summary_rows"] += 1
                if len(mismatch_examples) < 25:
                    mismatch_examples.append({"accession": accession, "reason": "missing_summary_row"})
                continue
            expected_entries = parse_decimal(summary["table_entry_total"])
            expected_value = parse_decimal(summary["table_value_total"])
            if expected_entries is None or expected_value is None:
                reconciliation["missing_or_invalid_summary_totals"] += 1
                if len(mismatch_examples) < 25:
                    mismatch_examples.append({"accession": accession, "reason": "missing_or_invalid_summary_totals"})
                continue
            observed_entries = row_counts.get(accession, 0)
            observed_value = raw_value_sums.get(accession, Decimal(0))
            entry_match = expected_entries == Decimal(observed_entries)
            value_match = expected_value == observed_value
            reconciliation["holdings_filings"] += 1
            reconciliation["entry_total_matches"] += int(entry_match)
            reconciliation["value_total_matches"] += int(value_match)
            reconciliation["entry_total_mismatches"] += int(not entry_match)
            reconciliation["value_total_mismatches"] += int(not value_match)
            regime = filing["value_unit_regime"]
            bucket = regime_stats.setdefault(regime, {
                "filings": 0, "infotable_rows": 0, "entry_total_matches": 0,
                "value_total_matches": 0, "raw_value_sum_as_filed": Decimal(0),
            })
            bucket["filings"] += 1
            bucket["infotable_rows"] += observed_entries
            bucket["entry_total_matches"] += int(entry_match)
            bucket["value_total_matches"] += int(value_match)
            bucket["raw_value_sum_as_filed"] += observed_value
            if not entry_match or not value_match:
                if len(mismatch_examples) < 25:
                    mismatch_examples.append({
                        "accession": accession,
                        "filing_date": filing["filing_date"],
                        "report_period": filing["report_period"],
                        "form": form,
                        "expected_entries": str(expected_entries),
                        "observed_entries": observed_entries,
                        "expected_value_total_as_filed": str(expected_value),
                        "observed_value_sum_as_filed": str(observed_value),
                        "entry_match": entry_match,
                        "value_match": value_match,
                    })

        for bucket in regime_stats.values():
            bucket["raw_value_sum_as_filed"] = str(bucket["raw_value_sum_as_filed"])

        structural_review = any((
            duplicate_submission_rows,
            duplicate_summary_rows,
            orphan_rows,
            notice_rows,
            duplicate_line_keys,
            missing_line_keys,
            reconciliation["missing_summary_rows"],
            reconciliation["missing_or_invalid_summary_totals"],
            reconciliation["entry_total_mismatches"],
            reconciliation["value_total_mismatches"],
            reconciliation["notice_accessions_with_infotable_rows"],
        ))
        return {
            "dataset": label,
            "source_url": source_url,
            "zip_bytes": zip_bytes if zip_bytes is not None else zip_path.stat().st_size,
            "zip_sha256": zip_sha256,
            "filing_count": len(filings),
            "submission_type_counts": dict(Counter(x["form"] for x in filings.values())),
            "filing_date_range": {
                "min": min((x["filing_date"] for x in filings.values()), default=None),
                "max": max((x["filing_date"] for x in filings.values()), default=None),
            },
            "expected_value_unit_by_filing_date": regime_stats,
            "infotable": {
                "rows": field_quality["rows_seen"],
                "header": info_header,
                "figi_column_present": info_ix.get("figi") is not None,
                "figi_nonblank_rows": field_quality["rows_with_figi"],
                "cusip_missing_rows": field_quality["missing_cusip"],
                "cusip_non_nine_character_rows": field_quality["non_nine_character_cusip"],
                "field_quality_counts": dict(field_quality),
                "amount_type_counts": dict(amount_type_counts),
                "put_call_counts": dict(put_call_counts),
                "investment_discretion_counts": dict(discretion_counts),
                "orphan_rows": orphan_rows,
                "notice_rows": notice_rows,
                "duplicate_line_keys": duplicate_line_keys,
                "missing_line_keys": missing_line_keys,
            },
            "summarypage_reconciliation": dict(reconciliation),
            "mismatch_examples": mismatch_examples,
            "status": "REVIEW_DATA_INTEGRITY" if structural_review else "PASS_INTERNAL_RECONCILIATION_WITH_FIELD_EXCEPTIONS",
            "controls": {
                "values_preserved_as_filed": True,
                "automatic_rescaling": False,
                "filing_date_controls_required_unit_regime": True,
                "historical_f80_membership_verified": False,
                "public_availability_certified": False,
                "trading_signal_eligible": False,
                "return_or_alpha_test_run": False,
            },
        }


def parse_ams_raw_xml(info_bytes: bytes, cover_bytes: bytes) -> dict:
    info_root = ET.fromstring(info_bytes)
    cover_root = ET.fromstring(cover_bytes)
    info_rows = [x for x in info_root.iter() if local_name(x.tag) == "infotable"]
    values = []
    first_row = None
    for row in info_rows:
        raw_value = child_xml_text(row, "value")
        raw_shares = child_xml_text(row, "sshprnamt")
        value = parse_decimal(raw_value)
        if value is None:
            raise ValueError("ams_raw_xml_invalid_value")
        values.append(value)
        if first_row is None:
            first_row = {
                "cusip": child_xml_text(row, "cusip"),
                "title_of_class": child_xml_text(row, "titleofclass"),
                "raw_value": raw_value,
                "raw_shares": raw_shares,
            }
    entry_total = parse_decimal(first_xml_text(cover_root, "tableentrytotal"))
    value_total = parse_decimal(first_xml_text(cover_root, "tablevaluetotal"))
    raw_sum = sum(values, Decimal(0))
    return {
        "accession": AMS["accession"],
        "filing_date": AMS["filing_date"],
        "report_period": first_xml_text(cover_root, "periodofreport") or AMS["report_period"],
        "information_table_rows": len(info_rows),
        "information_table_raw_value_sum": str(raw_sum),
        "cover_page_entry_total": str(entry_total) if entry_total is not None else None,
        "cover_page_raw_value_total": str(value_total) if value_total is not None else None,
        "entry_total_match": entry_total == Decimal(len(info_rows)) if entry_total is not None else False,
        "raw_value_sum_matches_cover_total": raw_sum == value_total if value_total is not None else False,
        "first_raw_row": first_row,
        "information_table_xml_bytes": len(info_bytes),
        "information_table_xml_sha256": hashlib.sha256(info_bytes).hexdigest(),
        "cover_page_xml_bytes": len(cover_bytes),
        "cover_page_xml_sha256": hashlib.sha256(cover_bytes).hexdigest(),
        "prior_empirical_price_screen": {
            "rows": AMS["prior_price_screen_rows"],
            "scale_factor_candidate": AMS["prior_empirical_scale_factor"],
            "source": AMS["prior_price_screen_source"],
            "limitations": "Retrospective secondary-price screen; not a production price panel.",
        },
        "unit_adjudication": classify_empirical_scale_candidate(
            AMS["filing_date"], AMS["prior_empirical_scale_factor"]
        ),
        "source_values_normalized": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="phase699_output/summary.json")
    args = parser.parse_args()
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    user_agent = configure_sec_user_agent()
    result = {
        "phase": 699,
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "status": "UNKNOWN",
        "data_spend_usd": 0,
        "datasets": {},
        "ams_primary_xml": None,
        "signal_eligible": False,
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
                "dataset": label, "source_url": url, "status": "BLOCKED_OR_REVIEW",
                "error_type": type(exc).__name__, "error": str(exc)[:500],
            }
        finally:
            if path and path.exists():
                path.unlink()
        if index + 1 < len(DATASETS):
            time.sleep(1.0)

    try:
        info_bytes = download_bytes(AMS["information_table_url"], user_agent)
        cover_bytes = download_bytes(AMS["cover_page_url"], user_agent)
        result["ams_primary_xml"] = parse_ams_raw_xml(info_bytes, cover_bytes)
        result["ams_primary_xml"]["information_table_url"] = AMS["information_table_url"]
        result["ams_primary_xml"]["cover_page_url"] = AMS["cover_page_url"]
    except Exception as exc:
        result["ams_primary_xml"] = {
            "status": "BLOCKED_OR_REVIEW",
            "error_type": type(exc).__name__,
            "error": str(exc)[:500],
        }

    dataset_statuses = [x.get("status") for x in result["datasets"].values()]
    xml = result["ams_primary_xml"] or {}
    if any(x in {"BLOCKED_OR_REVIEW", "REVIEW_DATA_INTEGRITY"} for x in dataset_statuses):
        result["status"] = "REVIEW_OR_BLOCKED"
    elif not (xml.get("entry_total_match") and xml.get("raw_value_sum_matches_cover_total")):
        result["status"] = "REVIEW_OR_BLOCKED"
    else:
        result["status"] = "PASS_INTERNAL_RECONCILIATION_WITH_AS_FILED_EXCEPTIONS"
    result["controls"] = {
        "source_values_preserved": True,
        "automatic_rescaling": False,
        "alpha_test_run": False,
        "chronological_oos_run": False,
        "bootstrap_run": False,
        "loo_run": False,
        "holdout_used": False,
        "f80_baseline_frozen": True,
    }
    output.write_text(json.dumps(result, indent=2, sort_keys=True), encoding="utf-8")
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["status"] == "PASS_INTERNAL_RECONCILIATION_WITH_AS_FILED_EXCEPTIONS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
