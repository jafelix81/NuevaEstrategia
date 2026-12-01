from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from research import phase401_form144a_full_parent_identity_census as sec_transport
from research import phase614_sec_13f_first_seen_capture as phase614

PHASE = 755
SOURCE_RUN_ID = "46531580233"
OBSERVATIONS_PATH = Path("research/data/sec_13f_first_seen/accession_observations.csv")
SEC_ARCHIVES = "https://www.sec.gov/Archives/edgar/data"
SEC_SUBMISSIONS = "https://data.sec.gov/submissions"
EXPECTED_CANONICAL_COUNT = 15


def local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1].lower()


def find_descendant(parent: ET.Element | None, name: str) -> ET.Element | None:
    if parent is None:
        return None
    wanted = name.lower()
    for element in parent.iter():
        if local_name(element.tag) == wanted:
            return element
    return None


def first_text(parent: ET.Element | None, name: str) -> str | None:
    element = find_descendant(parent, name)
    if element is None or element.text is None:
        return None
    value = " ".join(element.text.split())
    return value or None


def normalize_cik(value: Any) -> str | None:
    digits = re.sub(r"\D", "", str(value or ""))
    return digits.zfill(10) if digits else None


def normalize_form(value: Any) -> str:
    return re.sub(r"\s+", "", str(value or "").upper().replace("FORM ", ""))


def normalize_date(value: Any) -> str | None:
    raw = str(value or "").strip()
    if not raw:
        return None
    for fmt in ("%Y-%m-%d", "%m-%d-%Y", "%m/%d/%Y"):
        try:
            return datetime.strptime(raw, fmt).date().isoformat()
        except ValueError:
            pass
    return None


def parse_bool(value: Any) -> bool | None:
    raw = str(value or "").strip().lower()
    if raw in {"true", "1", "yes"}:
        return True
    if raw in {"false", "0", "no"}:
        return False
    return None


def archive_url(cik: str, accession: str, document: str = "primary_doc.xml") -> str:
    normalized = normalize_cik(cik)
    if not normalized:
        raise ValueError("Missing or invalid SEC archive CIK")
    if not re.fullmatch(r"\d{10}-\d{2}-\d{6}", accession):
        raise ValueError(f"Invalid accession format: {accession!r}")
    if not re.fullmatch(r"[A-Za-z0-9._-]+", document):
        raise ValueError("Unsafe SEC primary-document filename")
    return (
        f"{SEC_ARCHIVES}/{int(normalized)}/"
        f"{accession.replace('-', '')}/{document}"
    )


