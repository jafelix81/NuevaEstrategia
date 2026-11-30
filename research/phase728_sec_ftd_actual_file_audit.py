#!/usr/bin/env python3
"""Bounded actual-file audit for two public SEC fails-to-deliver ZIP files.

This is a parser/source-integrity gate only. FTD is an aggregate unsettled
balance, not daily short-sale flow, participant identity, or a directional
Smart Money signal. No returns or signals are computed.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import re
import time
import zipfile
import zlib
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

SAMPLE_FILES = {
    "2018a": "https://www.sec.gov/files/data/fails-deliver-data/cnsfails201801a.zip",
    "202610b": "https://www.sec.gov/files/data/fails-deliver-data/cnsfails202610b.zip",
}
EXPECTED_HEADER = [
    "SETTLEMENT DATE",
    "CUSIP",
    "SYMBOL",
    "QUANTITY (FAILS)",
    "DESCRIPTION",
    "PRICE",
]
REQUEST_DELAY_SECONDS = 0.50


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def resolve_sec_user_agent() -> str:
    """Reuse the repository's validated secret-first / Phase 401 contact fallback."""
    from research.phase616_sec_13dg_global_index_discovery import configure_user_agent

    return configure_user_agent()


def parse_settlement_date(value: str) -> str:
    raw = str(value or "").strip()
    for fmt in ("%Y%m%d", "%Y-%m-%d"):
        try:
            return datetime.strptime(raw, fmt).date().isoformat()
        except ValueError:
            pass
    raise ValueError(f"invalid_settlement_date:{raw!r}")


def parse_quantity(value: str) -> int:
    raw = re.sub(r"[,\s]", "", str(value or "").strip())
    if not raw:
        raise ValueError("blank_quantity")
    try:
        return int(raw)
    except ValueError as exc:
        raise ValueError(f"invalid_quantity:{value!r}") from exc


def parse_price(value: str) -> str | None:
    raw = re.sub(r"[$,\\s]", "", str(value or "").strip())
    if raw in ("", "."):
        return None
    try:
        return format(Decimal(raw).normalize(), "f")
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f"invalid_price:{value!r}") from exc


