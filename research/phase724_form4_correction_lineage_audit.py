#!/usr/bin/env python3
"""Phase 724: search Form 4/A corrections and later same-owner Form 4 filings.

The audit starts from the 15 primary Form 4 filings and 25 after-filing-date P/A
rows quarantined in Phase 722. It obtains issuer and reporting-owner filing
histories from SEC submissions JSON, then retrieves candidate filings from the
same issuer archive. It compares transaction-row fingerprints in memory only.
No reporting-owner CIK/name, transaction date, share count, price, raw XML or
footnote text/IDs are persisted. Candidate links are leads, not authoritative
amendment lineage or proof of execution.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import re
import time
import zlib
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET

from research import phase715_sec_form4_edgar_acceptance_header_pit_audit as p715
from research import phase718_form4_primary_filing_adjudication as p718
from research import phase722_form4_after_filing_date_adjudication as p722

PHASE = 724
WINDOW_DAYS = 30
MAX_CANDIDATES_PER_TARGET = 250
RETRYABLE_HTTP = {429, 500, 502, 503, 504}
FORM_TYPES = {"4", "4/A"}


def now_utc() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def normalize_cik(value: Any) -> str:
    return p718.normalize_cik(value)


def parse_date(value: Any) -> date | None:
    token = str(value or "").strip()
    if not token:
        return None
    try:
        return date.fromisoformat(token)
    except ValueError:
        try:
            return date.fromisoformat(p718.normalize_date(token))
        except (TypeError, ValueError):
            return None


def cik_token(cik: str) -> str:
    return hashlib.sha256(cik.encode("ascii")).hexdigest()[:12]


def fetch_sec_bytes(url: str, user_agent: str, *, attempts: int = 4,
                    sleep_fn=time.sleep) -> tuple[bytes, dict[str, Any]]:
    last_error = None
    for attempt in range(attempts):
        request = Request(url, headers={
            "User-Agent": user_agent,
            "Accept": "application/json,text/plain,*/*;q=0.8",
            "Accept-Encoding": "gzip, deflate",
        })
        started = now_utc()
        try:
            with urlopen(request, timeout=45) as response:
                status = getattr(response, "status", 200)
                wire = response.read()
                headers = response.headers
            if status != 200:
                raise RuntimeError(f"sec_http_{status}")
            decoded = p718.decode_http_body(wire, headers.get("Content-Encoding"))
            return decoded, {
                "url": url,
                "http_status": status,
                "request_started_utc": started,
                "response_received_utc": now_utc(),
                "wire_bytes": len(wire),
                "decoded_bytes": len(decoded),
                "content_encoding": headers.get("Content-Encoding"),
                "content_type": headers.get("Content-Type"),
                "sha256": hashlib.sha256(decoded).hexdigest(),
            }
        except HTTPError as exc:
            last_error = f"HTTPError:{exc.code}"
            if exc.code not in RETRYABLE_HTTP:
                break
        except (URLError, TimeoutError, OSError, zlib.error, gzip.BadGzipFile, ValueError) as exc:
            last_error = f"{type(exc).__name__}:{str(exc)[:120]}"
        if attempt + 1 < attempts:
            sleep_fn(float(2 ** attempt))
    raise RuntimeError(last_error or "sec_request_failed")


def submissions_records(payload: dict[str, Any]) -> list[dict[str, str]]:
    """Convert SEC recent/archived submissions JSON column arrays to rows."""
    filings = payload.get("filings") or {}
    recent = filings.get("recent") or {}
    out: list[dict[str, str]] = []

    def append_columns(block: dict[str, Any], source: str) -> None:
        accessions = block.get("accessionNumber") or []
        forms = block.get("form") or []
        filing_dates = block.get("filingDate") or []
        report_dates = block.get("reportDate") or []
        docs = block.get("primaryDocument") or []
        lengths = {len(accessions), len(forms), len(filing_dates)}
        if len(lengths) > 1:
            raise ValueError("submissions_column_length_mismatch")
        for i, accession in enumerate(accessions):
            out.append({
                "accession": str(accession or "").strip(),
                "form": str(forms[i] or "").strip().upper(),
                "filing_date": str(filing_dates[i] or "").strip(),
                "report_date": str(report_dates[i] or "").strip() if i < len(report_dates) else "",
                "primary_document": str(docs[i] or "").strip() if i < len(docs) else "",
                "history_source": source,
            })

    append_columns(recent, "RECENT")
    return out


def archive_names_to_fetch(payload: dict[str, Any], earliest_date: date) -> list[str]:
    files = (payload.get("filings") or {}).get("files") or []
    names = []
    for item in files:
        if not isinstance(item, dict):
            continue
        filing_from = parse_date(item.get("filingFrom"))
        filing_to = parse_date(item.get("filingTo"))
        if filing_to is not None and filing_to < earliest_date:
            continue
        if filing_from is not None and filing_from > date.today():
            continue
        name = str(item.get("name") or "").strip()
        if name and re.fullmatch(r"CIK\d{10}-submissions-\d{3}\.json", name):
            names.append(name)
    return sorted(set(names))


def load_cik_history(cik: str, earliest_date: date, user_agent: str,
                     sleep_fn=time.sleep) -> dict[str, Any]:
    padded = normalize_cik(cik)
    if not padded:
        raise ValueError("invalid_history_cik")
    base_url = f"https://data.sec.gov/submissions/CIK{padded}.json"
    raw, meta = fetch_sec_bytes(base_url, user_agent, sleep_fn=sleep_fn)
    payload = json.loads(raw.decode("utf-8"))
    if normalize_cik(payload.get("cik")) not in {"", padded}:
        raise ValueError("submissions_cik_mismatch")
    records = submissions_records(payload)
    archive_meta = []
    archive_errors = []
    for name in archive_names_to_fetch(payload, earliest_date):
        time.sleep(0.25)
        url = f"https://data.sec.gov/submissions/{name}"
        try:
            archived_raw, archived_fetch = fetch_sec_bytes(url, user_agent, sleep_fn=sleep_fn)
            archived = json.loads(archived_raw.decode("utf-8"))
            archived_records = submissions_records(archived)
            records.extend(archived_records)
            archive_meta.append({
                "name": name,
                "record_count": len(archived_records),
                "sha256": archived_fetch["sha256"],
                "status": "PASS",
            })
        except Exception as exc:
            archive_errors.append({"name": name, "error_type": type(exc).__name__})
            archive_meta.append({"name": name, "status": "FAILED", "error_type": type(exc).__name__})
    dedup = {}
    for row in records:
        accession = row.get("accession", "")
        if accession:
            prior = dedup.get(accession)
            if prior and (prior["form"], prior["filing_date"]) != (row["form"], row["filing_date"]):
                raise ValueError("conflicting_duplicate_submission_accession")
            dedup[accession] = row
    return {
        "records": list(dedup.values()),
        "recent_count": len(payload.get("filings", {}).get("recent", {}).get("accessionNumber") or []),
        "archive_files": archive_meta,
        "archive_errors": archive_errors,
        "main_json_sha256": meta["sha256"],
        "main_json_bytes": meta["decoded_bytes"],
    }


def owner_ciks_from_xml(xml: bytes) -> list[str]:
    root = ET.fromstring(xml)
    if p718.local_name(root.tag) != "ownershipdocument":
        raise ValueError("ownership_xml_root_invalid")
    out = set()
    for owner in p718.direct_children(root, "reportingOwner"):
        owner_id = p718.direct_child(owner, "reportingOwnerId")
        cik = normalize_cik(p718.child_text(owner_id, "rptOwnerCik"))
        if cik:
            out.add(cik)
    if not out:
        raise ValueError("reporting_owner_cik_missing")
    return sorted(out)


def decimal_token(value: Any) -> str:
    token = str(value or "").strip().replace(",", "").replace("$", "")
    if not token:
        return ""
    negative = token.startswith("(") and token.endswith(")")
    if negative:
        token = token[1:-1]
    try:
        number = Decimal(token)
    except InvalidOperation:
        return token
    if negative:
        number = -number
    return format(number.normalize(), "f")


def row_fingerprint(fields: dict[str, str], include_date: bool) -> str:
    keys = ["transaction_code", "acquired_disposed", "security_title",
            "shares", "price", "ownership"]
    if include_date:
        keys.insert(0, "transaction_date")
    canonical = {key: fields.get(key, "") for key in keys}
    payload = json.dumps(canonical, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def pa_rows_from_xml(xml: bytes) -> list[dict[str, str]]:
    root = ET.fromstring(xml)
    table = p718.direct_child(root, "nonDerivativeTable")
    out = []
    for row in p718.direct_children(table, "nonDerivativeTransaction"):
        coding = p718.direct_child(row, "transactionCoding")
        amounts = p718.direct_child(row, "transactionAmounts")
        code = p718.child_text(coding, "transactionCode").upper()
        acquired = p718.child_text(amounts, "transactionAcquiredDisposedCode").upper()
        if code != "P" or acquired != "A":
            continue
        nature = p718.direct_child(row, "ownershipNature")
        fields = {
            "transaction_date": p718.normalize_date(p718.child_text(row, "transactionDate")),
            "transaction_code": code,
            "acquired_disposed": acquired,
            "security_title": p718.clean_text(p718.child_text(row, "securityTitle")).casefold(),
            "shares": decimal_token(p718.child_text(amounts, "transactionShares")),
            "price": decimal_token(p718.child_text(amounts, "transactionPricePerShare")),
            "ownership": p718.child_text(nature, "directOrIndirectOwnership").upper(),
        }
        fields["strict_fingerprint"] = row_fingerprint(fields, True)
        fields["date_agnostic_fingerprint"] = row_fingerprint(fields, False)
        out.append(fields)
    return out


def multiset_overlap(left: list[str], right: list[str]) -> int:
    return sum((Counter(left) & Counter(right)).values())


def candidate_records_for_target(history_rows: list[dict[str, str]], target: dict[str, Any],
                                  future_dates: list[date]) -> list[dict[str, str]]:
    original_date = parse_date(target["filing_date"])
    if original_date is None:
        raise ValueError("target_filing_date_invalid")
    out = {}
    for row in history_rows:
        accession = row.get("accession", "")
        form = row.get("form", "").upper()
        filed = parse_date(row.get("filing_date"))
        if not accession or accession == target["accession"] or form not in FORM_TYPES or filed is None or filed <= original_date:
            continue
        if form == "4/A":
            reason = "ALL_LATER_4A"
        else:
            near_future = any(abs((filed - tx_date).days) <= WINDOW_DAYS for tx_date in future_dates)
            if not near_future:
                continue
            reason = "FORM4_NEAR_REPORTED_FUTURE_DATE"
        item = dict(row)
        item["candidate_reason"] = reason
        prior = out.get(accession)
        if prior:
            sources = set(prior.get("history_source", "").split("|")) | set(item.get("history_source", "").split("|"))
            prior["history_source"] = "|".join(sorted(x for x in sources if x))
            if prior["candidate_reason"] != item["candidate_reason"]:
                prior["candidate_reason"] = "BOTH_SEARCH_WINDOWS"
        else:
            out[accession] = item
    return sorted(out.values(), key=lambda x: (x.get("filing_date", ""), x.get("accession", "")))


def classify_candidate(form: str, period_match: bool, owner_overlap: int,
                       strict_matches: int, date_agnostic_matches: int) -> str:
    if owner_overlap <= 0:
        return "NO_REPORTING_OWNER_OVERLAP"
    if form == "4/A":
        if period_match and strict_matches > 0:
            return "STRONG_SAME_PERIOD_ROW_CORRECTION_CANDIDATE"
        if period_match and date_agnostic_matches > 0:
            return "POSSIBLE_DATE_CORRECTION_CANDIDATE"
        if period_match:
            return "SAME_PERIOD_SAME_OWNER_AMENDMENT_UNRESOLVED"
        if strict_matches > 0:
            return "ROW_REPEATED_AMENDMENT_CANDIDATE"
        if date_agnostic_matches > 0:
            return "ECONOMIC_ROW_OVERLAP_UNRESOLVED"
        return "UNRELATED_SAME_OWNER_AMENDMENT"
    if strict_matches > 0:
        return "LATER_FORM4_REPEATS_EXACT_ROW_SIGNATURE"
    if date_agnostic_matches > 0:
        return "LATER_FORM4_POSSIBLE_ECONOMIC_ROW_MATCH"
    return "UNRELATED_SAME_OWNER_FORM4"


def parse_candidate_header(text: str, accession: str, filing_date: str) -> dict[str, Any]:
    """Validate both Form 4 and Form 4/A without weakening Phase 715's Form-4-only gate."""
    parsed = p715.parse_acceptance_header(text, accession, filing_date)
    form = str(parsed.get("header_form_type") or "").upper()
    form_match = form in FORM_TYPES
    parsed["form_type_match"] = form_match
    if not parsed.get("accession_match") or not form_match or not parsed.get("filed_date_match"):
        parsed["header_status"] = "HEADER_MISMATCH_OR_INVALID"
    elif not parsed.get("acceptance_datetime_et"):
        parsed["header_status"] = "MISSING_OR_INVALID_ACCEPTANCE_DATETIME"
    elif not parsed.get("acceptance_date_match"):
        parsed["header_status"] = "HEADER_MISMATCH_OR_INVALID"
    else:
        parsed["header_status"] = "PASS"
    return parsed


