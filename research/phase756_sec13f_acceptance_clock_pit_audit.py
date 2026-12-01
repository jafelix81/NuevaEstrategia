from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import re
import sys
import time
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from statistics import median
from typing import Any
from zoneinfo import ZoneInfo

import exchange_calendars as xcals
import pandas as pd

from research import phase401_form144a_full_parent_identity_census as sec_transport
from research import phase614_sec_13f_first_seen_capture as phase614

PHASE = 756
PHASE755_JSON = Path("research/phase755_sec13f_primary_document_identity_census_2026-11-30.json")
SEC_ARCHIVES = "https://www.sec.gov/Archives/edgar/data"
ET = ZoneInfo("America/New_York")
UTC = timezone.utc


def norm(value: Any) -> str:
    return str(value or "").strip()


def normalize_form(value: Any) -> str:
    return re.sub(r"\s+", "", norm(value).upper().replace("FORM ", ""))


def normalize_date(value: Any) -> str | None:
    raw = norm(value)
    if not raw:
        return None
    for fmt in ("%Y-%m-%d", "%Y%m%d", "%m-%d-%Y", "%m/%d/%Y", "%d-%b-%Y"):
        try:
            return datetime.strptime(raw, fmt).date().isoformat()
        except ValueError:
            pass
    return None


def parse_utc(value: str | datetime | None) -> datetime | None:
    if value is None:
        return None
    if isinstance(value, datetime):
        parsed = value
    else:
        raw = norm(value).replace("Z", "+00:00")
        parsed = datetime.fromisoformat(raw)
    if parsed.tzinfo is None:
        raise ValueError("Timestamp must include a timezone")
    return parsed.astimezone(UTC)


def _field(text: str, label: str) -> str | None:
    # ACCEPTANCE-DATETIME is an SGML tag in the complete-submission text;
    # neighboring header fields are normally colon-delimited.
    tag_label = label.replace(" ", "-")
    tag = re.search(rf"(?im)^\s*<{re.escape(tag_label)}>\s*([^<\r\n]+)", text)
    if tag:
        return norm(tag.group(1))
    match = re.search(rf"(?im)^\s*{re.escape(label)}\s*:\s*([^\r\n]+)", text)
    return norm(match.group(1)) if match else None


def parse_acceptance_header(
    text: str,
    expected_accession: str,
    expected_form: str,
    expected_filing_date: str,
) -> dict[str, Any]:
    accession = _field(text, "ACCESSION NUMBER")
    form_type = _field(text, "CONFORMED SUBMISSION TYPE")
    filed_as_of = _field(text, "FILED AS OF DATE")
    acceptance = _field(text, "ACCEPTANCE-DATETIME")

    digits = lambda value: re.sub(r"[^0-9]", "", norm(value))
    accession_match = bool(accession and digits(accession) == digits(expected_accession))
    form_match = bool(form_type and normalize_form(form_type) == normalize_form(expected_form))
    filed_date = normalize_date(filed_as_of)
    filed_date_match = bool(filed_date and filed_date == expected_filing_date)

    acceptance_et = None
    acceptance_utc = None
    clock_bucket = None
    if acceptance and re.fullmatch(r"\d{14}", acceptance):
        try:
            dt = datetime.strptime(acceptance, "%Y%m%d%H%M%S").replace(tzinfo=ET)
            acceptance_et = dt.isoformat()
            acceptance_utc = dt.astimezone(UTC).isoformat().replace("+00:00", "Z")
            clock = dt.timetz()
            if clock.hour < 9 or (clock.hour == 9 and clock.minute < 30):
                clock_bucket = "PREMARKET_CLOCK"
            elif clock.hour < 16:
                clock_bucket = "REGULAR_HOURS_CLOCK"
            else:
                clock_bucket = "AFTER_HOURS_CLOCK"
        except ValueError:
            acceptance_et = None

    acceptance_date_match = bool(
        acceptance
        and expected_filing_date
        and acceptance[:8] == expected_filing_date.replace("-", "")
    )
    if not accession_match or not form_match or not filed_date_match:
        status = "HEADER_MISMATCH_OR_INVALID"
    elif not acceptance or not re.fullmatch(r"\d{14}", acceptance) or not acceptance_et:
        status = "MISSING_OR_INVALID_ACCEPTANCE_DATETIME"
    elif not acceptance_date_match:
        status = "HEADER_MISMATCH_OR_INVALID"
    else:
        status = "PASS"

    return {
        "header_accession": accession,
        "header_form_type": form_type,
        "header_filed_as_of_date": filed_as_of,
        "accession_match": accession_match,
        "form_type_match": form_match,
        "filed_date_match": filed_date_match,
        "acceptance_date_match": acceptance_date_match,
        "acceptance_datetime_raw": acceptance,
        "acceptance_datetime_et": acceptance_et,
        "acceptance_datetime_utc": acceptance_utc,
        "acceptance_clock_bucket": clock_bucket,
        "header_status": status,
    }