def parse_primary_document(raw: bytes, observation: dict[str, str]) -> dict[str, Any]:
    root = ET.fromstring(raw)
    header = find_descendant(root, "headerData")
    filer_info = find_descendant(header, "filerInfo")
    filer = find_descendant(filer_info, "filer")
    credentials = find_descendant(filer, "credentials")
    cover = find_descendant(root, "coverPage")
    manager = find_descendant(cover, "filingManager")

    submission_type = first_text(header, "submissionType")
    filer_cik = normalize_cik(first_text(credentials, "cik"))
    manager_name = first_text(manager, "name")
    report_period = normalize_date(
        first_text(filer_info, "periodOfReport")
        or first_text(cover, "reportCalendarOrQuarter")
    )
    report_type = first_text(cover, "reportType")
    file_number = first_text(cover, "form13FFileNumber")
    is_amendment_raw = first_text(cover, "isAmendment")
    amendment_no = first_text(cover, "amendmentNo")
    amendment_type = first_text(cover, "amendmentType")

    expected_form = normalize_form(observation.get("form"))
    actual_form = normalize_form(submission_type)
    path_cik = normalize_cik(observation.get("feed_path_cik_unverified"))
    accession_prefix = normalize_cik(observation.get("accession", "").split("-")[0])

    if not submission_type or not filer_cik or not manager_name or not report_period:
        identity_status = "INCOMPLETE_PRIMARY_METADATA"
    elif actual_form != expected_form:
        identity_status = "FORM_MISMATCH"
    elif filer_cik != path_cik:
        identity_status = "ARCHIVE_PATH_CIK_MISMATCH"
    else:
        identity_status = "PRIMARY_IDENTITY_VERIFIED"

    other_managers = find_descendant(cover, "otherManagersInfo")
    other_manager_count = (
        sum(
            1 for child in list(other_managers)
            if local_name(child.tag) in {"othermanager", "othermanager2"}
        )
        if other_managers is not None
        else 0
    )

    return {
        "accession": observation["accession"],
        "expected_form": observation["form"],
        "filing_date": observation["filing_date"],
        "feed_path_cik": path_cik,
        "accession_prefix": accession_prefix,
        "accession_prefix_matches_path_cik": bool(path_cik and accession_prefix == path_cik),
        "submission_type": submission_type,
        "primary_filer_cik": filer_cik,
        "archive_path_cik_matches_primary_filer": bool(path_cik and filer_cik == path_cik),
        "filing_manager_name": manager_name,
        "report_period": report_period,
        "report_type": report_type,
        "form13f_file_number": file_number,
        "is_amendment": parse_bool(is_amendment_raw),
        "amendment_no": amendment_no,
        "amendment_type": amendment_type,
        "other_managers_count": other_manager_count,
        "feed_updated_utc": observation.get("feed_updated_utc") or None,
        "first_observed_at_utc": observation.get("page_received_at_utc") or None,
        "primary_doc_sha256": hashlib.sha256(raw).hexdigest(),
        "identity_status": identity_status,
        "fetch_status": "OK",
    }


def load_canonical_observations(
    path: Path = OBSERVATIONS_PATH,
    source_run_id: str = SOURCE_RUN_ID,
) -> tuple[list[dict[str, str]], str]:
    raw = path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    rows: list[dict[str, str]] = []
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            if row.get("poll_run_id") != source_run_id:
                continue
            if str(row.get("canonical_event_emitted", "")).strip().lower() != "true":
                continue
            if str(row.get("poll_success", "")).strip().lower() != "true":
                raise ValueError(f"Canonical observation from failed poll: {row.get('accession')}")
            rows.append(row)

    accessions = [row.get("accession", "") for row in rows]
    if len(accessions) != len(set(accessions)):
        raise ValueError("Duplicate canonical accessions in frozen Phase 614 input")
    if len(rows) != EXPECTED_CANONICAL_COUNT:
        raise ValueError(
            f"Expected {EXPECTED_CANONICAL_COUNT} canonical observations for "
            f"{source_run_id}; found {len(rows)}"
        )
    form_counts: dict[str, int] = defaultdict(int)
    for row in rows:
        form_counts[normalize_form(row.get("form"))] += 1
    if dict(form_counts) != {"13F-HR": 13, "13F-HR/A": 2}:
        raise ValueError(f"Unexpected frozen form counts: {dict(form_counts)}")
    return rows, digest


def candidate_parent_rows(
    recent: dict[str, list[Any]],
    report_period: str,
    amendment_filing_date: str,
) -> list[dict[str, str]]:
    # The SEC submissions API's primaryDocument may be a relative subpath.
    # For Form 13F, use the stable primary_doc.xml archive document directly;
    # never interpolate an unvalidated remote path into a URL.
    keys = ("accessionNumber", "form", "filingDate", "reportDate")
    arrays = {key: recent.get(key, []) or [] for key in keys}
    count = min((len(values) for values in arrays.values()), default=0)
    candidates: list[dict[str, str]] = []
    for index in range(count):
        form = normalize_form(arrays["form"][index])
        filed = normalize_date(arrays["filingDate"][index])
        period = normalize_date(arrays["reportDate"][index])
        accession = str(arrays["accessionNumber"][index] or "").strip()
        if (
            form in {"13F-HR", "13F-HR/A"}
            and period == report_period
            and filed
            and filed < amendment_filing_date
            and accession
        ):
            candidates.append(
                {
                    "accession": accession,
                    "form": form,
                    "filing_date": filed,
                    "report_period": period,
                    "primary_document": "primary_doc.xml",
                }
            )
    return sorted(candidates, key=lambda item: (item["filing_date"], item["accession"]), reverse=True)

