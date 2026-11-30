"""Aggregate-only audit of SEC annual Investment Company Series/Class CSV snapshots.

The SEC annual files are dated snapshots, not an effective-dated security master.
This module never persists raw rows, names, addresses, or downloaded source bytes.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from research import phase616_sec_13dg_global_index_discovery as p616


SOURCE_PAGE = "https://www.sec.gov/data-research/sec-markets-data/investment-company-series-class-information"
UNIVERSE_PATH = Path("research/data/finra_regsho_daily_first_seen/frozen_universe_335_tickers.csv")
PHASE685_PATH = Path("research/phase685_sec_series_class_identity_mapping_pilot_2026-11-28.json")
PHASE686_PATH = Path("research/phase686_sec_f80_unmapped_symbol_identity_role_reconciliation_2026-11-28.json")
EXPECTED_UNIVERSE_GIT_BLOB = "7edbd62b4fb34a6123276e4ce45cb3c1c62479c7"
MAX_DOWNLOAD_BYTES = 30_000_000
REQUIRED_FIELDS = ("CIK", "SERIES_ID", "CLASS_ID", "CLASS_TICKER", "ORGANIZATION_TYPE")
HEADER_ALIASES = {
    "CIK": ("CIK", "CIKNUMBER"),
    "SERIES_ID": ("SERIESID",),
    "CLASS_ID": ("CLASSID",),
    "CLASS_TICKER": ("CLASSTICKER", "CLASSTICKERSYMBOL", "TICKER"),
    "ORGANIZATION_TYPE": ("ORGANIZATIONTYPE", "ENTITYORGTYPE", "ORGTYPE"),
    "REPORTING_FILE_NUMBER": ("REPORTINGFILENUMBER", "FILENO", "REPFILENUM"),
}

@dataclass(frozen=True)
class SnapshotSpec:
    year: int
    url: str
    published_date: str | None

SNAPSHOTS = (
    SnapshotSpec(2010, "https://www.sec.gov/files/investment/data/other/investment-company-series-and-class-information/investmentcompanyseriesclass2010.csv", None),
    SnapshotSpec(2011, "https://www.sec.gov/files/investment/data/other/investment-company-series-and-class-information/investment_company_series_class_2011.csv", None),
    SnapshotSpec(2012, "https://www.sec.gov/files/investment/data/other/investment-company-series-and-class-information/investment_company_series_class_2012.csv", None),
    SnapshotSpec(2013, "https://www.sec.gov/files/investment/data/other/investment-company-series-and-class-information/investment_company_series_class_2013.csv", "2013-06-14"),
    SnapshotSpec(2014, "https://www.sec.gov/files/investment/data/other/investment-company-series-and-class-information/investment_company_series_class_2014.csv", "2014-04-01"),
    SnapshotSpec(2015, "https://www.sec.gov/files/investment/data/other/investment-company-series-and-class-information/investment_company_series_class_2015.csv", "2015-09-25"),
    SnapshotSpec(2016, "https://www.sec.gov/files/investment/data/other/investment-company-series-and-class-information/investment_company_series_class.csv", "2016-09-23"),
    SnapshotSpec(2017, "https://www.sec.gov/files/investment/data/other/investment-company-series-and-class-information/investment_company_series_class_2017.csv", "2017-09-15"),
    SnapshotSpec(2018, "https://www.sec.gov/files/investment/data/other/investment-company-series-and-class-information/investment_company_series_class_2018.csv", "2018-07-23"),
    SnapshotSpec(2019, "https://www.sec.gov/files/investment/data/other/investment-company-series-and-class-information/investment_company_series_class_2019.csv", "2019-07-09"),
    SnapshotSpec(2020, "https://www.sec.gov/files/investment/data/other/investment-company-series-and-class-information/investment_company_series_class_2020.csv", "2020-07-13"),
    SnapshotSpec(2021, "https://www.sec.gov/files/investment/data/other/investment-company-series-and-class-information/investment_company_series_class_2021.csv", "2021-07-12"),
    SnapshotSpec(2022, "https://www.sec.gov/files/investment/data/other/investment-company-series-and-class-information/investment_company_series_class_2022.csv", "2022-06-27"),
    SnapshotSpec(2023, "https://www.sec.gov/files/investment/data/other/investment-company-series-class-information/investment_company_series_class_2023.csv", "2023-06-08"),
    SnapshotSpec(2024, "https://www.sec.gov/files/investment/data/other/investment-company-series-and-class-information/investment-company-series-class-2024.csv", "2024-06-05"),
    SnapshotSpec(2025, "https://www.sec.gov/files/investment/data/other/investment-company-series-class-information/investment-company-series-class-2025.csv", "2025-06-02"),
    SnapshotSpec(2026, "https://www.sec.gov/files/investment/data/other/investment-company-series-class-information/investment-company-series-class-2026.csv", "2026-06-01"),
)

def normalize_header(value: str) -> str:
    return re.sub(r"[^A-Z0-9]", "", (value or "").upper())

def normalize_cik(value: str) -> str:
    value = (value or "").strip()
    if not value:
        return ""
    if not value.isdigit() or len(value) > 10:
        return ""
    return value.zfill(10)

def normalize_ticker(value: str) -> str:
    return (value or "").strip().upper()

def parse_csv_snapshot(data: bytes, year: int) -> dict[str, Any]:
    if not data:
        raise ValueError(f"{year}: empty SEC CSV")
    try:
        text = data.decode("utf-8-sig")
        encoding = "utf-8-sig"
    except UnicodeDecodeError:
        text = data.decode("cp1252")
        encoding = "cp1252"

    stream = io.StringIO(text, newline="")
    reader = csv.reader(stream)
    header: list[str] | None = None
    normalized_headers: dict[str, str] = {}
    preamble_rows = 0
    resolved: dict[str, str] = {}
    for candidate in reader:
        candidate_map = {
            normalize_header(value): value
            for value in candidate
            if value is not None
        }
        candidate_resolved: dict[str, str] = {}
        for logical, aliases in HEADER_ALIASES.items():
            for alias in aliases:
                if alias in candidate_map:
                    candidate_resolved[logical] = candidate_map[alias]
                    break
        missing = [field for field in REQUIRED_FIELDS if field not in candidate_resolved]
        if not missing:
            header = candidate
            normalized_headers = candidate_map
            resolved = candidate_resolved
            break
        normalized_headers = candidate_map
        preamble_rows += 1
        if preamble_rows >= 10:
            break
    if header is None:
        missing = [field for field in REQUIRED_FIELDS if field not in resolved]
        raise ValueError(
            f"{year}: missing required SEC fields: {','.join(missing)}; "
            f"normalized headers: {sorted(normalized_headers)}"
        )

    rows: list[dict[str, str | None]] = []
    source_row_count = 0
    invalid_identity_rows = 0
    blank_ticker_rows = 0
    invalid_series_ids = 0
    invalid_class_ids = 0
    invalid_ciks = 0
    for values in reader:
        if not values or not any(str(value or "").strip() for value in values):
            continue
        source_row_count += 1
        raw = {
            name: values[index] if index < len(values) else ""
            for index, name in enumerate(header)
        }
        cik_raw = (raw.get(resolved["CIK"]) or "").strip()
        series_id = (raw.get(resolved["SERIES_ID"]) or "").strip().upper()
        class_id = (raw.get(resolved["CLASS_ID"]) or "").strip().upper()
        ticker = normalize_ticker(raw.get(resolved["CLASS_TICKER"]) or "")
        cik = normalize_cik(cik_raw)
        valid = True
        if not cik:
            invalid_ciks += 1
            valid = False
        if not re.fullmatch(r"S\d{9}", series_id):
            invalid_series_ids += 1
            valid = False
        if not re.fullmatch(r"C\d{9}", class_id):
            invalid_class_ids += 1
            valid = False
        if not ticker:
            blank_ticker_rows += 1
        if not valid:
            invalid_identity_rows += 1
            continue
        reporting_field = resolved.get("REPORTING_FILE_NUMBER")
        rows.append({
            "cik": cik,
            "series_id": series_id,
            "class_id": class_id,
            "ticker": ticker or None,
            "organization_type": (raw.get(resolved["ORGANIZATION_TYPE"]) or "").strip(),
            "reporting_file_number": (raw.get(reporting_field, "") or "").strip() if reporting_field else "",
        })

    class_groups: dict[str, set[tuple[str, str, str | None]]] = defaultdict(set)
    ticker_to_classes: dict[str, set[str]] = defaultdict(set)
    series_ids: set[str] = set()
    ciks: set[str] = set()
    for row in rows:
        class_groups[row["class_id"]].add((row["cik"], row["series_id"], row["ticker"]))
        series_ids.add(row["series_id"])
        ciks.add(row["cik"])
        if row["ticker"]:
            ticker_to_classes[row["ticker"]].add(row["class_id"])
    duplicate_class_ids = {k: v for k, v in class_groups.items() if len(v) > 1}
    class_id_counts = Counter(row["class_id"] for row in rows)
    duplicate_class_id_rows = sum(count - 1 for count in class_id_counts.values() if count > 1)
    duplicate_ticker_ids = {k: v for k, v in ticker_to_classes.items() if len(v) > 1}

    return {
        "year": year,
        "encoding": encoding,
        "header_preamble_rows": preamble_rows,
        "source_row_count": source_row_count,
        "valid_identity_row_count": len(rows),
        "invalid_identity_row_count": invalid_identity_rows,
        "invalid_cik_count": invalid_ciks,
        "invalid_series_id_count": invalid_series_ids,
        "invalid_class_id_count": invalid_class_ids,
        "blank_ticker_row_count": blank_ticker_rows,
        "unique_cik_count": len(ciks),
        "unique_series_id_count": len(series_ids),
        "unique_class_id_count": len(class_groups),
        "duplicate_class_id_extra_rows": duplicate_class_id_rows,
        "class_id_with_conflicting_identity_count": len(duplicate_class_ids),
        "ticker_with_multiple_class_ids_count": len(duplicate_ticker_ids),
        "rows": rows,
    }

def load_target_inputs(root: Path) -> tuple[list[str], list[dict[str, str]], list[dict[str, str]]]:
    universe_path = root / UNIVERSE_PATH
    universe_bytes = universe_path.read_bytes()
    # Verify the frozen Git blob identity, not merely a matching row count.
    git_blob = hashlib.sha1(b"blob " + str(len(universe_bytes)).encode("ascii") + b"\0" + universe_bytes).hexdigest()
    if git_blob != EXPECTED_UNIVERSE_GIT_BLOB:
        raise ValueError("Frozen 335-symbol universe Git blob changed")
    universe_text = universe_bytes.decode("utf-8-sig")
    symbols = list(csv.DictReader(io.StringIO(universe_text)))
    if not symbols or "Ticker" not in symbols[0]:
        raise ValueError("Frozen universe CSV schema is invalid")
    tickers = [normalize_ticker(row.get("Ticker", "")) for row in symbols]
    if any(not ticker for ticker in tickers) or len(tickers) != len(set(tickers)):
        raise ValueError("Frozen universe has blank or duplicate tickers")
    if len(tickers) != 335:
        raise ValueError(f"Expected 335 frozen tickers, found {len(tickers)}")

    p685 = json.loads((root / PHASE685_PATH).read_text(encoding="utf-8"))
    p686 = json.loads((root / PHASE686_PATH).read_text(encoding="utf-8"))
    maps: list[dict[str, str]] = []
    for row in p685.get("manual_header_crosswalk", []):
        maps.append({
            "ticker": normalize_ticker(row.get("ticker", "")),
            "cik": normalize_cik(row.get("cik", "")),
            "series_id": (row.get("series_id") or "").strip().upper(),
            "class_id": (row.get("class_id") or "").strip().upper(),
        })
    for row in p686.get("newly_resolved_fund_classes", []):
        maps.append({
            "ticker": normalize_ticker(row.get("ticker", "")),
            "cik": normalize_cik(row.get("series_owner_cik", "")),
            "series_id": (row.get("series_id") or "").strip().upper(),
            "class_id": (row.get("class_id") or "").strip().upper(),
        })
    if len(maps) != 28 or len({m["ticker"] for m in maps}) != 28:
        raise ValueError("Expected 28 unique Phase 685/686 fund-class mappings")
    if any(m["ticker"] not in set(tickers) for m in maps):
        raise ValueError("A mapped fund ticker is outside the frozen 335-symbol list")
    for m in maps:
        if not m["cik"] or not re.fullmatch(r"S\d{9}", m["series_id"]) or not re.fullmatch(r"C\d{9}", m["class_id"]):
            raise ValueError(f"Invalid header-confirmed class mapping for {m['ticker']}")
    corporate = [
        {"ticker": normalize_ticker(x.get("ticker", "")), "issuer_cik": normalize_cik(x.get("issuer_cik", ""))}
        for x in p686.get("newly_resolved_corporate_issuers", [])
    ]
    if len(corporate) != 7 or any(x["ticker"] not in set(tickers) or not x["issuer_cik"] for x in corporate):
        raise ValueError("Expected seven role-correct corporate issuer mappings")
    if set(x["ticker"] for x in corporate) & set(x["ticker"] for x in maps):
        raise ValueError("Corporate issuer and fund-class role lists overlap")
    return tickers, maps, corporate

def summarize_target_coverage(
    parsed: dict[str, Any],
    target_tickers: list[str],
    expected_classes: list[dict[str, str]],
    corporate_issuers: list[dict[str, str]],
) -> dict[str, Any]:
    rows = parsed["rows"]
    target_set = set(target_tickers)
    ticker_rows: dict[str, list[dict[str, str | None]]] = defaultdict(list)
    class_rows: dict[str, list[dict[str, str | None]]] = defaultdict(list)
    for row in rows:
        if row["ticker"] in target_set:
            ticker_rows[str(row["ticker"])].append(row)
        class_rows[str(row["class_id"])].append(row)

    target_tickers_present = sorted(ticker_rows)
    per_class: list[dict[str, Any]] = []
    for expected in expected_classes:
        matches = class_rows.get(expected["class_id"], [])
        exact = [
            row for row in matches
            if row["cik"] == expected["cik"]
            and row["series_id"] == expected["series_id"]
            and row["class_id"] == expected["class_id"]
            and row["ticker"] == expected["ticker"]
        ]
        observed_tuples = sorted({
            (row["cik"], row["series_id"], row["class_id"], row["ticker"])
            for row in matches
        }, key=lambda x: (x[0], x[1], x[2], x[3] or ""))
        per_class.append({
            "ticker": expected["ticker"],
            "expected_cik": expected["cik"],
            "expected_series_id": expected["series_id"],
            "expected_class_id": expected["class_id"],
            "class_id_present": bool(matches),
            "exact_tuple_and_ticker_match": bool(exact),
            "observed_class_id_tuples": [
                {"cik": x[0], "series_id": x[1], "class_id": x[2], "ticker": x[3]}
                for x in observed_tuples
            ],
        })

    ticker_multi_class = {
        ticker: sorted({str(row["class_id"]) for row in matched})
        for ticker, matched in ticker_rows.items()
        if len({str(row["class_id"]) for row in matched}) > 1
    }
    corporate_ticker_hits = sorted(set(x["ticker"] for x in corporate_issuers) & set(ticker_rows))
    return {
        "target_ticker_count": len(target_tickers),
        "target_tickers_with_any_class_row": len(target_tickers_present),
        "target_tickers_without_class_row_count": len(target_tickers) - len(target_tickers_present),
        "target_tickers_without_class_row": sorted(target_set - set(target_tickers_present)),
        "target_ticker_rows": sum(len(v) for v in ticker_rows.values()),
        "target_tickers_with_multiple_class_ids": ticker_multi_class,
        "header_confirmed_fund_class_targets": len(expected_classes),
        "header_confirmed_class_ids_present": sum(bool(x["class_id_present"]) for x in per_class),
        "header_confirmed_exact_tuple_and_ticker_matches": sum(bool(x["exact_tuple_and_ticker_match"]) for x in per_class),
        "header_confirmed_class_id_present_but_tuple_or_ticker_mismatch": sum(
            bool(x["class_id_present"]) and not bool(x["exact_tuple_and_ticker_match"]) for x in per_class
        ),
        "header_confirmed_class_id_absent": sum(not bool(x["class_id_present"]) for x in per_class),
        "corporate_issuer_symbols_also_present_as_fund_class_tickers": corporate_ticker_hits,
        "fund_class_target_detail": per_class,
        "absence_semantics": "NOT_PRESENT_IN_THIS_ANNUAL_SNAPSHOT_UNKNOWN_NOT_INACTIVE",
    }

def build_cross_snapshot_summary(summaries: list[dict[str, Any]]) -> dict[str, Any]:
    years = [s["year"] for s in summaries]
    per_ticker: dict[str, list[int]] = defaultdict(list)
    class_id_versions: dict[str, set[tuple[str, str, str | None]]] = defaultdict(set)
    for snapshot in summaries:
        for item in snapshot["target_coverage"]["fund_class_target_detail"]:
            if item["class_id_present"]:
                per_ticker[item["ticker"]].append(snapshot["year"])
            for observed in item["observed_class_id_tuples"]:
                class_id_versions[item["expected_class_id"]].add((
                    observed["cik"], observed["series_id"], observed["ticker"]
                ))
    return {
        "snapshot_years": years,
        "fund_class_target_presence": [
            {"ticker": ticker, "observed_snapshot_years": sorted(per_ticker.get(ticker, [])),
             "observed_snapshot_count": len(set(per_ticker.get(ticker, [])))}
            for ticker in sorted({x["ticker"] for s in summaries for x in s["target_coverage"]["fund_class_target_detail"]})
        ],
        "expected_class_ids_with_multiple_observed_identity_versions": {
            class_id: [
                {"cik": x[0], "series_id": x[1], "ticker": x[2]}
                for x in sorted(versions, key=lambda z: (z[0], z[1], z[2] or ""))
            ]
            for class_id, versions in class_id_versions.items() if len(versions) > 1
        },
        "interpretation": "Annual snapshot presence is a dated observation only; it is not a row-level effective interval or a historical F80 membership record.",
    }

def configure_user_agent() -> str:
    """Reuse the validated shared SEC resolver and its established project-contact fallback."""
    return p616.configure_user_agent()


def download_bytes(url: str, user_agent: str, retries: int = 5) -> tuple[bytes, dict[str, str]]:
    if not user_agent or "@" not in user_agent:
        raise ValueError("SEC_USER_AGENT must contain an identified contact email")
    last_error: Exception | None = None
    for attempt in range(retries):
        request = urllib.request.Request(
            url,
            headers={
                "User-Agent": user_agent,
                "Accept": "text/csv,application/octet-stream,*/*",
                "Accept-Encoding": "identity",
                "Referer": SOURCE_PAGE,
            },
        )
        try:
            with urllib.request.urlopen(request, timeout=90) as response:
                if response.status != 200:
                    raise RuntimeError(f"SEC returned HTTP {response.status}")
                data = response.read(MAX_DOWNLOAD_BYTES + 1)
                if not data or len(data) > MAX_DOWNLOAD_BYTES:
                    raise RuntimeError("SEC CSV is empty or exceeds the 30 MB safety limit")
                headers = {
                    "last_modified": response.headers.get("Last-Modified", ""),
                    "etag": response.headers.get("ETag", ""),
                    "content_type": response.headers.get("Content-Type", ""),
                    "final_url": response.geturl(),
                }
                return data, headers
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, RuntimeError) as exc:
            last_error = exc
            if attempt + 1 < retries:
                time.sleep(min(2 ** attempt, 16))
    raise RuntimeError(f"SEC download failed after {retries} attempts: {last_error}")

def is_request_form_response(error: Exception) -> bool:
    return "REQUESTFORSERIESCLASSREPORTWITHADDRESSDATA" in str(error)


def is_non_tabular_response(error: Exception, content_type: str) -> bool:
    token = str(error)
    return (
        is_request_form_response(error)
        or "normalized headers: ['']" in token
        or "text/html" in (content_type or "").lower()
    )


def run_live(root: Path, output: Path) -> dict[str, Any]:
    user_agent = configure_user_agent()
    target_tickers, expected_classes, corporate_issuers = load_target_inputs(root)
    snapshot_results: list[dict[str, Any]] = []
    parsed_results: list[dict[str, Any]] = []
    unavailable_years: list[int] = []
    for index, spec in enumerate(SNAPSHOTS):
        downloaded_at = datetime.now(timezone.utc).isoformat()
        try:
            data, http = download_bytes(spec.url, user_agent)
        except RuntimeError as exc:
            if "HTTP Error 404" not in str(exc):
                raise RuntimeError(f"{spec.year} {spec.url}: {exc}") from exc
            unavailable_years.append(spec.year)
            snapshot_results.append({
                "year": spec.year,
                "published_date_from_sec_page": spec.published_date,
                "url": spec.url,
                "status": "UNAVAILABLE_HTTP_404",
                "downloaded_at_utc": downloaded_at,
                "failure_reason": "The SEC-listed annual snapshot URL returned HTTP 404 after bounded retries.",
                "raw_response_persisted": False,
            })
            print(f"PHASE735_SOURCE year={spec.year} status=UNAVAILABLE_HTTP_404 url={spec.url}")
            if index + 1 < len(SNAPSHOTS):
                time.sleep(0.5)
            continue
        try:
            parsed = parse_csv_snapshot(data, spec.year)
        except ValueError as exc:
            # The SEC's listed 2012 CSV endpoint currently returns a request-form
            # response rather than a tabular snapshot. Preserve its hash/HTTP
            # metadata as a source gap; do not treat the form as an empty dataset.
            if not is_non_tabular_response(exc, http.get("content_type", "")):
                raise ValueError(
                    f"{exc}; response_metadata={http}; bytes={len(data)}; "
                    f"sha256={hashlib.sha256(data).hexdigest()}"
                ) from exc
            unavailable_years.append(spec.year)
            snapshot_results.append({
                "year": spec.year,
                "published_date_from_sec_page": spec.published_date,
                "url": spec.url,
                "status": "UNAVAILABLE_NON_TABULAR_RESPONSE",
                "sha256": hashlib.sha256(data).hexdigest(),
                "bytes": len(data),
                "downloaded_at_utc": downloaded_at,
                "http": http,
                "failure_reason": "The SEC-listed CSV endpoint returned a non-tabular response; it was not treated as an empty dataset.",
                "raw_response_persisted": False,
            })
            print(f"PHASE735_SOURCE year={spec.year} status=UNAVAILABLE_NON_TABULAR bytes={len(data)} sha256={hashlib.sha256(data).hexdigest()} content_type={http.get('content_type', '')}")
            if index + 1 < len(SNAPSHOTS):
                time.sleep(0.5)
            continue

        coverage = summarize_target_coverage(parsed, target_tickers, expected_classes, corporate_issuers)
        item = {
            "year": spec.year,
            "published_date_from_sec_page": spec.published_date,
            "url": spec.url,
            "status": "PARSED",
            "sha256": hashlib.sha256(data).hexdigest(),
            "bytes": len(data),
            "downloaded_at_utc": downloaded_at,
            "http": http,
            "encoding": parsed["encoding"],
            "source_row_count": parsed["source_row_count"],
            "valid_identity_row_count": parsed["valid_identity_row_count"],
            "invalid_identity_row_count": parsed["invalid_identity_row_count"],
            "invalid_cik_count": parsed["invalid_cik_count"],
            "invalid_series_id_count": parsed["invalid_series_id_count"],
            "invalid_class_id_count": parsed["invalid_class_id_count"],
            "blank_ticker_row_count": parsed["blank_ticker_row_count"],
            "unique_cik_count": parsed["unique_cik_count"],
            "unique_series_id_count": parsed["unique_series_id_count"],
            "unique_class_id_count": parsed["unique_class_id_count"],
            "duplicate_class_id_extra_rows": parsed["duplicate_class_id_extra_rows"],
            "class_id_with_conflicting_identity_count": parsed["class_id_with_conflicting_identity_count"],
            "ticker_with_multiple_class_ids_count": parsed["ticker_with_multiple_class_ids_count"],
            "target_coverage": coverage,
        }
        snapshot_results.append(item)
        parsed_results.append(item)
        print(f"PHASE735_SOURCE year={spec.year} status=PARSED bytes={len(data)} sha256={item['sha256']} rows={parsed['source_row_count']} classes={parsed['unique_class_id_count']}")
        if index + 1 < len(SNAPSHOTS):
            time.sleep(0.5)

    expected_years = list(range(2010, 2027))
    if len(snapshot_results) != 17 or [x["year"] for x in snapshot_results] != expected_years:
        raise RuntimeError("The annual SEC snapshot panel is incomplete")
    parsed_years = [x["year"] for x in parsed_results]
    if parsed_years != [year for year in expected_years if year not in set(unavailable_years)]:
        raise RuntimeError(f"Unexpected parsed snapshot years: {parsed_years}")
    if len(parsed_results) < 15:
        raise RuntimeError(f"Fewer than 15 of 17 SEC snapshots parsed: {parsed_years}")
    if any(x["source_row_count"] <= 0 or x["valid_identity_row_count"] <= 0 for x in parsed_results):
        raise RuntimeError("At least one parsed SEC annual snapshot has no valid rows")

    manifest = {
        "phase": 735,
        "title": "SEC Investment Company Series/Class annual snapshot history audit",
        "status": "PASS_17_OF_17" if not unavailable_years else f"PARTIAL_{len(parsed_results)}_OF_17_NON_TABULAR_SOURCE_RESPONSES",
        "audit_date_utc": datetime.now(timezone.utc).isoformat(),
        "source_page": SOURCE_PAGE,
        "source_page_coverage": "January 2010 through June 2026",
        "source_page_last_updated": "2026-06-01",
        "listed_snapshot_count": 17,
        "parsed_snapshot_count": len(parsed_results),
        "unavailable_snapshot_years": unavailable_years,
        "source_limitations": [
            "SEC says registrant-maintained data are not guaranteed accurate.",
            "The report is not comprehensive for N-2 closed-end registrants or S-6 UITs.",
            "It may include classes not yet publicly selling and ceased classes not yet marked inactive.",
            "Class ticker is optional.",
            "Annual files are snapshots; published update dates are not row-level effective dates.",
            "Any listed endpoint returning a non-tabular response is retained as a hashed retrieval anomaly, not an empty snapshot.",
        ],
        "frozen_universe": {
            "path": str(UNIVERSE_PATH),
            "git_blob_sha1": EXPECTED_UNIVERSE_GIT_BLOB,
            "ticker_count": len(target_tickers),
            "historical_f80_membership_certified": False,
        },
        "header_confirmed_identity_inputs": {
            "phase685_fund_classes": 19,
            "phase686_additional_fund_classes": 9,
            "fund_class_targets": len(expected_classes),
            "corporate_issuer_targets": len(corporate_issuers),
            "identity_role_is_current_only": True,
        },
        "snapshots": snapshot_results,
        "cross_snapshot": build_cross_snapshot_summary(parsed_results),
        "guardrails": {
            "raw_source_bytes_persisted": False,
            "raw_rows_or_fund_names_persisted": False,
            "absence_treated_as_inactive": False,
            "snapshot_date_backdated_to_row_effective_date": False,
            "historical_f80_membership_verified": False,
            "security_class_cusip_continuity_certified": False,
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
        "next_gate": "Use only successfully parsed annual snapshots as dated identity observations; resolve any non-tabular endpoint and obtain independent effective-date and record-known evidence before any historical F80 membership or Form 4/13F event test.",
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return manifest

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--output", type=Path, default=Path("phase735_output/phase735_manifest.json"))
    args = parser.parse_args(argv)
    if not args.live:
        print("Phase 735 is live-only; offline regression must run through unittest.")
        return 2
    try:
        manifest = run_live(Path.cwd(), args.output)
    except Exception as exc:
        print(f"PHASE735_FAIL_CLOSED: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1
    print(json.dumps({
        "status": manifest["status"],
        "snapshot_count": len(manifest["snapshots"]),
        "parsed_snapshot_count": manifest["parsed_snapshot_count"],
        "unavailable_snapshot_years": manifest["unavailable_snapshot_years"],
        "years": [x["year"] for x in manifest["snapshots"]],
        "universe_tickers": manifest["frozen_universe"]["ticker_count"],
        "fund_class_targets": manifest["header_confirmed_identity_inputs"]["fund_class_targets"],
        "manifest": str(args.output),
        "guardrails": manifest["guardrails"],
    }, indent=2, sort_keys=True))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
