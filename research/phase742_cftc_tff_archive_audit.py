#!/usr/bin/env python3
"""Phase 742: public CFTC TFF archive integrity and 2016 overlap audit.

Downloads only official CFTC public ZIP archives. No model feature or backtest.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import re
import time
import urllib.request
import zipfile
from datetime import date
from pathlib import Path
from typing import Any

CFTC_ARCHIVE_INDEX = "https://www.cftc.gov/MarketReports/CommitmentsofTraders/HistoricalCompressed/index.htm"


def build_archives() -> dict[str, dict[str, str]]:
    """Build the complete public TFF archive catalog shown by the CFTC index.

    The 2010 files start on July 20, 2010. Annual files are published for
    2011-2026. The 2006-2016 aggregate supplies the earlier historical span.
    Futures-only and futures-and-options-combined remain distinct products.
    """
    result: dict[str, dict[str, str]] = {}
    products = (
        ("futures_only", "fut_fin_txt", "fin_fut_txt"),
        ("futures_and_options_combined", "com_fin_txt", "fin_com_txt"),
    )
    for format_name, annual_prefix, aggregate_prefix in products:
        result[f"tff_{format_name}_2006_2016"] = {
            "url": f"https://www.cftc.gov/files/dea/history/{aggregate_prefix}_2006_2016.zip",
            "format": format_name,
            "period": "2006-2016",
        }
        result[f"tff_{format_name}_2010_start"] = {
            "url": f"https://www.cftc.gov/files/dea/history/{annual_prefix}_2010.zip",
            "format": format_name,
            "period": "2010-07-20 onward",
        }
        for year in range(2011, 2027):
            result[f"tff_{format_name}_{year}"] = {
                "url": f"https://www.cftc.gov/files/dea/history/{annual_prefix}_{year}.zip",
                "format": format_name,
                "period": str(year),
            }
    return result


ARCHIVES = build_archives()
USER_AGENT = "Mozilla/5.0 (compatible; NuevaEstrategia-CFTC-TFF-Audit/1.0)"
KEY_ALIASES = {
    "report_date": ("report_date_as_yyyy_mm_dd", "report_date_as_mm_dd_yyyy", "as_of_date_in_form_yymmdd"),
    "market_code": ("cftc_contract_market_code",),
    "market_name": ("market_and_exchange_names", "contract_market_name"),
}


def normalize_header(value: str) -> str:
    value = value.lstrip("\ufeff").strip().lower()
    return re.sub(r"[^a-z0-9]+", "_", value).strip("_")


def normalize_value(value: str) -> str:
    # Preserve identifiers exactly; numeric canonicalization is applied only
    # to non-key columns during overlap comparison.
    return (value or "").strip()


def canonical_cell(value: str, column: str) -> str:
    value = (value or "").strip()
    if column == "report_date_as_yyyy_mm_dd":
        return parse_date(value)
    if column in {"cftc_contract_market_code", "market_and_exchange_names", "contract_market_name", "id"}:
        return value
    if value in {"", ".", "N/A", "NA"}:
        return ""
    compact = value.replace(",", "")
    try:
        number = float(compact)
        if number.is_integer():
            return str(int(number))
        return format(number, ".12g")
    except ValueError:
        return value


def parse_date(value: str) -> str:
    value = (value or "").strip()
    if not value:
        return ""
    candidate = value.split()[0]
    if len(candidate) >= 10 and candidate[4:5] == "-":
        candidate = candidate[:10]
    try:
        return date.fromisoformat(candidate).isoformat()
    except ValueError:
        for fmt in ("%m/%d/%Y", "%m/%d/%y", "%y%m%d", "%Y%m%d"):
            try:
                from datetime import datetime
                return datetime.strptime(candidate, fmt).date().isoformat()
            except ValueError:
                pass
    return ""


def parse_csv_text(text: str) -> tuple[list[str], list[dict[str, str]]]:
    sample = text[:8192]
    try:
        dialect = csv.Sniffer().sniff(sample, delimiters=",|\t;")
        delimiter = dialect.delimiter
    except csv.Error:
        delimiter = ","
    reader = csv.DictReader(io.StringIO(text), delimiter=delimiter)
    if not reader.fieldnames:
        raise ValueError("Archive text has no CSV header")
    headers = [normalize_header(x or "") for x in reader.fieldnames]
    if len(headers) != len(set(headers)) or any(not x for x in headers):
        raise ValueError("Archive header has blank or duplicate normalized columns")
    rows = []
    for raw in reader:
        if not raw or not any((v or "").strip() for v in raw.values()):
            continue
        rows.append({normalize_header(k or ""): normalize_value(v or "") for k, v in raw.items() if k})
    return headers, rows


def locate_key_columns(headers: list[str]) -> dict[str, str]:
    def pick(candidates: tuple[str, ...]) -> str | None:
        return next((x for x in candidates if x in headers), None)
    result = {
        "report_date": pick(KEY_ALIASES["report_date"]),
        "market_code": pick(KEY_ALIASES["market_code"]),
        "market_name": pick(KEY_ALIASES["market_name"]),
    }
    if not result["report_date"] or not result["market_code"] or not result["market_name"]:
        raise ValueError(f"Missing required TFF key columns: {result}")
    return result


def audit_rows(name: str, spec: dict[str, str], headers: list[str], rows: list[dict[str, str]]) -> dict[str, Any]:
    keys = locate_key_columns(headers)
    dates, codes, names = [], set(), set()
    key_counts: dict[tuple[str, str], int] = {}
    date_columns = [
        c for c in ("report_date_as_yyyy_mm_dd", "report_date_as_mm_dd_yyyy", "as_of_date_in_form_yymmdd")
        if c in headers
    ]
    date_crosscheck_rows = date_crosscheck_mismatches = 0
    bad_date = missing_code = 0
    row_by_key: dict[tuple[str, str], dict[str, str]] = {}
    for row in rows:
        d = parse_date(row.get(keys["report_date"], ""))
        if len(date_columns) > 1:
            parsed_dates = [parse_date(row.get(c, "")) for c in date_columns]
            if all(parsed_dates):
                date_crosscheck_rows += 1
                if len(set(parsed_dates)) > 1:
                    date_crosscheck_mismatches += 1
        code = row.get(keys["market_code"], "").strip()
        market = row.get(keys["market_name"], "").strip()
        if not d:
            bad_date += 1
            continue
        if not code:
            missing_code += 1
            continue
        dates.append(d)
        codes.add(code)
        names.add(market)
        # CFTC contract market code is the stable market identifier. Keep
        # the display name as a comparable field, not part of the primary key.
        key = (d, code)
        key_counts[key] = key_counts.get(key, 0) + 1
        row_by_key[key] = row
    duplicate_keys = sum(1 for n in key_counts.values() if n > 1)
    schema_hash = hashlib.sha256("\n".join(headers).encode("utf-8")).hexdigest()
    return {
        "name": name,
        "url": spec["url"],
        "format": spec["format"],
        "period": spec["period"],
        "row_count": len(rows),
        "valid_key_row_count": len(dates),
        "report_date_column": keys["report_date"],
        "date_crosscheck_columns": date_columns,
        "date_crosscheck_rows": date_crosscheck_rows,
        "date_crosscheck_mismatches": date_crosscheck_mismatches,
        "bad_date_rows": bad_date,
        "missing_market_code_rows": missing_code,
        "unique_report_dates": len(set(dates)),
        "min_report_date": min(dates) if dates else None,
        "max_report_date": max(dates) if dates else None,
        "unique_market_codes": len(codes),
        "unique_market_names": len(names),
        "duplicate_report_date_market_keys": duplicate_keys,
        "column_count": len(headers),
        "columns": headers,
        "schema_sha256": schema_hash,
        "_rows_by_key": row_by_key,
        "_duplicate_keys": {key for key, count in key_counts.items() if count > 1},
    }


def download(url: str, destination: Path, attempts: int = 3) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    last_error = None
    for attempt in range(attempts):
        try:
            request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(request, timeout=120) as response:
                data = response.read()
            if len(data) < 100:
                raise ValueError(f"Suspiciously small archive: {len(data)} bytes")
            destination.write_bytes(data)
            return
        except Exception as exc:
            last_error = exc
            if attempt + 1 < attempts:
                time.sleep(2 ** attempt)
    raise RuntimeError(f"Could not download {url}: {last_error}")


def read_zip(path: Path) -> tuple[list[str], list[dict[str, str]], list[dict[str, Any]]]:
    with zipfile.ZipFile(path) as archive:
        bad_member = archive.testzip()
        if bad_member:
            raise ValueError(f"ZIP CRC failure in {bad_member}")
        members = []
        text_members = [
            x for x in archive.infolist()
            if not x.is_dir() and x.filename.lower().endswith((".txt", ".csv"))
        ]
        if not text_members:
            raise ValueError(f"No .txt/.csv members in {path.name}")
        combined_rows: list[dict[str, str]] = []
        base_headers: list[str] | None = None
        for member in text_members:
            raw = archive.read(member)
            try:
                text = raw.decode("utf-8-sig")
            except UnicodeDecodeError:
                text = raw.decode("latin-1")
            headers, rows = parse_csv_text(text)
            if base_headers is None:
                base_headers = headers
            elif headers != base_headers:
                raise ValueError(f"Schema differs between members inside {path.name}")
            combined_rows.extend(rows)
            members.append({"name": member.filename, "size_bytes": member.file_size, "row_count": len(rows)})
        return base_headers or [], combined_rows, members


def compare_overlap(
    left: dict[str, Any],
    right: dict[str, Any],
    start_date: str,
    end_date: str,
) -> dict[str, Any]:
    left_rows = left["_rows_by_key"]
    right_rows = right["_rows_by_key"]
    left_keys = {k for k in left_rows if start_date <= k[0] <= end_date}
    right_keys = {k for k in right_rows if start_date <= k[0] <= end_date}
    left_duplicates = {k for k in left["_duplicate_keys"] if start_date <= k[0] <= end_date}
    right_duplicates = {k for k in right["_duplicate_keys"] if start_date <= k[0] <= end_date}
    common = sorted(left_keys & right_keys)
    common_cols = sorted(set(left["columns"]) & set(right["columns"]))
    compare_cols = [x for x in common_cols if x != "id"]
    raw_position_columns = [
        c for c in compare_cols
        if c == "open_interest_all" or c.endswith(("_positions_long_all", "_positions_short_all", "_positions_spread_all"))
    ]
    change_columns = [c for c in compare_cols if c.startswith("change_in_")]
    derived_metric_columns = [c for c in compare_cols if c.startswith(("pct_of_oi_", "conc_"))]
    mismatch_rows = mismatch_cells = 0
    raw_mismatch_cells = change_mismatch_cells = 0
    derived_mismatch_cells = other_mismatch_cells = 0
    derived_mismatch_fields = set()
    for key in common:
        row_mismatch = False
        for col in compare_cols:
            if canonical_cell(left_rows[key].get(col, ""), col) != canonical_cell(right_rows[key].get(col, ""), col):
                mismatch_cells += 1
                if col in raw_position_columns:
                    raw_mismatch_cells += 1
                elif col in change_columns:
                    change_mismatch_cells += 1
                elif col in derived_metric_columns:
                    derived_mismatch_cells += 1
                    derived_mismatch_fields.add(col)
                else:
                    other_mismatch_cells += 1
                row_mismatch = True
        if row_mismatch:
            mismatch_rows += 1
    return {
        "left": left["name"],
        "right": right["name"],
        "date_range": [start_date, end_date],
        "left_key_count": len(left_keys),
        "right_key_count": len(right_keys),
        "common_key_count": len(common),
        "left_only_keys": len(left_keys - right_keys),
        "right_only_keys": len(right_keys - left_keys),
        "common_columns_compared": len(compare_cols),
        "raw_position_columns_compared": len(raw_position_columns),
        "change_columns_compared": len(change_columns),
        "derived_metric_columns_compared": len(derived_metric_columns),
        "schema_identical": left["columns"] == right["columns"],
        "left_duplicate_report_date_market_keys": len(left_duplicates),
        "right_duplicate_report_date_market_keys": len(right_duplicates),
        "value_mismatch_rows": mismatch_rows,
        "value_mismatch_cells": mismatch_cells,
        "raw_position_mismatch_cells": raw_mismatch_cells,
        "change_mismatch_cells": change_mismatch_cells,
        "derived_metric_mismatch_cells": derived_mismatch_cells,
        "derived_metric_mismatch_fields": sorted(derived_mismatch_fields),
        "other_mismatch_cells": other_mismatch_cells,
        "exact_raw_position_overlap_match": (
            left_keys == right_keys and raw_mismatch_cells == 0
            and not left_duplicates and not right_duplicates
            and len(raw_position_columns) >= 10
        ),
        "exact_overlap_match": (
            left_keys == right_keys and mismatch_rows == 0
            and not left_duplicates and not right_duplicates
            and len(compare_cols) >= 10
        ),
    }

def run_audit(download_dir: Path) -> dict[str, Any]:
    summaries: dict[str, dict[str, Any]] = {}
    for name, spec in ARCHIVES.items():
        path = download_dir / f"{name}.zip"
        print(f"Downloading {name}: {spec['url']}")
        download(spec["url"], path)
        headers, rows, members = read_zip(path)
        summary = audit_rows(name, spec, headers, rows)
        if summary["valid_key_row_count"] != summary["row_count"]:
            raise ValueError(
                f"{name}: {summary['bad_date_rows']} bad dates and "
                f"{summary['missing_market_code_rows']} missing market codes"
            )
        if summary["date_crosscheck_mismatches"]:
            raise ValueError(
                f"{name}: {summary['date_crosscheck_mismatches']} rows disagree across report-date columns"
            )
        summary["zip_size_bytes"] = path.stat().st_size
        summary["zip_sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
        summary["members"] = members
        summaries[name] = summary

    overlaps: dict[str, dict[str, Any]] = {}
    for format_name in ("futures_only", "futures_and_options_combined"):
        aggregate = summaries[f"tff_{format_name}_2006_2016"]
        for year in range(2010, 2017):
            annual_key = (
                f"tff_{format_name}_2010_start" if year == 2010
                else f"tff_{format_name}_{year}"
            )
            start_date = "2010-07-20" if year == 2010 else f"{year}-01-01"
            overlaps[f"{format_name}_aggregate_vs_{year}"] = compare_overlap(
                aggregate, summaries[annual_key], start_date, f"{year}-12-31"
            )
    schema_variants: dict[str, list[str]] = {}
    for name, summary in summaries.items():
        schema_variants.setdefault(summary["schema_sha256"], []).append(name)
    public_summaries = {
        name: {k: v for k, v in summary.items() if not k.startswith("_")}
        for name, summary in summaries.items()
    }
    return {
        "phase": 742,
        "status": "COMPLETE_ARCHIVE_INTEGRITY_AUDIT",
        "audit_date": "2026-11-30",
        "source": "Official CFTC Historical Compressed TFF archives",
        "source_index_url": CFTC_ARCHIVE_INDEX,
        "archive_count": len(public_summaries),
        "schema_variant_count": len(schema_variants),
        "schema_variants": {k: sorted(v) for k, v in sorted(schema_variants.items())},
        "archive_catalog": {
            "formats": ["futures_only", "futures_and_options_combined"],
            "aggregate_period": "2006-2016",
            "2010_start_date": "2010-07-20",
            "annual_years": list(range(2011, 2027)),
        },
        "archives": public_summaries,
        "overlap_checks": overlaps,
        "guardrails": {
            "futures_only_and_combined_kept_separate": True,
            "source_files_modified": False,
            "raw_rows_committed_to_repository": False,
            "revision_vintage_stability_proven": False,
            "historical_publication_timestamps_certified": False,
            "effective_pit_panel_created": False,
            "signal_eligible": False,
            "backtest_performed": False,
            "oos_performed": False,
            "bootstrap": 0,
            "loo": 0,
            "holdout_used": False,
            "signals_promoted": 0,
            "paid_data_spend_usd": 0,
            "baseline": "F80_TOP20_PARTIAL50_BASELINE_C20",
            "baseline_status": "FROZEN",
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--download-dir", type=Path, default=Path("cftc_tff_raw"))
    parser.add_argument("--output", type=Path, default=Path("cftc_tff_audit/summary.json"))
    args = parser.parse_args()
    summary = run_audit(args.download_dir)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
