from __future__ import annotations

import argparse
import csv
import datetime as dt
import gzip
import hashlib
import json
import math
import pathlib
import sys
import urllib.error
import urllib.request
from typing import Any

FLOW_URL = "https://etfiq.com/data/flows/daily/latest.json"
FLOW_INDEX_URL = "https://etfiq.com/data/flows/index.json"
SERIES_URL = "https://etfiq.com/data/series/{ticker}.json"
LICENSE_URL = "https://etfiq.com/license/"
ATTRIBUTION = "ETFIQ (etfiq.com)"

# Frozen pilot universe. Missing symbols remain missing; they are never assigned zero flow/return.
TICKERS = (
    "SPY", "QQQ", "IWM", "DIA", "IVV", "VOO", "EFA", "EEM",
    "TLT", "IEF", "HYG", "LQD", "GLD", "XLF", "XLK", "XLE",
    "XLI", "XLV", "XLY", "XLP", "XLU", "XLB", "VNQ", "SMH",
)


def utc_now() -> dt.datetime:
    return dt.datetime.now(dt.timezone.utc)


def iso_utc(value: dt.datetime) -> str:
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError("timezone-aware datetime required")
    return value.astimezone(dt.timezone.utc).isoformat().replace("+00:00", "Z")


def parse_date(value: Any, field: str) -> dt.date:
    if not isinstance(value, str) or not value:
        raise ValueError(f"{field} must be an ISO date string")
    try:
        return dt.date.fromisoformat(value[:10])
    except ValueError as exc:
        raise ValueError(f"{field} is not a valid ISO date: {value!r}") from exc


def finite_number(value: Any, field: str, *, required: bool = True) -> float | None:
    if value is None and not required:
        return None
    if isinstance(value, bool):
        raise ValueError(f"{field} must be numeric, not boolean")
    try:
        result = float(value)
    except (TypeError, ValueError) as exc:
        if not required:
            return None
        raise ValueError(f"{field} must be numeric") from exc
    if not math.isfinite(result):
        raise ValueError(f"{field} must be finite")
    return result


def validate_etfiq_citation(payload: dict[str, Any], *, require_tri: bool = False, require_etfiq_computed_file: bool = False) -> dict[str, Any]:
    cite = payload.get("cite")
    if not isinstance(cite, dict) or cite.get("publisher") != "ETFIQ":
        raise ValueError("missing ETFIQ publisher citation")
    license_text = str(cite.get("license_text") or "")
    if "free to use with attribution" not in license_text.lower():
        raise ValueError("ETFIQ attribution licence text not present")
    if require_etfiq_computed_file and cite.get("class") != "ETFIQ-computed":
        raise ValueError("daily flow file is not classified as ETFIQ-computed")
    if require_tri:
        etfiq_fields = cite.get("etfiq_fields") or []
        if "tri" not in etfiq_fields:
            raise ValueError("tri is not identified as an ETFIQ-computed field")
        # The vendor close is intentionally excluded from all outputs.
        if "close" not in (cite.get("vendor_fields") or []):
            raise ValueError("expected vendor close field classification is absent")
    return cite


def last_completed_xnys_session(now: dt.datetime) -> str:
    if now.tzinfo is None or now.utcoffset() is None:
        raise ValueError("now must be timezone-aware")
    try:
        import exchange_calendars as xc
    except ImportError as exc:
        raise RuntimeError("exchange-calendars is required for XNYS session gating") from exc

    calendar = xc.get_calendar("XNYS")
    start = (now.date() - dt.timedelta(days=20)).isoformat()
    end = now.date().isoformat()
    sessions = calendar.sessions_in_range(start, end)
    for session in reversed(list(sessions)):
        close = calendar.session_close(session)
        close_dt = close.to_pydatetime() if hasattr(close, "to_pydatetime") else close
        if close_dt.tzinfo is None:
            close_dt = close_dt.replace(tzinfo=dt.timezone.utc)
        if close_dt.astimezone(dt.timezone.utc) <= now.astimezone(dt.timezone.utc):
            return session.date().isoformat()
    raise RuntimeError("no completed XNYS session found in the lookback window")


