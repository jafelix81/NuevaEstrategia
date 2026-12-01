#!/usr/bin/env python3
"""Phase 763 — SEC 13F filer identity and acceptance/first-seen clock census.

Uses official SEC submissions JSON to resolve each accession against Atom-link
path CIK and accession-prefix CIK candidates. Acceptance is only a legal lower
bound; the first Atom observation is a conservative knowledge upper bound.
No holdings or trading signals are built.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import statistics
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from research.phase614_sec_13f_first_seen_capture import configure_sec_user_agent
DATA_DIR = ROOT / "research" / "data" / "sec_13f_first_seen"
EVENTS_PATH = DATA_DIR / "events.csv"
OBSERVATIONS_PATH = DATA_DIR / "accession_observations.csv"
OUTPUT_PATH = ROOT / "research" / "phase763_sec13f_acceptance_clock_filer_identity_2026-12-01.json"
REPORT_PATH = ROOT / "research" / "PHASE763_SEC13F_ACCEPTANCE_CLOCK_AND_FILER_IDENTITY_CENSUS_2026-12-01.md"
ET = ZoneInfo("America/New_York")
UTC = ZoneInfo("UTC")
REQUEST_DELAY_SECONDS = 0.15
MAX_ATTEMPTS = 4


def normalize_accession(value: object) -> str:
    return "".join(ch for ch in str(value or "") if ch.isdigit())


def normalize_cik(value: object) -> str:
    digits = "".join(ch for ch in str(value or "") if ch.isdigit())
    return digits.zfill(10) if digits else ""


def extract_path_cik(filing_url: str) -> str:
    parsed = urlparse(str(filing_url or ""))
    if parsed.scheme != "https" or parsed.netloc != "www.sec.gov":
        return ""
    parts = parsed.path.split("/")
    if len(parts) < 7 or parts[1:4] != ["Archives", "edgar", "data"]:
        return ""
    return normalize_cik(parts[4])


def parse_utc(value: object) -> datetime | None:
    raw = str(value or "").strip()
    if not raw:
        return None
    try:
        parsed = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except ValueError:
        return None
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        return None
    return parsed.astimezone(UTC)


def iso_utc(value: datetime | None) -> str | None:
    if value is None:
        return None
    return value.astimezone(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def parse_acceptance(value: object) -> tuple[datetime | None, datetime | None]:
    parsed = parse_utc(value)
    if parsed is None:
        return None, None
    return parsed, parsed.astimezone(ET)

def acceptance_date_matches_filing_date_utc(acceptance_utc: datetime | None, filing_date: str) -> bool:
    """SEC submissions filingDate is compared with the UTC date of acceptanceDateTime."""
    return bool(acceptance_utc is not None and str(filing_date or "") == acceptance_utc.date().isoformat())

def acceptance_filing_date_relation(
    acceptance_utc: datetime | None,
    acceptance_et: datetime | None,
    filing_date: str,
) -> str:
    if acceptance_utc is None or acceptance_et is None:
        return "MISSING_ACCEPTANCE"
    utc_match = acceptance_date_matches_filing_date_utc(acceptance_utc, filing_date)
    et_match = str(filing_date or "") == acceptance_et.date().isoformat()
    if utc_match and et_match:
        return "UTC_AND_ET_DATES_MATCH"
    if utc_match:
        return "UTC_MATCH_ET_PREVIOUS_DATE"
    if et_match:
        return "ET_MATCH_UTC_PREVIOUS_DATE"
    return "NEITHER_DATE_MATCHES_REVIEW"


def csv_rows(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def recent_records(payload: dict) -> dict[str, dict]:
    """Index SEC submissions.recent arrays by normalized accession."""
    recent = (payload.get("filings") or {}).get("recent") or {}
    accessions = recent.get("accessionNumber") or []
    result: dict[str, dict] = {}
    fields = (
        "form", "filingDate", "reportDate", "acceptanceDateTime",
        "primaryDocument", "primaryDocDescription", "items", "size",
    )
    for index, accession in enumerate(accessions):
        key = normalize_accession(accession)
        if not key:
            continue
        row = {"accession_number": accession}
        for field in fields:
            values = recent.get(field) or []
            row[field] = values[index] if index < len(values) else ""
        if key in result:
            raise ValueError(f"duplicate_accession_in_submissions_recent:{accession}")
        result[key] = row
    return result


def resolve_filer_match(
    accession: str,
    path_cik: str,
    prefix_cik: str,
    submissions_by_cik: dict[str, dict],
) -> dict:
    key = normalize_accession(accession)
    matches = []
    for cik, source in submissions_by_cik.items():
        record = source.get("records", {}).get(key)
        if record is not None:
            matches.append((cik, source, record))
    if len(matches) != 1:
        return {
            "verified_cik": None, "company_name": None, "record": None,
            "source_url": None, "source_sha256": None, "source_response_bytes": None,
            "match_count": len(matches),
            "identity_status": "NO_CIK_MATCH" if not matches else "MULTIPLE_CIK_MATCHES",
            "path_cik_match": False, "accession_prefix_match": False,
        }
    cik, source, record = matches[0]
    if cik == path_cik and cik == prefix_cik:
        status = "VERIFIED_PATH_AND_PREFIX_CIK"
    elif cik == path_cik:
        status = "VERIFIED_PATH_CIK_PREFIX_DIFFERS"
    elif cik == prefix_cik:
        status = "VERIFIED_ACCESSION_PREFIX_CIK_PATH_DIFFERS"
    else:
        status = "VERIFIED_OTHER_CIK_PATH_AND_PREFIX_DIFFER"
    return {
        "verified_cik": cik,
        "company_name": source.get("company_name"),
        "record": record,
        "source_url": source.get("source_url"),
        "source_sha256": source.get("sha256"),
        "source_response_bytes": source.get("response_bytes"),
        "match_count": 1,
        "identity_status": status,
        "path_cik_match": cik == path_cik,
        "accession_prefix_match": cik == prefix_cik,
    }


def compute_knowledge_interval(
    acceptance_utc: datetime | None,
    prior_poll_lower_utc: datetime | None,
    first_seen_upper_utc: datetime | None,
) -> dict:
    if acceptance_utc is None or first_seen_upper_utc is None:
        return {"status": "UNBOUNDED_MISSING_ACCEPTANCE_OR_FIRST_SEEN", "lower": None, "upper": iso_utc(first_seen_upper_utc), "width_seconds": None}
    lower = max(acceptance_utc, prior_poll_lower_utc) if prior_poll_lower_utc else acceptance_utc
    if lower > first_seen_upper_utc:
        return {"status": "INVALID_LOWER_AFTER_UPPER", "lower": iso_utc(lower), "upper": iso_utc(first_seen_upper_utc), "width_seconds": None}
    status = "BOUNDED_PRIOR_POLL_ACCEPTANCE_FIRST_SEEN" if prior_poll_lower_utc else "BOUNDED_ACCEPTANCE_INITIAL_FIRST_SEEN"
    return {
        "status": status,
        "lower": iso_utc(lower),
        "upper": iso_utc(first_seen_upper_utc),
        "width_seconds": int((first_seen_upper_utc - lower).total_seconds()),
    }


def verify_first_seen_provenance(event: dict, observations: list[dict]) -> dict:
    accession = normalize_accession(event.get("accession"))
    run_id = str(event.get("first_seen_poll_run_id") or "")
    feed_name = str(event.get("feed_name") or "")
    candidates = [
        row for row in observations
        if normalize_accession(row.get("accession")) == accession
        and str(row.get("poll_run_id") or "") == run_id
        and str(row.get("feed_name") or "") == feed_name
        and str(row.get("canonical_event_emitted") or "").lower() == "true"
    ]
    if len(candidates) != 1:
        return {"verified": False, "status": "NO_UNIQUE_CANONICAL_FIRST_SEEN_OBSERVATION", "matched_rows": len(candidates)}
    row = candidates[0]
    hash_match = str(row.get("page_raw_sha256") or "") == str(event.get("feed_page_raw_sha256") or "")
    received_match = str(row.get("page_received_at_utc") or "") == str(event.get("feed_page_received_at_utc") or "")
    first_seen_match = str(event.get("first_seen_at_utc") or "") == str(event.get("feed_page_received_at_utc") or "")
    return {
        "verified": bool(hash_match and received_match and first_seen_match),
        "status": "PASS" if hash_match and received_match and first_seen_match else "PAGE_HASH_OR_RECEIPT_MISMATCH",
        "matched_rows": 1,
        "page_hash_match": hash_match,
        "page_received_at_match": received_match,
        "first_seen_equals_page_receipt": first_seen_match,
    }


def fetch_submissions(cik: str, user_agent: str) -> dict:
    url = f"https://data.sec.gov/submissions/CIK{cik}.json"
    request = Request(url, headers={
        "User-Agent": user_agent,
        "Accept": "application/json, text/plain;q=0.9, */*;q=0.8",
    })
    last_error = None
    last_status = None
    for attempt in range(MAX_ATTEMPTS):
        try:
            with urlopen(request, timeout=45) as response:
                raw = response.read()
                last_status = getattr(response, "status", 200)
                if last_status != 200:
                    raise RuntimeError(f"SEC_SUBMISSIONS_HTTP_{last_status}")
            payload = json.loads(raw.decode("utf-8"))
            root_cik = normalize_cik(payload.get("cik"))
            if root_cik != cik:
                raise ValueError(f"SEC_SUBMISSIONS_ROOT_CIK_MISMATCH:{cik}:{root_cik}")
            return {
                "query_cik": cik,
                "root_cik": root_cik,
                "company_name": str(payload.get("name") or "").strip(),
                "source_url": url,
                "http_status": 200,
                "response_bytes": len(raw),
                "sha256": hashlib.sha256(raw).hexdigest(),
                "records": recent_records(payload),
                "error": None,
            }
        except HTTPError as exc:
            last_status = exc.code
            last_error = f"HTTP_{exc.code}"
            if exc.code not in {403, 408, 425, 429, 500, 502, 503, 504}:
                break
        except (URLError, TimeoutError, json.JSONDecodeError, ValueError, RuntimeError) as exc:
            last_error = f"{type(exc).__name__}:{exc}"
        if attempt + 1 < MAX_ATTEMPTS:
            time.sleep(min(2 ** attempt, 8))
    return {
        "query_cik": cik, "root_cik": None, "company_name": None,
        "source_url": url, "http_status": last_status,
        "response_bytes": 0, "sha256": None, "records": {},
        "error": last_error or "UNKNOWN_SEC_SUBMISSIONS_ERROR",
    }


def research_observation_gate(
    manager_verified: bool,
    acceptance_verified: bool,
    security_identity_verified: bool,
    reportability_verified: bool,
    amendment_semantics_verified: bool,
) -> bool:
    return all((
        manager_verified, acceptance_verified, security_identity_verified,
        reportability_verified, amendment_semantics_verified,
    ))


def percentile(values: list[int], fraction: float) -> int | None:
    if not values:
        return None
    ordered = sorted(values)
    index = max(0, min(len(ordered) - 1, math.ceil(fraction * len(ordered)) - 1))
    return int(ordered[index])


def lag_stats(values: list[int]) -> dict:
    if not values:
        return {"count": 0, "min_seconds": None, "median_seconds": None, "p90_seconds": None, "max_seconds": None}
    return {
        "count": len(values),
        "min_seconds": min(values),
        "median_seconds": int(statistics.median(values)),
        "p90_seconds": percentile(values, 0.90),
        "max_seconds": max(values),
    }

def format_lag_stats(stats: dict) -> str:
    def hours(value: int | None) -> str:
        return "n/a" if value is None else f"{value / 3600:.2f} h ({value:,} s)"
    return (
        f"n={stats['count']}, min {hours(stats['min_seconds'])}, "
        f"median {hours(stats['median_seconds'])}, p90 {hours(stats['p90_seconds'])}, "
        f"max {hours(stats['max_seconds'])}"
    )


def build_event_record(event: dict, observations: list[dict], submissions_by_cik: dict[str, dict]) -> dict:
    accession = str(event.get("accession") or "")
    accession_prefix_cik = normalize_cik(accession.split("-")[0] if accession else "")
    path_cik = extract_path_cik(event.get("filing_url") or "")
    feed_path_cik = normalize_cik(event.get("feed_path_cik_unverified"))
    if not path_cik:
        path_cik = feed_path_cik
    match = resolve_filer_match(accession, path_cik, accession_prefix_cik, submissions_by_cik)
    record = match.get("record") or {}
    acceptance_utc, acceptance_et = parse_acceptance(record.get("acceptanceDateTime"))
    first_seen_utc = parse_utc(event.get("first_seen_at_utc") or event.get("feed_page_received_at_utc"))
    prior_poll_lower = parse_utc(event.get("first_seen_interval_lower_bound_utc"))
    interval = compute_knowledge_interval(acceptance_utc, prior_poll_lower, first_seen_utc)
    provenance = verify_first_seen_provenance(event, observations)

    form_match = str(record.get("form") or "").upper() == str(event.get("form") or "").upper()
    filing_date_match = str(record.get("filingDate") or "") == str(event.get("filing_date") or "")
    acceptance_utc_date_match = acceptance_date_matches_filing_date_utc(
        acceptance_utc, str(event.get("filing_date") or "")
    )
    acceptance_et_date_match = bool(
        acceptance_et is not None and str(event.get("filing_date") or "") == acceptance_et.date().isoformat()
    )
    filing_date_relation = acceptance_filing_date_relation(
        acceptance_utc, acceptance_et, str(event.get("filing_date") or "")
    )
    manager_verified = bool(match.get("verified_cik") and match.get("company_name"))
    # SEC filingDate and acceptanceDateTime are separate official fields; their calendar dates need not match.
    acceptance_verified = bool(acceptance_utc is not None and form_match and filing_date_match)
    interval_bounded = interval["status"].startswith("BOUNDED_")
    metadata_eligible = bool(
        manager_verified and acceptance_verified and interval_bounded and provenance.get("verified")
    )
    form = str(event.get("form") or "").upper()
    amendment_status = (
        "NOT_ADJUDICATED" if form == "13F-HR/A"
        else "NOTICE_ONLY" if form == "13F-NT"
        else "NOT_APPLICABLE_ORIGINAL"
    )
    research_eligible = research_observation_gate(
        manager_verified, acceptance_verified, False, False, False
    )
    errors = []
    if match.get("match_count") != 1:
        errors.append(match.get("identity_status"))
    if not form_match:
        errors.append("FORM_MISMATCH")
    if not filing_date_match:
        errors.append("FILING_DATE_MISMATCH")
    if not acceptance_verified:
        errors.append("ACCEPTANCE_CLOCK_NOT_VERIFIED")
    if not provenance.get("verified"):
        errors.append(provenance.get("status"))
    if not interval_bounded:
        errors.append(interval.get("status"))

    acceptance_to_first_seen = (
        int((first_seen_utc - acceptance_utc).total_seconds())
        if first_seen_utc and acceptance_utc and first_seen_utc >= acceptance_utc
        else None
    )
    return {
        "accession": accession,
        "form": form,
        "feed_name": event.get("feed_name"),
        "filing_date": event.get("filing_date"),
        "report_period": record.get("reportDate") or None,
        "filing_url": event.get("filing_url"),
        "first_seen_poll_run_id": event.get("first_seen_poll_run_id"),
        "first_seen_at_utc": iso_utc(first_seen_utc),
        "first_seen_is_upper_bound_not_exact_receipt": True,
        "first_seen_page_sha256": event.get("feed_page_raw_sha256"),
        "first_seen_page_received_at_utc": event.get("feed_page_received_at_utc"),
        "first_seen_provenance": provenance,
        "original_poll_interval_status": event.get("first_seen_interval_status"),
        "original_poll_interval_lower_bound_utc": event.get("first_seen_interval_lower_bound_utc") or None,
        "knowledge_interval_status": interval["status"],
        "knowledge_interval_lower_bound_utc": interval["lower"],
        "knowledge_interval_upper_bound_utc": interval["upper"],
        "knowledge_interval_width_seconds": interval["width_seconds"],
        "acceptance_datetime_utc": iso_utc(acceptance_utc),
        "acceptance_datetime_et": acceptance_et.isoformat() if acceptance_et else None,
        "acceptance_to_first_seen_upper_bound_seconds": acceptance_to_first_seen,
        "acceptance_clock_source": "SEC data.sec.gov/submissions CIK*.json filings.recent.acceptanceDateTime",
        "submission_source_url": match.get("source_url"),
        "submission_json_sha256": match.get("source_sha256"),
        "submission_json_bytes": match.get("source_response_bytes"),
        "submission_record": {
            "accession_number": record.get("accession_number"),
            "form": record.get("form"),
            "filing_date": record.get("filingDate"),
            "report_date": record.get("reportDate"),
            "acceptance_datetime": record.get("acceptanceDateTime"),
            "primary_document": record.get("primaryDocument"),
        },
        "accession_prefix_cik": accession_prefix_cik,
        "feed_path_cik_unverified": feed_path_cik,
        "filing_url_path_cik": path_cik,
        "verified_filer_cik": match.get("verified_cik"),
        "verified_filer_name": match.get("company_name"),
        "path_cik_matches_verified_filer": match.get("path_cik_match"),
        "accession_prefix_matches_verified_filer": match.get("accession_prefix_match"),
        "path_vs_prefix_cik_mismatch": bool(path_cik and accession_prefix_cik and path_cik != accession_prefix_cik),
        "filer_identity_status": match.get("identity_status"),
        "manager_identity_verified": manager_verified,
        "form_matches_sec_submissions": form_match,
        "filing_date_matches_sec_submissions": filing_date_match,
        "acceptance_utc_date_matches_filing_date": acceptance_utc_date_match,
        "acceptance_et_date_matches_filing_date": acceptance_et_date_match,
        "acceptance_filing_date_relation": filing_date_relation,
        "timing_review_flags": ["FILING_DATE_DIFFERS_FROM_ACCEPTANCE_UTC_AND_ET_DATES"] if filing_date_relation == "NEITHER_DATE_MATCHES_REVIEW" else [],
        "acceptance_clock_verified": acceptance_verified,
        "security_identity_verified": False,
        "amendment_semantics_status": amendment_status,
        "historical_f80_membership_verified": False,
        "public_availability_certified": False,
        "event_metadata_interval_bounded": interval_bounded,
        "metadata_observation_eligible": metadata_eligible,
        "research_observation_eligible": research_eligible,
        "research_ineligibility_reason": (
            "Holdings/security identity, reportability, and amendment semantics are not adjudicated in Phase 763."
            if form in {"13F-HR", "13F-HR/A"}
            else "13F-NT is a notice, not a holdings report."
        ),
        "signal_eligible": False,
        "errors": errors,
    }


def build_report(result: dict) -> str:
    summary = result["summary"]
    mismatch_rows = [row for row in result["events"] if row["path_vs_prefix_cik_mismatch"]]
    lines = [
        "# Phase 763 — SEC 13F acceptance-clock and filer-identity census",
        "",
        f"**Audit date:** {result['audit_date']}  ",
        f"**Status:** **{result['status']}**  ",
        f"**Source events:** {summary['event_count']} unique accessions from the append-only Phase 614 ledger",
        "",
        "## Executive result",
        "",
        f"- {summary['event_count']} accession events: {summary['form_counts'].get('13F-HR', 0)} originals, {summary['form_counts'].get('13F-HR/A', 0)} amendments, and {summary['form_counts'].get('13F-NT', 0)} notices.",
        f"- {summary['candidate_cik_count']} unique CIK candidates queried from the SEC submissions API.",
        f"- {summary['manager_identity_verified_count']}/{summary['event_count']} filer identities verified against the SEC submissions record.",
        f"- {summary['acceptance_clock_verified_count']}/{summary['event_count']} acceptance timestamps verified against form and filing date.",
        f"- {summary['knowledge_interval_bounded_count']}/{summary['event_count']} events now have a conservative acceptance-to-first-seen or prior-poll/acceptance-to-first-seen interval.",
        f"- Acceptance timestamps verified: {summary['acceptance_clock_verified_count']}/{summary['event_count']}; filingDate/acceptance calendar relation: {summary['acceptance_filing_date_relation_counts']}; relation-review flags: {summary['acceptance_filing_date_relation_review_count']}.",
        f"- {summary['metadata_observation_eligible_count']}/{summary['event_count']} are metadata-observation eligible; **0 are research-observation or signal eligible**.",
        "",
        "SEC submissions filingDate and acceptanceDateTime are separate official fields; their calendar dates are not required to match. UTC and ET date relationships are reported separately, and the ET clock is retained for market-session mapping.",
        "Acceptance is a legal lower bound, not exact public receipt. The first Atom page receipt is a conservative knowledge upper bound, not exact first-public availability.",
        "",
        "## CIK path reconciliation",
        "",
        f"The feed ledger contains {summary['path_prefix_cik_mismatch_rows']} rows where the SEC archive path CIK differs from the first ten digits of the accession. {summary['path_prefix_mismatch_unique_verified_count']} of those were uniquely resolved by the SEC submissions index.",
        "",
        "| Accession | Atom path CIK | Accession prefix | SEC-verified filer CIK | Manager | Status |",
        "|---|---|---|---|---|---|",
    ]
    for row in mismatch_rows:
        lines.append(
            f"| {row['accession']} | {row['filing_url_path_cik']} | {row['accession_prefix_cik']} | "
            f"{row['verified_filer_cik'] or 'UNRESOLVED'} | {(row['verified_filer_name'] or 'UNRESOLVED').replace('|', '/')} | {row['filer_identity_status']} |"
        )
    lines += [
        "",
        "## First-seen interval construction",
        "",
        f"- {summary['original_poll_bounded_event_count']} events already had a previous-successful-poll lower bound; Phase 763 takes the later of that bound and verified SEC acceptance.",
        f"- {summary['initial_baseline_event_count']} initial-baseline events had no prior poll. Their interval lower bound is verified acceptance; the upper bound remains the first recorded Atom page receipt.",
        f"- Acceptance-to-first-seen upper-bound lag: {format_lag_stats(summary['acceptance_to_first_seen_lag_seconds'])}.",
        f"- Conservative knowledge-interval width: {format_lag_stats(summary['knowledge_interval_width_seconds'])}.",
        "",
        "## Why this is not yet a trading dataset",
        "",
        "- Manager CIK/name and EDGAR acceptance metadata are verified; no 13F information-table security identity or Official List reportability is adjudicated here.",
        "- The Form 13F-HR/A events remain amendment-semantic unresolved; they are not assumed to be restatements or new-holdings amendments.",
        "- The two 13F-NT events are notices, not holdings reports.",
        "- Historical F80 membership is not required by the research design and was not tested.",
        "- Exact first-public receipt remains uncertified; first_seen_at_utc is a conservative observation upper bound.",
        "- No holdings feature, security master, return, alpha, OOS, bootstrap/LOO, or production change was created.",
        "",
        "## Reproducibility",
        "",
        f"- Events CSV SHA-256: {result['source_files']['events_csv_sha256']}.",
        f"- Accession-observations CSV SHA-256: {result['source_files']['accession_observations_csv_sha256']}.",
        f"- SEC submissions CIK requests: {summary['candidate_cik_count']}; non-404 request errors: {summary['submission_request_non404_error_count']}; expected candidate CIK 404s: {summary['candidate_cik_404_count']}.",
        f"- First-seen page provenance checks passed: {summary['first_seen_provenance_verified_count']}/{summary['event_count']}.",
        "",
        "## Controls",
        "",
        "- Raw append-only Phase 614 ledger was not edited.",
        "- No feed updated timestamp was treated as verified public time.",
        "- No CIK was inferred solely from accession prefix or archive path; unique SEC submissions matches control identity.",
        "- No holdings/security identity or Official List eligibility was inferred.",
        "- Research-observation eligible: 0; signal eligible: 0.",
        "- No production/strategy/F80 change; data/vendor spend USD 0.",
        "",
        "## Next gate",
        "",
        "Parse the 61 13F-HR/13F-HR/A filings' cover pages and information tables; adjudicate amendment number/type and original/restatement/new-holdings relationships; check every raw CUSIP against the correct report-period Official List; and keep the acceptance-to-first-seen interval as a conservative knowledge clock. Only after those gates may any holdings observation enter research.",
        "",
    ]
    return "\n".join(lines)


def run_live() -> dict:
    user_agent = configure_sec_user_agent()
    events = csv_rows(EVENTS_PATH)
    observations = csv_rows(OBSERVATIONS_PATH)
    if not events:
        raise RuntimeError("phase614_events_ledger_empty")
    accessions = [normalize_accession(row.get("accession")) for row in events]
    if len(set(accessions)) != len(accessions):
        raise RuntimeError("duplicate_accession_in_phase614_events_ledger")

    path_ciks = {extract_path_cik(row.get("filing_url") or "") or normalize_cik(row.get("feed_path_cik_unverified")) for row in events}
    prefix_ciks = {normalize_cik(str(row.get("accession") or "").split("-")[0]) for row in events}
    candidate_ciks = sorted(cik for cik in path_ciks | prefix_ciks if cik)
    submissions_by_cik: dict[str, dict] = {}
    request_records = []
    for index, cik in enumerate(candidate_ciks):
        if index:
            time.sleep(REQUEST_DELAY_SECONDS)
        source = fetch_submissions(cik, user_agent)
        submissions_by_cik[cik] = source
        request_records.append({
            "query_cik": cik,
            "root_cik": source.get("root_cik"),
            "company_name": source.get("company_name"),
            "source_url": source.get("source_url"),
            "http_status": source.get("http_status"),
            "response_bytes": source.get("response_bytes"),
            "sha256": source.get("sha256"),
            "recent_accession_count": len(source.get("records", {})),
            "error": source.get("error"),
        })

    records = [build_event_record(row, observations, submissions_by_cik) for row in events]
    form_counts = dict(Counter(row["form"] for row in records))
    identity_counts = dict(Counter(row["filer_identity_status"] for row in records))
    clock_counts = dict(Counter("VERIFIED" if row["acceptance_clock_verified"] else "QUARANTINED" for row in records))
    interval_counts = dict(Counter(row["knowledge_interval_status"] for row in records))
    acceptance_lags = [row["acceptance_to_first_seen_upper_bound_seconds"] for row in records if row["acceptance_to_first_seen_upper_bound_seconds"] is not None]
    interval_widths = [row["knowledge_interval_width_seconds"] for row in records if row["knowledge_interval_width_seconds"] is not None]
    mismatch_rows = [row for row in records if row["path_vs_prefix_cik_mismatch"]]
    summary = {
        "event_count": len(records),
        "unique_accession_count": len(set(row["accession"] for row in records)),
        "form_counts": form_counts,
        "candidate_cik_count": len(candidate_ciks),
        "successful_submission_response_count": sum(1 for row in request_records if row["http_status"] == 200),
        "candidate_cik_404_count": sum(1 for row in request_records if row["http_status"] == 404),
        "submission_request_non404_error_count": sum(1 for row in request_records if row["http_status"] not in {200, 404}),
        "manager_identity_verified_count": sum(1 for row in records if row["manager_identity_verified"]),
        "acceptance_clock_verified_count": sum(1 for row in records if row["acceptance_clock_verified"]),
        "knowledge_interval_bounded_count": sum(1 for row in records if row["event_metadata_interval_bounded"]),
        "metadata_observation_eligible_count": sum(1 for row in records if row["metadata_observation_eligible"]),
        "research_observation_eligible_count": sum(1 for row in records if row["research_observation_eligible"]),
        "signal_eligible_count": sum(1 for row in records if row["signal_eligible"]),
        "public_availability_certified_count": sum(1 for row in records if row["public_availability_certified"]),
        "first_seen_provenance_verified_count": sum(1 for row in records if row["first_seen_provenance"]["verified"]),
        "original_poll_bounded_event_count": sum(1 for row in records if row["original_poll_interval_status"] == "BOUNDED_METADATA_ONLY"),
        "initial_baseline_event_count": sum(1 for row in records if row["original_poll_interval_status"] == "NO_PRIOR_SUCCESSFUL_POLL"),
        "path_prefix_cik_mismatch_rows": len(mismatch_rows),
        "path_prefix_mismatch_unique_verified_count": sum(1 for row in mismatch_rows if row["manager_identity_verified"]),
        "filer_identity_status_counts": identity_counts,
        "acceptance_clock_status_counts": clock_counts,
        "acceptance_filing_date_relation_counts": dict(Counter(row["acceptance_filing_date_relation"] for row in records)),
        "acceptance_filing_date_relation_review_count": sum(1 for row in records if row["timing_review_flags"]),
        "knowledge_interval_status_counts": interval_counts,
        "acceptance_to_first_seen_lag_seconds": lag_stats(acceptance_lags),
        "knowledge_interval_width_seconds": lag_stats(interval_widths),
    }
    status = "PASS_ALL_EVENTS_RECONCILED" if (
        summary["metadata_observation_eligible_count"] == summary["event_count"]
        and summary["submission_request_non404_error_count"] == 0
        and summary["first_seen_provenance_verified_count"] == summary["event_count"]
    ) else "PARTIAL_QUARANTINED"
    source_files = {
        "events_csv_sha256": hashlib.sha256(EVENTS_PATH.read_bytes()).hexdigest(),
        "accession_observations_csv_sha256": hashlib.sha256(OBSERVATIONS_PATH.read_bytes()).hexdigest(),
    }
    result = {
        "phase": 763,
        "audit_date": "2026-12-01",
        "status": status,
        "purpose": "Verify SEC 13F filer CIK/name and acceptance timestamps, then construct conservative acceptance-to-first-seen knowledge intervals without certifying exact public receipt.",
        "source_files": source_files,
        "summary": summary,
        "submission_cik_requests": request_records,
        "events": records,
        "controls": {
            "raw_phase614_ledger_modified": False,
            "feed_updated_timestamp_used_as_public_clock": False,
            "accession_prefix_used_as_filer_identity_without_sec_match": False,
            "archive_path_cik_used_as_filer_identity_without_sec_match": False,
            "exact_public_availability_certified": False,
            "security_identity_verified": False,
            "official_list_reportability_verified": False,
            "amendment_semantics_verified": False,
            "holdings_features_created": False,
            "research_observation_eligible_count": 0,
            "signal_eligible_count": 0,
            "returns_tested": False,
            "alpha_tested": False,
            "chronological_oos": False,
            "bootstrap_loo": False,
            "production_changed": False,
            "strategy_changed": False,
            "f80_required": False,
            "data_spend_usd": 0,
        },
        "limitations": [
            "SEC acceptanceDateTime is a lower bound, not exact first-public dissemination.",
            "The first Atom page receipt is a conservative observation upper bound, not exact receipt by every downstream user.",
            "The 13F information tables and report-period Official List eligibility were not adjudicated in Phase 763.",
            "Form 13F-HR/A amendment semantics were not adjudicated.",
            "Historical F80 membership was not required and was not tested.",
        ],
    }
    OUTPUT_PATH.write_text(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")
    REPORT_PATH.write_text(build_report(result), encoding="utf-8")
    print(json.dumps({"status": status, "summary": summary}, indent=2, sort_keys=True))
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true", help="query public SEC submissions JSON and persist a metadata-only audit")
    args = parser.parse_args()
    if not args.live:
        raise SystemExit("explicit_--live_required")
    run_live()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