def inspect_candidate(candidate: dict[str, str], target: dict[str, Any],
                      target_owners: list[str], target_period: str,
                      target_future_rows: list[dict[str, str]], user_agent: str) -> dict[str, Any]:
    accession = candidate["accession"]
    submission, _fetch_meta = p718.fetch_complete_submission(accession, user_agent, target["issuer_cik"])
    header = parse_candidate_header(
        submission.decode("latin-1", "replace"), accession, candidate["filing_date"]
    )
    if header.get("header_status") != "PASS":
        raise ValueError("candidate_header_validation_failed")
    xml = p718.p496_extract_ownership_xml(submission)
    if xml is None:
        raise ValueError("candidate_ownership_xml_missing")
    root = ET.fromstring(xml)
    issuer = p718.direct_child(root, "issuer")
    candidate_issuer_cik = normalize_cik(p718.child_text(issuer, "issuerCik"))
    if candidate_issuer_cik != target["issuer_cik"]:
        return {
            "target_accession": target["accession"],
            "accession": accession,
            "form": candidate["form"],
            "filing_date": candidate["filing_date"],
            "record_status": "ISSUER_MISMATCH",
            "candidate_issuer_matches": False,
            "candidate_xml_sha256": hashlib.sha256(xml).hexdigest(),
            "history_source": candidate.get("history_source"),
            "candidate_reason": candidate.get("candidate_reason"),
        }
    candidate_owners = owner_ciks_from_xml(xml)
    overlap = len(set(target_owners) & set(candidate_owners))
    period = p718.normalize_date(p718.child_text(root, "periodOfReport"))
    rows = pa_rows_from_xml(xml)
    target_strict = [x["strict_fingerprint"] for x in target_future_rows]
    target_no_date = [x["date_agnostic_fingerprint"] for x in target_future_rows]
    candidate_strict = [x["strict_fingerprint"] for x in rows]
    candidate_no_date = [x["date_agnostic_fingerprint"] for x in rows]
    strict_matches = multiset_overlap(target_strict, candidate_strict)
    no_date_matches = multiset_overlap(target_no_date, candidate_no_date)
    form_header = header.get("header_form_type")
    form_match = form_header == candidate["form"]
    period_match = bool(target_period and period and target_period == period)
    classification = classify_candidate(candidate["form"], period_match, overlap, strict_matches, no_date_matches)
    return {
        "target_accession": target["accession"],
        "accession": accession,
        "form": candidate["form"],
        "header_form": form_header,
        "form_match": form_match,
        "filing_date": candidate["filing_date"],
        "report_date": candidate.get("report_date") or None,
        "period_of_report": period or None,
        "period_match": period_match,
        "header_status": header.get("header_status"),
        "header_filed_date_match": header.get("filed_date_match"),
        "candidate_issuer_matches": True,
        "target_owner_count": len(target_owners),
        "candidate_owner_count": len(candidate_owners),
        "owner_overlap_count": overlap,
        "owner_set_exact_match": set(target_owners) == set(candidate_owners),
        "candidate_pa_rows": len(rows),
        "strict_future_row_fingerprint_matches": strict_matches,
        "date_agnostic_future_row_fingerprint_matches": no_date_matches,
        "classification": classification,
        "candidate_xml_sha256": hashlib.sha256(xml).hexdigest(),
        "history_source": candidate.get("history_source"),
        "candidate_reason": candidate.get("candidate_reason"),
        "retrieved_at_utc": now_utc(),
        "raw_submission_persisted": False,
        "raw_xml_persisted": False,
        "owner_names_or_ciks_persisted": False,
        "row_dates_or_values_persisted": False,
    }