def next_xnys_session_open_after(
    timestamp_utc: datetime | str,
    calendar: Any | None = None,
) -> datetime:
    instant = parse_utc(timestamp_utc)
    if instant is None:
        raise ValueError("Missing availability upper-bound timestamp")
    cal = calendar or xcals.get_calendar("XNYS")
    start = pd.Timestamp(instant.date() - timedelta(days=1))
    end = pd.Timestamp(instant.date() + timedelta(days=14))
    for session in cal.sessions_in_range(start, end):
        session_open = cal.session_open(session).to_pydatetime()
        if session_open.tzinfo is None:
            session_open = session_open.replace(tzinfo=UTC)
        session_open = session_open.astimezone(UTC)
        # Strictly later avoids using an opening bar at the exact acceptance time.
        if session_open > instant:
            return session_open
    raise ValueError(f"No XNYS session open found after {instant.isoformat()}")


def build_targets(phase755: dict[str, Any]) -> list[dict[str, Any]]:
    filings = phase755.get("filings", [])
    if len(filings) != 15 or any(item.get("fetch_status") != "OK" for item in filings):
        raise ValueError("Phase 755 primary-document census is incomplete")
    by_accession = {item["accession"]: item for item in filings}
    if len(by_accession) != len(filings):
        raise ValueError("Duplicate Phase 755 accessions")

    targets: list[dict[str, Any]] = []
    for item in filings:
        targets.append({
            "source_role": "feed_observation",
            "accession": item["accession"],
            "cik": item["primary_filer_cik"],
            "form": item["expected_form"],
            "filing_date": item["filing_date"],
            "report_period": item["report_period"],
            "filing_manager_name": item["filing_manager_name"],
            "form13f_file_number": item.get("form13f_file_number"),
            "feed_updated_utc": item.get("feed_updated_utc"),
            "first_observed_at_utc": item.get("first_observed_at_utc"),
        })

    for link in phase755.get("amendment_parent_audit", []):
        amendment = by_accession.get(link.get("amendment_accession"))
        if amendment is None:
            raise ValueError(f"Amendment missing from Phase 755 filing census: {link.get('amendment_accession')}")
        for parent in link.get("matching_original_parents", []):
            targets.append({
                "source_role": "original_parent",
                "accession": parent["accession"],
                "cik": amendment["primary_filer_cik"],
                "form": parent["form"],
                "filing_date": parent["filing_date"],
                "report_period": link["report_period"],
                "filing_manager_name": amendment["filing_manager_name"],
                "form13f_file_number": parent.get("form13f_file_number"),
                "feed_updated_utc": None,
                "first_observed_at_utc": None,
            })
        previous = link.get("previous_amendment")
        if previous:
            targets.append({
                "source_role": "prior_amendment",
                "accession": previous["accession"],
                "cik": amendment["primary_filer_cik"],
                "form": previous["form"],
                "filing_date": previous["filing_date"],
                "report_period": link["report_period"],
                "filing_manager_name": amendment["filing_manager_name"],
                "form13f_file_number": previous.get("form13f_file_number"),
                "feed_updated_utc": None,
                "first_observed_at_utc": None,
            })

    accessions = [item["accession"] for item in targets]
    if len(accessions) != len(set(accessions)):
        raise ValueError("Duplicate accession across feed observations and amendment-chain documents")
    return targets


