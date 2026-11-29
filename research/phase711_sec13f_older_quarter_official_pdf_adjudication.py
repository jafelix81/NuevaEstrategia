#!/usr/bin/env python3
"""Phase 711 — adjudicate older-quarter 13F mismatches against SEC Official List PDFs."""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import re
import sys
import tempfile
import time
import zipfile
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from pypdf import PdfReader

from research.phase614_sec_13f_first_seen_capture import configure_sec_user_agent
from research.phase699_sec13f_value_regime_and_holdings_integrity import (
    DATASETS, cell, download_to_temp, find_member,
)
from research.phase700_sec13f_cusip_checkdigit_audit import classify_cusip
from research.phase703_sec13f_cusip_mismatch_cluster_census import instrument_bucket
from research.phase704_sec13f_filer_cik_error_concentration import read_filing_index
from research.phase706_pacer_cusip_crossfiler_corroboration import read_infotable_header

PDF_LISTS = {
    "2019Q2": "https://www.sec.gov/divisions/investment/13f/13flist2019q2.pdf",
    "2021Q3": "https://www.sec.gov/files/investment/13flist2021q3.pdf",
    "2024Q4": "https://www.sec.gov/files/investment/13flist2024q4.pdf",
    "2025Q3": "https://www.sec.gov/files/investment/13flist2025q3.pdf",
}
CUSIP_ROW_RE = re.compile(r"(?<![A-Z0-9])([A-Z0-9]{6})\s+([A-Z0-9]{2})\s+([A-Z0-9])(?=\s|$)")
MIN_PDF_PAGES = 400
MIN_PDF_UNIQUE_IDS = 10_000


def quarter_label(report_period: object) -> str:
    value = datetime.strptime(str(report_period).strip(), "%Y-%m-%d").date()
    return f"{value.year}Q{((value.month - 1) // 3) + 1}"


def parse_cusip_lines(lines) -> tuple[set[str], int]:
    ids = set()
    rows = 0
    for line in lines:
        for match in CUSIP_ROW_RE.finditer(str(line).upper()):
            cusip = "".join(match.groups())
            if len(cusip) == 9:
                ids.add(cusip)
                rows += 1
    return ids, rows


def collect_older_quarter_targets(zip_path: Path) -> tuple[list[dict], dict]:
    groups = {}
    counts = Counter()
    with zipfile.ZipFile(zip_path) as archive:
        filings, submission_meta = read_filing_index(archive)
        member = find_member(archive.namelist(), "INFOTABLE")
        with archive.open(member) as raw:
            reader = csv.reader(
                io.TextIOWrapper(raw, encoding="utf-8-sig", errors="replace", newline=""),
                delimiter="\t",
            )
            ix = read_infotable_header(reader)
            for row in reader:
                if not row:
                    continue
                counts["infotable_rows_seen"] += 1
                accession = cell(row, ix["accession"])
                filing = filings.get(accession)
                if not filing:
                    counts["unjoined_accession_rows"] += 1
                    continue
                if str(filing.get("form") or "").upper() not in {"13F-HR", "13F-HR/A"}:
                    continue
                period = str(filing.get("report_period") or "")
                quarter = quarter_label(period)
                if quarter not in PDF_LISTS:
                    continue
                cusip = cell(row, ix["cusip"]).strip().upper()
                if classify_cusip(cusip)["status"] != "CHECK_DIGIT_MISMATCH":
                    continue
                title = cell(row, ix["title"])
                put_call = cell(row, ix["put_call"])
                if instrument_bucket(cusip, title, put_call) != "NON_OPTION_LIKE":
                    counts["excluded_non_nonoption_mismatch_rows"] += 1
                    continue
                counts["older_quarter_nonoption_mismatch_rows"] += 1
                filer_cik = str(filing.get("filer_cik") or "").strip()
                if not filer_cik:
                    counts["missing_filer_cik_rows"] += 1
                    continue
                issuer = " ".join(cell(row, ix["issuer"]).upper().split()) or "<BLANK>"
                title_norm = " ".join(title.upper().split()) or "<BLANK>"
                put_call_norm = " ".join(put_call.upper().split()) or "<BLANK>"
                key = (quarter, filer_cik, cusip, issuer, title_norm, put_call_norm)
                item = groups.setdefault(key, {
                    "report_quarter": quarter,
                    "report_period": period,
                    "filer_cik": filer_cik,
                    "cusip_as_filed": cusip,
                    "issuer_as_filed": issuer,
                    "title_of_class_as_filed": title_norm,
                    "put_call_as_filed": put_call_norm,
                    "row_count": 0,
                    "accessions": set(),
                    "filing_dates": set(),
                })
                item["row_count"] += 1
                item["accessions"].add(accession)
                item["filing_dates"].add(str(filing.get("filing_date") or ""))
    targets = []
    for item in groups.values():
        targets.append({
            **item,
            "accessions": sorted(item["accessions"]),
            "filing_dates": sorted(x for x in item["filing_dates"] if x),
        })
    targets.sort(key=lambda x: (x["report_quarter"], x["filer_cik"], x["cusip_as_filed"]))
    counts["target_clusters"] = len(targets)
    counts["distinct_filers"] = len({x["filer_cik"] for x in targets})
    if counts["unjoined_accession_rows"] or counts["missing_filer_cik_rows"]:
        raise ValueError("source_join_incomplete")
    return targets, {"submission": submission_meta, "counts": dict(counts)}


