#!/usr/bin/env python3
"""Offline validator for the CFTC TFF release-exception and revision ledger."""
from __future__ import annotations
import argparse
import json
from datetime import date
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
DEFAULT_MANIFEST = ROOT / "phase744_cftc_tff_release_exception_ledger_2026-11-30.json"

def iso(value: Any, field: str) -> date:
    if not isinstance(value, str):
        raise ValueError(f"{field} must be an ISO date string")
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise ValueError(f"{field} invalid ISO date: {value!r}") from exc

def validate_manifest(payload: dict[str, Any]) -> dict[str, Any]:
    if payload.get("phase") != 744:
        raise ValueError("manifest phase must be 744")
    if payload.get("status") != "COMPLETE_DOCUMENTED_EXCEPTION_AND_REVISION_LEDGER":
        raise ValueError("unexpected manifest status")
    normal = payload.get("normal_schedule", {})
    if normal.get("usual_publication_time_et") != "15:30" or normal.get("pit_usable_as_actual") is not False:
        raise ValueError("normal schedule cannot be promoted to actual PIT")
    backfill = payload.get("prelaunch_backfill", {})
    if backfill.get("first_documented_historical_backfill_publication_date") != "2010-12-03":
        raise ValueError("pre-launch TFF first-known date changed")
    if backfill.get("earliest_conservative_use_date") != "2010-12-06" or backfill.get("signal_eligible") is not False:
        raise ValueError("pre-launch backfill use rule changed")
    if iso(backfill["report_date_end"], "backfill.report_date_end") >= iso(backfill["first_documented_historical_backfill_publication_date"], "backfill.first_known"):
        raise ValueError("pre-launch report dates were backdated")
    events = payload.get("events")
    if not isinstance(events, list) or len(events) != 29:
        raise ValueError("expected 28 documented event records")
    ids = set()
    for event in events:
        event_id = event.get("event_id")
        if not event_id or event_id in ids:
            raise ValueError(f"missing or duplicate event_id: {event_id!r}")
        ids.add(event_id)
        if event.get("signal_eligible") is not False or event.get("first_public_timestamp_certified") is not False:
            raise ValueError(f"{event_id}: event cannot be signal/PIT eligible")
        if not event.get("source_urls") or any("cftc.gov" not in u for u in event["source_urls"]):
            raise ValueError(f"{event_id}: official CFTC URL missing")
        for key in ("announcement_date","report_date","report_date_start","report_date_end",
                    "documented_publication_date","announced_new_publish_date","actual_position_date"):
            if event.get(key) is not None:
                iso(event[key], f"{event_id}.{key}")
        for vintage in event.get("report_vintages", []):
            for key in ("report_date","normal_publish_date","documented_publication_date",
                        "original_publish_date","announced_new_publish_date"):
                if vintage.get(key) is not None:
                    iso(vintage[key], f"{event_id}.vintage.{key}")
    by_id = {e["event_id"]: e for e in events}
    required = {
        "2010-tff-historical-backfill","2014-tff-combined-report-available",
        "2017-bitcoin-tff-coverage-addition","2018-legacy-concentration-correction-excluded",
        "2023-ion-catchup","2025-shutdown-catchup","2026-semiweekly-cot-plan",
        "2026-november-30-holiday-scheduled-release"
    }
    if required - set(by_id):
        raise ValueError(f"required records missing: {sorted(required-set(by_id))}")
    ion = by_id["2023-ion-catchup"]["report_vintages"]
    if len(ion) != 7:
        raise ValueError("ION catch-up must preserve seven documented vintages")
    for v in ion:
        if iso(v["documented_publication_date"], "ION actual date") <= iso(v["normal_publish_date"], "ION normal date"):
            raise ValueError("ION catch-up date must be later than normal schedule")
    shutdown = by_id["2025-shutdown-catchup"]["report_vintages"]
    if len(shutdown) != 13 or any(v.get("documented_publication_date") is not None for v in shutdown):
        raise ValueError("2025 schedule must contain 13 announced dates, not asserted actual releases")
    if any(v.get("announced_new_publish_date") is None for v in shutdown):
        raise ValueError("2025 catch-up row lacks announced replacement date")
    semiweekly = by_id["2026-semiweekly-cot-plan"]
    if semiweekly.get("scope_code") != "COT_GENERAL_TFF_UNCONFIRMED" or semiweekly.get("documented_publication_date") is not None:
        raise ValueError("semiweekly COT plan must remain unconfirmed for TFF")
    if by_id["2026-november-30-holiday-scheduled-release"].get("documented_publication_date") is not None:
        raise ValueError("Nov 30 release was not yet due at the audit cutoff")
    if by_id["2018-legacy-concentration-correction-excluded"].get("scope_code") != "TFF_EXPLICIT_UNAFFECTED":
        raise ValueError("Legacy-only concentration issue must preserve TFF as unaffected")
    if by_id["2014-soybean-options-correction-excluded"].get("scope_code") != "NON_TFF_EXPLICIT":
        raise ValueError("2014 soybean options correction must remain excluded from TFF")
    disp = payload.get("global_disposition", {})
    for key in ("full_weekly_actual_release_calendar_available","exact_historical_first_public_timestamps_available",
                "row_level_as_published_revision_vintages_available","tff_scope_resolved_for_all_general_cot_events",
                "historical_pit_panel_created","historical_backtest_allowed"):
        if disp.get(key) is not False:
            raise ValueError(f"global disposition must keep {key}=false")
    if disp.get("prospective_first_seen_capture_remains_authoritative") is not True:
        raise ValueError("prospective first-seen must remain authoritative")
    if disp.get("signals_promoted") != 0 or disp.get("baseline_status") != "FROZEN":
        raise ValueError("signal or frozen-baseline guardrail changed")
    return {
        "phase":744,"status":"PASS","event_count":len(events),
        "scope_counts":{s:sum(1 for e in events if e.get("scope_code")==s) for s in sorted({e.get("scope_code") for e in events})},
        "events_with_documented_publication_date":sum(1 for e in events if e.get("documented_publication_date")),
        "events_with_announced_schedule_only":sum(1 for e in events if e.get("announced_new_publish_date") and not e.get("documented_publication_date")),
        "ion_report_vintages":len(ion),"shutdown_report_vintages":len(shutdown),
        "exact_first_public_timestamps_certified":0,"historical_pit_panel_created":False,
        "signal_eligible":False,"signals_promoted":0,"paid_data_spend_usd":0,
        "baseline":"F80_TOP20_PARTIAL50_BASELINE_C20","baseline_status":"FROZEN"
    }

def main() -> int:
    parser=argparse.ArgumentParser()
    parser.add_argument("--manifest",type=Path,default=DEFAULT_MANIFEST)
    parser.add_argument("--output",type=Path,default=None)
    args=parser.parse_args()
    summary=validate_manifest(json.loads(args.manifest.read_text(encoding="utf-8")))
    rendered=json.dumps(summary,indent=2,sort_keys=True)+"\n"
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(rendered,encoding="utf-8")
    print(rendered,end="")
    return 0

if __name__=="__main__":
    raise SystemExit(main())