def submission_text_url(cik: str, accession: str) -> str:
    normalized_cik = re.sub(r"\D", "", str(cik or "")).lstrip("0")
    if not normalized_cik:
        raise ValueError("Missing filer CIK")
    if not re.fullmatch(r"\d{10}-\d{2}-\d{6}", accession):
        raise ValueError(f"Invalid accession: {accession}")
    return (
        f"{SEC_ARCHIVES}/{normalized_cik}/"
        f"{accession.replace('-', '')}/{accession}.txt"
    )


def fetch_acceptance_record(
    target: dict[str, Any],
    fetch_bytes=sec_transport.fetch_bytes,
) -> dict[str, Any]:
    url = submission_text_url(target["cik"], target["accession"])
    raw = fetch_bytes(url, sec=True, timeout=60, retries=4)
    text = raw.decode("utf-8", "replace")
    parsed = parse_acceptance_header(
        text,
        target["accession"],
        target["form"],
        target["filing_date"],
    )
    return {
        **target,
        "url": url,
        "response_bytes": len(raw),
        "response_sha256": hashlib.sha256(raw).hexdigest(),
        "fetch_status": "OK",
        **parsed,
    }


def _error_record(target: dict[str, Any], error: Exception) -> dict[str, Any]:
    return {
        **target,
        "fetch_status": "ERROR",
        "header_status": "NOT_VERIFIED",
        "fetch_error": f"{type(error).__name__}: {str(error)[:240]}",
    }


def _percentile(values: list[float], p: float) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    index = max(0, min(len(ordered) - 1, math.ceil(p * len(ordered)) - 1))
    return ordered[index]


def distribution(values: list[float]) -> dict[str, float | int | None]:
    if not values:
        return {"count": 0, "min": None, "median": None, "p90": None, "max": None}
    return {
        "count": len(values),
        "min": min(values),
        "median": median(values),
        "p90": _percentile(values, 0.90),
        "max": max(values),
    }


def apply_availability_clock(
    records: list[dict[str, Any]],
    calendar: Any | None = None,
) -> None:
    for item in records:
        item["first_seen_after_acceptance"] = None
        item["collector_latency_seconds"] = None
        item["availability_upper_bound_utc"] = None
        item["next_xnys_session_open_after_upper_bound_utc"] = None
        item["next_xnys_session_open_after_upper_bound_et"] = None
        item["observation_order_status"] = "NO_COLLECTOR_OBSERVATION"

        if item.get("header_status") != "PASS":
            continue
        acceptance = parse_utc(item.get("acceptance_datetime_utc"))
        if acceptance is None:
            continue
        first_seen = parse_utc(item.get("first_observed_at_utc"))
        if first_seen is not None:
            latency = (first_seen - acceptance).total_seconds()
            item["collector_latency_seconds"] = latency
            item["first_seen_after_acceptance"] = latency >= 0
            item["observation_order_status"] = (
                "FIRST_SEEN_AT_OR_AFTER_ACCEPTANCE"
                if latency >= 0
                else "FIRST_SEEN_PRECEDES_ACCEPTANCE"
            )
            if latency < 0:
                continue
            upper = max(acceptance, first_seen)
        else:
            upper = acceptance
            item["observation_order_status"] = "ACCEPTANCE_ONLY_NO_FEED_OBSERVATION"

        item["availability_upper_bound_utc"] = upper.isoformat().replace("+00:00", "Z")
        session_open = next_xnys_session_open_after(upper, calendar=calendar)
        item["next_xnys_session_open_after_upper_bound_utc"] = (
            session_open.isoformat().replace("+00:00", "Z")
        )
        item["next_xnys_session_open_after_upper_bound_et"] = (
            session_open.astimezone(ET).isoformat()
        )
        try:
            report_period = date.fromisoformat(item["report_period"])
            filing_date = date.fromisoformat(item["filing_date"])
            item["report_period_to_filing_lag_days"] = (filing_date - report_period).days
        except (KeyError, TypeError, ValueError):
            item["report_period_to_filing_lag_days"] = None