def parse_pipe_text(raw: bytes) -> dict[str, Any]:
    text = raw.decode("latin-1")
    reader = csv.reader(io.StringIO(text), delimiter="|")
    rows = [row for row in reader if any(str(value).strip() for value in row)]
    if not rows:
        raise ValueError("empty_ftd_text")
    header = [str(value).strip().upper() for value in rows[0]]
    if header != EXPECTED_HEADER:
        raise ValueError(f"unexpected_ftd_header:{header!r}")

    data_rows = 0
    trailer_rows = 0
    trailer_record_count: int | None = None
    trailer_total_quantity: int | None = None
    duplicate_trailer_rows = 0
    malformed_length = 0
    bad_dates = 0
    bad_quantities = 0
    bad_prices = 0
    missing_prices = 0
    negative_quantities = 0
    nonpositive_prices = 0
    missing_cusip = 0
    missing_ticker = 0
    total_quantity = 0
    exact_seen: set[tuple[str, ...]] = set()
    exact_duplicate_rows = 0
    key_counts: dict[tuple[str, str], int] = {}
    dates: list[str] = []
    symbols: set[str] = set()
    cusips: set[str] = set()
    cusip_lengths: dict[str, int] = {}
    valid_rows = 0

    for row in rows[1:]:
        if len(row) == 1:
            trailer = str(row[0]).strip()
            if trailer.startswith("Trailer record count "):
                trailer_rows += 1
                if trailer_record_count is not None:
                    duplicate_trailer_rows += 1
                else:
                    try:
                        trailer_record_count = int(trailer.rsplit(" ", 1)[1].replace(",", ""))
                    except ValueError:
                        malformed_length += 1
                continue
            if trailer.startswith("Trailer total quantity of shares "):
                trailer_rows += 1
                if trailer_total_quantity is not None:
                    duplicate_trailer_rows += 1
                else:
                    try:
                        trailer_total_quantity = int(trailer.rsplit(" ", 1)[1].replace(",", ""))
                    except ValueError:
                        malformed_length += 1
                continue
        if len(row) != 6:
            malformed_length += 1
            continue

        data_rows += 1
        normalized = tuple(str(value).strip() for value in row)
        if normalized in exact_seen:
            exact_duplicate_rows += 1
        exact_seen.add(normalized)

        try:
            quantity = parse_quantity(row[3])
        except ValueError:
            bad_quantities += 1
            quantity = None
        if quantity is not None:
            total_quantity += quantity
            if quantity < 0:
                negative_quantities += 1

        try:
            settlement_date = parse_settlement_date(row[0])
        except ValueError:
            bad_dates += 1
            settlement_date = None

        try:
            price_value = parse_price(row[5])
        except ValueError:
            bad_prices += 1
            price_value = None
        if price_value is None and str(row[5] or "").strip() in ("", "."):
            missing_prices += 1
        elif price_value is not None and Decimal(price_value) <= 0:
            nonpositive_prices += 1

        cusip = str(row[1] or "").strip().upper()
        symbol = str(row[2] or "").strip().upper()
        if not cusip:
            missing_cusip += 1
        else:
            cusips.add(cusip)
            cusip_lengths[str(len(cusip))] = cusip_lengths.get(str(len(cusip)), 0) + 1
        if not symbol:
            missing_ticker += 1
        else:
            symbols.add(symbol)

        if settlement_date:
            dates.append(settlement_date)
            if cusip:
                key_counts[(settlement_date, cusip)] = key_counts.get((settlement_date, cusip), 0) + 1
        if settlement_date and quantity is not None and not (
            price_value is None and str(row[5] or "").strip() not in ("", ".")
        ):
            valid_rows += 1

    trailer_count_matches = trailer_record_count == data_rows
    trailer_quantity_matches = trailer_total_quantity == total_quantity
    duplicate_key_groups = sum(1 for count in key_counts.values() if count > 1)
    duplicate_key_rows = sum(count for count in key_counts.values() if count > 1)
    ordered = dates == sorted(dates)
    reverse_ordered = dates == sorted(dates, reverse=True)
    status = (
        "PASS_SCHEMA_TYPES_AND_TRAILERS"
        if not any((
            malformed_length, bad_dates, bad_quantities, bad_prices, negative_quantities,
            exact_duplicate_rows, duplicate_key_groups, duplicate_trailer_rows,
        )) and trailer_count_matches and trailer_quantity_matches
        else "QUARANTINE_REQUIRES_TRAILER_OR_ROW_REVIEW"
    )
    return {
        "status": status,
        "header": header,
        "record_rows": data_rows,
        "valid_rows": valid_rows,
        "trailer_rows": trailer_rows,
        "trailer_record_count": trailer_record_count,
        "trailer_total_quantity": trailer_total_quantity,
        "parsed_total_quantity": total_quantity,
        "trailer_record_count_matches_data_rows": trailer_count_matches,
        "trailer_total_quantity_matches_data_rows": trailer_quantity_matches,
        "duplicate_trailer_rows": duplicate_trailer_rows,
        "malformed_record_length_rows": malformed_length,
        "invalid_settlement_date_rows": bad_dates,
        "invalid_quantity_rows": bad_quantities,
        "invalid_price_rows": bad_prices,
        "rows_missing_price": missing_prices,
        "negative_quantity_rows": negative_quantities,
        "nonpositive_price_rows": nonpositive_prices,
        "rows_missing_cusip": missing_cusip,
        "rows_missing_ticker": missing_ticker,
        "unique_cusips": len(cusips),
        "unique_symbols": len(symbols),
        "cusip_length_counts": dict(sorted(cusip_lengths.items())),
        "exact_duplicate_rows": exact_duplicate_rows,
        "duplicate_settlement_date_cusip_key_groups": duplicate_key_groups,
        "duplicate_settlement_date_cusip_key_rows": duplicate_key_rows,
        "settlement_date_min": min(dates) if dates else None,
        "settlement_date_max": max(dates) if dates else None,
        "settlement_dates_monotonic_ascending": ordered,
        "settlement_dates_monotonic_descending": reverse_ordered,
        "raw_rows_deduplicated": False,
    }

def parse_zip_bytes(payload: bytes) -> dict[str, Any]:
    with zipfile.ZipFile(io.BytesIO(payload)) as archive:
        members = [item for item in archive.infolist() if not item.is_dir()]
        if len(members) != 1:
            raise ValueError(f"unexpected_zip_member_count:{len(members)}")
        member = members[0]
        normalized_name = member.filename.replace("\\", "/")
        if normalized_name.startswith("/") or ".." in normalized_name.split("/"):
            raise ValueError("unsafe_zip_member_path")
        raw = archive.read(member)
    parsed = parse_pipe_text(raw)
    parsed["zip_member"] = member.filename
    parsed["uncompressed_bytes"] = len(raw)
    parsed["uncompressed_sha256"] = sha256_bytes(raw)
    return parsed