def evaluate_parent_candidates(
    amendment: dict[str, Any],
    candidates: list[dict[str, str]],
    candidate_results: list[dict[str, Any]],
) -> dict[str, Any]:
    original_matches: list[dict[str, Any]] = []
    prior_amendment_matches: list[dict[str, Any]] = []
    fetch_errors = [item for item in candidate_results if item.get("fetch_status") != "OK"]
    current_amendment_no = None
    try:
        current_amendment_no = int(str(amendment.get("amendment_no") or ""))
    except ValueError:
        pass

    for item in candidate_results:
        if item.get("fetch_status") != "OK":
            continue
        parent = item["parsed"]
        if parent.get("primary_filer_cik") != amendment.get("primary_filer_cik"):
            continue
        if parent.get("report_period") != amendment.get("report_period"):
            continue
        if parent.get("filing_manager_name") != amendment.get("filing_manager_name"):
            continue
        parent_file = parent.get("form13f_file_number")
        amendment_file = amendment.get("form13f_file_number")
        if parent_file and amendment_file and parent_file != amendment_file:
            continue

        match = {
            "accession": item["accession"],
            "filing_date": item["filing_date"],
            "form": normalize_form(item.get("form")),
            "amendment_no": parent.get("amendment_no"),
            "amendment_type": parent.get("amendment_type"),
            "form13f_file_number": parent_file,
            "file_number_match": bool(parent_file and amendment_file and parent_file == amendment_file),
        }
        if match["form"] == "13F-HR":
            original_matches.append(match)
        elif match["form"] == "13F-HR/A":
            try:
                prior_no = int(str(match.get("amendment_no") or ""))
            except ValueError:
                prior_no = None
            if current_amendment_no is not None and prior_no is not None and prior_no < current_amendment_no:
                prior_amendment_matches.append(match)

    if fetch_errors:
        original_status = "PARENT_CANDIDATE_FETCH_INCOMPLETE"
    elif len(original_matches) == 1 and original_matches[0]["file_number_match"]:
        original_status = "UNIQUE_ORIGINAL_PARENT"
    elif len(original_matches) == 1:
        original_status = "UNIQUE_ORIGINAL_PARENT_FILE_NUMBER_UNVERIFIED"
    elif len(original_matches) > 1:
        original_status = "AMBIGUOUS_MULTIPLE_ORIGINAL_PARENTS"
    elif candidates:
        original_status = "NO_PRIMARY_DOCUMENT_MATCH"
    else:
        original_status = "NO_PRIOR_ORIGINAL_CANDIDATE"

    previous_amendment = None
    if current_amendment_no is None:
        previous_amendment_status = "AMENDMENT_NUMBER_UNKNOWN"
    elif current_amendment_no <= 1:
        previous_amendment_status = "NO_PRIOR_AMENDMENT_EXPECTED"
    elif not prior_amendment_matches:
        previous_amendment_status = "PREVIOUS_AMENDMENT_NOT_FOUND"
    else:
        highest_prior_no = max(int(item["amendment_no"]) for item in prior_amendment_matches)
        nearest = [item for item in prior_amendment_matches if int(item["amendment_no"]) == highest_prior_no]
        if len(nearest) == 1:
            previous_amendment = nearest[0]
            previous_amendment_status = "UNIQUE_PREVIOUS_AMENDMENT"
        else:
            previous_amendment_status = "AMBIGUOUS_PREVIOUS_AMENDMENT"

    if fetch_errors:
        chain_status = "INCOMPLETE_RETRIEVAL"
    elif original_status in {"UNIQUE_ORIGINAL_PARENT", "UNIQUE_ORIGINAL_PARENT_FILE_NUMBER_UNVERIFIED"}:
        if current_amendment_no is not None and current_amendment_no <= 1:
            chain_status = "ORIGINAL_PARENT_RESOLVED"
        elif previous_amendment_status == "UNIQUE_PREVIOUS_AMENDMENT":
            chain_status = "AMENDMENT_CHAIN_RESOLVED"
        else:
            chain_status = "ORIGINAL_FOUND_PRIOR_AMENDMENT_CHAIN_UNRESOLVED"
    else:
        chain_status = "ORIGINAL_PARENT_UNRESOLVED"

    return {
        "amendment_accession": amendment["accession"],
        "report_period": amendment.get("report_period"),
        "amendment_no": amendment.get("amendment_no"),
        "amendment_type": amendment.get("amendment_type"),
        "is_amendment_flag": amendment.get("is_amendment"),
        "candidate_count": len(candidates),
        "candidate_accessions": [item["accession"] for item in candidates],
        "matching_original_parent_count": len(original_matches),
        "matching_original_parents": original_matches,
        "previous_amendment_candidate_count": len(prior_amendment_matches),
        "previous_amendment": previous_amendment,
        "previous_amendment_status": previous_amendment_status,
        "fetch_error_count": len(fetch_errors),
        "retrieval_complete": not fetch_errors,
        "original_parent_status": original_status,
        "chain_status": chain_status,
        "status": original_status,
    }