def summarize_target(target: dict[str, Any], original_xml: bytes,
                     target_owners: list[str], target_owner_node_count: int,
                     target_period: str, future_rows: list[dict[str, str]],
                     history_rows: list[dict[str, str]], user_agent: str
                     ) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    future_dates = [parse_date(x["transaction_date"]) for x in future_rows if parse_date(x["transaction_date"])]
    candidates = candidate_records_for_target(history_rows, target, future_dates)
    total_candidates = len(candidates)
    truncated = total_candidates > MAX_CANDIDATES_PER_TARGET
    candidates = candidates[:MAX_CANDIDATES_PER_TARGET]
    inspected = []
    fetch_failures = Counter()
    issuer_history_failures = 0
    for i, candidate in enumerate(candidates):
        if i:
            time.sleep(0.25)
        try:
            item = inspect_candidate(candidate, target, target_owners, target_period, future_rows, user_agent)
        except Exception as exc:
            kind = type(exc).__name__
            fetch_failures[kind] += 1
            if "ISSUER_HISTORY" in candidate.get("history_source", ""):
                issuer_history_failures += 1
            item = {
                "target_accession": target["accession"],
                "accession": candidate["accession"],
                "form": candidate["form"],
                "filing_date": candidate["filing_date"],
                "record_status": "FETCH_OR_PARSE_FAILED",
                "error_type": kind,
                "history_source": candidate.get("history_source"),
                "candidate_reason": candidate.get("candidate_reason"),
                "raw_submission_persisted": False,
                "raw_xml_persisted": False,
            }
        inspected.append(item)
    target_history_rows = [x for x in history_rows if x.get("accession") == target["accession"]]
    target_history_sources = sorted({
        source for row in target_history_rows for source in row.get("history_source", "").split("|") if source
    })
    owner_matched = [x for x in inspected if x.get("owner_overlap_count", 0) > 0]
    amendments = [x for x in owner_matched if x.get("form") == "4/A"]
    later_forms = [x for x in owner_matched if x.get("form") == "4"]
    relevant = [
        x for x in owner_matched
        if x.get("classification") not in {"UNRELATED_SAME_OWNER_AMENDMENT", "UNRELATED_SAME_OWNER_FORM4"}
    ]
    return {
        "target_accession": target["accession"],
        "issuer_cik": target["issuer_cik"],
        "filing_date": target["filing_date"],
        "target_owner_node_count": target_owner_node_count,
        "target_unique_owner_cik_count": len(target_owners),
        "target_future_pa_rows": len(future_rows),
        "target_period_of_report": target_period or None,
        "target_xml_sha256": hashlib.sha256(original_xml).hexdigest(),
        "target_xml_sha256_matches_phase722": hashlib.sha256(original_xml).hexdigest() == target["expected_xml_sha256"],
        "submissions_history_target_accession_seen": any(x.get("accession") == target["accession"] for x in history_rows),
        "submissions_history_sources_for_target": target_history_sources,
        "candidate_filings_found": total_candidates,
        "candidate_filings_inspected": len(inspected),
        "candidate_header_validations_passed": sum(x.get("header_status") == "PASS" for x in inspected),
        "candidate_cap_applied": truncated,
        "candidate_form4a_inspected": sum(x.get("form") == "4/A" for x in inspected),
        "candidate_form4_inspected": sum(x.get("form") == "4" for x in inspected),
        "same_issuer_candidates": sum(x.get("candidate_issuer_matches") is True for x in inspected),
        "same_owner_candidates": len(owner_matched),
        "same_owner_form4a_candidates": len(amendments),
        "same_owner_later_form4_candidates": len(later_forms),
        "relevant_row_overlap_candidates": len(relevant),
        "strong_same_period_row_correction_candidates": sum(x.get("classification") == "STRONG_SAME_PERIOD_ROW_CORRECTION_CANDIDATE" for x in amendments),
        "possible_date_correction_candidates": sum(x.get("classification") == "POSSIBLE_DATE_CORRECTION_CANDIDATE" for x in amendments),
        "later_form4_exact_row_candidates": sum(x.get("classification") == "LATER_FORM4_REPEATS_EXACT_ROW_SIGNATURE" for x in later_forms),
        "later_form4_possible_economic_row_candidates": sum(x.get("classification") == "LATER_FORM4_POSSIBLE_ECONOMIC_ROW_MATCH" for x in later_forms),
        "candidate_fetch_failures_by_error_type": dict(sorted(fetch_failures.items())),
        "candidate_fetch_failures_from_issuer_history": issuer_history_failures,
        "raw_owner_ciks_persisted": False,
        "raw_owner_names_persisted": False,
        "row_dates_or_values_persisted": False,
    }, inspected