def download_pdf(url: str, user_agent: str) -> tuple[Path, int, str]:
    request = Request(url, headers={
        "User-Agent": user_agent,
        "Accept": "application/pdf,*/*;q=0.8",
    })
    handle = tempfile.NamedTemporaryFile(prefix="phase711_", suffix=".pdf", delete=False)
    path = Path(handle.name)
    digest = hashlib.sha256()
    size = 0
    try:
        with handle, urlopen(request, timeout=90) as response:
            if getattr(response, "status", 200) != 200:
                raise RuntimeError(f"pdf_http_{response.status}:{url}")
            while True:
                chunk = response.read(1024 * 1024)
                if not chunk:
                    break
                handle.write(chunk)
                digest.update(chunk)
                size += len(chunk)
    except Exception:
        path.unlink(missing_ok=True)
        raise
    return path, size, digest.hexdigest()


def parse_official_pdf(path: Path) -> tuple[set[str], dict]:
    reader = PdfReader(str(path), strict=False)
    if len(reader.pages) < MIN_PDF_PAGES:
        raise ValueError(f"official_pdf_page_count_too_low:{len(reader.pages)}")
    ids = set()
    parsed_rows = 0
    text_chars = 0
    sample_lines = []
    for page_number, page in enumerate(reader.pages):
        text = page.extract_text() or ""
        text_chars += len(text)
        page_ids, page_rows = parse_cusip_lines(text.splitlines())
        ids.update(page_ids)
        parsed_rows += page_rows
        if len(sample_lines) < 5 and page_ids:
            for line in text.splitlines():
                if CUSIP_ROW_RE.search(line.upper()):
                    sample_lines.append(line.strip()[:180])
                    if len(sample_lines) >= 5:
                        break
    if len(ids) < MIN_PDF_UNIQUE_IDS or text_chars < 100_000:
        raise ValueError(
            f"official_pdf_text_extraction_incomplete:pages={len(reader.pages)}:"
            f"ids={len(ids)}:chars={text_chars}"
        )
    return ids, {
        "pages": len(reader.pages),
        "text_chars": text_chars,
        "parsed_cusip_rows": parsed_rows,
        "unique_cusips": len(ids),
        "sample_lines": sample_lines,
    }