def audit_amendment_parent(
    amendment: dict[str, Any],
    fetch_bytes=sec_transport.fetch_bytes,
) -> dict[str, Any]:
    cik = normalize_cik(amendment.get("primary_filer_cik") or amendment.get("feed_path_cik"))
    if not cik:
        return {
            "amendment_accession": amendment["accession"],
            "retrieval_complete": False,
            "status": "MISSING_FILER_CIK",
        }
    url = f"{SEC_SUBMISSIONS}/CIK{cik}.json"
    try:
        payload = json.loads(fetch_bytes(url, sec=True, timeout=60, retries=4).decode("utf-8"))
    except Exception as error:
        return {
            "amendment_accession": amendment["accession"],
            "submissions_url": url,
            "retrieval_complete": False,
            "status": "SUBMISSIONS_FETCH_ERROR",
            "error": f"{type(error).__name__}: {str(error)[:240]}",
        }

    recent = payload.get("filings", {}).get("recent", {})
    candidates = candidate_parent_rows(
        recent,
        amendment.get("report_period") or "",
        amendment.get("filing_date") or "",
    )
    candidate_results: list[dict[str, Any]] = []
    for candidate in candidates:
        try:
            parent_url = archive_url(cik, candidate["accession"], "primary_doc.xml")
            raw = fetch_bytes(parent_url, sec=True, timeout=60, retries=4)
            observation = {
                "accession": candidate["accession"],
                "form": candidate["form"],
                "filing_date": candidate["filing_date"],
                "feed_path_cik_unverified": cik,
            }
            parsed = parse_primary_document(raw, observation)
            candidate_results.append({**candidate, "fetch_status": "OK", "parsed": parsed})
        except Exception as error:
            candidate_results.append(
                {
                    **candidate,
                    "fetch_status": "ERROR",
                    "error": f"{type(error).__name__}: {str(error)[:240]}",
                }
            )
    result = evaluate_parent_candidates(amendment, candidates, candidate_results)
    result["submissions_url"] = url
    result["candidate_fetch_errors"] = [
        {"accession": item["accession"], "error": item.get("error")}
        for item in candidate_results
        if item.get("fetch_status") != "OK"
    ]
    return result