def fetch_json(url: str) -> tuple[dict[str, Any], dict[str, Any]]:
    requested_at = utc_now()
    request = urllib.request.Request(
        url,
        headers={
            "Accept": "application/json",
            "Cache-Control": "no-cache",
            "User-Agent": "SmartMoneyResearch-Phase779/1.0 (+https://github.com/jafelix81/NuevaEstrategia)",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=40) as response:
            body = response.read()
            received_at = utc_now()
            status = int(getattr(response, "status", 200))
            headers = response.headers
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f"HTTP {exc.code} fetching {url}") from exc
    except Exception as exc:
        raise RuntimeError(f"request failed for {url}: {type(exc).__name__}: {exc}") from exc

    if status != 200:
        raise RuntimeError(f"unexpected HTTP status {status} for {url}")
    try:
        payload = json.loads(body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"non-UTF8 or invalid JSON from {url}") from exc
    if not isinstance(payload, dict):
        raise ValueError(f"JSON root must be an object: {url}")

    meta = {
        "url": url,
        "http_status": status,
        "requested_at_utc": iso_utc(requested_at),
        "first_seen_at_utc": iso_utc(received_at),
        "etag": headers.get("ETag"),
        "last_modified": headers.get("Last-Modified"),
        "content_type": headers.get("Content-Type"),
        "content_length_header": headers.get("Content-Length"),
        "response_bytes": len(body),
        "response_sha256": hashlib.sha256(body).hexdigest(),
    }
    return payload, meta


def classify_asof(as_of: str, last_completed_session: str) -> str:
    data_date = parse_date(as_of, "as_of")
    session_date = parse_date(last_completed_session, "last_completed_session")
    if data_date < session_date:
        return "STALE_AS_OF"
    if data_date > session_date:
        return "FUTURE_AS_OF"
    return "AS_OF_CURRENT"