def download_file(url: str, user_agent: str, *, retries: int = 4) -> tuple[bytes, dict[str, Any]]:
    last_error: Exception | None = None
    for attempt in range(retries):
        request = Request(
            url,
            headers={
                "User-Agent": user_agent,
                "Accept": "application/zip,application/octet-stream,*/*",
                "Accept-Encoding": "identity",
            },
        )
        try:
            with urlopen(request, timeout=90) as response:
                payload = response.read()
                metadata = {
                    "requested_url": url,
                    "final_url": response.geturl(),
                    "http_status": getattr(response, "status", 200),
                    "content_type": response.headers.get("Content-Type"),
                    "content_encoding": response.headers.get("Content-Encoding"),
                    "content_length_header": response.headers.get("Content-Length"),
                    "etag": response.headers.get("ETag"),
                    "last_modified": response.headers.get("Last-Modified"),
                    "downloaded_bytes": len(payload),
                    "zip_sha256": sha256_bytes(payload),
                }
                return payload, metadata
        except HTTPError as exc:
            last_error = exc
            if exc.code == 404 or exc.code not in (403, 408, 429, 500, 502, 503, 504):
                raise
            retry_after = exc.headers.get("Retry-After") if exc.headers else None
            try:
                delay = float(retry_after) if retry_after else min(45.0, 2.0**attempt)
            except (TypeError, ValueError):
                delay = min(45.0, 2.0**attempt)
            time.sleep(delay)
        except (URLError, TimeoutError, OSError) as exc:
            last_error = exc
            time.sleep(min(30.0, 2.0**attempt))
    raise RuntimeError(f"SEC FTD download failed after retries: {url}: {last_error}")


def run_live_audit(output_dir: Path) -> dict[str, Any]:
    user_agent = resolve_sec_user_agent()
    raw_dir = output_dir / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)
    output_dir.mkdir(parents=True, exist_ok=True)
    observed_at = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    results: dict[str, Any] = {}

    for index, (label, url) in enumerate(SAMPLE_FILES.items()):
        if index:
            time.sleep(REQUEST_DELAY_SECONDS)
        try:
            payload, metadata = download_file(url, user_agent)
            (raw_dir / f"{label}.zip").write_bytes(payload)
            parsed = parse_zip_bytes(payload)
            results[label] = {**metadata, **parsed}
        except Exception as exc:
            results[label] = {
                "requested_url": url,
                "status": "DOWNLOAD_OR_PARSE_FAILURE",
                "error_type": type(exc).__name__,
                "error": str(exc)[:500],
            }

    statuses = [row.get("status") for row in results.values()]
    passed = len(results) == len(SAMPLE_FILES) and all(
        status == "PASS_SCHEMA_TYPES_AND_TRAILERS" for status in statuses
    )
    summary = {
        "phase": 729,
        "audit": "SEC_FTD_TWO_FILE_ACTUAL_SOURCE_AUDIT_TRAILER_SEMANTICS_RECHECK",
        "observed_at_utc": observed_at,
        "source": "SEC Fails-to-Deliver Data",
        "sample_files": results,
        "disposition": (
            "PASS_ACTUAL_FILE_SCHEMA_TYPE_AND_TRAILER_AUDIT_ONLY"
            if passed
            else "QUARANTINE_ACTUAL_FILE_TRAILER_OR_DUPLICATE_GRAIN_REVIEW_REQUIRED"
        ),
        "controls": {
            "raw_zip_files_retained_in_artifact": True,
            "raw_rows_deduplicated": False,
            "historical_active_universe_coverage_certified": False,
            "effective_dated_cusip_identity_certified": False,
            "exact_public_availability_certified": False,
            "settlement_date_used_as_knowledge_date": False,
            "ftd_interpreted_as_short_sale_flow": False,
            "directional_smart_money_signal_admitted": False,
            "return_data_inspected": False,
            "alpha_test_run": False,
            "chronological_oos_run": False,
            "bootstrap_run": False,
            "loo_run": False,
            "holdout_used": False,
            "f80_top20_partial50_baseline_c20_frozen": True,
            "vendor_contact": False,
            "data_purchase": False,
            "data_budget_usd": 0,
        },
        "limitations": {
            "ftd_quantity_is_aggregate_outstanding_balance_not_daily_flow": True,
            "ftd_can_arise_from_long_or_short_sales": True,
            "settlement_date_is_economic_date_not_knowledge_date": True,
            "historical_release_cadence_is_approximate_not_exact_pit": True,
            "fixed_335_symbol_overlap_is_not_historical_active_universe_coverage": True,
        },
    }
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "summary.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="Download the bounded two-file SEC sample.")
    parser.add_argument("--output-dir", type=Path, default=Path("phase728_sec_ftd_actual_file_audit"))
    args = parser.parse_args()
    if not args.live:
        parser.error("--live is required; offline parsing is exercised by unit tests.")
    summary = run_live_audit(args.output_dir)
    print(json.dumps(summary, indent=2, sort_keys=True))
    if summary["disposition"] != "PASS_ACTUAL_FILE_SCHEMA_TYPE_AND_TRAILER_AUDIT_ONLY":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