def summarize_repeated_groups(filings: list[dict[str, Any]]) -> list[dict[str, Any]]:
    grouped: dict[tuple[str, str, str], list[dict[str, Any]]] = defaultdict(list)
    for item in filings:
        if item.get("fetch_status") != "OK" or normalize_form(item.get("expected_form")) != "13F-HR":
            continue
        key = (
            str(item.get("feed_path_cik") or ""),
            str(item.get("filing_date") or ""),
            normalize_form(item.get("expected_form")),
        )
        grouped[key].append(item)

    result: list[dict[str, Any]] = []
    for (path_cik, filing_date, form), items in sorted(grouped.items()):
        if len(items) < 2:
            continue
        names = sorted({str(item.get("filing_manager_name") or "") for item in items if item.get("filing_manager_name")})
        file_numbers = sorted({str(item.get("form13f_file_number") or "") for item in items if item.get("form13f_file_number")})
        periods = sorted({str(item.get("report_period") or "") for item in items if item.get("report_period")})
        report_types = sorted({str(item.get("report_type") or "") for item in items if item.get("report_type")})
        result.append(
            {
                "archive_path_cik": path_cik,
                "filing_date": filing_date,
                "form": form,
                "accession_count": len(items),
                "accessions": sorted(item["accession"] for item in items),
                "distinct_filing_manager_names": names,
                "distinct_file_numbers": file_numbers,
                "distinct_report_periods": periods,
                "distinct_report_types": report_types,
                "requires_manual_portfolio_identity_adjudication": True,
                "automatic_deduplication_permitted": False,
            }
        )
    return result


def _observation_error(row: dict[str, str], error: Exception) -> dict[str, Any]:
    return {
        "accession": row.get("accession"),
        "expected_form": row.get("form"),
        "filing_date": row.get("filing_date"),
        "feed_path_cik": normalize_cik(row.get("feed_path_cik_unverified")),
        "feed_updated_utc": row.get("feed_updated_utc") or None,
        "first_observed_at_utc": row.get("page_received_at_utc") or None,
        "fetch_status": "ERROR",
        "identity_status": "NOT_VERIFIED",
        "fetch_error": f"{type(error).__name__}: {str(error)[:240]}",
    }


