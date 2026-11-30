"""Aggregate-only audit of public SEC Submissions API history for SCUPDAT.

The audit tests whether EDGAR Series/Class maintenance transmissions appear in
public filer submission histories. It never assumes SCUPDAT is public, and it
does not download filing bodies, prices, or forward returns.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import time
import urllib.error
import urllib.request
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from research import phase616_sec_13dg_global_index_discovery as p616

API_ROOT = "https://data.sec.gov/submissions"
MAX_DOWNLOAD_BYTES = 50_000_000
MAX_HISTORY_FILES_PER_CIK = 100
REQUEST_PAUSE_SECONDS = 0.25
RELEVANT_FORMS = {
    "N-1A", "N-2", "N-3", "N-4", "N-6", "N-14", "S-6",
    "485APOS", "485BPOS", "485BXT", "497", "497K", "497J",
    "497AD", "497H2", "SCUPDAT",
}
PROSPECTUS_FORMS = {
    "N-1A", "N-2", "N-3", "N-4", "N-6", "N-14", "S-6",
    "485APOS", "485BPOS", "485BXT", "497", "497K", "497J",
    "497AD", "497H2",
}
TARGETS = {
    "0001100663": {
        "class_ids": ["C000012084", "C000119715"],
        "roles": ["IGW/SOXX ticker-version observation", "IEFA persistent Series-ID mismatch"],
    },
    "0001579982": {
        "class_ids": ["C000133119", "C000133120", "C000133121", "C000133122"],
        "roles": ["ARKG/ARKQ/ARKK/ARKW blank-to-ticker observations"],
    },
    "0001064641": {
        "class_ids": ["C000161049"],
        "roles": ["XLRE blank-to-ticker observation"],
    },
    "0001174610": {
        "class_ids": ["C000231184"],
        "roles": ["BITO null-to-ticker observation"],
    },
}


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def normalize_form(value: Any) -> str:
    return str(value or "").strip().upper()


def rows_from_columnar(payload: dict[str, Any]) -> list[dict[str, Any]]:
    """Convert SEC's columnar recent/history object to rows with strict lengths."""
    if not isinstance(payload, dict):
        raise ValueError("SEC filing history is not an object")
    columns = {key: value for key, value in payload.items() if isinstance(value, list)}
    required = ("form", "filingDate", "accessionNumber")
    missing = [key for key in required if key not in columns]
    if missing:
        raise ValueError(f"SEC filing history missing required columns: {missing}")
    lengths = {len(value) for value in columns.values()}
    if len(lengths) > 1:
        raise ValueError(f"SEC columnar arrays have inconsistent lengths: {sorted(lengths)}")
    count = next(iter(lengths), 0)
    return [{key: values[index] for key, values in columns.items()} for index in range(count)]