def build_flow_snapshot(
    payload: dict[str, Any],
    *,
    last_completed_session: str,
    first_seen_at_utc: str,
    target_tickers: tuple[str, ...] = TICKERS,
) -> dict[str, Any]:
    cite = validate_etfiq_citation(payload, require_etfiq_computed_file=True)
    as_of_raw = payload.get("asOf") or cite.get("as_of")
    as_of = parse_date(as_of_raw, "flows.asOf").isoformat()
    freshness = classify_asof(as_of, last_completed_session)

    rows = payload.get("funds")
    if not isinstance(rows, list):
        raise ValueError("daily flows payload must contain a funds list")

    target = set(target_tickers)
    grouped: dict[str, list[dict[str, Any]]] = {ticker: [] for ticker in target_tickers}
    for row in rows:
        if not isinstance(row, dict):
            continue
        ticker = row.get("ticker")
        if ticker in target:
            grouped[ticker].append(row)

    selected: list[dict[str, Any]] = []
    missing: list[str] = []
    quarantined: list[dict[str, Any]] = []
    for ticker in target_tickers:
        matches = grouped[ticker]
        if not matches:
            missing.append(ticker)
            continue
        if len(matches) != 1:
            quarantined.append({"ticker": ticker, "reason": "DUPLICATE_TICKER_ROWS", "row_count": len(matches)})
            continue

        row = matches[0]
        if row.get("basis") != "daily":
            quarantined.append({"ticker": ticker, "reason": "NON_DAILY_BASIS"})
            continue
        if row.get("held") is True:
            quarantined.append({"ticker": ticker, "reason": "HELD_OUT_BY_PUBLISHER"})
            continue
        if row.get("status") != "ok":
            quarantined.append({"ticker": ticker, "reason": "PUBLISHER_STATUS_NOT_OK", "status": row.get("status")})
            continue

        try:
            # Persist only ETFIQ-computed flow fields. Do not read issuer-owned
            # starting-net-assets, NAV-date or share-count fields.
            flow_usd = finite_number(row.get("flowUsd"), "flowUsd")
            round_trip = finite_number(row.get("roundTripUsd"), "roundTripUsd", required=False)
            published_flow_pct = finite_number(
                row.get("flowPctOfStartNetAssets"), "flowPctOfStartNetAssets", required=False
            )
        except (ValueError, TypeError) as exc:
            quarantined.append({"ticker": ticker, "reason": "INVALID_ETFIQ_FLOW_FIELD", "detail": str(exc)})
            continue

        ex_round_trip_usd = None if round_trip is None else flow_usd - round_trip
        data_eligible = freshness == "AS_OF_CURRENT"
        selected.append({
            "ticker": ticker,
            "name": row.get("name"),
            "issuer": row.get("issuer"),
            "category": row.get("category"),
            "theme": row.get("theme"),
            "as_of": as_of,
            "first_seen_at_utc": first_seen_at_utc,
            "flow_usd": flow_usd,
            "round_trip_usd": round_trip,
            "flow_ex_round_trip_usd": ex_round_trip_usd,
            "flow_pct_of_start_aum_published": published_flow_pct,
            "held": False,
            "publisher_status": "ok",
            "data_eligible_for_prospective_feature": data_eligible,
            # No signal is emitted in this source-feasibility phase.
            "signal_eligible": False,
        })

    total = payload.get("total") if isinstance(payload.get("total"), dict) else {}
    return {
        "publisher": "ETFIQ",
        "license_url": LICENSE_URL,
        "attribution": ATTRIBUTION,
        "as_of": as_of,
        "last_completed_xnys_session": last_completed_session,
        "freshness": freshness,
        "first_seen_at_utc": first_seen_at_utc,
        "total_rows_in_snapshot": len(rows),
        "total_funds_reported": total.get("funds"),
        "funds_published": payload.get("fundsPublished"),
        "funds_not_read": payload.get("fundsNotRead"),
        "total_flow_usd": total.get("flowUsd"),
        "held_funds": total.get("heldFunds"),
        "target_universe_count": len(target_tickers),
        "target_rows_valid": len(selected),
        "target_rows_missing": missing,
        "target_rows_quarantined": quarantined,
        "rows": selected,
        "signal_count": 0,
    }


def extract_tri_points(payload: dict[str, Any]) -> list[dict[str, Any]]:
    candidates: list[list[dict[str, Any]]] = []

    def date_value(item: dict[str, Any]) -> Any:
        return item.get("date", item.get("d"))

    def walk(node: Any) -> None:
        if isinstance(node, dict):
            dates = node.get("dates")
            tri_values = node.get("tri")
            if isinstance(dates, list) and isinstance(tri_values, list) and len(dates) == len(tri_values):
                candidates.append([{"date": d, "tri": v} for d, v in zip(dates, tri_values)])
            for value in node.values():
                walk(value)
        elif isinstance(node, list):
            records = [
                item for item in node
                if isinstance(item, dict) and date_value(item) is not None and "tri" in item
            ]
            if records:
                candidates.append(records)
            for item in node:
                walk(item)

    walk(payload)
    if not candidates:
        raise ValueError("no date/tri point collection found in ETFIQ series response")

    raw_points = max(candidates, key=len)
    points: list[dict[str, Any]] = []
    seen: set[str] = set()
    for item in raw_points:
        day = parse_date(date_value(item), "series point date").isoformat()
        if day in seen:
            raise ValueError(f"duplicate TRI date: {day}")
        seen.add(day)
        tri = finite_number(item.get("tri"), "tri")
        if tri is None or tri <= 0:
            raise ValueError(f"TRI must be positive for {day}")
        points.append({"date": day, "tri": tri})

    points.sort(key=lambda item: item["date"])
    return points


