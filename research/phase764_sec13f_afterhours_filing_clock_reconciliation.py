#!/usr/bin/env python3
"""Phase 764 — reconcile SEC 13F after-hours acceptance and filing-date clocks.

This is a deterministic, offline audit of the immutable Phase 763 metadata census.
It does not retrieve filings, infer exact public release, parse holdings, or emit signals.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from statistics import median
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")
UTC = timezone.utc
CUTOFF_ET = time(17, 30)
NEXT_DAY_FILING_TIME_ET = time(6, 0)
TRACKED_FORMS = {"13F-HR", "13F-HR/A", "13F-NT", "13F-NT/A"}
SAME_DAY_AFTER_HOURS_EXCEPTIONS = {
    "3", "3/A", "4", "4/A", "5", "5/A", "144", "144/A",
    "SCHEDULE 14N", "SCHEDULE 13D", "SCHEDULE 13D/A",
    "SCHEDULE 13G", "SCHEDULE 13G/A",
    "F-1MEF", "F-3MEF", "F-4MEF", "N-14MEF", "N-2MEF",
    "POS 462B", "S-11MEF", "S-1MEF", "S-3MEF", "S-4MEF", "S-BMEF",
}
PHASE763_SOURCE_GIT_BLOB_SHA = "315bdf94fa8dc575eaafd085feff5ba39c4e5476"
PHASE763_SOURCE_PATH = "research/phase763_sec13f_acceptance_clock_filer_identity_2026-12-01.json"


def parse_utc(value: str) -> datetime:
    raw = str(value or "").strip()
    if not raw:
        raise ValueError("missing_utc_timestamp")
    parsed = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError(f"naive_timestamp:{raw}")
    return parsed.astimezone(UTC)


def is_same_day_after_hours_exception(form: str) -> bool:
    return str(form or "").strip().upper() in SAME_DAY_AFTER_HOURS_EXCEPTIONS


def classify_event(event: dict) -> str:
    form = str(event.get("form") or "").strip().upper()
    if form not in TRACKED_FORMS:
        raise ValueError(f"unsupported_form:{form}")
    if is_same_day_after_hours_exception(form):
        raise ValueError(f"unexpected_exception_form_in_13f_cohort:{form}")

    accepted_et = parse_utc(event["acceptance_datetime_utc"]).astimezone(ET)
    filed = date.fromisoformat(event["filing_date"])
    accepted_clock = accepted_et.timetz().replace(tzinfo=None)

    if accepted_et.date() == filed:
        if accepted_clock <= CUTOFF_ET:
            return "SAME_DAY_BEFORE_17_30_ET"
        return "SAME_DAY_AFTER_17_30_REVIEW"

    # This cohort's three prior-evening acceptances were followed by the next
    # calendar/business day filing date (2026-11-25 after 2026-11-24).
    if (
        accepted_et.date() + timedelta(days=1) == filed
        and accepted_clock > CUTOFF_ET
        and accepted_et.weekday() < 5
        and filed.weekday() < 5
    ):
        return "NEXT_BUSINESS_DAY_AFTER_17_30_ET"

    return "UNRESOLVED"


def nearest_rank(values: list[int], quantile: float) -> int:
    if not values:
        raise ValueError("empty_values")
    ordered = sorted(values)
    return ordered[math.ceil(quantile * len(ordered)) - 1]


def width_stats(values: list[int]) -> dict:
    if not values:
        raise ValueError("empty_widths")
    return {
        "n": len(values),
        "min_seconds": min(values),
        "median_seconds": int(median(values)),
        "p90_nearest_rank_seconds": nearest_rank(values, 0.90),
        "max_seconds": max(values),
    }


def build_audit(source: dict) -> dict:
    if source.get("status") != "PASS_ALL_EVENTS_RECONCILED":
        raise ValueError("phase763_source_not_reconciled")
    events = source.get("events") or []
    if len(events) != 63:
        raise ValueError(f"unexpected_phase763_event_count:{len(events)}")

    counts: dict[str, int] = {}
    same_day = 0
    unresolved = 0
    old_widths: list[int] = []
    new_widths: list[int] = []
    after_hours_records: list[dict] = []

    for event in events:
        form = str(event.get("form") or "").strip().upper()
        counts[form] = counts.get(form, 0) + 1
        status = classify_event(event)
        old_lower = parse_utc(event["knowledge_interval_lower_bound_utc"])
        upper = parse_utc(event["knowledge_interval_upper_bound_utc"])
        acceptance = parse_utc(event["acceptance_datetime_utc"])

        if status == "SAME_DAY_BEFORE_17_30_ET":
            same_day += 1
            legal_floor = acceptance
        elif status == "NEXT_BUSINESS_DAY_AFTER_17_30_ET":
            filed = date.fromisoformat(event["filing_date"])
            legal_floor = datetime.combine(
                filed, NEXT_DAY_FILING_TIME_ET, tzinfo=ET
            ).astimezone(UTC)
        else:
            unresolved += 1
            continue

        new_lower = max(old_lower, legal_floor)
        if new_lower > upper:
            raise ValueError(f"negative_knowledge_interval:{event.get('accession')}")

        old_width = int((upper - old_lower).total_seconds())
        new_width = int((upper - new_lower).total_seconds())
        old_widths.append(old_width)
        new_widths.append(new_width)

        if status == "NEXT_BUSINESS_DAY_AFTER_17_30_ET":
            after_hours_records.append({
                "accession": event["accession"],
                "form": form,
                "verified_filer_cik": event.get("verified_filer_cik"),
                "verified_filer_name": event.get("verified_filer_name"),
                "acceptance_datetime_utc": event["acceptance_datetime_utc"],
                "acceptance_datetime_et": event.get("acceptance_datetime_et"),
                "filing_date": event["filing_date"],
                "filing_date_clock_status": status,
                "prior_knowledge_lower_bound_utc": old_lower.isoformat().replace("+00:00", "Z"),
                "legal_dissemination_floor_utc": legal_floor.isoformat().replace("+00:00", "Z"),
                "revised_knowledge_lower_bound_utc": new_lower.isoformat().replace("+00:00", "Z"),
                "first_seen_upper_bound_utc": upper.isoformat().replace("+00:00", "Z"),
                "old_interval_width_seconds": old_width,
                "revised_interval_width_seconds": new_width,
                "notice_only": form in {"13F-NT", "13F-NT/A"},
            })

    if same_day != 60 or len(after_hours_records) != 3 or unresolved:
        raise ValueError(
            f"unexpected_clock_census:same_day={same_day}:"
            f"after_hours={len(after_hours_records)}:unresolved={unresolved}"
        )

    after_hours_records.sort(key=lambda row: row["accession"])
    form_counts = dict(sorted(counts.items()))
    return {
        "phase": 764,
        "title": "SEC 13F after-hours filing-date and dissemination-clock reconciliation",
        "audit_date": "2026-12-01",
        "status": "PASS_63_OF_63_CLOCKS_RECONCILED",
        "source": {
            "path": PHASE763_SOURCE_PATH,
            "git_blob_sha": PHASE763_SOURCE_GIT_BLOB_SHA,
            "status": source["status"],
            "event_count": len(events),
        },
        "rule": {
            "regulation": "17 CFR 232.13(a)(2), with exceptions in 232.13(a)(4)",
            "cutoff_et": "17:30",
            "edgar_operating_hours_et": "06:00-22:00",
            "next_business_day_filing_time_et": "06:00",
            "dissemination_rule": (
                "Most direct-transmission submissions beginning after 17:30 ET "
                "and accepted by EDGAR receive a 06:00 ET next-business-day filing "
                "date and are not disseminated until that next business day."
            ),
            "exception_summary": (
                "The rule's same-day after-hours exceptions include Forms 3, 4 and 5, "
                "Schedule 14N, Form 144, and Schedules 13D/13G; neither Form 13F nor "
                "Form 13F-NT is listed."
            ),
            "transmission_start_caveat": (
                "The public acceptanceDateTime does not expose when transmission began. "
                "The observed after-17:30 acceptance plus next-business-day filingDate "
                "is consistent with the rule, but does not independently prove the "
                "transmission-start time."
            ),
        },
        "summary": {
            "event_count": len(events),
            "form_counts": form_counts,
            "same_day_before_cutoff_count": same_day,
            "next_business_day_after_cutoff_count": len(after_hours_records),
            "unresolved_relation_count": unresolved,
            "phase763_relation_review_flags": 1,
            "relation_review_flags_remaining": unresolved,
            "legal_lower_bound_revised_count": len(after_hours_records),
            "old_interval_width_stats_seconds": width_stats(old_widths),
            "revised_interval_width_stats_seconds": width_stats(new_widths),
            "public_availability_certified_count": sum(
                bool(event.get("public_availability_certified")) for event in events
            ),
            "research_observation_eligible_count": sum(
                bool(event.get("research_observation_eligible")) for event in events
            ),
            "signal_eligible_count": sum(bool(event.get("signal_eligible")) for event in events),
        },
        "after_hours_records": after_hours_records,
        "limitations": [
            "The SEC rule is keyed to transmission commencement, which is not present in the public submissions record; this audit reconciles the observed filingDate/acceptanceDateTime combination without asserting an exact transmission-start time.",
            "06:00 ET on the assigned next-business-day filing date is used only as the earliest dissemination floor; it is not an exact public-release timestamp.",
            "The first Atom page receipt remains a conservative upper bound, not an exact first-public-availability timestamp.",
            "No 13F cover pages or Information Tables were downloaded or parsed in this phase; the 26 amendment events remain semantically unresolved except where earlier phases independently adjudicated them.",
            "No holdings feature, security identity, Official List eligibility, return, alpha, chronological OOS, bootstrap/LOO, or production change is established.",
        ],
        "decision": (
            "RECLASSIFY_THREE_PRIOR_EVENING_ACCEPTANCES_AS_EXPECTED_NEXT_BUSINESS_DAY_FILINGS; "
            "KEEP_ALL_EVENTS_METADATA_ONLY"
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default=PHASE763_SOURCE_PATH)
    parser.add_argument(
        "--output",
        default="research/phase764_sec13f_afterhours_filing_clock_reconciliation_2026-12-01.json",
    )
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    source_bytes = Path(args.input).read_bytes()
    git_blob = hashlib.sha1(
        b"blob " + str(len(source_bytes)).encode("ascii") + b"\x00" + source_bytes
    ).hexdigest()
    if git_blob != PHASE763_SOURCE_GIT_BLOB_SHA:
        raise SystemExit(f"Phase 763 source blob changed: {git_blob}")
    source = json.loads(source_bytes.decode("utf-8"))
    expected = build_audit(source)
    output_path = Path(args.output)
    if args.check:
        actual = json.loads(output_path.read_text(encoding="utf-8"))
        if actual != expected:
            raise SystemExit("Phase 764 committed JSON does not match deterministic rebuild.")
        print("Phase 764 JSON reproduces exactly; all 63 filing-date clocks reconcile.")
    else:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(
            json.dumps(expected, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
        print("Wrote Phase 764 deterministic clock reconciliation.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
