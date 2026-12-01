#!/usr/bin/env python3
"""Phase 758 — cross-quarter SEC 13F CUSIP anomaly chronology.

Identity/eligibility audit only. Candidate CUSIPs are never applied as
corrections, and the SEC Official List is not treated as a ticker master.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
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
    "73935A104": "Check digit matches, but the CUSIP is absent from all eight SEC Official Lists in this audit; investigate 13F reportability separately from identifier validity.",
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


def parse_list_with_line_numbers(raw: bytes, *, quarter: str, source_url: str):
    records, meta = phase757.parse_official_list(raw, quarter=quarter, source_url=source_url)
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
    for row in anomaly_rows:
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
        normalize_label(x.get("issuer")) == normalize_label(spec["expected_issuer"])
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
        q3_rows = q3_records.get(cusip, [])
        q3_status = status_for_records(q3_rows)
        if q3_status != first["official_list_status"]:
            raise ValueError("phase757_vs_phase758_q3_membership_mismatch:" + cusip)
        candidate = candidate_review(cusip, q3_records)
        output.append({
            "cusip_as_filed": cusip,
            "filing_manager_name": first.get("filing_manager_name", ""),
            "accessions": sorted({x["accession"] for x in observations}),
            "report_periods": sorted({x["report_period"] for x in observations}),
            "row_count": len(observations),
            "issuer_as_filed": first.get("issuer_as_filed", ""),
            "title_of_class_as_filed": first.get("title_of_class_as_filed", ""),
            "cusip_check_digit_status": first.get("cusip_check_digit_status", ""),
            "expected_check_digit": classify_cusip(cusip).get("expected_check_digit"),
            "observed_check_digit": classify_cusip(cusip).get("observed_check_digit"),
            "report_quarter_status": q3_status,
            "cross_quarter_status": chronology,
            "quarters_listed_before_q3": present_before_q3,
            "q3_source_lines": q3_rows,
            **candidate,
            "manual_note": MANUAL_NOTES.get(cusip, ""),
            "observations": [
                {
                    "accession": x["accession"], "filing_date": x["filing_date"],
                    "report_period": x["report_period"], "row_number": x["row_number"],
                    "xml_filename": x["xml_filename"], "xml_sha256": x["xml_sha256"],
                    "issuer_as_filed": x["issuer_as_filed"],
                    "title_of_class_as_filed": x["title_of_class_as_filed"],
                }
                for x in observations
            ],
        })
    return output
