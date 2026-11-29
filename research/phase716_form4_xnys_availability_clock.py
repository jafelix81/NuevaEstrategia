#!/usr/bin/env python3
"""Phase 716: map verified SEC Form 4 acceptance headers to XNYS clocks.

Consumes the immutable metadata-only Phase 715 Actions artifact. It makes no
SEC requests and does not equate EDGAR acceptance with exact first-public
receipt. It returns (a) next scheduled XNYS open strictly after acceptance,
and (b) the next open after the first completed daily bar strictly after
acceptance. Scheduled opens are calendar clocks, not guaranteed fills.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter
from datetime import date
from pathlib import Path
from statistics import median
from zoneinfo import ZoneInfo

import exchange_calendars as xcals
import pandas as pd

EXPECTED_EXCHANGE_CALENDARS_VERSION = "4.13.1"
EXPECTED_INPUT_JSON_SHA256 = "4157bbb5028a1c18611953166e316c90b2de964109b7d236aa9ddd84ad502ae2"
PHASE715_RUN_ID = 46268227076
PHASE715_ARTIFACT_ID = 15312882281
PHASE715_ARTIFACT_ZIP_SHA256 = "98263c01e3de93700f6a87dbe49dba4e3e4e5643d95c114ccd7edab7f20f84db"
CALENDAR_START = "2001-01-01"
CALENDAR_END = "2027-12-31"
AUDIT_START = "2013-01-01"
AUDIT_AS_OF = "2026-11-24"
ET = ZoneInfo("America/New_York")
PASS = "PASS_FORM4_XNYS_ACCEPTANCE_CLOCK_MAPPING"


def parse_aware_timestamp(value: str) -> pd.Timestamp:
    ts = pd.Timestamp(value)
    if ts.tzinfo is None or ts.utcoffset() is None:
        raise ValueError("timestamp_must_be_timezone_aware")
    return ts.tz_convert("UTC")


def iso_utc(value: pd.Timestamp) -> str:
    return value.tz_convert("UTC").isoformat()


def _session_date(index_value) -> str:
    return pd.Timestamp(index_value).date().isoformat()


def map_acceptance_to_xnys(accepted_at: str, calendar) -> dict:
    """Return strict next-open and completed-daily-bar execution clocks."""
    accepted = parse_aware_timestamp(accepted_at)
    schedule = calendar.schedule

    opens_after = schedule.loc[schedule["open"] > accepted]
    closes_after = schedule.loc[schedule["close"] > accepted]
    if opens_after.empty or closes_after.empty:
        raise ValueError("acceptance_outside_calendar_coverage")

    event_open_session = opens_after.index[0]
    event_open = opens_after.iloc[0]["open"]

    completed_bar_session = closes_after.index[0]
    completed_bar_close = closes_after.iloc[0]["close"]
    completed_position = schedule.index.get_loc(completed_bar_session)
    if completed_position + 1 >= len(schedule):
        raise ValueError("next_daily_signal_session_outside_calendar_coverage")

    next_daily_session = schedule.index[completed_position + 1]
    next_daily_open = schedule.iloc[completed_position + 1]["open"]

    accepted_et = accepted.tz_convert(ET)
    event_open_et = event_open.tz_convert(ET)
    next_daily_open_et = next_daily_open.tz_convert(ET)

    return {
        "acceptance_datetime_utc": iso_utc(accepted),
        "acceptance_datetime_et": accepted_et.isoformat(),
        "event_only_next_xnys_open_session": _session_date(event_open_session),
        "event_only_next_xnys_open_at_utc": iso_utc(event_open),
        "first_completed_daily_bar_session": _session_date(completed_bar_session),
        "first_completed_daily_bar_close_at_utc": iso_utc(completed_bar_close),
        "daily_bar_signal_next_xnys_open_session": _session_date(next_daily_session),
        "daily_bar_signal_next_xnys_open_at_utc": iso_utc(next_daily_open),
        "event_open_same_et_filing_date": event_open_et.date() == accepted_et.date(),
        "daily_bar_signal_open_same_as_event_open": next_daily_open_et == event_open_et,
        "event_open_wait_minutes": round((event_open - accepted).total_seconds() / 60.0, 3),
        "daily_bar_signal_open_wait_minutes": round((next_daily_open - accepted).total_seconds() / 60.0, 3),
        "event_open_et_calendar_day_lag": (event_open_et.date() - accepted_et.date()).days,
        "daily_bar_open_et_calendar_day_lag": (next_daily_open_et.date() - accepted_et.date()).days,
    }


def audit_calendar(calendar) -> dict:
    schedule = calendar.schedule.loc[AUDIT_START:AUDIT_AS_OF]
    opens_et = schedule["open"].dt.tz_convert(ET)
    closes_et = schedule["close"].dt.tz_convert(ET)

    def is_session(day: str) -> bool:
        return bool(calendar.is_session(pd.Timestamp(day)))

    def close_et(day: str) -> str | None:
        stamp = pd.Timestamp(day)
        if not is_session(day):
            return None
        return calendar.session_close(stamp).tz_convert(ET).strftime("%H:%M")

    official_checks = {
        "2026-07-03": {"is_session": False},
        "2026-11-26": {"is_session": False},
        "2026-11-27": {"is_session": True, "close_et": "13:00"},
        "2026-12-24": {"is_session": True, "close_et": "13:00"},
    }
    official_results = {}
    for day, expected in official_checks.items():
        actual_session = is_session(day)
        actual_close = close_et(day)
        official_results[day] = {
            "expected": expected,
            "actual": {
                "is_session": actual_session,
                **({"close_et": actual_close} if actual_session else {}),
            },
            "pass": actual_session == expected["is_session"]
            and ("close_et" not in expected or actual_close == expected["close_et"]),
        }

    special_closures = {
        "2001-09-11": False,
        "2001-09-12": False,
        "2001-09-13": False,
        "2001-09-14": False,
        "2012-10-29": False,
        "2012-10-30": False,
        "2018-12-05": False,
        "2025-01-09": False,
    }
    special_results = {
        day: {
            "expected_is_session": expected,
            "actual_is_session": is_session(day),
            "pass": is_session(day) == expected,
        }
        for day, expected in special_closures.items()
    }

    dst_checks = {
        "2026-02-27_open_utc": calendar.session_open(pd.Timestamp("2026-02-27")).isoformat(),
        "2026-03-09_open_utc": calendar.session_open(pd.Timestamp("2026-03-09")).isoformat(),
    }
    checks = {
        "session_count_matches_phase612": len(schedule) == 3496,
        "no_weekend_sessions": all(pd.Timestamp(x).weekday() < 5 for x in schedule.index),
        "all_opens_0930_et": sorted(set(opens_et.dt.strftime("%H:%M"))) == ["09:30"],
        "closes_only_regular_or_early": set(closes_et.dt.strftime("%H:%M")).issubset({"13:00", "16:00"}),
        "early_close_count_matches_phase612": int((closes_et.dt.strftime("%H:%M") == "13:00").sum()) == 29,
        "official_2026_cross_checks": all(x["pass"] for x in official_results.values()),
        "historical_special_closures": all(x["pass"] for x in special_results.values()),
        "dst_winter_open_utc": dst_checks["2026-02-27_open_utc"] == "2026-02-27T14:30:00+00:00",
        "dst_summer_open_utc": dst_checks["2026-03-09_open_utc"] == "2026-03-09T13:30:00+00:00",
    }
    return {
        "status": "PASS" if all(checks.values()) else "REVIEW",
        "exchange": "XNYS",
        "exchange_calendars_version": xcals.__version__,
        "calendar_engine_start": CALENDAR_START,
        "calendar_engine_end": CALENDAR_END,
        "audit_start": AUDIT_START,
        "audit_as_of": AUDIT_AS_OF,
        "session_count_2013_to_2026_11_24": int(len(schedule)),
        "early_close_count_1300_et": int((closes_et.dt.strftime("%H:%M") == "13:00").sum()),
        "official_2026_cross_checks": official_results,
        "historical_special_closure_checks": special_results,
        "dst_open_checks": dst_checks,
        "checks": checks,
        "limitations": [
            "exchange_calendars is third-party maintained, not an official NYSE data feed",
            "selected holidays, early closes and historical emergency closures are cross-checked, not every historical exchange notice",
            "EDGAR acceptance is not asserted to equal exact first-public web receipt",
            "scheduled next open is not proof of an executable fill or auction allocation",
            "halts, symbol-specific restrictions, order cutoffs and slippage are not modeled",
        ],
    }


def build_result(input_path: str | Path, calendar=None) -> dict:
    raw = Path(input_path).read_bytes()
    input_sha = hashlib.sha256(raw).hexdigest()
    if input_sha != EXPECTED_INPUT_JSON_SHA256:
        raise ValueError(f"phase715_input_sha256_mismatch:{input_sha}")

    source = json.loads(raw)
    if source.get("phase") != 715 or source.get("status") != "PASS_SAMPLE_ACCEPTANCE_HEADER_AUDIT":
        raise ValueError("phase715_source_artifact_not_pass")
    filings = source.get("filings", [])
    if len(filings) != 60:
        raise ValueError("phase715_sample_size_mismatch")
    if len({x.get("accession_number") for x in filings}) != len(filings):
        raise ValueError("duplicate_accession_in_phase715_sample")
    if len({(x.get("quarter"), x.get("symbol")) for x in filings}) != len(filings):
        raise ValueError("duplicate_quarter_symbol_in_phase715_sample")
    expected_quarters = {"2006Q1", "2012Q1", "2023Q1", "2023Q2", "2025Q3", "2026Q3"}
    quarter_counts = Counter(x.get("quarter") for x in filings)
    if set(quarter_counts) != expected_quarters or any(quarter_counts[q] != 10 for q in expected_quarters):
        raise ValueError("phase715_stratified_quarter_counts_mismatch")

    cal = calendar or xcals.get_calendar("XNYS", start=CALENDAR_START, end=CALENDAR_END)
    rows = []
    for filing in filings:
        required_true = (
            "accession_match",
            "form_type_match",
            "filed_date_match",
            "acceptance_date_match",
        )
        if filing.get("header_status") != "PASS" or any(filing.get(k) is not True for k in required_true):
            raise ValueError(f"phase715_header_not_verified:{filing.get('accession_number')}")
        accepted_et = parse_aware_timestamp(filing["acceptance_datetime_utc"]).tz_convert(ET)
        if accepted_et.date().isoformat() != filing["filing_date"]:
            raise ValueError(f"filing_date_acceptance_et_mismatch:{filing['accession_number']}")
        clock = accepted_et.time()
        expected_bucket = (
            "PREMARKET_CLOCK" if (clock.hour, clock.minute) < (9, 30)
            else "REGULAR_HOURS_CLOCK" if (clock.hour, clock.minute) < (16, 0)
            else "AFTER_HOURS_CLOCK"
        )
        if filing.get("acceptance_clock_bucket") != expected_bucket:
            raise ValueError(f"acceptance_clock_bucket_mismatch:{filing['accession_number']}")
        clocks = map_acceptance_to_xnys(filing["acceptance_datetime_utc"], cal)
        rows.append({
            "quarter": filing["quarter"],
            "accession_number": filing["accession_number"],
            "issuer_cik": filing["issuer_cik"],
            "symbol": filing["symbol"],
            "filing_date": filing["filing_date"],
            "transaction_date_min": filing["transaction_date_min"],
            "transaction_date_max": filing["transaction_date_max"],
            "p_a_rows_in_accession": filing["p_a_rows_in_accession"],
            "acceptance_clock_bucket": filing["acceptance_clock_bucket"],
            **clocks,
        })

    calendar_result = audit_calendar(cal)
    bucket_counts = dict(sorted(Counter(x["acceptance_clock_bucket"] for x in rows).items()))
    event_lags = dict(sorted(Counter(str(x["event_open_et_calendar_day_lag"]) for x in rows).items()))
    daily_lags = dict(sorted(Counter(str(x["daily_bar_open_et_calendar_day_lag"]) for x in rows).items()))
    event_waits = [x["event_open_wait_minutes"] for x in rows]
    daily_waits = [x["daily_bar_signal_open_wait_minutes"] for x in rows]

    return {
        "phase": 716,
        "status": PASS if calendar_result["status"] == "PASS" else "REVIEW_CALENDAR",
        "generated_utc": pd.Timestamp.now(tz="UTC").replace(microsecond=0).isoformat(),
        "input": {
            "phase715_run_id": PHASE715_RUN_ID,
            "phase715_artifact_id": PHASE715_ARTIFACT_ID,
            "phase715_artifact_zip_sha256": PHASE715_ARTIFACT_ZIP_SHA256,
            "phase715_json_sha256": input_sha,
            "sampled_filings": len(filings),
            "raw_sec_requests_made": False,
        },
        "calendar_audit": calendar_result,
        "summary": {
            "sampled_filings": len(rows),
            "acceptance_clock_buckets": bucket_counts,
            "event_only_open_same_et_filing_date": sum(x["event_open_same_et_filing_date"] for x in rows),
            "daily_bar_signal_open_same_as_event_open": sum(x["daily_bar_signal_open_same_as_event_open"] for x in rows),
            "event_open_et_calendar_day_lag_counts": event_lags,
            "daily_bar_open_et_calendar_day_lag_counts": daily_lags,
            "event_open_wait_minutes_median": round(median(event_waits), 3),
            "daily_bar_signal_open_wait_minutes_median": round(median(daily_waits), 3),
        },
        "filings": rows,
        "controls": {
            "acceptance_header_verified_in_source_sample": True,
            "acceptance_equals_exact_first_public_receipt": False,
            "first_public_receipt_certified": False,
            "next_xnys_open_mapped": True,
            "daily_bar_signal_next_open_mapped": True,
            "scheduled_open_is_guaranteed_fill": False,
            "historical_f80_membership_verified": False,
            "security_class_identity_verified": False,
            "transaction_owner_attribution_certified": False,
            "p_code_treated_as_open_market_proof": False,
            "returns_tested": False,
            "alpha_tested": False,
            "chronological_oos_tested": False,
            "bootstrap_loo_tested": False,
            "holdout_used": False,
            "signal_promoted": False,
            "production_changed": False,
            "f80_baseline_frozen": True,
            "data_spend_usd": 0,
        },
        "interpretation": (
            "Clock mapping only. The event-only next open is a lower-bound session "
            "clock after acceptance; daily-bar-derived use is delayed until the next "
            "session after the first completed daily bar. Neither is an execution fill "
            "or a certified first-public-receipt timestamp."
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    if xcals.__version__ != EXPECTED_EXCHANGE_CALENDARS_VERSION:
        raise RuntimeError(f"exchange_calendars_version_mismatch:{xcals.__version__}")
    result = build_result(args.input)
    Path(args.output).write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "phase": result["phase"],
        "status": result["status"],
        "summary": result["summary"],
        "calendar_checks": result["calendar_audit"]["checks"],
        "controls": result["controls"],
    }, sort_keys=True))
    if result["status"] != PASS:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