def validate_result(result: dict[str, Any]) -> None:
    if result.get("phase") != PHASE or not isinstance(result.get("targets"), list):
        raise ValueError("phase724_result_shape_invalid")
    if any(not row.get("target_accession") for row in result.get("candidate_filings", [])):
        raise ValueError("phase724_candidate_target_linkage_missing")
    controls = result.get("controls", {})
    forbidden_true = (
        "owner_ciks_persisted", "owner_names_persisted", "row_dates_persisted",
        "row_values_persisted", "raw_xml_persisted", "raw_submissions_persisted",
        "returns_tested", "alpha_tested", "oos_tested", "bootstrap_loo_tested",
        "holdout_used", "signal_promoted", "production_changed",
    )
    if any(controls.get(key) for key in forbidden_true):
        raise ValueError("phase724_guardrail_violation")
    if controls.get("f80_baseline_frozen") is not True or controls.get("data_spend_usd") != 0:
        raise ValueError("phase724_baseline_or_spend_guardrail")
    serialized = json.dumps(result, sort_keys=True).lower()
    for forbidden in (
        '"owner_cik":', '"rptownercik":', '"reporting_owner_name":',
        '"transaction_date":', '"shares":', '"price":', '"footnote_id":',
        '"footnote_text":', '"raw_xml":', '"raw_submission":',
    ):
        if forbidden in serialized:
            raise ValueError("phase724_raw_or_identity_field_persisted")