def parse_submissions_payload(payload: dict[str, Any]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    filings = payload.get("filings")
    if not isinstance(filings, dict):
        raise ValueError("SEC submissions JSON has no filings object")
    if isinstance(filings.get("recent"), dict):
        rows = rows_from_columnar(filings["recent"])
    else:
        # Historical submission JSON files expose the columnar arrays directly
        # under the filings object rather than nesting them under "recent".
        rows = rows_from_columnar(filings)
    files = filings.get("files", [])
    if not isinstance(files, list):
        raise ValueError("SEC filings.files is not a list")
    return rows, [item for item in files if isinstance(item, dict)]



def validate_history_file(
    payload: dict[str, Any], expected_cik: str, rows: list[dict[str, Any]], expected_count: Any
) -> None:
    reported_cik = str(payload.get("cik") or "").strip()
    if reported_cik and reported_cik.zfill(10) != expected_cik:
        raise ValueError(f"historical submissions CIK mismatch: expected {expected_cik}, got {reported_cik}")
    if expected_count not in (None, ""):
        try:
            count = int(expected_count)
        except (TypeError, ValueError) as exc:
            raise ValueError("historical file filingCount metadata is not an integer") from exc
        if count != len(rows):
            raise ValueError(f"historical file filingCount mismatch: listed {count}, parsed {len(rows)}")


def deduplicate_rows(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    by_accession: dict[str, dict[str, Any]] = {}
    for row in rows:
        accession = str(row.get("accessionNumber") or "").strip()
        if not accession:
            # Preserve a deterministic fallback key, but it cannot be used to
            # infer identity beyond the public form/date fields.
            accession = "|".join((
                str(row.get("form") or ""),
                str(row.get("filingDate") or ""),
                str(row.get("primaryDocument") or ""),
            ))
        current = by_accession.get(accession)
        if current is None:
            by_accession[accession] = dict(row)
        else:
            for key, value in row.items():
                if current.get(key) in (None, "") and value not in (None, ""):
                    current[key] = value
    return list(by_accession.values())


def summarize_cik(
    cik: str,
    rows: list[dict[str, Any]],
    history_file_count: int,
    history_files_fetched: int,
    history_errors: list[dict[str, str]],
    history_truncated: bool,
    source_files: list[dict[str, Any]],
) -> dict[str, Any]:
    unique_rows = deduplicate_rows(rows)
    form_counts = Counter(normalize_form(row.get("form")) for row in unique_rows)
    dates = sorted(
        str(row.get("filingDate"))[:10]
        for row in unique_rows
        if row.get("filingDate")
    )
    relevant = [
        row for row in unique_rows
        if normalize_form(row.get("form")) in RELEVANT_FORMS
    ]
    relevant_dates = sorted(
        str(row.get("filingDate"))[:10]
        for row in relevant
        if row.get("filingDate")
    )
    scupdat = [
        row for row in unique_rows
        if normalize_form(row.get("form")) == "SCUPDAT"
    ]
    prospectus_counts = {
        form: int(form_counts.get(form, 0))
        for form in sorted(PROSPECTUS_FORMS)
        if form_counts.get(form, 0)
    }
    scupdat_records = [
        {
            "accession_number": str(row.get("accessionNumber") or ""),
            "filing_date": str(row.get("filingDate") or ""),
            "acceptance_datetime": str(row.get("acceptanceDateTime") or ""),
            "primary_document_present": bool(row.get("primaryDocument")),
        }
        for row in sorted(
            scupdat,
            key=lambda item: (
                str(item.get("filingDate") or ""),
                str(item.get("accessionNumber") or ""),
            ),
        )
    ]
    history_complete = not history_errors and not history_truncated
    if scupdat:
        visibility = "PRESENT_IN_PUBLIC_SUBMISSIONS_API"
    elif history_complete:
        visibility = "NOT_FOUND_IN_COMPLETE_AVAILABLE_PUBLIC_SUBMISSIONS_HISTORY"
    else:
        visibility = "INCONCLUSIVE_HISTORY_INCOMPLETE"
    return {
        "cik": cik,
        "target_class_ids": TARGETS[cik]["class_ids"],
        "target_roles": TARGETS[cik]["roles"],
        "submission_count": len(unique_rows),
        "first_filing_date": dates[0] if dates else None,
        "last_filing_date": dates[-1] if dates else None,
        "relevant_form_count": len(relevant),
        "first_relevant_form_date": relevant_dates[0] if relevant_dates else None,
        "last_relevant_form_date": relevant_dates[-1] if relevant_dates else None,
        "prospectus_and_registration_form_counts": prospectus_counts,
        "scupdat_count": len(scupdat),
        "scupdat_with_acceptance_datetime_count": sum(
            bool(row.get("acceptanceDateTime")) for row in scupdat
        ),
        "scupdat_records": scupdat_records,
        "history_file_count_listed": history_file_count,
        "history_file_count_fetched": history_files_fetched,
        "history_complete_under_api_file_list": history_complete,
        "history_truncated_at_limit": history_truncated,
        "history_errors": history_errors,
        "scupdat_public_visibility_result": visibility,
        "source_files": source_files,
    }


def download_json(url: str, user_agent: str, retries: int = 4) -> tuple[dict[str, Any], dict[str, Any]]:
    if not user_agent or "@" not in user_agent:
        raise ValueError("SEC_USER_AGENT must contain an identified contact email")
    last_error: Exception | None = None
    for attempt in range(retries):
        request = urllib.request.Request(
            url,
            headers={
                "User-Agent": user_agent,
                "Accept": "application/json,*/*",
                "Accept-Encoding": "identity",
            },
        )
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                data = response.read(MAX_DOWNLOAD_BYTES + 1)
                if response.status != 200:
                    raise RuntimeError(f"SEC returned HTTP {response.status}")
                if not data or len(data) > MAX_DOWNLOAD_BYTES:
                    raise RuntimeError("SEC JSON is empty or exceeds the 50 MB safety limit")
                parsed = json.loads(data.decode("utf-8"))
                if not isinstance(parsed, dict):
                    raise ValueError("SEC JSON root is not an object")
                metadata = {
                    "url": url,
                    "retrieved_at_utc": utc_now(),
                    "bytes": len(data),
                    "sha256": hashlib.sha256(data).hexdigest(),
                    "content_type": response.headers.get("Content-Type", ""),
                    "last_modified": response.headers.get("Last-Modified", ""),
                    "etag": response.headers.get("ETag", ""),
                }
                return parsed, metadata
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, RuntimeError, ValueError, json.JSONDecodeError) as exc:
            last_error = exc
            if attempt + 1 < retries:
                time.sleep(min(2 ** attempt, 8))
    raise RuntimeError(f"SEC JSON request failed after {retries} attempts: {last_error}")


def run_live(output: Path) -> dict[str, Any]:
    user_agent = p616.configure_user_agent()
    cik_results: list[dict[str, Any]] = []
    request_count = 0
    for cik in sorted(TARGETS):
        main_url = f"{API_ROOT}/CIK{cik}.json"
        payload, metadata = download_json(main_url, user_agent)
        request_count += 1
        reported_cik = str(payload.get("cik") or "").zfill(10)
        if reported_cik != cik:
            raise ValueError(f"SEC CIK mismatch: requested {cik}, response {reported_cik}")
        rows, history_files = parse_submissions_payload(payload)
        source_files = [{"kind": "current", **metadata}]
        history_errors: list[dict[str, str]] = []
        listed_count = len(history_files)
        history_truncated = listed_count > MAX_HISTORY_FILES_PER_CIK
        files_to_fetch = history_files[:MAX_HISTORY_FILES_PER_CIK]
        fetched_count = 0
        for file_item in files_to_fetch:
            name = str(file_item.get("name") or "").strip()
            if not name or "/" in name or ".." in name:
                history_errors.append({"file": name or "<missing>", "error": "INVALID_HISTORY_FILENAME"})
                continue
            url = f"{API_ROOT}/{name}"
            time.sleep(REQUEST_PAUSE_SECONDS)
            request_count += 1
            try:
                historical_payload, historical_metadata = download_json(url, user_agent)
                historical_rows, _ = parse_submissions_payload(historical_payload)
                validate_history_file(historical_payload, cik, historical_rows, file_item.get("filingCount"))
                rows.extend(historical_rows)
                source_files.append({
                    "kind": "historical",
                    "name": name,
                    "filing_from": str(file_item.get("filingFrom") or ""),
                    "filing_to": str(file_item.get("filingTo") or ""),
                    "filing_count_listed": file_item.get("filingCount"),
                    "parsed_row_count": len(historical_rows),
                    **historical_metadata,
                })
                fetched_count += 1
            except Exception as exc:
                detail = str(exc)[:240]
                history_errors.append({
                    "file": name,
                    "error": type(exc).__name__,
                    "detail": detail,
                })
                print(
                    "PHASE737_HISTORY_ERROR "
                    f"cik={cik} file={name} error={type(exc).__name__} detail={detail}"
                )
        summary = summarize_cik(
            cik,
            rows,
            listed_count,
            fetched_count,
            history_errors,
            history_truncated,
            source_files,
        )
        cik_results.append(summary)
        print(
            "PHASE737_CIK "
            f"cik={cik} submissions={summary['submission_count']} "
            f"history_files={fetched_count}/{listed_count} "
            f"scupdat={summary['scupdat_count']} "
            f"visibility={summary['scupdat_public_visibility_result']}"
        )
        time.sleep(REQUEST_PAUSE_SECONDS)

    all_history_complete = all(item["history_complete_under_api_file_list"] for item in cik_results)
    total_scupdat = sum(item["scupdat_count"] for item in cik_results)
    if total_scupdat:
        overall_visibility = "SCUPDAT_FOUND_IN_PUBLIC_SUBMISSIONS_HISTORY"
    elif all_history_complete:
        overall_visibility = "NO_SCUPDAT_FOUND_IN_COMPLETE_AVAILABLE_HISTORY_FOR_TARGET_CIKS"
    else:
        overall_visibility = "INCONCLUSIVE_INCOMPLETE_HISTORY"
    manifest = {
        "phase": 737,
        "title": "SEC SCUPDAT public submissions history feasibility audit",
        "audit_date_utc": utc_now(),
        "source": "SEC EDGAR public Submissions API",
        "api_root": API_ROOT,
        "api_documentation": "https://www.sec.gov/search-filings/edgar-application-programming-interfaces",
        "sec_series_class_update_guide": "https://www.sec.gov/submit-filings/filer-support-resources/how-do-i-guides/obtain-update-investment-company-series-class-ids",
        "target_cik_count": len(TARGETS),
        "request_count": request_count,
        "max_history_files_per_cik": MAX_HISTORY_FILES_PER_CIK,
        "ciks": cik_results,
        "total_scupdat_count": total_scupdat,
        "all_target_histories_complete_under_api_file_list": all_history_complete,
        "overall_scupdat_public_visibility_result": overall_visibility,
        "interpretation": (
            "A SCUPDAT record in the public submissions API is positive evidence of public discoverability. "
            "No SCUPDAT in a complete API history is a bounded no-go for this public endpoint and these CIKs, "
            "not proof that no filer-side EDGAR maintenance occurred."
        ),
        "guardrails": {
            "raw_submission_rows_persisted": False,
            "filer_names_or_addresses_persisted": False,
            "filing_bodies_downloaded": False,
            "ticker_effective_dates_inferred": False,
            "first_public_availability_certified": False,
            "prices_or_forward_returns_accessed": False,
            "event_study_or_alpha_tested": False,
            "chronological_oos_tested": False,
            "bootstrap_loo_tested": False,
            "holdout_used": False,
            "signal_promoted": False,
            "production_changed": False,
            "f80_baseline_frozen": True,
            "data_spend_usd": 0,
        },
        "next_gate": (
            "If SCUPDAT is found, inspect only the corresponding public accession metadata/document and "
            "preserve acceptance separately from first-seen. If absent from complete API histories, "
            "record no-go for SCUPDAT as a public source and test public registration/prospectus filings "
            "only for explicit class/ticker change evidence."
        ),
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": "PASS" if all_history_complete else "INCOMPLETE_HISTORY",
        "target_ciks": len(TARGETS),
        "request_count": request_count,
        "total_scupdat_count": total_scupdat,
        "overall_scupdat_public_visibility_result": overall_visibility,
        "manifest": str(output),
    }, indent=2))
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--output", type=Path, default=Path("phase737_output/manifest.json"))
    args = parser.parse_args()
    if not args.live:
        raise SystemExit("Use --live only from the explicitly dispatched SEC public-history workflow")
    run_live(args.output)


if __name__ == "__main__":
    main()
