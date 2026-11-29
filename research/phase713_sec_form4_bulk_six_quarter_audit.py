#!/usr/bin/env python3
"""Phase 713: six-quarter SEC Insider Transactions bulk-history audit.

The audit downloads six public SEC ZIPs, hashes them, checks table schemas,
compound keys and accession joins, and measures a broad original-Form-4
Table-I P/A cohort. It retains aggregate counts only. P means open-market OR
private purchase; it is not treated as proof of execution venue or intent.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import re
import time
import zipfile
from collections import Counter
from datetime import datetime, timezone
from pathlib import PurePosixPath
from urllib.request import Request, urlopen
from typing import Any, Callable

SOURCE_PAGE = "https://www.sec.gov/data-research/sec-markets-data/insider-transactions-data-sets"
README_URL = "https://www.sec.gov/files/insider_transactions_readme.pdf"
UNIVERSE_COMMIT = "1aa1b91f383ce9cef375a43e775c736a27356a5"
UNIVERSE_BLOB_SHA1 = "7edbd62b4fb34a6123276e4ce45cb3c1c62479c7"
UNIVERSE_SHA256 = "f850655a22a8843dad90e9562b3152b9ca064560586109022b5bfd205a003dda"

SAMPLE_URLS = {
    "2006Q1": "https://www.sec.gov/files/structureddata/data/insider-transactions-data-sets/2006q1_form345.zip",
    "2012Q1": "https://www.sec.gov/files/structureddata/data/insider-transactions-data-sets/2012q1_form345.zip",
    "2023Q1": "https://www.sec.gov/files/structureddata/data/insider-transactions-data-sets/2023q1_form345.zip",
    "2023Q2": "https://www.sec.gov/files/structureddata/data/insider-transactions-data-sets/2023q2_form345.zip",
    "2025Q3": "https://www.sec.gov/files/structureddata/data/insider-transactions-data-sets/2025q3_form345.zip",
    "2026Q3": "https://www.sec.gov/files/datastandardsinnovation/data/insider-transactions-data-sets/2026q3_form345.zip",
}
PHASE271_BASELINE = {"2012Q1": 6702, "2026Q3": 5007}
TABLE_KEYS = {
    "SUBMISSION": ("ACCESSION_NUMBER",),
    "REPORTINGOWNER": ("ACCESSION_NUMBER", "RPTOWNERCIK"),
    "NONDERIV_TRANS": ("ACCESSION_NUMBER", "NONDERIV_TRANS_SK"),
    "NONDERIV_HOLDING": ("ACCESSION_NUMBER", "NONDERIV_HOLDING_SK"),
    "DERIV_TRANS": ("ACCESSION_NUMBER", "DERIV_TRANS_SK"),
    "DERIV_HOLDING": ("ACCESSION_NUMBER", "DERIV_HOLDING_SK"),
    "FOOTNOTES": ("ACCESSION_NUMBER", "FOOTNOTE_ID"),
    "OWNER_SIGNATURE": ("ACCESSION_NUMBER", "OWNERSIGNATURENAME"),
}
REQUIRED_FIELDS = {
    "SUBMISSION": {"ACCESSION_NUMBER", "FILING_DATE", "PERIOD_OF_REPORT", "DOCUMENT_TYPE", "ISSUERCIK", "ISSUERNAME", "ISSUERTRADINGSYMBOL"},
    "REPORTINGOWNER": {"ACCESSION_NUMBER", "RPTOWNERCIK"},
    "NONDERIV_TRANS": {"ACCESSION_NUMBER", "NONDERIV_TRANS_SK", "SECURITY_TITLE", "TRANS_DATE", "TRANS_FORM_TYPE", "TRANS_CODE", "TRANS_ACQUIRED_DISP_CD", "DIRECT_INDIRECT_OWNERSHIP"},
    "NONDERIV_HOLDING": {"ACCESSION_NUMBER", "NONDERIV_HOLDING_SK"},
    "DERIV_TRANS": {"ACCESSION_NUMBER", "DERIV_TRANS_SK"},
    "DERIV_HOLDING": {"ACCESSION_NUMBER", "DERIV_HOLDING_SK"},
    "FOOTNOTES": {"ACCESSION_NUMBER", "FOOTNOTE_ID", "FOOTNOTE_TXT"},
    "OWNER_SIGNATURE": {"ACCESSION_NUMBER", "OWNERSIGNATURENAME"},
}
REQUIRED_TABLES = {"SUBMISSION", "REPORTINGOWNER", "NONDERIV_TRANS"}
CORE_TABLES = {"SUBMISSION", "REPORTINGOWNER", "NONDERIV_TRANS"}
TABLE_SUFFIXES = {".TSV", ".TXT", ".CSV"}
BASELINE_DESCRIPTION = (
    "Original Form 4 only; NONDERIV_TRANS TRANS_FORM_TYPE=4, TRANS_CODE=P, "
    "TRANS_ACQUIRED_DISP_CD=A. SEC code P means open-market OR private purchase; "
    "this broad P/A cohort is not proof of open-market execution or discretionary intent."
)


def now_utc() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def norm(value: Any) -> str:
    return str(value or "").strip()


def norm_symbol(value: Any) -> str:
    return norm(value).upper()


def normalize_aff10b5one(value: Any, field_present: bool) -> str:
    if not field_present:
        return "ABSENT_SCHEMA"
    text = norm(value).upper()
    if text in {"1", "TRUE", "Y", "YES"}:
        return "TRUE"
    if text in {"0", "FALSE", "N", "NO"}:
        return "FALSE"
    if not text:
        return "BLANK_UNKNOWN"
    return "OTHER"


def _is_json(raw: bytes) -> bool:
    try:
        json.loads(raw.decode("utf-8"))
        return True
    except (UnicodeDecodeError, json.JSONDecodeError):
        return False


def _table_member(names: list[str], table: str) -> str | None:
    matches = []
    for name in names:
        base = PurePosixPath(name).name.upper()
        suffix = PurePosixPath(name).suffix.upper()
        if suffix in TABLE_SUFFIXES and base.rsplit(".", 1)[0] == table:
            matches.append(name)
    if len(matches) > 1:
        raise ValueError(f"multiple_table_members:{table}")
    return matches[0] if matches else None


def _scan_table(
    archive: zipfile.ZipFile,
    member: str | None,
    table: str,
    submission_accessions: set[str],
    callback: Callable[[dict[str, str]], None] | None = None,
) -> dict[str, Any]:
    if member is None:
        return {
            "present": False, "member": None, "row_count": 0, "columns": [],
            "missing_required_columns": sorted(REQUIRED_FIELDS[table]),
            "duplicate_primary_keys": 0, "duplicate_accessions": 0,
            "duplicate_keys_with_multiple_signature_dates": 0,
            "duplicate_keys_with_same_signature_date_only": 0,
            "missing_key_rows": 0, "orphan_accession_rows": 0,
        }

    keys = TABLE_KEYS[table]
    seen: set[tuple[str, ...]] = set()
    duplicate_keys: set[tuple[str, ...]] = set()
    duplicate_accessions: set[str] = set()
    signature_dates: dict[tuple[str, ...], set[str]] = {}
    duplicates = missing_keys = orphans = rows = 0
    with archive.open(member, "r") as raw:
        with io.TextIOWrapper(raw, encoding="utf-8-sig", newline="") as text:
            reader = csv.DictReader(text, delimiter="\t")
            columns = [norm(x).upper() for x in (reader.fieldnames or [])]
            missing_columns = sorted(REQUIRED_FIELDS[table] - set(columns))
            for raw_row in reader:
                row = {norm(k).upper(): str(v or "") for k, v in raw_row.items() if k is not None}
                rows += 1
                accession = norm(row.get("ACCESSION_NUMBER"))
                key = tuple(norm(row.get(field)) for field in keys)
                if any(not value for value in key):
                    missing_keys += 1
                elif key in seen:
                    duplicates += 1
                    duplicate_keys.add(key)
                    if accession:
                        duplicate_accessions.add(accession)
                else:
                    seen.add(key)
                if table == "OWNER_SIGNATURE":
                    signature_dates.setdefault(key, set()).add(norm(row.get("OWNERSIGNATUREDATE")))
                if table != "SUBMISSION" and accession and accession not in submission_accessions:
                    orphans += 1
                if callback:
                    callback(row)

    multi_date = sum(1 for key in duplicate_keys if len(signature_dates.get(key, set())) > 1)
    same_date = sum(1 for key in duplicate_keys if len(signature_dates.get(key, set())) <= 1)
    return {
        "present": True, "member": member, "row_count": rows,
        "columns": columns, "missing_required_columns": missing_columns,
        "duplicate_primary_keys": duplicates,
        "duplicate_accessions": len(duplicate_accessions),
        "duplicate_keys_with_multiple_signature_dates": multi_date,
        "duplicate_keys_with_same_signature_date_only": same_date,
        "missing_key_rows": missing_keys, "orphan_accession_rows": orphans,
    }

def audit_archive_bytes(
    quarter: str,
    payload: bytes,
    universe: set[str],
    download_meta: dict[str, Any] | None = None,
) -> dict[str, Any]:
    try:
        archive = zipfile.ZipFile(io.BytesIO(payload))
    except zipfile.BadZipFile as exc:
        raise ValueError(f"invalid_zip:{quarter}") from exc

    submissions: dict[str, dict[str, str]] = {}
    form_counts: Counter[str] = Counter()
    owner_counts: Counter[str] = Counter()
    footnote_keys: set[tuple[str, str]] = set()
    candidate_accessions: Counter[str] = Counter()
    candidate_symbols: Counter[str] = Counter()
    candidate_issuers: set[str] = set()
    candidate_aff10b5_rows: Counter[str] = Counter()
    candidate_refs: set[tuple[str, str]] = set()
    candidate_rows = candidate_rows_in_universe = 0
    candidate_rows_shares = candidate_rows_price = candidate_rows_footnoted = 0
    form4a_p_a_rows = 0
    tables: dict[str, dict[str, Any]] = {}

    with archive:
        bad_member = archive.testzip()
        if bad_member:
            raise ValueError(f"corrupt_zip_member:{quarter}:{bad_member}")
        names = archive.namelist()
        members = {table: _table_member(names, table) for table in TABLE_KEYS}
        metadata_files = []
        for name in names:
            if PurePosixPath(name).suffix.lower() == ".json" and "metadata" in PurePosixPath(name).name.lower():
                raw_meta = archive.read(name)
                metadata_files.append({
                    "member": name, "bytes": len(raw_meta),
                    "sha256": hashlib.sha256(raw_meta).hexdigest(),
                    "json_parseable": _is_json(raw_meta),
                })

        def capture_submission(row: dict[str, str]) -> None:
            accession = norm(row.get("ACCESSION_NUMBER"))
            if not accession:
                return
            form = norm(row.get("DOCUMENT_TYPE")).upper()
            form_counts[form or "<BLANK>"] += 1
            submissions[accession] = {
                "DOCUMENT_TYPE": form,
                "FILING_DATE": row.get("FILING_DATE", ""),
                "PERIOD_OF_REPORT": row.get("PERIOD_OF_REPORT", ""),
                "DATE_OF_ORIG_SUB": row.get("DATE_OF_ORIG_SUB", ""),
                "ISSUERCIK": row.get("ISSUERCIK", ""),
                "ISSUERNAME": row.get("ISSUERNAME", ""),
                "ISSUERTRADINGSYMBOL": row.get("ISSUERTRADINGSYMBOL", ""),
                "AFF10B5ONE": row.get("AFF10B5ONE", ""),
            }

        tables["SUBMISSION"] = _scan_table(
            archive, members["SUBMISSION"], "SUBMISSION", set(), capture_submission
        )
        submission_accessions = set(submissions)
        submission_fields = set(tables["SUBMISSION"]["columns"])

        def capture_owner(row: dict[str, str]) -> None:
            accession = norm(row.get("ACCESSION_NUMBER"))
            if accession:
                owner_counts[accession] += 1

        tables["REPORTINGOWNER"] = _scan_table(
            archive, members["REPORTINGOWNER"], "REPORTINGOWNER",
            submission_accessions, capture_owner,
        )

        def capture_transaction(row: dict[str, str]) -> None:
            nonlocal candidate_rows, candidate_rows_in_universe
            nonlocal candidate_rows_shares, candidate_rows_price
            nonlocal candidate_rows_footnoted, form4a_p_a_rows
            accession = norm(row.get("ACCESSION_NUMBER"))
            submission = submissions.get(accession, {})
            doc_type = norm(submission.get("DOCUMENT_TYPE")).upper()
            trans_form = norm(row.get("TRANS_FORM_TYPE")).upper()
            code = norm(row.get("TRANS_CODE")).upper()
            acquired = norm(row.get("TRANS_ACQUIRED_DISP_CD")).upper()
            is_p_a = trans_form == "4" and code == "P" and acquired == "A"
            if doc_type == "4/A" and is_p_a:
                form4a_p_a_rows += 1
            if doc_type != "4" or not is_p_a:
                return

            candidate_rows += 1
            if accession:
                candidate_accessions[accession] += 1
            symbol = norm_symbol(submission.get("ISSUERTRADINGSYMBOL"))
            if symbol:
                candidate_symbols[symbol] += 1
                if symbol in universe:
                    candidate_rows_in_universe += 1
            issuer_cik = norm(submission.get("ISSUERCIK"))
            if issuer_cik:
                candidate_issuers.add(issuer_cik)
            if norm(row.get("TRANS_SHARES")):
                candidate_rows_shares += 1
            if norm(row.get("TRANS_PRICEPERSHARE")):
                candidate_rows_price += 1

            candidate_aff10b5_rows[normalize_aff10b5one(
                submission.get("AFF10B5ONE"), "AFF10B5ONE" in submission_fields
            )] += 1
            refs = set()
            for field, value in row.items():
                if field.endswith("_FN") and norm(value):
                    refs.update(x for x in re.split(r"[,;\s]+", norm(value)) if x)
            if refs:
                candidate_rows_footnoted += 1
                candidate_refs.update((accession, ref) for ref in refs)

        tables["NONDERIV_TRANS"] = _scan_table(
            archive, members["NONDERIV_TRANS"], "NONDERIV_TRANS",
            submission_accessions, capture_transaction,
        )

        for table in ("NONDERIV_HOLDING", "DERIV_TRANS", "DERIV_HOLDING", "FOOTNOTES", "OWNER_SIGNATURE"):
            callback = None
            if table == "FOOTNOTES":
                callback = lambda row: footnote_keys.add((
                    norm(row.get("ACCESSION_NUMBER")), norm(row.get("FOOTNOTE_ID"))
                ))
            tables[table] = _scan_table(
                archive, members[table], table, submission_accessions, callback
            )

    candidate_owner_buckets: Counter[str] = Counter()
    candidate_aff10b5_accessions: Counter[str] = Counter()
    for accession in candidate_accessions:
        count = owner_counts.get(accession, 0)
        candidate_owner_buckets["0" if count == 0 else "1" if count == 1 else "2+"] += 1
        submission = submissions.get(accession, {})
        candidate_aff10b5_accessions[normalize_aff10b5one(
            submission.get("AFF10B5ONE"), "AFF10B5ONE" in submission_fields
        )] += 1

    resolved_refs = candidate_refs & footnote_keys
    unresolved_refs = candidate_refs - footnote_keys
    core_issues = []
    auxiliary_warnings = []
    for table, summary in tables.items():
        table_findings = []
        if not summary["present"]:
            if table in REQUIRED_TABLES:
                table_findings.append(f"missing_required_table:{table}")
        else:
            if summary["missing_required_columns"]:
                table_findings.append(f"missing_required_columns:{table}")
            if summary["duplicate_primary_keys"]:
                table_findings.append(f"duplicate_primary_keys:{table}")
            if summary["missing_key_rows"]:
                table_findings.append(f"missing_key_rows:{table}")
            if summary["orphan_accession_rows"]:
                table_findings.append(f"orphan_accession_rows:{table}")
        if table in CORE_TABLES:
            core_issues.extend(table_findings)
        else:
            auxiliary_warnings.extend(table_findings)
    if unresolved_refs:
        auxiliary_warnings.append(f"unresolved_candidate_footnote_references:{len(unresolved_refs)}")
    if core_issues:
        integrity_status = "QUARANTINE_CORE_SOURCE_SCHEMA_OR_KEY_INTEGRITY"
    elif auxiliary_warnings:
        integrity_status = "PASS_CORE_COHORT_INTEGRITY_AUXILIARY_WARNINGS"
    else:
        integrity_status = "PASS_CORE_COHORT_INTEGRITY"
    baseline = PHASE271_BASELINE.get(quarter)
    return {
        "quarter": quarter,
        "url": SAMPLE_URLS[quarter],
        "download": download_meta or {},
        "archive": {
            "bytes": len(payload), "sha256": hashlib.sha256(payload).hexdigest(),
            "zip_test": "PASS", "member_count": len(names), "members": names,
            "metadata_files": metadata_files,
        },
        "tables": tables,
        "submission": {
            "rows": tables["SUBMISSION"]["row_count"],
            "form_counts": dict(sorted(form_counts.items())),
            "aff10b5one_schema": "PRESENT" if "AFF10B5ONE" in submission_fields else "ABSENT",
            "aff10b5one_candidate_rows": dict(sorted(candidate_aff10b5_rows.items())),
            "aff10b5one_candidate_accessions": dict(sorted(candidate_aff10b5_accessions.items())),
            "missing_filing_date_rows": sum(1 for row in submissions.values() if not norm(row.get("FILING_DATE"))),
        },
        "reporting_owners": {
            "rows": tables["REPORTINGOWNER"]["row_count"],
            "accessions_with_owner_rows": len(owner_counts),
        },
        "transactions": {
            "nonderivative_rows": tables["NONDERIV_TRANS"]["row_count"],
            "original_form4_table1_p_a_rows": candidate_rows,
            "original_form4_table1_p_a_accessions": len(candidate_accessions),
            "original_form4_table1_p_a_issuer_ciks": len(candidate_issuers),
            "original_form4_table1_p_a_symbols": len(candidate_symbols),
            "original_form4_table1_p_a_rows_with_static_f80_exact_symbol": candidate_rows_in_universe,
            "original_form4_table1_p_a_static_f80_symbols": sorted(s for s in candidate_symbols if s in universe),
            "candidate_accession_owner_count_buckets": dict(sorted(candidate_owner_buckets.items())),
            "candidate_accessions_with_multiple_owners": candidate_owner_buckets.get("2+", 0),
            "candidate_accessions_without_owner_row": candidate_owner_buckets.get("0", 0),
            "candidate_rows_with_shares": candidate_rows_shares,
            "candidate_rows_with_price": candidate_rows_price,
            "candidate_rows_with_any_footnote_reference": candidate_rows_footnoted,
            "candidate_distinct_footnote_references": len(candidate_refs),
            "candidate_footnote_references_resolved": len(resolved_refs),
            "candidate_footnote_references_unresolved": len(unresolved_refs),
            "form4a_p_a_rows_excluded_from_primary_cohort": form4a_p_a_rows,
            "phase271_base_count": baseline,
            "phase271_base_count_delta": candidate_rows - baseline if baseline is not None else None,
            "phase271_base_count_status": (
                "EXACT_REPRODUCTION" if baseline is not None and candidate_rows == baseline
                else "SOURCE_OR_RULE_DRIFT" if baseline is not None else "NO_PRIOR_COMPARISON"
            ),
            "cohort_definition": BASELINE_DESCRIPTION,
        },
        "integrity": {
            "status": integrity_status,
            "issues": core_issues,
            "warnings": auxiliary_warnings,
            "core_tables": sorted(CORE_TABLES),
            "core_child_accessions_joined": not any(
                tables[t]["orphan_accession_rows"] for t in CORE_TABLES if tables[t]["present"]
            ),
            "core_table_keys_unique": not any(
                tables[t]["duplicate_primary_keys"] or tables[t]["missing_key_rows"]
                for t in CORE_TABLES if tables[t]["present"]
            ),
            "all_child_accessions_joined": not any(x["orphan_accession_rows"] for x in tables.values()),
            "all_present_table_keys_unique": not any(
                x["duplicate_primary_keys"] or x["missing_key_rows"] for x in tables.values()
            ),
            "owner_signature_duplicate_primary_keys": tables["OWNER_SIGNATURE"]["duplicate_primary_keys"],
            "owner_signature_duplicate_accessions": tables["OWNER_SIGNATURE"]["duplicate_accessions"],
            "owner_signature_duplicate_keys_with_multiple_dates": tables["OWNER_SIGNATURE"]["duplicate_keys_with_multiple_signature_dates"],
            "owner_signature_duplicate_keys_with_same_date_only": tables["OWNER_SIGNATURE"]["duplicate_keys_with_same_signature_date_only"],
            "footnote_reference_gaps_reported_not_repaired": True,
        },
    }


def load_universe(path: str) -> set[str]:
    symbols = set()
    with open(path, "r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        fields = {norm(x).lower(): x for x in (reader.fieldnames or [])}
        ticker_field = fields.get("ticker")
        if not ticker_field:
            raise ValueError("frozen_universe_missing_ticker_column")
        for row in reader:
            symbol = norm_symbol(row.get(ticker_field))
            if symbol:
                symbols.add(symbol)
    if len(symbols) != 335:
        raise ValueError(f"expected_335_unique_tickers_got_{len(symbols)}")
    return symbols


def download_archive(quarter: str, url: str, user_agent: str) -> tuple[bytes, dict[str, Any]]:
    request = Request(url, headers={
        "User-Agent": user_agent,
        "Accept": "application/zip,application/octet-stream,*/*;q=0.8",
        "Accept-Encoding": "gzip, deflate",
    })
    started = now_utc()
    with urlopen(request, timeout=180) as response:
        status = getattr(response, "status", 200)
        if status != 200:
            raise RuntimeError(f"sec_http_{status}:{quarter}")
        payload = response.read()
        headers = response.headers
    return payload, {
        "http_status": status, "request_started_utc": started,
        "response_received_utc": now_utc(),
        "content_length_header": headers.get("Content-Length"),
        "last_modified_header": headers.get("Last-Modified"),
        "etag_header": headers.get("ETag"),
        "date_header": headers.get("Date"),
        "content_type": headers.get("Content-Type"),
    }


def run_live(universe_path: str) -> dict[str, Any]:
    from research.phase614_sec_13f_first_seen_capture import configure_sec_user_agent

    user_agent = configure_sec_user_agent()
    universe = load_universe(universe_path)
    quarter_results = []
    for index, (quarter, url) in enumerate(SAMPLE_URLS.items()):
        if index:
            time.sleep(1.1)
        payload, meta = download_archive(quarter, url, user_agent)
        quarter_results.append(audit_archive_bytes(quarter, payload, universe, meta))

    pass_statuses = {"PASS_CORE_COHORT_INTEGRITY", "PASS_CORE_COHORT_INTEGRITY_AUXILIARY_WARNINGS"}
    all_pass = all(x["integrity"]["status"] in pass_statuses for x in quarter_results)
    any_auxiliary_warnings = any(x["integrity"]["warnings"] for x in quarter_results)
    total_rows = sum(x["transactions"]["original_form4_table1_p_a_rows"] for x in quarter_results)
    total_accessions = sum(x["transactions"]["original_form4_table1_p_a_accessions"] for x in quarter_results)
    total_f80_rows = sum(x["transactions"]["original_form4_table1_p_a_rows_with_static_f80_exact_symbol"] for x in quarter_results)
    return {
        "phase": 713,
        "status": (
            "PASS_SIX_QUARTER_CORE_COHORT_AUDIT_AUXILIARY_WARNINGS"
            if all_pass and any_auxiliary_warnings
            else "PASS_SIX_QUARTER_CORE_COHORT_AUDIT"
            if all_pass else "QUARANTINE_ONE_OR_MORE_ARCHIVES"
        ),
        "generated_utc": now_utc(),
        "source": {
            "name": "SEC Insider Transactions Data Sets",
            "source_page": SOURCE_PAGE, "readme": README_URL,
            "sample_quarters": list(SAMPLE_URLS),
            "quarterly_archives_downloaded": len(quarter_results),
            "total_download_bytes": sum(x["archive"]["bytes"] for x in quarter_results),
            "all_archive_sha256_recorded": all(bool(x["archive"]["sha256"]) for x in quarter_results),
            "raw_archives_committed": False,
        },
        "frozen_universe": {
            "commit": UNIVERSE_COMMIT, "blob_sha1": UNIVERSE_BLOB_SHA1,
            "sha256": UNIVERSE_SHA256, "unique_tickers": len(universe),
            "comparison_type": "STATIC_EXACT_SYMBOL_ONLY_NOT_HISTORICAL_MEMBERSHIP",
        },
        "summary": {
            "original_form4_table1_p_a_rows": total_rows,
            "original_form4_table1_p_a_accessions": total_accessions,
            "static_f80_exact_symbol_candidate_rows": total_f80_rows,
            "static_f80_exact_symbol_candidate_row_share_pct": round(100 * total_f80_rows / total_rows, 4) if total_rows else None,
            "all_six_archives_core_cohort_integrity_pass": all_pass,
            "auxiliary_warning_quarter_count": sum(bool(x["integrity"]["warnings"]) for x in quarter_results),
        },
        "quarters": quarter_results,
        "controls": {
            "raw_filing_xml_downloaded": False, "raw_transaction_rows_retained": False,
            "owner_to_transaction_many_to_many_join": False, "owner_attribution_certified": False,
            "acceptance_datetime_joined": False, "first_public_receipt_certified": False,
            "historical_f80_membership_verified": False, "security_class_identity_verified": False,
            "p_code_treated_as_open_market_proof": False, "aff10b5one_missing_treated_as_false": False,
            "amendments_treated_as_new_trades": False, "returns_tested": False, "alpha_tested": False,
            "chronological_oos_tested": False, "bootstrap_loo_tested": False, "holdout_used": False,
            "signal_promoted": False, "production_changed": False, "f80_baseline_frozen": True,
            "data_spend_usd": 0,
        },
    }


def validate_result(result: dict[str, Any]) -> None:
    if result.get("phase") != 713 or len(result.get("quarters", [])) != 6:
        raise ValueError("invalid_phase_or_sample_size")
    controls = result.get("controls", {})
    forbidden = (
        "owner_attribution_certified", "acceptance_datetime_joined",
        "first_public_receipt_certified", "historical_f80_membership_verified",
        "security_class_identity_verified", "p_code_treated_as_open_market_proof",
        "returns_tested", "alpha_tested", "chronological_oos_tested",
        "bootstrap_loo_tested", "holdout_used", "signal_promoted", "production_changed",
    )
    if any(controls.get(key) for key in forbidden):
        raise ValueError("research_guardrail_violation")
    if not controls.get("f80_baseline_frozen") or controls.get("data_spend_usd") != 0:
        raise ValueError("baseline_or_budget_guardrail_violation")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--universe", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    if not args.live:
        raise SystemExit("SEC archive download requires explicit --live")
    result = run_live(args.universe)
    validate_result(result)
    with open(args.output, "w", encoding="utf-8") as handle:
        json.dump(result, handle, indent=2, sort_keys=True)
        handle.write("\n")
    print(json.dumps({
        "phase": result["phase"], "status": result["status"], "summary": result["summary"],
        "quarters": [{
            "quarter": x["quarter"], "bytes": x["archive"]["bytes"],
            "sha256": x["archive"]["sha256"], "integrity": x["integrity"],
            "candidate_rows": x["transactions"]["original_form4_table1_p_a_rows"],
            "candidate_accessions": x["transactions"]["original_form4_table1_p_a_accessions"],
            "static_f80_rows": x["transactions"]["original_form4_table1_p_a_rows_with_static_f80_exact_symbol"],
            "phase271_base_count_status": x["transactions"]["phase271_base_count_status"],
        } for x in result["quarters"]],
    }, sort_keys=True))
    if not result["status"].startswith("PASS_SIX_QUARTER_CORE_COHORT_AUDIT"):
        raise SystemExit(2)


if __name__ == "__main__":
    main()