def run_live(target_manifest_path: str, user_agent: str) -> dict[str, Any]:
    manifest = p722.load_manifest(target_manifest_path)
    targets = manifest["targets"]
    prepared = []
    history_start_by_cik: dict[str, date] = {}
    history_kind_by_cik: dict[str, set[str]] = defaultdict(set)
    for i, target in enumerate(targets):
        if i:
            time.sleep(0.25)
        submission, _meta = p718.fetch_complete_submission(
            target["accession"], user_agent, target["issuer_cik"]
        )
        header = p715.parse_acceptance_header(
            submission.decode("latin-1", "replace"), target["accession"], target["filing_date"]
        )
        xml = p718.p496_extract_ownership_xml(submission)
        if xml is None:
            raise ValueError("target_ownership_xml_missing")
        if hashlib.sha256(xml).hexdigest() != target["expected_xml_sha256"]:
            raise ValueError("target_xml_hash_mismatch_phase722")
        parsed = p718.parse_ownership_xml(xml)
        if normalize_cik(parsed.get("issuer_cik")) != target["issuer_cik"]:
            raise ValueError("target_issuer_cik_mismatch")
        if parsed.get("owner_count") != target["owner_count"]:
            raise ValueError("target_owner_count_mismatch")
        owners = owner_ciks_from_xml(xml)
        root = ET.fromstring(xml)
        owner_node_count = len(p718.direct_children(root, "reportingOwner"))
        if owner_node_count != target["owner_count"]:
            raise ValueError("target_owner_node_count_mismatch")
        period = p718.normalize_date(p718.child_text(root, "periodOfReport"))
        pa_rows = pa_rows_from_xml(xml)
        future_rows = [
            row for row in pa_rows
            if p722.date_relation(row["transaction_date"], target["filing_date"]) == "AFTER"
        ]
        if len(pa_rows) != target["expected_pa_rows"] or len(future_rows) != target["expected_after_filing_rows"]:
            raise ValueError("target_transaction_row_count_mismatch")
        if header.get("header_status") != "PASS" or header.get("header_form_type") != "4":
            raise ValueError("target_header_validation_failed")
        prepared.append({
            "target": target, "xml": xml, "owners": owners,
            "owner_node_count": owner_node_count, "period": period,
            "future_rows": future_rows,
        })
        start = parse_date(target["filing_date"])
        for cik, kind in [(target["issuer_cik"], "ISSUER_HISTORY")] + [(x, "OWNER_HISTORY") for x in owners]:
            if not cik or start is None:
                continue
            history_kind_by_cik[cik].add(kind)
            history_start_by_cik[cik] = min(history_start_by_cik.get(cik, start), start)
    histories: dict[str, dict[str, Any]] = {}
    history_errors = Counter()
    for cik in sorted(history_kind_by_cik):
        time.sleep(0.25)
        try:
            histories[cik] = load_cik_history(cik, history_start_by_cik[cik], user_agent)
        except Exception as exc:
            history_errors[type(exc).__name__] += 1
            histories[cik] = {"records": [], "archive_files": [], "archive_errors": [{"error_type": type(exc).__name__}]}
    outputs = []
    candidate_outputs = []
    for item in prepared:
        target = item["target"]
        combined = {}
        for cik in [target["issuer_cik"], *item["owners"]]:
            history = histories.get(cik, {})
            for row in history.get("records", []):
                accession = row.get("accession", "")
                if not accession:
                    continue
                prior = combined.get(accession)
                if prior:
                    kinds = set(prior.get("history_source", "").split("|")) | set(history_kind_by_cik[cik])
                    prior["history_source"] = "|".join(sorted(x for x in kinds if x))
                else:
                    copy = dict(row)
                    copy["history_source"] = "|".join(sorted(history_kind_by_cik[cik]))
                    combined[accession] = copy
        summary, inspected = summarize_target(
            target, item["xml"], item["owners"], item["owner_node_count"],
            item["period"], item["future_rows"], list(combined.values()), user_agent,
        )
        outputs.append(summary)
        candidate_outputs.extend(inspected)
        print(
            f"PHASE724_TARGET {target['accession']} candidates={summary['candidate_filings_found']} "
            f"same_owner={summary['same_owner_candidates']} relevant={summary['relevant_row_overlap_candidates']}",
            flush=True,
        )
    archive_files = [x for h in histories.values() for x in h.get("archive_files", [])]
    archive_errors = [x for h in histories.values() for x in h.get("archive_errors", [])]
    result = {
        "phase": PHASE,
        "title": "SEC Form 4/A correction lineage and later same-owner filing search",
        "generated_utc": now_utc(),
        "status": "PASS_HISTORY_SEARCH_COMPLETE" if not history_errors and not archive_errors and all(x["target_xml_sha256_matches_phase722"] for x in outputs) and sum(x["submissions_history_target_accession_seen"] for x in outputs) == len(outputs) and not any(x["candidate_cap_applied"] or x["candidate_fetch_failures_from_issuer_history"] for x in outputs) else "REVIEW_REQUIRED_HISTORY_SEARCH",
        "source": {
            "source_phase722_run_id": 46318921610,
            "target_filings": len(targets),
            "target_original_xml_revalidated": sum(x["target_xml_sha256_matches_phase722"] for x in outputs),
            "unique_history_subjects": len(histories),
            "history_subject_tokens": sorted(cik_token(x) for x in histories),
            "submissions_json_downloads": len(histories) + sum(x.get("status") == "PASS" for x in archive_files),
            "archive_files_downloaded": sum(x.get("status") == "PASS" for x in archive_files),
            "archive_files_failed": len(archive_errors),
            "history_subject_failures_by_error_type": dict(sorted(history_errors.items())),
            "archive_errors": archive_errors,
            "history_coverage_start": min(history_start_by_cik.values()).isoformat() if history_start_by_cik else None,
            "history_coverage_end": date.today().isoformat(),
            "owner_ciks_persisted": False,
            "owner_names_persisted": False,
            "raw_submissions_json_persisted": False,
        },
        "summary": {
            "target_filings": len(outputs),
            "target_future_pa_rows": sum(x["target_future_pa_rows"] for x in outputs),
            "targets_found_in_submissions_history": sum(x["submissions_history_target_accession_seen"] for x in outputs),
            "candidate_filings_found": sum(x["candidate_filings_found"] for x in outputs),
            "candidate_filings_inspected": sum(x["candidate_filings_inspected"] for x in outputs),
            "candidate_header_validations_passed": sum(x["candidate_header_validations_passed"] for x in outputs),
            "candidate_target_linkage_complete": all(bool(x.get("target_accession")) for x in candidate_outputs),
            "candidate_form4a_inspected": sum(x["candidate_form4a_inspected"] for x in outputs),
            "candidate_form4_inspected": sum(x["candidate_form4_inspected"] for x in outputs),
            "same_issuer_candidates": sum(x["same_issuer_candidates"] for x in outputs),
            "same_owner_candidates": sum(x["same_owner_candidates"] for x in outputs),
            "same_owner_form4a_candidates": sum(x["same_owner_form4a_candidates"] for x in outputs),
            "same_owner_later_form4_candidates": sum(x["same_owner_later_form4_candidates"] for x in outputs),
            "relevant_row_overlap_candidates": sum(x["relevant_row_overlap_candidates"] for x in outputs),
            "strong_same_period_row_correction_candidates": sum(x["strong_same_period_row_correction_candidates"] for x in outputs),
            "possible_date_correction_candidates": sum(x["possible_date_correction_candidates"] for x in outputs),
            "later_form4_exact_row_candidates": sum(x["later_form4_exact_row_candidates"] for x in outputs),
            "later_form4_possible_economic_row_candidates": sum(x["later_form4_possible_economic_row_candidates"] for x in outputs),
            "targets_with_candidate_cap": sum(x["candidate_cap_applied"] for x in outputs),
            "candidate_fetch_failures_from_issuer_history": sum(x["candidate_fetch_failures_from_issuer_history"] for x in outputs),
        },
        "targets": outputs,
        "candidate_filings": candidate_outputs,
        "controls": {
            "owner_ciks_persisted": False,
            "owner_names_persisted": False,
            "row_dates_persisted": False,
            "row_values_persisted": False,
            "raw_xml_persisted": False,
            "raw_submissions_persisted": False,
            "footnote_ids_or_text_persisted": False,
            "candidate_lineage_declared_authoritative": False,
            "candidate_row_overlap_treated_as_proof": False,
            "future_transaction_date_treated_as_execution_or_availability": False,
            "p_code_treated_as_open_market_proof": False,
            "returns_tested": False,
            "alpha_tested": False,
            "oos_tested": False,
            "bootstrap_loo_tested": False,
            "holdout_used": False,
            "signal_promoted": False,
            "production_changed": False,
            "f80_baseline_frozen": True,
            "data_spend_usd": 0,
        },
    }
    validate_result(result)
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--target-manifest", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    if not args.live:
        raise SystemExit("Phase 724 requires explicit --live")
    from research.phase614_sec_13f_first_seen_capture import configure_sec_user_agent
    user_agent = configure_sec_user_agent()
    result = run_live(args.target_manifest, user_agent)
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    Path(args.output).write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"phase": PHASE, "status": result["status"], "summary": result["summary"]}, sort_keys=True))
    if result["status"] != "PASS_HISTORY_SEARCH_COMPLETE":
        raise SystemExit(2)


if __name__ == "__main__":
    main()