def run_live_audit(
    source_run_id: str = SOURCE_RUN_ID,
    observations_path: Path = OBSERVATIONS_PATH,
    output_dir: Path = Path("research"),
    fetch_bytes=sec_transport.fetch_bytes,
) -> dict[str, Any]:
    observations, input_sha256 = load_canonical_observations(observations_path, source_run_id)
    phase614.configure_sec_user_agent()

    filings: list[dict[str, Any]] = []
    for row in observations:
        try:
            url = archive_url(row["feed_path_cik_unverified"], row["accession"], "primary_doc.xml")
            raw = fetch_bytes(url, sec=True, timeout=60, retries=4)
            parsed = parse_primary_document(raw, row)
            parsed["primary_doc_url"] = url
            parsed["feed_path_cik"] = normalize_cik(row.get("feed_path_cik_unverified"))
            filings.append(parsed)
        except Exception as error:
            filings.append(_observation_error(row, error))

    parent_links = [
        audit_amendment_parent(item, fetch_bytes=fetch_bytes)
        for item in filings
        if item.get("fetch_status") == "OK"
        and normalize_form(item.get("expected_form")) == "13F-HR/A"
    ]

    successful = [item for item in filings if item.get("fetch_status") == "OK"]
    primary_failures = [item for item in filings if item.get("fetch_status") != "OK"]
    parent_incomplete = [item for item in parent_links if not item.get("retrieval_complete", False)]
    forms_match = sum(
        normalize_form(item.get("submission_type")) == normalize_form(item.get("expected_form"))
        for item in successful
    )
    path_matches = sum(bool(item.get("archive_path_cik_matches_primary_filer")) for item in successful)
    prefix_matches = sum(bool(item.get("accession_prefix_matches_path_cik")) for item in successful)
    audit_date = max(
        (str(item.get("first_observed_at_utc") or "")[:10] for item in successful),
        default=datetime.now(timezone.utc).date().isoformat(),
    )

    summary: dict[str, Any] = {
        "phase": PHASE,
        "title": "SEC 13F primary-document identity and amendment-parent census",
        "as_of": audit_date,
        "source": {
            "phase614_run_id": source_run_id,
            "observations_path": str(observations_path),
            "observations_sha256": input_sha256,
            "canonical_observations": len(observations),
            "expected_forms": {"13F-HR": 13, "13F-HR/A": 2},
            "primary_document_filename": "primary_doc.xml",
            "submissions_endpoint_used_for_amendments": True,
        },
        "primary_document_audit": {
            "attempted": len(filings),
            "downloaded": len(successful),
            "failed": len(primary_failures),
            "submission_form_matches": forms_match,
            "archive_path_cik_matches_primary_filer": path_matches,
            "accession_prefix_matches_archive_path_cik": prefix_matches,
            "all_primary_identities_verified": (
                len(successful) == len(observations)
                and all(item.get("identity_status") == "PRIMARY_IDENTITY_VERIFIED" for item in successful)
            ),
        },
        "repeated_same_day_groups": summarize_repeated_groups(filings),
        "amendment_parent_audit": parent_links,
        "filings": filings,
        "audit_complete": not primary_failures and not parent_incomplete and len(parent_links) == 2,
        "limitations": [
            "Primary-document identity and amendment-parent audit only; no information-table holdings were downloaded.",
            "No security/CUSIP/issuer mapping, historical F80 membership, or point-in-time universe eligibility was tested.",
            "Atom updated timestamps and poll receipt intervals are not certified first-public-availability timestamps.",
            "Same-day parent candidates are excluded because filingDate alone cannot establish within-day ordering.",
            "No prices, returns, event study, incremental-alpha test, chronological OOS, bootstrap, LOO, or holdout test was run.",
        ],
        "guardrails": {
            "holdings_rows_downloaded": False,
            "security_identity_verified": False,
            "historical_f80_membership_verified": False,
            "public_availability_certified": False,
            "signal_eligible": False,
            "alpha_tested": False,
            "oos_tested": False,
            "bootstrap_loo_tested": False,
            "paid_data_spend_usd": 0,
            "production_changed": False,
            "f80_baseline_frozen": "F80_TOP20_PARTIAL50_BASELINE_C20",
        },
    }

    output_dir.mkdir(parents=True, exist_ok=True)
    json_path = output_dir / f"phase755_sec13f_primary_document_identity_census_{audit_date}.json"
    csv_path = output_dir / f"phase755_sec13f_primary_document_identity_census_{audit_date}.csv"
    md_path = output_dir / f"PHASE755_SEC13F_PRIMARY_DOCUMENT_IDENTITY_CENSUS_{audit_date}.md"

    columns = [
        "accession", "expected_form", "filing_date", "feed_path_cik", "accession_prefix",
        "primary_filer_cik", "filing_manager_name", "report_period", "report_type",
        "form13f_file_number", "is_amendment", "amendment_no", "amendment_type",
        "identity_status", "primary_doc_sha256", "primary_doc_url", "fetch_status", "fetch_error",
    ]
    with csv_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(filings)

    lines = [
        "# Phase 755 — SEC 13F primary-document identity and amendment-parent census",
        "",
        f"Audit date: {audit_date}",
        f"Source poll: https://github.com/jafelix81/NuevaEstrategia/actions/runs/{source_run_id}",
        "Scope: 15 frozen canonical metadata observations (13 13F-HR; 2 13F-HR/A).",
        "",
        "## Primary-document results",
        "",
        f"- Primary documents downloaded: {len(successful)}/{len(observations)}.",
        f"- Filing-form matches: {forms_match}/{len(successful)}.",
        f"- Archive-path CIKs matching primary-document filer CIK: {path_matches}/{len(successful)}.",
        f"- Accession prefixes matching archive-path CIK: {prefix_matches}/{len(successful)} (diagnostic only; not an identity rule).",
        f"- Primary-document fetch failures: {len(primary_failures)}.",
        "",
        "## Repeated same-day filing groups",
        "",
    ]
    if summary["repeated_same_day_groups"]:
        for group in summary["repeated_same_day_groups"]:
            lines.extend(
                [
                    f"- Archive-path CIK {group['archive_path_cik']}, {group['filing_date']}: "
                    f"{group['accession_count']} {group['form']} accessions.",
                    f"  - Filing manager names: {', '.join(group['distinct_filing_manager_names']) or 'unavailable'}.",
                    f"  - 13F file numbers: {', '.join(group['distinct_file_numbers']) or 'unavailable'}.",
                    f"  - Report periods: {', '.join(group['distinct_report_periods']) or 'unavailable'}.",
                    f"  - Report types: {', '.join(group['distinct_report_types']) or 'unavailable'}.",
                    "  - No automatic deduplication or independent-manager count is permitted.",
                ]
            )
    else:
        lines.append("- No repeated same-day 13F-HR archive-path group was present in the downloaded records.")
    lines.extend(["", "## Amendment-parent reconciliation", ""])
    for item in parent_links:
        matches = item.get("matching_original_parents", [])
        parent_text = ", ".join(f"{x['accession']} ({x['filing_date']})" for x in matches) or "none confirmed"
        previous = item.get("previous_amendment") or {}
        previous_text = (
            f"{previous.get('accession')} (amendment {previous.get('amendment_no')})"
            if previous else "none confirmed"
        )
        lines.append(
            f"- {item['amendment_accession']} — original parent: {item['original_parent_status']}; "
            f"candidate original(s): {parent_text}; prior amendment: "
            f"{item['previous_amendment_status']} ({previous_text}); chain: {item['chain_status']}."
        )
    lines.extend(
        [
            "",
            "## Disposition",
            "",
            "- Primary-document filer identity and candidate amendment parents only.",
            "- No holdings rows, security identities, historical F80 membership, or public-availability certification are admitted.",
            "- No signal, event study, return test, OOS, bootstrap, LOO, or holdout test is performed.",
            "- No paid data is acquired; production remains unchanged.",
            "- F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.",
            "",
            "## Reproduction",
            "",
            "~~~bash",
            "python -m unittest -v research.test_phase755_sec13f_primary_document_identity_census",
            f"python -m research.phase755_sec13f_primary_document_identity_census --source-run-id {source_run_id} --output-dir research",
            "~~~",
            "",
        ]
    )
    md_path.write_text("\n".join(lines), encoding="utf-8")

    summary["output_files"] = {
        "json": str(json_path),
        "csv": str(csv_path),
        "markdown": str(md_path),
    }
    json_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-run-id", default=SOURCE_RUN_ID)
    parser.add_argument("--observations", type=Path, default=OBSERVATIONS_PATH)
    parser.add_argument("--output-dir", type=Path, default=Path("research"))
    args = parser.parse_args()
    summary = run_live_audit(
        source_run_id=args.source_run_id,
        observations_path=args.observations,
        output_dir=args.output_dir,
    )
    print(json.dumps({
        "phase": summary["phase"],
        "audit_complete": summary["audit_complete"],
        "primary_document_audit": summary["primary_document_audit"],
        "repeated_group_count": len(summary["repeated_same_day_groups"]),
        "amendment_parent_statuses": [item.get("status") for item in summary["amendment_parent_audit"]],
        "output_files": summary["output_files"],
    }, indent=2))
    return 0 if summary["audit_complete"] else 2


if __name__ == "__main__":
    sys.exit(main())
