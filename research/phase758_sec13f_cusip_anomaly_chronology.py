#!/usr/bin/env python3
"""Phase 758 — cross-quarter SEC 13F CUSIP anomaly chronology.

Identity/eligibility audit only. Candidate CUSIPs are never applied as
corrections, and the SEC Official List is not treated as a ticker master.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import re
import sys
import time
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from research import phase401_form144a_full_parent_identity_census as sec_transport
from research import phase757_sec13f_infotable_availability_coverage as phase757
from research.phase614_sec_13f_first_seen_capture import configure_sec_user_agent
from research.phase700_sec13f_cusip_checkdigit_audit import classify_cusip

PHASE = 758
AS_OF = "2026-12-01"
PHASE757_CSV = Path("research/phase757_sec13f_infotable_identity_rows_2026-11-30.csv")
PHASE757_JSON = Path("research/phase757_sec13f_infotable_availability_coverage_2026-11-30.json")
EXPECTED_PHASE757_CSV_SHA256 = "af095b1fdbfda986b92e5811d9742f13a37ecfa0c536709ec21c09c974e93aee"
PDF_LIST_URLS = {"2025Q3": "https://www.sec.gov/files/investment/13flist2025q3.pdf"}

# Candidate alternates are manually specified review hypotheses, not corrections.
CANDIDATE_ALTERNATES = {
    "040413106": {"candidate_cusip": "040413205", "expected_issuer": "ARISTA NETWORKS INC",
                  "reason": "Same issuer label appears in the report-quarter Official List under a different CUSIP."},
    "512807108": {"candidate_cusip": "512807306", "expected_issuer": "LAM RESEARCH CORP",
                  "reason": "Same issuer label appears in the report-quarter Official List under a different CUSIP."},
    "46489V104": {"candidate_cusip": "46489V302", "expected_issuer": "PERSPECTIVE THERAPEUTICS INC",
                  "reason": "Same issuer label appears in the report-quarter Official List under a different CUSIP."},
    "003073108": {"candidate_cusip": "03073E105", "expected_issuer": "CENCORA INC",
                  "reason": "Issuer label aligns with the current Official List entry, but the as-filed CUSIP fails its check digit."},
    "075513105": {"candidate_cusip": "75513E101", "expected_issuer": "RTX CORPORATION",
                  "reason": "Issuer label aligns with the current Official List entry, but the as-filed CUSIP fails its check digit."},
    "089417113": {"candidate_cusip": "89417E109", "expected_issuer": "TRAVELERS COMPANIES INC",
                  "reason": "Issuer label aligns with the current Official List entry, but the as-filed CUSIP fails its check digit."},
}

# The SEC list itself shows a deleted old CUSIP and an added new CUSIP.
# These are transition candidates only; they are not asserted to be fungible.
DELETE_ADD_TRANSITIONS = {
    "30231G102": {"candidate_cusip": "30233Q108", "expected_issuer": "EXXONMOBIL HOLDINGS CORP",
                  "reason": "Old EXXON MOBIL CORP line is marked *D*; new EXXONMOBIL HOLDINGS CORP line is marked *A*."},
    "48208B203": {"candidate_cusip": "48208B302", "expected_issuer": "JUPITER NEUROSCIENCES INC",
                  "reason": "Old Jupiter CUSIP is marked *D*; a new CUSIP for the issuer is marked *A*."},
}

MANUAL_NOTES = {
    "73935A104": "Check digit matches, but the CUSIP is absent from the Q3 2026 list; cross-quarter presence is reported separately and 13F reportability needs its own review.",
    "102183100": "No report-quarter list entry or reviewed alternate is established; resolve issuer/security history before use.",
    "21925H100": "No report-quarter list entry or reviewed alternate is established; resolve issuer/security history before use.",
    "431643105": "No report-quarter list entry or reviewed alternate is established; resolve issuer/security history before use.",
    "108913831": "The as-filed Vanguard 529F label is not mapped to a different Vanguard fund or share class.",
    "74975E303": "Foreign sponsored ADR; absence from the Section 13(f) list is not an identifier correction.",
    "450737101": "Foreign sponsored ADR; absence from the Section 13(f) list is not an identifier correction.",
    "29265W207": "Foreign ADR; the separate Enel Chile entry is not treated as the same issuer/security.",
}

OUTPUT_JSON = Path("research/phase758_sec13f_cusip_anomaly_chronology_2026-12-01.json")
OUTPUT_CSV = Path("research/phase758_sec13f_cusip_anomaly_chronology_2026-12-01.csv")
OUTPUT_MD = Path("research/PHASE758_SEC13F_CUSIP_ANOMALY_CHRONOLOGY_2026-12-01.md")


def normalize_label(value: Any) -> str:
    return re.sub(r"[^A-Z0-9]+", " ", str(value or "").upper()).strip()


def status_for_records(records: list[dict[str, str]]) -> str:
    if not records:
        return "NOT_LISTED_AS_FILED"
    active = [x for x in records if x.get("status") != "*D*"]
    deleted = [x for x in records if x.get("status") == "*D*"]
    if active and deleted:
        return "LIST_STATUS_CONFLICT"
    if active:
        return "LISTED_CURRENT"
    return "DELETED_AS_OF_LIST"


def parse_list_with_line_numbers(raw: bytes, *, quarter: str, source_url: str, min_lines: int = 8_000):
    records, meta = phase757.parse_official_list(raw, min_lines=min_lines, quarter=quarter, source_url=source_url)
    by_cusip: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for line_number, line in enumerate(raw.decode("utf-8-sig", errors="replace").splitlines(), start=1):
        if len(line) < 9:
            continue
        cusip = line[0:9].strip().upper()
        if not re.fullmatch(r"[A-Z0-9]{9}", cusip):
            continue
        by_cusip[cusip].append({
            "cusip": cusip,
            "option_indicator": line[9:10].strip() if len(line) >= 10 else "",
            "issuer": " ".join(line[10:40].split()) if len(line) >= 40 else "",
            "description": " ".join(line[40:67].split()) if len(line) >= 67 else "",
            "status": line[67:70].strip() if len(line) >= 70 else "",
            "line_number": line_number,
            "raw_line": line.rstrip(),
        })
    if set(by_cusip) != set(records):
        raise ValueError("line_number_parser_and_official_list_parser_disagree:" + quarter)
    return dict(by_cusip), meta


def parse_pdf_extracted_text(
    page_texts: list[str], *, quarter: str, source_url: str, min_unique_cusips: int = 8_000
) -> tuple[dict[str, list[dict[str, Any]]], dict[str, Any]]:
    records: dict[str, list[dict[str, Any]]] = defaultdict(list)
    full_text = "\n".join(page_texts)
    source_line_number = 0
    option_rows_excluded = 0
    parsed_rows = 0
    for page_number, page_text in enumerate(page_texts, start=1):
        for line in page_text.splitlines():
            source_line_number += 1
            clean = " ".join(line.split())
            match = re.match(r"^([A-Z0-9]{6})\s*([A-Z0-9]{2})\s*([A-Z0-9])\s+(.*)$", clean)
            if not match:
                continue
            cusip = (match.group(1) + match.group(2) + match.group(3)).upper()
            rest = match.group(4).strip()
            option_indicator = ""
            if rest.startswith("*"):
                option_indicator = "*"
                rest = rest[1:].strip()
            status = ""
            status_match = re.search(r"\s+(ADDED|DELETED)\s*$", rest, flags=re.I)
            if status_match:
                status = "*A*" if status_match.group(1).upper() == "ADDED" else "*D*"
                rest = rest[:status_match.start()].strip()
            # The PDF lists option CUSIPs as CALL/PUT rows; the TXT file is the base-security list.
            if re.search(r"\b(CALL|PUT)\s*$", rest, flags=re.I):
                option_rows_excluded += 1
                continue
            if not rest:
                continue
            records[cusip].append({
                "cusip": cusip,
                "option_indicator": option_indicator,
                "issuer": rest,
                "description": "",
                "status": status,
                "line_number": source_line_number,
                "page_number": page_number,
                "raw_line": clean,
                "source_type": "PDF",
            })
            parsed_rows += 1
    if len(records) < min_unique_cusips:
        raise ValueError("q3_2025_pdf_base_security_count_too_low:" + str(len(records)))
    current_match = re.search(
        r"This list is current as of\s+([A-Za-z]+\s+\d{1,2},\s+\d{4})",
        full_text, flags=re.I,
    )
    run_date_match = re.search(r"Run Date:\s*(\d{1,2}/\d{1,2}/\d{4})", full_text, flags=re.I)
    run_time_match = re.search(r"Run Time:\s*(\d{1,2}:\d{2})", full_text, flags=re.I)
    year_qtr_match = re.search(r"Year:\s*(\d{4})\s+Qtr:\s*(\d+)", full_text, flags=re.I)
    current_as_of = None
    if current_match:
        current_as_of = datetime.strptime(current_match.group(1), "%B %d, %Y").date().isoformat()
    run_date = None
    if run_date_match:
        run_date = datetime.strptime(run_date_match.group(1), "%m/%d/%Y").date().isoformat()
    run_time = run_time_match.group(1) if run_time_match else None
    if not year_qtr_match or year_qtr_match.group(1) != "2025" or year_qtr_match.group(2) != "3":
        raise ValueError("q3_2025_pdf_cover_period_mismatch")
    if current_as_of != "2025-09-30" or run_date != "2025-10-01" or run_time != "10:03":
        raise ValueError("q3_2025_pdf_cover_date_mismatch")
    deleted_only = sum(all(x["status"] == "*D*" for x in items) for items in records.values())
    active = sum(any(x["status"] != "*D*" for x in items) for items in records.values())
    return dict(records), {
        "quarter": quarter,
        "url": source_url,
        "source_type": "PDF_BASE_SECURITIES_ONLY",
        "pages": len(page_texts),
        "lines": source_line_number,
        "base_security_rows": parsed_rows,
        "option_rows_excluded": option_rows_excluded,
        "unique_cusips": len(records),
        "duplicate_cusip_lines": sum(max(0, len(items) - 1) for items in records.values()),
        "deleted_only_cusips": deleted_only,
        "active_cusips": active,
        "current_as_of": current_as_of,
        "run_date": run_date,
        "run_time": run_time,
        "year": int(year_qtr_match.group(1)),
        "qtr": int(year_qtr_match.group(2)),
    }


def parse_official_list_pdf(raw: bytes, *, quarter: str, source_url: str):
    try:
        from pypdf import PdfReader
    except ImportError as error:
        raise RuntimeError("pypdf_7_2_0_required_for_2025Q3_official_pdf") from error
    reader = PdfReader(io.BytesIO(raw))
    page_texts = []
    for page in reader.pages:
        try:
            page_texts.append(page.extract_text(extraction_mode="layout") or "")
        except TypeError:
            page_texts.append(page.extract_text() or "")
    records, meta = parse_pdf_extracted_text(
        page_texts, quarter=quarter, source_url=source_url
    )
    meta["bytes"] = len(raw)
    meta["sha256"] = hashlib.sha256(raw).hexdigest()
    return records, meta


def recompute_phase757_membership(rows, lists_by_quarter):
    corrected = []
    for source_row in rows:
        row = dict(source_row)
        quarter = row["official_list_quarter"]
        cusip = row["cusip_as_filed"]
        status = status_for_records(lists_by_quarter[quarter].get(cusip, []))
        row["phase757_original_status"] = row["official_list_status"]
        row["corrected_official_list_status"] = status
        row["membership_status_changed"] = status != row["official_list_status"]
        corrected.append(row)
    return corrected


def read_phase757_inputs(csv_path: Path, json_path: Path, expected_hash: str | None = EXPECTED_PHASE757_CSV_SHA256):
    raw_csv = csv_path.read_bytes()
    digest = hashlib.sha256(raw_csv).hexdigest()
    if expected_hash and digest != expected_hash:
        raise ValueError("phase757_csv_hash_mismatch:" + digest)
    with csv_path.open("r", encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    phase757_json = json.loads(json_path.read_text(encoding="utf-8"))
    if phase757_json.get("phase") != 757:
        raise ValueError("phase757_json_identity_mismatch")
    if len(rows) != 4243:
        raise ValueError("unexpected_phase757_row_count:" + str(len(rows)))
    anomaly_rows = [
        row for row in rows
        if row.get("official_list_status") != "LISTED_CURRENT"
        or row.get("cusip_check_digit_status") != "CHECK_DIGIT_MATCH"
    ]
    unique_cusips = {row.get("cusip_as_filed") for row in anomaly_rows}
    if len(anomaly_rows) != 16 or len(unique_cusips) != 16:
        raise ValueError("unexpected_phase757_anomaly_denominator")
    if Counter(row.get("official_list_status") for row in anomaly_rows) != Counter({
        "NOT_LISTED_AS_FILED": 14, "DELETED_AS_OF_LIST": 2
    }):
        raise ValueError("unexpected_phase757_official_list_anomaly_counts")
    if sum(row.get("cusip_check_digit_status") == "CHECK_DIGIT_MISMATCH" for row in anomaly_rows) != 3:
        raise ValueError("unexpected_phase757_check_digit_mismatch_count")
    managers = {
        item["accession"]: item.get("filing_manager_name", "")
        for item in phase757_json.get("filings", [])
    }
    for row in rows:
        row["filing_manager_name"] = managers.get(row["accession"], "")
        recalculated = classify_cusip(row["cusip_as_filed"]).get("status")
        if recalculated != row.get("cusip_check_digit_status"):
            raise ValueError("phase757_check_digit_recalculation_mismatch:" + row["cusip_as_filed"])
    return rows, anomaly_rows, digest, phase757_json


def candidate_review(cusip: str, q3_records: dict[str, list[dict[str, Any]]]) -> dict[str, Any]:
    if cusip in DELETE_ADD_TRANSITIONS:
        spec = DELETE_ADD_TRANSITIONS[cusip]
        disposition = "DELETE_ADD_PAIR_NOT_EQUIVALENCE"
    elif cusip in CANDIDATE_ALTERNATES:
        spec = CANDIDATE_ALTERNATES[cusip]
        disposition = "ISSUER_LABEL_CANDIDATE_ONLY"
    else:
        return {
            "candidate_cusip": None, "candidate_verified": False,
            "candidate_issuer": None, "candidate_description": None,
            "candidate_status": "NO_REVIEWED_ALTERNATE",
            "candidate_line_number": None, "candidate_raw_line": None,
            "review_disposition": "UNRESOLVED_NO_REVIEWED_ALTERNATE",
            "reason": MANUAL_NOTES.get(cusip, "No alternate identifier has been verified."),
        }
    candidate = spec["candidate_cusip"]
    candidate_rows = q3_records.get(candidate, [])
    active = [x for x in candidate_rows if x.get("status") != "*D*"]
    issuer_ok = any(
        normalize_label(x.get("issuer") or x.get("issuer_and_description") or "").startswith(
            normalize_label(spec["expected_issuer"])
        )
        for x in active
    )
    old_rows = q3_records.get(cusip, [])
    if disposition == "DELETE_ADD_PAIR_NOT_EQUIVALENCE":
        old_deleted = status_for_records(old_rows) == "DELETED_AS_OF_LIST"
        candidate_added = any(x.get("status") == "*A*" for x in active)
        verified = old_deleted and candidate_added and issuer_ok
    else:
        verified = bool(active) and issuer_ok
    chosen = active[0] if active else (candidate_rows[0] if candidate_rows else {})
    return {
        "candidate_cusip": candidate,
        "candidate_verified": bool(verified),
        "candidate_issuer": chosen.get("issuer"),
        "candidate_description": chosen.get("description"),
        "candidate_status": chosen.get("status"),
        "candidate_line_number": chosen.get("line_number"),
        "candidate_raw_line": chosen.get("raw_line"),
        "review_disposition": disposition if verified else "CANDIDATE_NOT_VERIFIED",
        "reason": spec["reason"],
    }


def build_anomaly_records(anomaly_rows, lists_by_quarter):
    q3_records = lists_by_quarter["2026Q3"]
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in anomaly_rows:
        grouped[row["cusip_as_filed"]].append(row)
    output = []
    for cusip in sorted(grouped):
        observations = grouped[cusip]
        first = observations[0]
        chronology = {
            quarter: status_for_records(records.get(cusip, []))
            for quarter, records in sorted(lists_by_quarter.items())
        }
        present_before_q3 = [
            quarter for quarter, status in chronology.items()
            if quarter != "2026Q3" and status != "NOT_LISTED_AS_FILED"
        ]
        report_quarter_statuses = {}
        for row in observations:
            quarter = row["official_list_quarter"]
            observed_status = status_for_records(lists_by_quarter[quarter].get(cusip, []))
            if observed_status != row["corrected_official_list_status"]:
                raise ValueError("corrected_row_membership_mismatch:" + cusip + ":" + quarter)
            report_quarter_statuses[quarter] = observed_status
        report_quarter_status = "; ".join(
            f"{quarter}:{status}" for quarter, status in sorted(report_quarter_statuses.items())
        )
        q3_rows = q3_records.get(cusip, [])
        candidate = candidate_review(cusip, q3_records)
        output.append({
            "cusip_as_filed": cusip,
            "filing_manager_names": sorted({x.get("filing_manager_name", "") for x in observations}),
            "filing_manager_name": first.get("filing_manager_name", ""),
            "accessions": sorted({x["accession"] for x in observations}),
            "report_periods": sorted({x["report_period"] for x in observations}),
            "report_quarters": sorted(report_quarter_statuses),
            "report_quarter_statuses": report_quarter_statuses,
            "report_quarter_status": report_quarter_status,
            "row_count": len(observations),
            "issuer_as_filed": first.get("issuer_as_filed", ""),
            "title_of_class_as_filed": first.get("title_of_class_as_filed", ""),
            "cusip_check_digit_status": first.get("cusip_check_digit_status", ""),
            "expected_check_digit": classify_cusip(cusip).get("expected_check_digit"),
            "observed_check_digit": classify_cusip(cusip).get("observed_check_digit"),
            "cross_quarter_status": chronology,
            "quarters_listed_before_q3": present_before_q3,
            "q3_source_lines": q3_rows,
            **candidate,
            "manual_note": MANUAL_NOTES.get(cusip, ""),
            "observations": [
                {
                    "accession": x["accession"], "filing_date": x["filing_date"],
                    "report_period": x["report_period"], "official_list_quarter": x["official_list_quarter"],
                    "phase757_original_status": x["phase757_original_status"],
                    "corrected_official_list_status": x["corrected_official_list_status"],
                    "membership_status_changed": x["membership_status_changed"],
                    "row_number": x["row_number"], "xml_filename": x["xml_filename"],
                    "xml_sha256": x["xml_sha256"], "issuer_as_filed": x["issuer_as_filed"],
                    "title_of_class_as_filed": x["title_of_class_as_filed"],
                }
                for x in observations
            ],
        })
    return output

def render_report(result: dict[str, Any]) -> str:
    s = result["summary"]
    rec = result["phase757_reconciliation"]
    q3 = result["official_lists"]["2025Q3"]
    lines = [
        "# Phase 758 — SEC 13F CUSIP anomaly chronology and Q3 2025 source correction",
        "",
        f"Audit date: {result['as_of']}",
        f"Status: **{result['status']}**",
        "",
        "## Material source-integrity finding",
        "",
        f"- The SEC 2025Q3 TXT endpoint returned the same SHA-256 as the 2025Q1 TXT endpoint: **{result['source']['q3_text_identical_to_q1']}**.",
        f"- The Q3 PDF contains **{q3['unique_cusips']:,}** base-security CUSIPs versus **{q3['text_file_unique_cusips']:,}** in the TXT file: **{q3['pdf_only_cusips_vs_text_file']:,}** appear only in the PDF and **{q3['text_file_only_cusips_vs_pdf']:,}** only in the TXT (symmetric difference **{result['source']['q3_text_pdf_symmetric_difference']:,}**). The Q3 TXT file is quarantined and is not used for chronology.",
        f"- The replacement source is the SEC Q3 2025 PDF, {q3['pages']} pages, current as of **{q3['current_as_of']}**, generated **{q3['run_date']} {q3['run_time']}**. Run time is not a public-availability timestamp.",
        "- Only a bounded set of row-level identifiers, source line/page references, and hashes is persisted; the PDF and full extracted list are not committed.",
        "",
        "## Phase 757 sample re-reconciliation",
        "",
        f"- Rows rechecked: **{rec['rows_rechecked']}**; rows whose Official List membership status changed after correcting Q3 2025: **{rec['membership_status_changed_rows']}**.",
        f"- Original Phase 757 flagged rows: **{rec['original_flagged_rows']}**; corrected flagged rows: **{rec['corrected_flagged_rows']}**.",
        f"- Original row status counts: {json.dumps(rec['original_status_counts'], sort_keys=True)}.",
        f"- Corrected row status counts: {json.dumps(rec['corrected_status_counts'], sort_keys=True)}.",
        f"- Corrected anomalies: **{s['corrected_anomaly_rows']}** rows across **{s['unique_cusips']}** unique CUSIPs.",
        f"- Corrected report-quarter statuses: **{s['not_listed_as_filed']} absent / {s['deleted_as_of_list']} deleted**.",
        f"- Check-digit mismatches: **{s['check_digit_mismatches']}**; all original CUSIP strings are preserved.",
        "",
        "## Cross-quarter anomaly disposition",
        "",
        f"- Issuer-label alternate candidates verified in the Q3 2026 list: **{s['issuer_label_candidates_verified']}**; candidates are not accepted mappings.",
        f"- Explicit SEC *D* to *A* transition pairs verified: **{s['delete_add_pairs_verified']}**; these are not asserted to be economically identical securities.",
        f"- CUSIPs without a reviewed alternate: **{s['unresolved_no_alternate']}**.",
        f"- Old CUSIPs present in at least one earlier quarter list: **{s['present_in_any_prior_quarter']}**.",
        f"- Old CUSIPs absent from all eight corrected quarter lists: **{s['absent_from_all_eight']}**.",
        "",
        "| As-filed CUSIP | Manager | As-filed issuer | Check digit | Report-quarter status | Candidate / transition | Disposition |",
        "|---|---|---|---|---|---|---|",
    ]
    for item in result["anomalies"]:
        manager = item["filing_manager_name"].replace("|", "/")
        issuer = item["issuer_as_filed"].replace("|", "/")
        lines.append(
            f"| {item['cusip_as_filed']} | {manager} | {issuer} | "
            f"{item['cusip_check_digit_status']} | {item['report_quarter_status']} | "
            f"{item['candidate_cusip'] or '—'} | {item['review_disposition']} |"
        )
    lines += [
        "",
        "### Candidate evidence in the 2026Q3 Official List",
        "",
        "| As-filed CUSIP | Candidate CUSIP | Official List issuer / description | Line | Status |",
        "|---|---|---|---:|---|",
    ]
    for item in result["anomalies"]:
        if item["candidate_cusip"]:
            lines.append(
                f"| {item['cusip_as_filed']} | {item['candidate_cusip']} | "
                f"{item.get('candidate_issuer') or '—'} | "
                f"{item.get('candidate_line_number') or '—'} | {item['candidate_status']} |"
            )
    lines += [
        "",
        "## SEC Official List versions used",
        "",
        "| Quarter | Source type | Extracted lines / pages | Unique CUSIPs | Deleted-only | SHA-256 prefix |",
        "|---|---|---:|---:|---:|---|",
    ]
    for quarter, meta in sorted(result["official_lists"].items()):
        lines.append(
            f"| {quarter} | {meta.get('source_type', 'TXT')} | "
            f"{meta.get('lines', meta.get('pages', '—')):,} | {meta['unique_cusips']:,} | "
            f"{meta['deleted_only_cusips']:,} | {meta['sha256'][:16]}… |"
        )
    lines += [
        "",
        "## Point-in-time and interpretation limits",
        "",
        "- The SEC describes these lists as quarterly Section 13(f) eligibility references. They are not complete issuer/security masters.",
        "- Exact first-publication timestamps for historical list versions remain uncertified. PDF run time is a generation timestamp, not proof of first public availability.",
        "- A valid CUSIP check digit establishes only syntactic integrity; it does not establish correct issuer/class identity or Section 13(f) eligibility.",
        "- A CUSIP absent from the Q3 2026 Official List is not automatically an invalid identifier. The QQQ row has a valid check digit; its reportability needs separate adjudication.",
        "- The six issuer-label candidates remain quarantined. The three malformed as-filed CUSIPs are not repaired despite plausible current-list alternatives.",
        "- The two *D*/*A* pairs are list-level transitions, not proof of fungibility or identical economic exposure.",
        "- No fuzzy matching, ticker inference, or automatic corporate-action repair is permitted.",
        "- The 15-filing sample is not a broad manager-universe census; seven White Sand quarter snapshots remain one manager, not seven independent managers.",
        "- No manager-flow feature, holdings-change signal, return test, alpha, chronological OOS, bootstrap/LOO, or independent holdout is performed.",
        "",
        "## Disposition",
        "",
        "Keep all corrected anomalies quarantined from holdings-change features until a separately sourced, effective-dated security master resolves issuer, class, corporate actions, and 13F eligibility. Next gate: expand the cohort across independent managers and quarters, then audit security-class and amendment completeness before any signal test.",
        "",
        "No paid data; spend USD 0. No strategy, benchmark, exposure, or production change. F80 remains optional.",
        "",
        "## Reproduction",
        "",
        "~~~bash",
        "python -m unittest -v research.test_phase758_sec13f_cusip_anomaly_chronology",
        "python -m research.phase758_sec13f_cusip_anomaly_chronology --output-dir research",
        "~~~",
        "",
    ]
    return "\n".join(lines)


def run_live_audit(
    csv_path: Path = PHASE757_CSV,
    json_path: Path = PHASE757_JSON,
    output_dir: Path = Path("research"),
    fetch_bytes=None,
    expected_hash: str | None = EXPECTED_PHASE757_CSV_SHA256,
) -> dict[str, Any]:
    rows, original_anomaly_rows, csv_sha, phase757_json = read_phase757_inputs(
        csv_path, json_path, expected_hash=expected_hash
    )
    configure_sec_user_agent()
    fetch = fetch_bytes or (lambda url: sec_transport.fetch_bytes(url, sec=True, timeout=90, retries=4))
    lists_by_quarter: dict[str, dict[str, list[dict[str, Any]]]] = {}
    list_meta: dict[str, dict[str, Any]] = {}
    raw_lists: dict[str, bytes] = {}
    for quarter, url in sorted(phase757.OFFICIAL_LIST_URLS.items()):
        if quarter == "2025Q3":
            continue
        raw = fetch(url)
        raw_lists[quarter] = raw
        parsed, meta = parse_list_with_line_numbers(raw, quarter=quarter, source_url=url)
        meta["source_type"] = "TXT_FIXED_WIDTH"
        lists_by_quarter[quarter] = parsed
        list_meta[quarter] = meta
        time.sleep(0.15)

    q3_text_url = phase757.OFFICIAL_LIST_URLS["2025Q3"]
    q3_text_raw = fetch(q3_text_url)
    q3_text_records, q3_text_meta = phase757.parse_official_list(
        q3_text_raw, quarter="2025Q3", source_url=q3_text_url
    )
    q1_text_sha = hashlib.sha256(raw_lists["2025Q1"]).hexdigest()
    q3_text_sha = hashlib.sha256(q3_text_raw).hexdigest()
    q3_pdf_url = PDF_LIST_URLS["2025Q3"]
    q3_pdf_raw = fetch(q3_pdf_url)
    q3_pdf_records, q3_pdf_meta = parse_official_list_pdf(
        q3_pdf_raw, quarter="2025Q3", source_url=q3_pdf_url
    )
    q3_text_pdf_symmetric_difference = len(
        set(q3_text_records).symmetric_difference(set(q3_pdf_records))
    )
    q3_pdf_cusips = set(q3_pdf_records)
    q3_text_only = len(set(q3_text_records) - q3_pdf_cusips)
    q3_pdf_only = len(q3_pdf_cusips - set(q3_text_records))
    q3_text_identical_to_q1 = q3_text_sha == q1_text_sha
    q3_pdf_meta.update({
        "text_file_url": q3_text_url,
        "text_file_sha256": q3_text_sha,
        "q1_text_file_sha256": q1_text_sha,
        "text_file_identical_to_2025Q1": q3_text_identical_to_q1,
        "text_file_quarantined": q3_text_identical_to_q1,
        "text_file_lines": q3_text_meta["lines"],
        "text_file_unique_cusips": q3_text_meta["unique_cusips"],
        "text_file_only_cusips_vs_pdf": q3_text_only,
        "pdf_only_cusips_vs_text_file": q3_pdf_only,
        "text_pdf_cusip_symmetric_difference": q3_text_pdf_symmetric_difference,
    })
    lists_by_quarter["2025Q3"] = q3_pdf_records
    list_meta["2025Q3"] = q3_pdf_meta

    corrected_rows = recompute_phase757_membership(rows, lists_by_quarter)
    corrected_anomaly_rows = [
        row for row in corrected_rows
        if row["corrected_official_list_status"] != "LISTED_CURRENT"
        or row["cusip_check_digit_status"] != "CHECK_DIGIT_MATCH"
    ]
    anomalies = build_anomaly_records(corrected_anomaly_rows, lists_by_quarter)
    candidate_failures = sum(
        bool(item["candidate_cusip"]) and not item["candidate_verified"]
        for item in anomalies
    )
    original_status_counts = dict(sorted(Counter(x["official_list_status"] for x in rows).items()))
    corrected_status_counts = dict(sorted(Counter(x["corrected_official_list_status"] for x in corrected_rows).items()))
    changed_rows = [x for x in corrected_rows if x["membership_status_changed"]]
    changed_by_quarter = dict(sorted(Counter(x["official_list_quarter"] for x in changed_rows).items()))
    reconciliation = {
        "rows_rechecked": len(corrected_rows),
        "rows_in_2025Q3": sum(x["official_list_quarter"] == "2025Q3" for x in corrected_rows),
        "membership_status_changed_rows": len(changed_rows),
        "membership_status_changed_rows_by_quarter": changed_by_quarter,
        "original_flagged_rows": len(original_anomaly_rows),
        "corrected_flagged_rows": len(corrected_anomaly_rows),
        "original_status_counts": original_status_counts,
        "corrected_status_counts": corrected_status_counts,
        "q3_2025_text_identical_to_q1": q3_text_identical_to_q1,
        "q3_2025_text_pdf_cusip_symmetric_difference": q3_text_pdf_symmetric_difference,
    }
    summary = {
        "phase757_rows": len(rows),
        "corrected_anomaly_rows": len(corrected_anomaly_rows),
        "unique_cusips": len(anomalies),
        "not_listed_as_filed": sum(x["corrected_official_list_status"] == "NOT_LISTED_AS_FILED" for x in corrected_anomaly_rows),
        "deleted_as_of_list": sum(x["corrected_official_list_status"] == "DELETED_AS_OF_LIST" for x in corrected_anomaly_rows),
        "check_digit_mismatches": sum(x["cusip_check_digit_status"] == "CHECK_DIGIT_MISMATCH" for x in corrected_anomaly_rows),
        "issuer_label_candidates_verified": sum(
            x["review_disposition"] == "ISSUER_LABEL_CANDIDATE_ONLY" and x["candidate_verified"] for x in anomalies
        ),
        "delete_add_pairs_verified": sum(
            x["review_disposition"] == "DELETE_ADD_PAIR_NOT_EQUIVALENCE" and x["candidate_verified"] for x in anomalies
        ),
        "unresolved_no_alternate": sum(x["review_disposition"] == "UNRESOLVED_NO_REVIEWED_ALTERNATE" for x in anomalies),
        "candidate_verification_failures": candidate_failures,
        "present_in_any_prior_quarter": sum(bool(x["quarters_listed_before_q3"]) for x in anomalies),
        "absent_from_all_eight": sum(
            all(v == "NOT_LISTED_AS_FILED" for v in x["cross_quarter_status"].values())
            for x in anomalies
        ),
    }
    if q3_text_identical_to_q1 and q3_text_pdf_symmetric_difference == 0:
        raise ValueError("q3_2025_pdf_text_source_alias_not_detected")
    if summary["issuer_label_candidates_verified"] != len(CANDIDATE_ALTERNATES):
        raise ValueError("issuer_label_candidate_verification_count_mismatch")
    if summary["delete_add_pairs_verified"] != len(DELETE_ADD_TRANSITIONS):
        raise ValueError("delete_add_transition_verification_count_mismatch")
    if candidate_failures:
        raise ValueError("candidate_verification_failures:" + str(candidate_failures))
    result = {
        "phase": PHASE,
        "title": "SEC 13F cross-quarter CUSIP anomaly chronology with 2025Q3 PDF correction",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "as_of": AS_OF,
        "status": "PASS_BOUNDED_CUSIP_ANOMALY_CHRONOLOGY_SOURCE_CORRECTED",
        "source": {
            "phase757_csv": str(csv_path),
            "phase757_csv_sha256": csv_sha,
            "phase757_json": str(json_path),
            "phase757_phase": phase757_json.get("phase"),
            "sec_official_list_page": phase757.OFFICIAL_LIST_PAGE_URL,
            "q3_text_identical_to_q1": q3_text_identical_to_q1,
            "q3_text_pdf_symmetric_difference": q3_text_pdf_symmetric_difference,
            "q3_text_only_cusips_vs_pdf": q3_text_only,
            "q3_pdf_only_cusips_vs_text": q3_pdf_only,
            "exact_initial_publication_timestamps_certified": False,
            "raw_pdf_persisted": False,
            "full_pdf_text_persisted": False,
        },
        "phase757_reconciliation": reconciliation,
        "summary": summary,
        "official_lists": list_meta,
        "anomalies": anomalies,
        "guardrails": {
            "cusip_repairs": False,
            "automatic_mapping": False,
            "fuzzy_mapping": False,
            "ticker_inference": False,
            "raw_xml_committed": False,
            "raw_pdf_committed": False,
            "full_official_list_committed": False,
            "holdings_quantities_committed": False,
            "holdings_values_committed": False,
            "voting_quantities_committed": False,
            "signal_eligible": False,
            "alpha_tested": False,
            "oos_tested": False,
            "bootstrap_loo": False,
            "holdout_used": False,
            "production_changed": False,
            "data_spend_usd": 0,
            "f80_is_constraint": False,
        },
    }
    output_dir.mkdir(parents=True, exist_ok=True)
    output_json = output_dir / OUTPUT_JSON.name
    output_csv = output_dir / OUTPUT_CSV.name
    output_md = output_dir / OUTPUT_MD.name
    output_json.write_text(json.dumps(result, indent=2, sort_keys=True), encoding="utf-8")
    fields = [
        "cusip_as_filed", "filing_manager_name", "filing_manager_names", "accessions",
        "issuer_as_filed", "title_of_class_as_filed", "cusip_check_digit_status",
        "expected_check_digit", "observed_check_digit", "report_quarters",
        "report_quarter_status", "quarters_listed_before_q3",
        *[f"status_{q}" for q in sorted(list_meta)],
        "candidate_cusip", "candidate_verified", "candidate_issuer", "candidate_description",
        "candidate_status", "candidate_line_number", "review_disposition", "reason", "manual_note",
    ]
    with output_csv.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for item in anomalies:
            flat = dict(item)
            flat["accessions"] = ";".join(item["accessions"])
            flat["filing_manager_names"] = ";".join(item["filing_manager_names"])
            flat["report_quarters"] = ";".join(item["report_quarters"])
            flat["quarters_listed_before_q3"] = ";".join(item["quarters_listed_before_q3"])
            for quarter, status in item["cross_quarter_status"].items():
                flat[f"status_{quarter}"] = status
            writer.writerow(flat)
    output_md.write_text(render_report(result), encoding="utf-8")
    return result

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--phase757-csv", default=str(PHASE757_CSV))
    parser.add_argument("--phase757-json", default=str(PHASE757_JSON))
    parser.add_argument("--output-dir", default="research")
    args = parser.parse_args()
    try:
        result = run_live_audit(
            Path(args.phase757_csv), Path(args.phase757_json), Path(args.output_dir)
        )
    except Exception as error:
        print(json.dumps({
            "phase": PHASE, "status": "BLOCKED_OR_REVIEW",
            "error_type": type(error).__name__, "error": str(error)[:500],
        }, indent=2))
        return 1
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["status"] == "PASS_BOUNDED_CUSIP_ANOMALY_CHRONOLOGY_SOURCE_CORRECTED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