def run_live_audit(
    phase755_json: Path = PHASE755_JSON,
    output_dir: Path = Path("research"),
    fetch_bytes=sec_transport.fetch_bytes,
    calendar: Any | None = None,
) -> dict[str, Any]:
    raw_phase755 = phase755_json.read_bytes()
    phase755 = json.loads(raw_phase755.decode("utf-8"))
    targets = build_targets(phase755)
    phase614.configure_sec_user_agent()

    records: list[dict[str, Any]] = []
    for index, target in enumerate(targets):
        if index:
            time.sleep(0.25)
        try:
            records.append(fetch_acceptance_record(target, fetch_bytes=fetch_bytes))
        except Exception as error:
            records.append(_error_record(target, error))

    apply_availability_clock(records, calendar=calendar)
    feed_rows = [item for item in records if item["source_role"] == "feed_observation"]
    parent_rows = [item for item in records if item["source_role"] != "feed_observation"]
    passed = [item for item in records if item.get("header_status") == "PASS"]
    first_seen_rows = [item for item in feed_rows if item.get("first_observed_at_utc")]
    first_seen_after = [item for item in first_seen_rows if item.get("first_seen_after_acceptance") is True]
    next_open_rows = [item for item in records if item.get("next_xnys_session_open_after_upper_bound_utc")]
    collector_latencies = [
        float(item["collector_latency_seconds"])
        for item in first_seen_after
        if item.get("collector_latency_seconds") is not None
    ]
    report_lags = [
        float(item["report_period_to_filing_lag_days"])
        for item in feed_rows
        if item.get("report_period_to_filing_lag_days") is not None
    ]
    buckets: dict[str, int] = {}
    for item in feed_rows:
        bucket = item.get("acceptance_clock_bucket") or "UNKNOWN"
        buckets[bucket] = buckets.get(bucket, 0) + 1

    batch_results: list[dict[str, Any]] = []
    for group in phase755.get("repeated_same_day_groups", []):
        accessions = set(group.get("accessions", []))
        batch_rows = [item for item in feed_rows if item["accession"] in accessions]
        observed = [
            parse_utc(item["first_observed_at_utc"])
            for item in batch_rows
            if item.get("first_observed_at_utc")
        ]
        acceptance_times = [
            parse_utc(item["acceptance_datetime_utc"])
            for item in batch_rows
            if item.get("acceptance_datetime_utc")
        ]
        batch_upper = max(observed) if observed else None
        batch_open = next_xnys_session_open_after(batch_upper, calendar=calendar) if batch_upper else None
        batch_results.append({
            "archive_path_cik": group["archive_path_cik"],
            "filing_date": group["filing_date"],
            "manager_name": (group.get("distinct_filing_manager_names") or [None])[0],
            "accession_count": len(batch_rows),
            "accessions": sorted(accessions),
            "report_periods": group.get("distinct_report_periods", []),
            "acceptance_min_utc": min(acceptance_times).isoformat().replace("+00:00", "Z") if acceptance_times else None,
            "acceptance_max_utc": max(acceptance_times).isoformat().replace("+00:00", "Z") if acceptance_times else None,
            "feed_first_seen_batch_upper_bound_utc": batch_upper.isoformat().replace("+00:00", "Z") if batch_upper else None,
            "conservative_batch_eligibility_open_utc": batch_open.isoformat().replace("+00:00", "Z") if batch_open else None,
            "conservative_batch_eligibility_open_et": batch_open.astimezone(ET).isoformat() if batch_open else None,
            "interpretation": "ONE_FILER_LEVEL_DISCLOSURE_BATCH_WITH_DISTINCT_QUARTER_SNAPSHOTS",
            "independent_manager_events": 1,
            "quarter_snapshot_count": len(group.get("distinct_report_periods", [])),
        })

    audit_complete = (
        len(records) == 18
        and len(passed) == 18
        and len(feed_rows) == 15
        and len(first_seen_rows) == 15
        and len(first_seen_after) == 15
        and len(next_open_rows) == 18
        and all(item.get("observation_order_status") != "FIRST_SEEN_PRECEDES_ACCEPTANCE" for item in feed_rows)
    )
    generated = datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    audit_date = phase755.get("as_of", "2026-11-30")

    summary: dict[str, Any] = {
        "phase": PHASE,
        "title": "SEC 13F EDGAR acceptance-header and conservative PIT clock audit",
        "generated_utc": generated,
        "as_of": audit_date,
        "status": "PASS_18_OF_18_ACCEPTANCE_HEADERS_AND_PIT_CLOCKS" if audit_complete else "INCOMPLETE_ACCEPTANCE_OR_PIT_CLOCK_AUDIT",
        "source": {
            "phase755_json": str(phase755_json),
            "phase755_json_sha256": hashlib.sha256(raw_phase755).hexdigest(),
            "complete_submission_text_pattern": "https://www.sec.gov/Archives/edgar/data/{primary_filer_cik}/{accession_no_dashes}/{accession}.txt",
            "feed_observations": 15,
            "amendment_chain_documents": len(parent_rows),
            "total_documents": len(targets),
            "raw_submission_text_committed": False,
        },
        "acceptance_header_audit": {
            "attempted": len(records),
            "passed": len(passed),
            "failed": len(records) - len(passed),
            "feed_observation_headers_passed": sum(item.get("header_status") == "PASS" for item in feed_rows),
            "amendment_chain_headers_passed": sum(item.get("header_status") == "PASS" for item in parent_rows),
            "acceptance_clock_buckets_feed_observations": dict(sorted(buckets.items())),
        },
        "point_in_time_clock": {
            "feed_first_seen_after_acceptance": len(first_seen_after),
            "feed_first_seen_observations": len(first_seen_rows),
            "collector_latency_seconds": distribution(collector_latencies),
            "next_xnys_session_open_computed": len(next_open_rows),
            "calendar": "XNYS via exchange_calendars",
            "calendar_library_version": xcals.__version__,
            "availability_upper_bound_rule": "max(EDGAR ACCEPTANCE-DATETIME, Phase 614 page_received_at_utc); parent documents use acceptance time only",
            "daily_eligibility_rule": "first XNYS session open strictly after the availability upper bound",
            "first_public_receipt_certified": False,
            "acceptance_assumed_equal_first_public_time": False,
        },
        "filing_lag_days_from_report_period_to_filing_date": distribution(report_lags),
        "same_day_multi_period_batches": batch_results,
        "records": records,
        "audit_complete": audit_complete,
        "limitations": [
            "EDGAR ACCEPTANCE-DATETIME is an acceptance lower bound, not an exact first-public web receipt timestamp.",
            "Phase 614 page_received_at_utc is a collector observation upper bound, not the first public receipt.",
            "The next XNYS open after the later of acceptance and collector first-seen is a conservative daily-bar eligibility boundary, not a claim about exact dissemination time.",
            "No information-table holdings, security/class mapping, Official List filing-date eligibility, historical F80 membership, or full-universe coverage was tested.",
            "No prices/returns, event study, incremental alpha, chronological OOS, bootstrap, LOO, or holdout test was run.",
        ],
        "guardrails": {
            "first_public_receipt_certified": False,
            "holdings_rows_downloaded": False,
            "security_identity_verified": False,
            "official_list_membership_verified": False,
            "historical_f80_membership_verified": False,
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
    json_path = output_dir / f"phase756_sec13f_acceptance_clock_pit_audit_{audit_date}.json"
    csv_path = output_dir / f"phase756_sec13f_acceptance_clock_pit_audit_{audit_date}.csv"
    md_path = output_dir / f"PHASE756_SEC13F_ACCEPTANCE_CLOCK_PIT_AUDIT_{audit_date}.md"

    columns = [
        "source_role", "accession", "cik", "form", "filing_date", "report_period",
        "filing_manager_name", "form13f_file_number", "header_status", "acceptance_datetime_et",
        "acceptance_datetime_utc", "acceptance_clock_bucket", "feed_updated_utc",
        "first_observed_at_utc", "first_seen_after_acceptance", "collector_latency_seconds",
        "availability_upper_bound_utc", "next_xnys_session_open_after_upper_bound_utc",
        "next_xnys_session_open_after_upper_bound_et", "report_period_to_filing_lag_days",
        "response_sha256", "url", "fetch_status", "fetch_error",
    ]
    with csv_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(records)

    batch_lines = []
    for batch in batch_results:
        batch_lines.append(
            f"- {batch['manager_name']}: {batch['accession_count']} quarter snapshots; "
            f"acceptance window {batch['acceptance_min_utc']} to {batch['acceptance_max_utc']}; "
            f"feed first-seen upper bound {batch['feed_first_seen_batch_upper_bound_utc']}; "
            f"conservative eligibility {batch['conservative_batch_eligibility_open_et']}."
        )
    lines = [
        "# Phase 756 — SEC 13F EDGAR acceptance-header and conservative PIT clock audit",
        "",
        f"Generated: {generated}",
        f"Phase 755 source: {phase755_json}",
        "",
        "## Results",
        "",
        f"- Acceptance headers passed: {len(passed)}/{len(records)} (15 feed observations; {len(parent_rows)} linked chain documents).",
        f"- Feed first-seen timestamps at or after acceptance: {len(first_seen_after)}/{len(first_seen_rows)}.",
        f"- Next XNYS session open computed: {len(next_open_rows)}/{len(records)}.",
        f"- Collector latency (seconds): {summary['point_in_time_clock']['collector_latency_seconds']}.",
        f"- Report-period-to-filing-date lag (days, feed observations): {summary['filing_lag_days_from_report_period_to_filing_date']}.",
        "",
        "## Same-day multi-period batch",
        "",
        *(batch_lines or ["- No repeated same-day multi-period batch was present."]),
        "",
        "## Point-in-time disposition",
        "",
        "- For feed observations, the information-time upper bound is the later of EDGAR ACCEPTANCE-DATETIME and Phase 614 page_received_at_utc.",
        "- For linked parent documents without a Phase 614 observation, the acceptance timestamp is used.",
        "- The conservative daily eligibility time is the first XNYS session open strictly after that upper bound.",
        "- This does not certify exact first-public web receipt. Acceptance is not assumed to equal first public availability.",
        "- Report-period quarter-end is never substituted for filing/acceptance availability.",
        "",
        "## Reproduction",
        "",
        "~~~bash",
        "pip install exchange_calendars==4.13.1",
        "python -m unittest -v research.test_phase756_sec13f_acceptance_clock_pit_audit",
        f"python -m research.phase756_sec13f_acceptance_clock_pit_audit --phase755-json {phase755_json} --output-dir research",
        "~~~",
        "",
        "No holdings/security mapping, Official List eligibility, historical F80 membership, return/event study, OOS, bootstrap/LOO, or holdout test was run. No paid data was acquired; no production change; F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.",
    ]
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    summary["output_files"] = {
        "json": str(json_path),
        "csv": str(csv_path),
        "markdown": str(md_path),
    }
    json_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--phase755-json", type=Path, default=PHASE755_JSON)
    parser.add_argument("--output-dir", type=Path, default=Path("research"))
    args = parser.parse_args()
    summary = run_live_audit(args.phase755_json, args.output_dir)
    print(json.dumps({
        "phase": summary["phase"],
        "status": summary["status"],
        "audit_complete": summary["audit_complete"],
        "acceptance_header_audit": summary["acceptance_header_audit"],
        "point_in_time_clock": summary["point_in_time_clock"],
        "filing_lag_days": summary["filing_lag_days_from_report_period_to_filing_date"],
        "same_day_batches": summary["same_day_multi_period_batches"],
        "output_files": summary["output_files"],
    }, indent=2))
    return 0 if summary["audit_complete"] else 2


if __name__ == "__main__":
    sys.exit(main())