def build_series_snapshot(
    ticker: str,
    payload: dict[str, Any],
    response_meta: dict[str, Any],
    *,
    last_completed_session: str,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    cite = validate_etfiq_citation(payload, require_tri=True)
    as_of_raw = payload.get("asOf") or cite.get("as_of")
    as_of = parse_date(as_of_raw, "series.asOf").isoformat()
    freshness = classify_asof(as_of, last_completed_session)
    points = extract_tri_points(payload)

    declared_count = payload.get("count")
    count_match = None if declared_count is None else int(declared_count) == len(points)
    declared_first = payload.get("first")
    declared_last = payload.get("last")
    if declared_first and parse_date(declared_first, "series.first").isoformat() != points[0]["date"]:
        raise ValueError(f"{ticker}: first-date metadata does not match TRI points")
    if declared_last and parse_date(declared_last, "series.last").isoformat() != points[-1]["date"]:
        raise ValueError(f"{ticker}: last-date metadata does not match TRI points")

    summary = {
        "ticker": ticker,
        "url": response_meta["url"],
        "as_of": as_of,
        "freshness": freshness,
        "first_seen_at_utc": response_meta["first_seen_at_utc"],
        "response_sha256": response_meta["response_sha256"],
        "response_bytes": response_meta["response_bytes"],
        "http_status": response_meta.get("http_status"),
        "etag": response_meta.get("etag"),
        "last_modified": response_meta.get("last_modified"),
        "content_type": response_meta.get("content_type"),
        "tri_point_count": len(points),
        "first_point_date": points[0]["date"],
        "last_point_date": points[-1]["date"],
        "declared_count": declared_count,
        "declared_count_matches": count_match,
        "vendor_close_excluded": True,
        "tri_license_class": "ETFIQ-computed; free with attribution",
        "signal_eligible": False,
    }
    vintage_rows = [
        {
            "ticker": ticker,
            "date": point["date"],
            "tri": point["tri"],
            "known_at_utc": response_meta["first_seen_at_utc"],
            "source_id": "ETFIQ:/data/series/" + ticker.lower() + ".json",
            "source_sha256": response_meta["response_sha256"],
            "source_as_of": as_of,
            "attribution": ATTRIBUTION,
        }
        for point in points
    ]
    return summary, vintage_rows


def build_index_summary(payload: dict[str, Any], last_completed_session: str) -> dict[str, Any]:
    cite = validate_etfiq_citation(payload)
    as_of = parse_date(payload.get("asOf") or cite.get("as_of"), "flow_index.asOf").isoformat()
    daily = payload.get("daily") if isinstance(payload.get("daily"), dict) else {}
    coverage = payload.get("coverage") if isinstance(payload.get("coverage"), dict) else {}
    coverage_daily = coverage.get("daily") if isinstance(coverage.get("daily"), dict) else {}
    return {
        "as_of": as_of,
        "freshness": classify_asof(as_of, last_completed_session),
        "daily_funds_index": daily.get("funds"),
        "daily_assets_pct_index": daily.get("assetsPct"),
        "daily_funds_coverage": coverage_daily.get("funds"),
        "daily_assets_pct_coverage": coverage_daily.get("assetsPct"),
        "universe_funds": (coverage.get("universe") or {}).get("funds") if isinstance(coverage.get("universe"), dict) else None,
        "monthly_funds": (payload.get("monthly") or {}).get("funds") if isinstance(payload.get("monthly"), dict) else None,
    }


def run_live(output_dir: pathlib.Path) -> dict[str, Any]:
    capture_started = utc_now()
    last_completed = last_completed_xnys_session(capture_started)

    flow_payload, flow_meta = fetch_json(FLOW_URL)
    flow_snapshot = build_flow_snapshot(
        flow_payload,
        last_completed_session=last_completed,
        first_seen_at_utc=flow_meta["first_seen_at_utc"],
    )

    index_payload, index_meta = fetch_json(FLOW_INDEX_URL)
    index_summary = build_index_summary(index_payload, last_completed)

    series_summaries: list[dict[str, Any]] = []
    tri_rows: list[dict[str, Any]] = []
    series_errors: list[dict[str, str]] = []
    for ticker in TICKERS:
        url = SERIES_URL.format(ticker=ticker.lower())
        try:
            payload, meta = fetch_json(url)
            summary, rows = build_series_snapshot(
                ticker, payload, meta, last_completed_session=last_completed
            )
            series_summaries.append(summary)
            tri_rows.extend(rows)
        except Exception as exc:
            series_errors.append({"ticker": ticker, "url": url, "error": f"{type(exc).__name__}: {exc}"})

    if not series_summaries:
        raise RuntimeError("no ETFIQ TRI series could be validated")

    # The latest flow file may lag the latest completed XNYS session. Such rows are recorded,
    # but no feature or signal is made eligible until the as-of date catches up.
    flow_count = int(flow_snapshot["total_funds_reported"] or 0)
    index_count = int(index_summary["daily_funds_index"] or 0)
    coverage_gap = index_count - flow_count
    rows_array_count = int(flow_snapshot["total_rows_in_snapshot"])
    published_count = int(flow_snapshot["funds_published"] or 0)
    not_read_count = int(flow_snapshot["funds_not_read"] or 0)
    published_minus_not_read_minus_snapshot = published_count - not_read_count - flow_count
    rows_array_minus_declared_total = rows_array_count - flow_count
    published_minus_not_read_minus_rows_array = published_count - not_read_count - rows_array_count
    index_minus_rows_array = index_count - rows_array_count

    capture_completed = utc_now()
    capture_id = capture_completed.strftime("%Y%m%dT%H%M%SZ")
    output_dir.mkdir(parents=True, exist_ok=True)

    flow_output = {
        "cite": {
            "publisher": "ETFIQ",
            "page": "https://etfiq.com/flows/",
            "license": LICENSE_URL,
            "license_text": "Computed by ETFIQ. Free to use with attribution: ETFIQ (etfiq.com).",
            "fields_note": "Only ETFIQ-computed flowUsd, roundTripUsd, flowPctOfStartNetAssets and ETFIQ labels are retained; issuer-published starting net assets, NAV dates and share counts, plus project-derived metrics requiring those fields, are excluded.",
            "attribution": ATTRIBUTION,
        },
        "capture": flow_meta,
        "flow_index_capture": index_meta,
        "index_summary": index_summary,
        "flow_snapshot": flow_snapshot,
    }
    flow_path = output_dir / f"etfiq_flow_snapshot_{capture_id}.json"
    flow_path.write_text(json.dumps(flow_output, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    tri_path = output_dir / f"etfiq_tri_vintages_{capture_id}.csv.gz"
    fieldnames = [
        "ticker", "date", "tri", "known_at_utc", "source_id",
        "source_sha256", "source_as_of", "attribution",
    ]
    with gzip.open(tri_path, "wt", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(tri_rows)

    manifest = {
        "phase": 779,
        "capture_id": capture_id,
        "capture_started_at_utc": iso_utc(capture_started),
        "capture_completed_at_utc": iso_utc(capture_completed),
        "last_completed_xnys_session": last_completed,
        "publisher": "ETFIQ",
        "attribution": ATTRIBUTION,
        "license_url": LICENSE_URL,
        "public_data_access": "no account, API key, email, vendor contact or purchase",
        "allowed_fields_only": {
            "flows": "ETFIQ-computed flowUsd, roundTripUsd, flowPctOfStartNetAssets and ETFIQ labels; round-trip-excluded USD is computed only from ETFIQ flowUsd and roundTripUsd",
            "series": "tri only; ETFIQ-computed total return index",
            "excluded": ["vendor close (Tiingo)", "raw issuer files", "issuer-published net-assets, NAV-date and share-count fields", "project-derived metrics requiring issuer-owned inputs"],
        },
        "flow": {
            "url": FLOW_URL,
            "as_of": flow_snapshot["as_of"],
            "freshness": flow_snapshot["freshness"],
            "response_sha256": flow_meta["response_sha256"],
            "response_bytes": flow_meta["response_bytes"],
            "first_seen_at_utc": flow_meta["first_seen_at_utc"],
            "valid_target_rows": flow_snapshot["target_rows_valid"],
            "missing_target_tickers": flow_snapshot["target_rows_missing"],
            "quarantined_target_rows": flow_snapshot["target_rows_quarantined"],
            "signal_count": 0,
        },
        "flow_index": {
            "url": FLOW_INDEX_URL,
            "as_of": index_summary["as_of"],
            "freshness": index_summary["freshness"],
            "response_sha256": index_meta["response_sha256"],
            "response_bytes": index_meta["response_bytes"],
            "daily_funds_index": index_count,
            "latest_snapshot_declared_total_funds": flow_count,
            "latest_snapshot_array_rows": rows_array_count,
            "index_minus_declared_total_funds": coverage_gap,
            "index_minus_array_rows": index_minus_rows_array,
            "array_rows_minus_declared_total": rows_array_minus_declared_total,
            "published_minus_not_read_minus_declared_total": published_minus_not_read_minus_snapshot,
            "published_minus_not_read_minus_array_rows": published_minus_not_read_minus_rows_array,
            "daily_assets_pct_index": index_summary["daily_assets_pct_index"],
        },
        "tri_series": series_summaries,
        "tri_series_errors": series_errors,
        "tri_vintage_csv": tri_path.name,
        "tri_vintage_rows": len(tri_rows),
        "non_claims": [
            "No historical first-public timestamp is inferred from the provider as-of date.",
            "Collector first-seen is a conservative project knowledge bound, not proof of exact public-release time.",
            "No strategy signal, backtest, alpha, OOS result or production change is generated.",
            "No missing ETF flow or TRI value is imputed as zero.",
            "The flow dataset's daily coverage is incomplete and may vary by date.",
        ],
    }
    manifest_path = output_dir / f"etfiq_manifest_{capture_id}.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    print(json.dumps({
        "capture_id": capture_id,
        "last_completed_xnys_session": last_completed,
        "flow_as_of": flow_snapshot["as_of"],
        "flow_freshness": flow_snapshot["freshness"],
        "valid_target_flows": flow_snapshot["target_rows_valid"],
        "missing_target_flows": len(flow_snapshot["target_rows_missing"]),
        "quarantined_target_flows": len(flow_snapshot["target_rows_quarantined"]),
        "flow_index_funds": index_count,
        "latest_snapshot_declared_total_funds": flow_count,
        "latest_snapshot_array_rows": rows_array_count,
        "index_minus_declared_total_funds": coverage_gap,
        "index_minus_array_rows": index_minus_rows_array,
        "array_rows_minus_declared_total": rows_array_minus_declared_total,
        "published_minus_not_read_minus_declared_total": published_minus_not_read_minus_snapshot,
        "published_minus_not_read_minus_array_rows": published_minus_not_read_minus_rows_array,
        "tri_series_validated": len(series_summaries),
        "tri_series_failed": len(series_errors),
        "tri_vintage_rows": len(tri_rows),
        "signal_count": 0,
        "output_files": [flow_path.name, tri_path.name, manifest_path.name],
    }, indent=2))
    return manifest


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Phase 779 ETFIQ public ETF-flow/TRI source pilot")
    parser.add_argument("--live", action="store_true", help="fetch public ETFIQ JSON endpoints")
    parser.add_argument("--output-dir", default="research/phase779_output")
    args = parser.parse_args(argv)
    if not args.live:
        parser.error("only --live is supported")
    try:
        run_live(pathlib.Path(args.output_dir))
    except Exception as exc:
        print(f"PHASE779_ERROR: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
