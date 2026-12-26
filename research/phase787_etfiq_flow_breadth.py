#!/usr/bin/env python3
"""Phase 787: prospective ETF equity-flow breadth vs 20-session momentum.

This is a narrow, pre-registered SPY/SH risk-on/off experiment. It uses only
ETFIQ-computed daily flow breadth and ETFIQ-computed TRI values. It does not
backfill flow history, infer first-public times, or use vendor close/issuer AUM.

Signal: fraction of daily-reporting "Stocks" ETFs with positive flowPctOfStartNetAssets.
Candidate: SPY when breadth >= 50%, otherwise SH.
Baseline: SPY when 20-session SPY TRI momentum as-of the same flow date is > 0,
otherwise SH.
Execution: first XNYS close strictly after all source responses are received.
Holding period: one XNYS session, then flat. Each trade is a separate round trip.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import math
import random
import statistics
import sys
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any

FLOW_URL = "https://etfiq.com/data/flows/daily/latest.json"
INDEX_URL = "https://etfiq.com/data/flows/index.json"
SERIES_URLS = {
    "SPY": "https://etfiq.com/data/series/spy.json",
    "SH": "https://etfiq.com/data/series/sh.json",
}
ATTRIBUTION = "ETFIQ (etfiq.com)"
LICENSE_URL = "https://etfiq.com/license/"
MIN_STOCK_ETFS = 1000
MAX_FLOW_AGE_SESSIONS = 1
COSTS_BPS_PER_SIDE = (5.0, 10.0, 20.0)
PRIMARY_COST_BPS = 10.0
MIN_INFERENCE_N = 30
REPLICATION_N = 60
BOOTSTRAP_REPS = 10000
BOOTSTRAP_BLOCK = 5


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def iso_utc(value: datetime) -> str:
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError("timezone_aware_datetime_required")
    return value.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def parse_utc(value: str, field: str) -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field}:missing_timestamp")
    raw = value.strip()
    if raw.endswith("Z"):
        raw = raw[:-1] + "+00:00"
    parsed = datetime.fromisoformat(raw)
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"{field}:explicit_timezone_required")
    return parsed.astimezone(timezone.utc)


def parse_date(value: Any, field: str) -> date:
    if not isinstance(value, str) or not value:
        raise ValueError(f"{field}:missing_date")
    try:
        return date.fromisoformat(value[:10])
    except ValueError as exc:
        raise ValueError(f"{field}:invalid_date") from exc


def latest_source_receipt_at(
    flow_meta: dict[str, Any],
    index_meta: dict[str, Any],
    spy_meta: dict[str, Any],
    sh_meta: dict[str, Any],
) -> datetime:
    """Use the latest receipt clock across every frozen signal input."""
    return max(
        parse_utc(flow_meta["received_at_utc"], "flow_received_at"),
        parse_utc(index_meta["received_at_utc"], "index_received_at"),
        parse_utc(spy_meta["received_at_utc"], "spy_received_at"),
        parse_utc(sh_meta["received_at_utc"], "sh_received_at"),
    )


def finite_number(value: Any, field: str) -> float:
    if isinstance(value, bool):
        raise ValueError(f"{field}:boolean_not_numeric")
    try:
        result = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{field}:not_numeric") from exc
    if not math.isfinite(result):
        raise ValueError(f"{field}:not_finite")
    return result


def validate_etfiq_citation(payload: dict[str, Any], *, require_tri: bool = False) -> dict[str, Any]:
    cite = payload.get("cite")
    if not isinstance(cite, dict) or cite.get("publisher") != "ETFIQ":
        raise ValueError("missing_etfiq_citation")
    if "free to use with attribution" not in str(cite.get("license_text", "")).lower():
        raise ValueError("etfiq_attribution_license_not_present")
    if require_tri:
        if "tri" not in (cite.get("etfiq_fields") or []):
            raise ValueError("tri_not_declared_etfiq_computed")
        if "close" not in (cite.get("vendor_fields") or []):
            raise ValueError("vendor_close_classification_missing")
    elif cite.get("class") != "ETFIQ-computed":
        raise ValueError("flow_file_not_classified_etfiq_computed")
    return cite


def compute_flow_breadth(payload: dict[str, Any], min_count: int = MIN_STOCK_ETFS) -> dict[str, Any]:
    cite = validate_etfiq_citation(payload)
    as_of = payload.get("asOf") or cite.get("as_of")
    parse_date(as_of, "flow_as_of")
    funds = payload.get("funds")
    if not isinstance(funds, list):
        raise ValueError("flow_funds_array_missing")

    by_ticker: dict[str, list[dict[str, Any]]] = {}
    for row in funds:
        if not isinstance(row, dict) or row.get("category") != "Stocks":
            continue
        ticker = str(row.get("ticker") or "").strip().upper()
        if not ticker:
            continue
        by_ticker.setdefault(ticker, []).append(row)

    eligible: list[tuple[str, float]] = []
    duplicate_tickers = []
    held_count = 0
    status_count = 0
    missing_value_count = 0
    for ticker, rows in by_ticker.items():
        if len(rows) != 1:
            duplicate_tickers.append(ticker)
            continue
        row = rows[0]
        if row.get("basis") != "daily":
            continue
        if row.get("held") is True:
            held_count += 1
            continue
        if row.get("status") != "ok":
            status_count += 1
            continue
        try:
            value = finite_number(row.get("flowPctOfStartNetAssets"), "flow_pct")
        except ValueError:
            missing_value_count += 1
            continue
        eligible.append((ticker, value))

    eligible.sort(key=lambda x: x[0])
    n = len(eligible)
    positive = sum(1 for _, value in eligible if value > 0)
    breadth = positive / n if n else None
    median = statistics.median(value for _, value in eligible) if n else None
    return {
        "as_of": as_of,
        "stock_etf_rows_seen": len(by_ticker),
        "valid_stock_etfs": n,
        "positive_flow_stock_etfs": positive,
        "positive_flow_breadth": breadth,
        "median_flow_pct": median,
        "duplicate_tickers_excluded": sorted(duplicate_tickers),
        "held_rows_excluded": held_count,
        "non_ok_rows_excluded": status_count,
        "missing_or_invalid_flow_pct_excluded": missing_value_count,
        "coverage_eligible": n >= min_count,
        "min_required_stock_etfs": min_count,
        "total_funds_reported": (payload.get("total") or {}).get("funds"),
        "array_rows": len(funds),
        "funds_published": payload.get("fundsPublished"),
        "funds_not_read": payload.get("fundsNotRead"),
        "attribution": ATTRIBUTION,
    }


def extract_tri_points(payload: dict[str, Any]) -> list[dict[str, Any]]:
    cite = validate_etfiq_citation(payload, require_tri=True)
    del cite
    series = payload.get("series")
    points: list[dict[str, Any]] = []
    if isinstance(series, list):
        for row in series:
            if not isinstance(row, dict):
                raise ValueError("tri_series_row_not_object")
            d = parse_date(row.get("date"), "tri_date").isoformat()
            value = finite_number(row.get("tri"), "tri")
            if value <= 0:
                raise ValueError("tri_must_be_positive")
            points.append({"date": d, "tri": value})
    elif isinstance(payload.get("dates"), list) and isinstance(payload.get("tri"), list):
        if len(payload["dates"]) != len(payload["tri"]):
            raise ValueError("tri_parallel_array_length_mismatch")
        for d, value in zip(payload["dates"], payload["tri"]):
            parsed_date = parse_date(d, "tri_date").isoformat()
            parsed_value = finite_number(value, "tri")
            if parsed_value <= 0:
                raise ValueError("tri_must_be_positive")
            points.append({"date": parsed_date, "tri": parsed_value})
    else:
        raise ValueError("tri_series_shape_not_supported")

    dates = [row["date"] for row in points]
    if len(dates) != len(set(dates)):
        raise ValueError("duplicate_tri_dates")
    if dates != sorted(dates):
        raise ValueError("tri_dates_not_sorted")
    if not points:
        raise ValueError("empty_tri_series")
    return points


def series_last_date(payload: dict[str, Any], points: list[dict[str, Any]]) -> str:
    return str(payload.get("last") or points[-1]["date"])[:10]


def compute_momentum_20(
    points: list[dict[str, Any]],
    flow_as_of: str,
    prior_20_sessions: list[str],
) -> float | None:
    values = {row["date"]: row["tri"] for row in points if row["date"] <= flow_as_of}
    required = list(prior_20_sessions) + [flow_as_of]
    if len(required) != 21 or any(d not in values for d in required):
        return None
    start = values[required[0]]
    end = values[required[-1]]
    if start <= 0 or end <= 0:
        return None
    return end / start - 1.0


def candidate_asset(positive_flow_breadth: float) -> str:
    return "SPY" if positive_flow_breadth >= 0.5 else "SH"


def momentum_asset(momentum_20: float) -> str:
    return "SPY" if momentum_20 > 0 else "SH"


def apply_round_trip_cost(gross_return: float, cost_bps_per_side: float) -> float:
    if not math.isfinite(gross_return):
        raise ValueError("gross_return_not_finite")
    if not math.isfinite(cost_bps_per_side) or cost_bps_per_side < 0:
        raise ValueError("invalid_cost_bps")
    # Each observation is a separately opened and closed one-session trade.
    return gross_return - (2.0 * cost_bps_per_side / 10000.0)


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    rows = []
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def append_jsonl(path: Path, row: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n")


def write_json(path: Path, value: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    temp.replace(path)


def fetch_json(url: str) -> tuple[bytes, dict[str, Any], dict[str, Any]]:
    requested_at = utc_now()
    request = urllib.request.Request(
        url,
        headers={
            "Accept": "application/json",
            "Cache-Control": "no-cache",
            "User-Agent": "SmartMoneyResearch-Phase787/1.0 (+https://github.com/jafelix81/NuevaEstrategia)",
        },
    )
    with urllib.request.urlopen(request, timeout=45) as response:
        raw = response.read()
        status = int(response.status)
        headers = {str(k).lower(): str(v) for k, v in response.headers.items()}
    received_at = utc_now()
    payload = json.loads(raw.decode("utf-8"))
    metadata = {
        "url": url,
        "http_status": status,
        "requested_at_utc": iso_utc(requested_at),
        "received_at_utc": iso_utc(received_at),
        "response_headers": headers,
        "response_bytes": len(raw),
        "response_sha256": hashlib.sha256(raw).hexdigest(),
    }
    return raw, payload, metadata


def sanitize_source_payload(label: str, payload: dict[str, Any]) -> dict[str, Any]:
    """Retain only ETFIQ-computed fields and ETFIQ labels; never store vendor close or issuer AUM/NAV."""
    cite = payload.get("cite") or {}
    if label == "flow":
        validate_etfiq_citation(payload)
        allowed = (
            "ticker", "name", "issuer", "category", "theme", "flowUsd",
            "roundTripUsd", "flowPctOfStartNetAssets", "basis", "held",
            "status", "why", "page",
        )
        return {
            "cite": cite,
            "asOf": payload.get("asOf"),
            "basis": payload.get("basis"),
            "total": {
                key: value for key, value in (payload.get("total") or {}).items()
                if key in ("funds", "flowUsd", "roundTripUsd", "inflowsUsd", "outflowsUsd", "fundsIn", "fundsOut", "heldFunds")
            },
            "fundsPublished": payload.get("fundsPublished"),
            "fundsNotRead": payload.get("fundsNotRead"),
            "funds": [
                {key: row.get(key) for key in allowed if key in row}
                for row in payload.get("funds", []) if isinstance(row, dict)
            ],
        }
    if label == "flow_index":
        validate_etfiq_citation(payload)
        stocks = ((payload.get("coverage") or {}).get("byCategory") or {}).get("Stocks") or {}
        return {
            "cite": cite,
            "asOf": payload.get("asOf"),
            "daily": payload.get("daily"),
            "monthly": payload.get("monthly"),
            "stocks_daily_coverage": {
                "funds": stocks.get("daily"),
                "assetsPct": stocks.get("dailyAssetsPct"),
            },
        }
    if label in ("spy_tri", "sh_tri"):
        validate_etfiq_citation(payload, require_tri=True)
        points = extract_tri_points(payload)
        return {
            "cite": cite,
            "first": payload.get("first") or points[0]["date"],
            "last": payload.get("last") or points[-1]["date"],
            "count": payload.get("count") or len(points),
            "series": points,
        }
    raise ValueError(f"unknown_snapshot_label:{label}")


def save_sanitized_snapshot(root: Path, label: str, session: str, payload: dict[str, Any], metadata: dict[str, Any]) -> None:
    digest = metadata["response_sha256"]
    receipt = metadata["received_at_utc"].replace(":", "").replace("-", "")
    stem = f"{label}_{session}_{receipt}_{digest[:12]}"
    raw_path = root / "snapshots" / f"{stem}.json.gz"
    meta_path = root / "snapshots" / f"{stem}.metadata.json"
    raw_path.parent.mkdir(parents=True, exist_ok=True)
    if raw_path.exists() or meta_path.exists():
        return
    sanitized = sanitize_source_payload(label, payload)
    raw_path.write_bytes(gzip.compress(
        (json.dumps(sanitized, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8"),
        mtime=0,
    ))
    meta_path.write_text(json.dumps(metadata, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def get_calendar():
    import exchange_calendars as xc
    return xc.get_calendar("XNYS")


def _session_dates(calendar, start: str, end: str) -> list[str]:
    return [session.date().isoformat() for session in calendar.sessions_in_range(start, end)]


def _session_label(calendar, session_date: str):
    sessions = list(calendar.sessions_in_range(session_date, session_date))
    if len(sessions) != 1:
        raise ValueError(f"not_an_xnys_session:{session_date}")
    return sessions[0]


def session_close_utc(calendar, session_date: str) -> datetime:
    close = calendar.session_close(_session_label(calendar, session_date))
    if hasattr(close, "to_pydatetime"):
        close = close.to_pydatetime()
    return close.astimezone(timezone.utc)


def last_completed_session(calendar, now: datetime) -> str:
    start = (now.date() - timedelta(days=20)).isoformat()
    end = now.date().isoformat()
    sessions = list(calendar.sessions_in_range(start, end))
    for session in reversed(sessions):
        session_date = session.date().isoformat()
        if session_close_utc(calendar, session_date) <= now:
            return session_date
    raise RuntimeError("no_completed_xnys_session_in_lookback")


def flow_age_in_sessions(calendar, flow_as_of: str, last_completed: str) -> int | None:
    if flow_as_of > last_completed:
        return None
    dates = _session_dates(calendar, flow_as_of, last_completed)
    if not dates or dates[0] != flow_as_of or dates[-1] != last_completed:
        return None
    return len(dates) - 1


def first_close_after(calendar, known_at: datetime) -> str:
    start = (known_at.date() - timedelta(days=2)).isoformat()
    end = (known_at.date() + timedelta(days=20)).isoformat()
    for session in calendar.sessions_in_range(start, end):
        session_date = session.date().isoformat()
        if session_close_utc(calendar, session_date) > known_at:
            return session_date
    raise RuntimeError("no_future_xnys_close_found")


def next_session(calendar, session_date: str) -> str:
    dates = _session_dates(calendar, session_date, (date.fromisoformat(session_date) + timedelta(days=14)).isoformat())
    if len(dates) < 2 or dates[0] != session_date:
        raise RuntimeError(f"next_xnys_session_not_found:{session_date}")
    return dates[1]


def prior_20_sessions(calendar, flow_as_of: str) -> list[str] | None:
    start = (date.fromisoformat(flow_as_of) - timedelta(days=60)).isoformat()
    dates = _session_dates(calendar, start, flow_as_of)
    if not dates or dates[-1] != flow_as_of or len(dates) < 21:
        return None
    return dates[-21:-1]


def append_tri_point(
    ledger: Path,
    ticker: str,
    point: dict[str, Any],
    received_at: str,
    source_sha256: str,
    calendar,
) -> bool:
    """Append the first observed value, then later corrections, for a required label date."""
    session = point["date"]
    close_at = session_close_utc(calendar, session)
    prior = [
        row for row in read_jsonl(ledger)
        if row.get("ticker") == ticker and row.get("date") == session
    ]
    if not prior:
        version = "first_seen"
    elif float(prior[-1]["tri"]) != float(point["tri"]):
        version = "correction"
    else:
        return False
    append_jsonl(ledger, {
        "ticker": ticker,
        "date": session,
        "tri": point["tri"],
        "known_at_utc": received_at,
        "session_close_at_utc": iso_utc(close_at),
        "version": version,
        "source_sha256": source_sha256,
    })
    return True


def first_available_point(ledger_rows: list[dict[str, Any]], ticker: str, session: str) -> dict[str, Any] | None:
    # These are outcome labels, not signal inputs. They may be received after the
    # session close, but are not used until the exit session has completed.
    for row in ledger_rows:
        if row.get("ticker") == ticker and row.get("date") == session and row.get("version") == "first_seen":
            return row
    return None

def binomial_sign_test_two_sided(differences: list[float]) -> float | None:
    nonzero = [x for x in differences if x != 0]
    n = len(nonzero)
    if n == 0:
        return None
    positive = sum(x > 0 for x in nonzero)
    tail = min(positive, n - positive)
    probability = sum(math.comb(n, k) for k in range(tail + 1)) / (2 ** n)
    return min(1.0, 2.0 * probability)


def circular_block_bootstrap_ci(
    values: list[float],
    *,
    reps: int = BOOTSTRAP_REPS,
    block_length: int = BOOTSTRAP_BLOCK,
    seed: int = 787,
) -> list[float] | None:
    n = len(values)
    if n < MIN_INFERENCE_N:
        return None
    rng = random.Random(seed)
    means = []
    for _ in range(reps):
        sample: list[float] = []
        while len(sample) < n:
            start = rng.randrange(n)
            for offset in range(block_length):
                sample.append(values[(start + offset) % n])
                if len(sample) == n:
                    break
        means.append(statistics.fmean(sample))
    means.sort()
    low = means[int(0.025 * (reps - 1))]
    high = means[int(0.975 * (reps - 1))]
    return [low, high]


def _return_stats(values: list[float]) -> dict[str, Any]:
    if not values:
        return {"n": 0, "mean": None, "stdev": None, "sharpe_per_trade": None, "max_drawdown": None}
    mean = statistics.fmean(values)
    stdev = statistics.stdev(values) if len(values) > 1 else None
    wealth = 1.0
    peak = 1.0
    max_dd = 0.0
    for value in values:
        wealth *= 1.0 + value
        peak = max(peak, wealth)
        max_dd = min(max_dd, wealth / peak - 1.0)
    return {
        "n": len(values),
        "mean": mean,
        "stdev": stdev,
        "sharpe_per_trade": (mean / stdev) if stdev and stdev > 0 else None,
        "max_drawdown": max_dd,
        "compound_return": wealth - 1.0,
    }


def _paired_summary(rows: list[dict[str, Any]], cost_bps: float) -> dict[str, Any]:
    suffix = str(int(cost_bps))
    candidate = [float(row[f"candidate_net_{suffix}bps"]) for row in rows]
    baseline = [float(row[f"baseline_net_{suffix}bps"]) for row in rows]
    differences = [a - b for a, b in zip(candidate, baseline)]
    loo = [
        statistics.fmean(differences[:i] + differences[i + 1:])
        for i in range(len(differences))
        if len(differences) > 1
    ]
    return {
        "cost_bps_per_side": cost_bps,
        "candidate": _return_stats(candidate),
        "momentum_baseline": _return_stats(baseline),
        "paired_excess_mean": statistics.fmean(differences),
        "paired_excess_block_bootstrap_95_ci": circular_block_bootstrap_ci(differences),
        "paired_excess_sign_test_p_two_sided": binomial_sign_test_two_sided(differences),
        "leave_one_out_mean_min": min(loo) if loo else None,
        "leave_one_out_mean_max": max(loo) if loo else None,
        "candidate_win_rate": sum(x > 0 for x in differences) / len(differences) if differences else None,
    }


def build_analysis(outcomes: list[dict[str, Any]], updated_at: str) -> dict[str, Any]:
    ordered = sorted(outcomes, key=lambda row: row["exit_session"])
    n = len(ordered)
    if n < MIN_INFERENCE_N:
        status = "INSUFFICIENT_INDEPENDENT_OBSERVATIONS"
    elif n < REPLICATION_N:
        status = "INITIAL_PROSPECTIVE_OOS_ONLY"
    else:
        status = "TWO_COHORTS_AVAILABLE_NO_PROMOTION"
    result = {
        "phase": 787,
        "updated_at_utc": updated_at,
        "hypothesis": "daily ETF equity-flow breadth selects SPY vs SH for the next XNYS session",
        "comparator": "20-session SPY TRI momentum selects SPY vs SH",
        "execution": "first XNYS close strictly after source receipt",
        "holding_period": "one XNYS close-to-close session",
        "source_asof_max_age_sessions": MAX_FLOW_AGE_SESSIONS,
        "minimum_daily_stock_etf_coverage": MIN_STOCK_ETFS,
        "cost_scenarios_bps_per_side": list(COSTS_BPS_PER_SIDE),
        "independent_observations": n,
        "status": status,
        "cost_results": [_paired_summary(ordered, cost) for cost in COSTS_BPS_PER_SIDE] if n else [],
        "cohort_1_first_30": (
            _paired_summary(ordered[:30], PRIMARY_COST_BPS) if n >= 30 else None
        ),
        "cohort_2_next_30": (
            _paired_summary(ordered[30:60], PRIMARY_COST_BPS) if n >= 60 else None
        ),
        "promotion_policy": (
            "No promotion from fewer than 60 independent daily observations. "
            "Do not tune thresholds, universe, horizon or execution using these observations. "
            "After 60, require positive net paired excess in both 30-observation cohorts, "
            "positive leave-one-out lower bound, and a 95% block-bootstrap interval above zero "
            "at 10 bps/side; 20 bps/side is a cost stress, not a selectable scenario."
        ),
        "non_claims": [
            "No historical flow backtest: ETFIQ daily flow archive is not available as an immutable historical PIT panel.",
            "This is a prospective market-level ETF flow breadth hypothesis, not proof of institutional or informed trading.",
            "The daily reporter population changes; coverage counts and missingness are retained, never zero-imputed.",
            "SH is a daily-reset inverse ETF; its TRI captures that product's realized path and is not a frictionless short index.",
            "No F80 or production/portfolio change is implied.",
        ],
    }
    return result


def _read_state(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {"phase": 787, "last_flow_as_of_signaled": None}
    return json.loads(path.read_text(encoding="utf-8"))


def _write_observation(path: Path, row: dict[str, Any]) -> None:
    append_jsonl(path, row)


def run_live(output_dir: Path) -> dict[str, Any]:
    calendar = get_calendar()
    now = utc_now()
    last_completed = last_completed_session(calendar, now)
    captures: dict[str, tuple[dict[str, Any], dict[str, Any]]] = {}

    for label, url in (
        ("flow", FLOW_URL),
        ("flow_index", INDEX_URL),
        ("spy_tri", SERIES_URLS["SPY"]),
        ("sh_tri", SERIES_URLS["SH"]),
    ):
        raw, payload, metadata = fetch_json(url)
        save_sanitized_snapshot(output_dir, label, last_completed, payload, metadata)
        captures[label] = (payload, metadata)

    flow_payload, flow_meta = captures["flow"]
    index_payload, index_meta = captures["flow_index"]
    spy_payload, spy_meta = captures["spy_tri"]
    sh_payload, sh_meta = captures["sh_tri"]

    flow = compute_flow_breadth(flow_payload)
    index_cite = validate_etfiq_citation(index_payload)
    del index_cite
    index_daily = index_payload.get("daily") or {}
    index_stocks = ((index_payload.get("coverage") or {}).get("byCategory") or {}).get("Stocks") or {}
    flow_as_of = str(flow["as_of"])[:10]
    age = flow_age_in_sessions(calendar, flow_as_of, last_completed)
    flow_fresh = age is not None and age <= MAX_FLOW_AGE_SESSIONS

    spy_points = extract_tri_points(spy_payload)
    sh_points = extract_tri_points(sh_payload)
    spy_last = series_last_date(spy_payload, spy_points)
    sh_last = series_last_date(sh_payload, sh_points)

    # The momentum control is computed strictly through the flow observation date.
    prior = prior_20_sessions(calendar, flow_as_of) if flow_fresh else None
    momentum = compute_momentum_20(spy_points, flow_as_of, prior) if prior else None

    signal_known_at = latest_source_receipt_at(flow_meta, index_meta, spy_meta, sh_meta)
    entry_session = first_close_after(calendar, signal_known_at)
    exit_session = next_session(calendar, entry_session)

    observation = {
        "last_completed_xnys_session_at_capture": last_completed,
        "flow_as_of": flow_as_of,
        "flow_age_sessions": age,
        "flow_age_eligible": flow_fresh,
        "stock_etf_rows_seen": flow["stock_etf_rows_seen"],
        "valid_stock_etfs": flow["valid_stock_etfs"],
        "positive_flow_stock_etfs": flow["positive_flow_stock_etfs"],
        "positive_flow_breadth": flow["positive_flow_breadth"],
        "median_flow_pct": flow["median_flow_pct"],
        "coverage_eligible": flow["coverage_eligible"],
        "flow_total_funds_reported": flow["total_funds_reported"],
        "flow_array_rows": flow["array_rows"],
        "flow_funds_published": flow["funds_published"],
        "flow_funds_not_read": flow["funds_not_read"],
        "flow_index_as_of": index_payload.get("asOf") or (index_payload.get("cite") or {}).get("as_of"),
        "flow_index_daily_funds": index_daily.get("funds"),
        "flow_index_daily_assets_pct": index_daily.get("assetsPct"),
        "flow_index_stocks_daily_funds": index_stocks.get("daily"),
        "flow_index_stocks_daily_assets_pct": index_stocks.get("dailyAssetsPct"),
        "spy_tri_last_date": spy_last,
        "sh_tri_last_date": sh_last,
        "momentum_20": momentum,
        "signal_known_at_utc": iso_utc(signal_known_at),
        "entry_session": entry_session,
        "exit_session": exit_session,
        "flow_sha256": flow_meta["response_sha256"],
        "flow_index_sha256": index_meta["response_sha256"],
        "spy_tri_sha256": spy_meta["response_sha256"],
        "sh_tri_sha256": sh_meta["response_sha256"],
        "signal_eligible": False,
        "signal_ineligible_reason": None,
        "attribution": ATTRIBUTION,
    }

    tri_ledger = output_dir / "tri_points.jsonl"

    if not flow_fresh:
        observation["signal_ineligible_reason"] = "FLOW_ASOF_FUTURE_OR_OLDER_THAN_ONE_COMPLETED_SESSION"
    elif not flow["coverage_eligible"]:
        observation["signal_ineligible_reason"] = "INSUFFICIENT_DAILY_STOCK_ETF_COVERAGE"
    elif momentum is None:
        observation["signal_ineligible_reason"] = "MISSING_20_SESSION_SPY_TRI_HISTORY_ASOF_FLOW_DATE"
    elif not any(row["date"] == flow_as_of for row in sh_points):
        observation["signal_ineligible_reason"] = "MISSING_SH_TRI_HISTORY_ASOF_FLOW_DATE"
    else:
        signals_path = output_dir / "signals.jsonl"
        existing_signals = read_jsonl(signals_path)
        if any(row.get("flow_as_of") == flow_as_of for row in existing_signals):
            observation["signal_ineligible_reason"] = "FLOW_ASOF_ALREADY_SIGNALED"
        else:
            candidate = candidate_asset(float(flow["positive_flow_breadth"]))
            baseline = momentum_asset(float(momentum))
            signal = {
                "flow_as_of": flow_as_of,
                "signal_known_at_utc": iso_utc(signal_known_at),
                "flow_age_sessions": age,
                "positive_flow_breadth": flow["positive_flow_breadth"],
                "valid_stock_etfs": flow["valid_stock_etfs"],
                "median_flow_pct": flow["median_flow_pct"],
                "candidate_asset": candidate,
                "baseline_asset": baseline,
                "momentum_20": momentum,
                "entry_session": entry_session,
                "exit_session": exit_session,
                "round_trip_turnover": 2.0,
                "execution_rule": "first XNYS close strictly after all source receipts",
                "holding_period": "one XNYS close-to-close session",
                "flow_sha256": flow_meta["response_sha256"],
                "spy_tri_feature_sha256": spy_meta["response_sha256"],
                "sh_tri_label_sha256_at_signal": sh_meta["response_sha256"],
            }
            append_jsonl(signals_path, signal)
            observation["signal_eligible"] = True
            observation["signal_ineligible_reason"] = None

    _write_observation(output_dir / "observations.jsonl", observation)

    # Append first-seen/correction TRI vintages for pending entry/exit label dates.
    signals = read_jsonl(output_dir / "signals.jsonl")
    existing_outcomes = read_jsonl(output_dir / "outcomes.jsonl")
    completed_flow_dates = {row.get("flow_as_of") for row in existing_outcomes}
    pending_signals = [row for row in signals if row.get("flow_as_of") not in completed_flow_dates]
    needed_dates: dict[str, set[str]] = {"SPY": set(), "SH": set()}
    for pending in pending_signals:
        for ticker in {pending["candidate_asset"], pending["baseline_asset"], "SPY"}:
            needed_dates.setdefault(ticker, set()).update((pending["entry_session"], pending["exit_session"]))
    for ticker, points, metadata in (
        ("SPY", spy_points, spy_meta),
        ("SH", sh_points, sh_meta),
    ):
        for point in points:
            if point["date"] in needed_dates.get(ticker, set()) and point["date"] <= last_completed:
                append_tri_point(
                    tri_ledger, ticker, point,
                    metadata["received_at_utc"], metadata["response_sha256"], calendar,
                )
    point_rows = read_jsonl(tri_ledger)
    for signal in signals:
        flow_date = signal["flow_as_of"]
        if flow_date in completed_flow_dates:
            continue
        if signal["exit_session"] > last_completed:
            continue
        required = []
        for ticker in (signal["candidate_asset"], signal["baseline_asset"], "SPY"):
            entry_point = first_available_point(point_rows, ticker, signal["entry_session"])
            exit_point = first_available_point(point_rows, ticker, signal["exit_session"])
            if entry_point is None or exit_point is None:
                required.append((ticker, entry_point, exit_point))
            else:
                required.append((ticker, entry_point, exit_point))
        missing = [(ticker, entry, exit_) for ticker, entry, exit_ in required if entry is None or exit_ is None]
        if missing:
            # Do not impute or substitute later corrections for a missing first-seen value.
            continue
        point_map = {ticker: (entry, exit_) for ticker, entry, exit_ in required}
        cand_entry, cand_exit = point_map[signal["candidate_asset"]]
        base_entry, base_exit = point_map[signal["baseline_asset"]]
        spy_entry, spy_exit = point_map["SPY"]
        candidate_gross = float(cand_exit["tri"]) / float(cand_entry["tri"]) - 1.0
        baseline_gross = float(base_exit["tri"]) / float(base_entry["tri"]) - 1.0
        spy_gross = float(spy_exit["tri"]) / float(spy_entry["tri"]) - 1.0
        outcome = {
            "flow_as_of": flow_date,
            "entry_session": signal["entry_session"],
            "exit_session": signal["exit_session"],
            "candidate_asset": signal["candidate_asset"],
            "baseline_asset": signal["baseline_asset"],
            "candidate_gross": candidate_gross,
            "baseline_gross": baseline_gross,
            "spy_gross": spy_gross,
            "round_trip_turnover": 2.0,
            "entry_known_at_candidate_utc": cand_entry["known_at_utc"],
            "exit_known_at_candidate_utc": cand_exit["known_at_utc"],
            "entry_known_at_baseline_utc": base_entry["known_at_utc"],
            "exit_known_at_baseline_utc": base_exit["known_at_utc"],
            "candidate_entry_sha256": cand_entry["source_sha256"],
            "candidate_exit_sha256": cand_exit["source_sha256"],
            "baseline_entry_sha256": base_entry["source_sha256"],
            "baseline_exit_sha256": base_exit["source_sha256"],
        }
        for cost in COSTS_BPS_PER_SIDE:
            suffix = str(int(cost))
            outcome[f"candidate_net_{suffix}bps"] = apply_round_trip_cost(candidate_gross, cost)
            outcome[f"baseline_net_{suffix}bps"] = apply_round_trip_cost(baseline_gross, cost)
            outcome[f"spy_net_{suffix}bps"] = apply_round_trip_cost(spy_gross, cost)
        append_jsonl(output_dir / "outcomes.jsonl", outcome)
        completed_flow_dates.add(flow_date)

    outcomes = read_jsonl(output_dir / "outcomes.jsonl")
    analysis = build_analysis(outcomes, iso_utc(utc_now()))
    write_json(output_dir / "analysis.json", analysis)

    result = {
        "phase": 787,
        "last_completed_xnys_session": last_completed,
        "flow_as_of": flow_as_of,
        "flow_age_sessions": age,
        "valid_stock_etfs": flow["valid_stock_etfs"],
        "positive_flow_breadth": flow["positive_flow_breadth"],
        "spy_tri_last_date": spy_last,
        "sh_tri_last_date": sh_last,
        "signal_eligible": observation["signal_eligible"],
        "signal_ineligible_reason": observation["signal_ineligible_reason"],
        "total_signals": len(signals),
        "completed_outcomes": len(outcomes),
        "analysis_status": analysis["status"],
        "output_dir": str(output_dir),
    }
    print(json.dumps(result, indent=2, sort_keys=True))
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Phase 787 ETFIQ prospective equity-flow breadth test")
    parser.add_argument("--live", action="store_true", help="fetch public ETFIQ JSON and append prospective evidence")
    parser.add_argument("--output-dir", default="research/phase787_etfiq_flow_breadth")
    args = parser.parse_args(argv)
    if not args.live:
        parser.error("only --live is supported")
    try:
        run_live(Path(args.output_dir))
    except Exception as exc:
        print(f"PHASE787_ERROR: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