def adjudicate(targets: list[dict], lists: dict[str, set[str]]) -> dict:
    for item in targets:
        if item["report_quarter"] not in lists:
            raise ValueError(f"missing_pdf_list_for_quarter:{item['report_quarter']}")
    by_quarter = {}
    annotated = []
    for quarter in sorted(PDF_LISTS):
        cohort = [x for x in targets if x["report_quarter"] == quarter]
        ids = {x["cusip_as_filed"] for x in cohort}
        listed = ids.intersection(lists[quarter])
        absent = ids.difference(lists[quarter])
        by_quarter[quarter] = {
            "rows": sum(x["row_count"] for x in cohort),
            "clusters": len(cohort),
            "distinct_filers": len({x["filer_cik"] for x in cohort}),
            "distinct_as_filed_ids": len(ids),
            "listed_ids": len(listed),
            "not_listed_ids": len(absent),
            "rows_listed": sum(x["row_count"] for x in cohort if x["cusip_as_filed"] in listed),
            "rows_not_listed": sum(x["row_count"] for x in cohort if x["cusip_as_filed"] in absent),
            "official_list_unique_ids": len(lists[quarter]),
        }
    for item in targets:
        annotated.append({
            **item,
            "official_list_membership": (
                "LISTED_AS_FILED"
                if item["cusip_as_filed"] in lists[item["report_quarter"]]
                else "NOT_LISTED_AS_FILED"
            ),
        })
    return {"by_report_quarter": by_quarter, "targets": annotated}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="phase711_output/summary.json")
    args = parser.parse_args()
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    result = {
        "phase": 711,
        "status": "UNKNOWN",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "controls": {
            "source_values_modified": False,
            "cusip_repairs": False,
            "adr_substitution": False,
            "fuzzy_matching": False,
            "historical_f80_membership": False,
            "pit_availability_certified": False,
            "signal_eligible": False,
            "alpha_tested": False,
            "oos_tested": False,
            "bootstrap_loo": False,
            "holdout_used": False,
            "production_changed": False,
            "data_spend_usd": 0,
            "f80_baseline_frozen": True,
        },
        "sources": {},
        "cohort": {},
        "official_pdf_lists": {},
        "adjudication": {},
    }
    temp_paths = []
    try:
        user_agent = configure_sec_user_agent()
        p13f_path, p13f_size, p13f_sha = download_to_temp(
            DATASETS["2026_jun_jul_aug"], user_agent
        )
        temp_paths.append(p13f_path)
        targets, cohort_meta = collect_older_quarter_targets(p13f_path)
        result["cohort"] = cohort_meta
        result["sources"]["form13f_2026_jun_aug"] = {
            "url": DATASETS["2026_jun_jul_aug"],
            "bytes": p13f_size,
            "sha256": p13f_sha,
        }
        lists = {}
        for quarter, url in PDF_LISTS.items():
            pdf_path, size, sha = download_pdf(url, user_agent)
            temp_paths.append(pdf_path)
            lists[quarter], pdf_meta = parse_official_pdf(pdf_path)
            result["official_pdf_lists"][quarter] = {
                "url": url,
                "bytes": size,
                "sha256": sha,
                **pdf_meta,
            }
            time.sleep(0.5)
        result["adjudication"] = adjudicate(targets, lists)
        result["status"] = "PASS_OLDER_QUARTER_OFFICIAL_PDF_ADJUDICATION"
    except Exception as exc:
        result["status"] = "BLOCKED_OR_REVIEW"
        result["error_type"] = type(exc).__name__
        result["error"] = str(exc)[:600]
    finally:
        for path in temp_paths:
            path.unlink(missing_ok=True)
    output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "phase": result["phase"],
        "status": result["status"],
        "cohort": result.get("cohort", {}).get("counts", {}),
        "official_pdf_lists": {
            q: {k: v for k, v in meta.items() if k != "sample_lines"}
            for q, meta in result.get("official_pdf_lists", {}).items()
        },
        "adjudication": result.get("adjudication", {}).get("by_report_quarter", {}),
        "controls": result["controls"],
        "error": result.get("error"),
    }, indent=2, sort_keys=True))
    return 0 if result["status"] == "PASS_OLDER_QUARTER_OFFICIAL_PDF_ADJUDICATION" else 1


if __name__ == "__main__":
    raise SystemExit(main())

# Bounded PDF download and extraction requested after offline regression passed.
