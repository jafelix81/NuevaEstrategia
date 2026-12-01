#!/usr/bin/env python3
"""Phase 757 — bounded SEC 13F information-table availability and identity coverage audit."""
from __future__ import annotations
import argparse, csv, hashlib, json, re, sys, time, xml.etree.ElementTree as ET
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path: sys.path.insert(0, str(ROOT))
from research import phase401_form144a_full_parent_identity_census as sec_transport
from research.phase614_sec_13f_first_seen_capture import configure_sec_user_agent
from research.phase700_sec13f_cusip_checkdigit_audit import classify_cusip

PHASE = 757
PHASE755_JSON = Path("research/phase755_sec13f_primary_document_identity_census_2026-11-30.json")
PHASE756_JSON = Path("research/phase756_sec13f_acceptance_clock_pit_audit_2026-11-30.json")
OFFICIAL_LIST_URLS = {
    "2024Q4": "https://www.sec.gov/files/investment/13flist2024q4.txt",
    "2025Q1": "https://www.sec.gov/files/investment/13flist2025q1.txt",
    "2025Q2": "https://www.sec.gov/files/investment/13flist2025q2.txt",
    "2025Q3": "https://www.sec.gov/files/investment/13flist2025q3-txt.txt",
    "2025Q4": "https://www.sec.gov/files/investment/13flist2025q4.txt",
    "2026Q1": "https://www.sec.gov/files/investment/13flist2026q1.txt",
    "2026Q2": "https://www.sec.gov/files/investment/13flist2026q2-txt.txt",
    "2026Q3": "https://www.sec.gov/files/investment/13flist2026q3.txt",
}
OFFICIAL_LIST_PAGE_URL = "https://www.sec.gov/rules-regulations/staff-guidance/official-list-section-13f-securities"
SEC_ARCHIVES = "https://www.sec.gov/Archives/edgar/data"
EXPECTED_FEED_FILINGS = 15
EXPECTED_FORMS = {"13F-HR": 13, "13F-HR/A": 2}
ROW_FIELDS = (
    "accession", "report_period", "official_list_quarter", "filing_date", "availability_upper_bound_utc",
    "next_eligible_session_open_utc", "xml_filename", "xml_sha256", "row_number",
    "cusip_as_filed", "issuer_as_filed", "title_of_class_as_filed", "put_call",
    "investment_discretion", "other_manager", "figi_present",
    "cusip_check_digit_status", "official_list_status", "official_list_issuer",
    "official_list_description", "issuer_exact_match", "title_exact_match",
)

def local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1].lower()

def clean_text(value: Any) -> str:
    return " ".join(str(value or "").split())

def norm_label(value: Any) -> str:
    return re.sub(r"[^A-Z0-9]+", " ", clean_text(value).upper()).strip()

def find_first(parent: ET.Element | None, name: str) -> ET.Element | None:
    if parent is None: return None
    wanted = name.lower()
    for node in parent.iter():
        if local_name(node.tag) == wanted: return node
    return None

def first_text(parent: ET.Element | None, name: str) -> str:
    node = find_first(parent, name)
    return clean_text(node.text if node is not None else "")

def quarter_for_report_period(report_period: str) -> str:
    try:
        dt = datetime.strptime(str(report_period), "%Y-%m-%d").date()
    except ValueError as error:
        raise ValueError("invalid_13f_report_period:" + str(report_period)) from error
    quarter_ends = {(3, 31): 1, (6, 30): 2, (9, 30): 3, (12, 31): 4}
    q = quarter_ends.get((dt.month, dt.day))
    if q is None:
        raise ValueError("report_period_is_not_calendar_quarter_end:" + str(report_period))
    return f"{dt.year}Q{q}"


def quarter_end_for_quarter(quarter: str) -> str:
    match = re.fullmatch(r"(\d{4})Q([1-4])", str(quarter))
    if not match:
        raise ValueError("invalid_official_list_quarter:" + str(quarter))
    year, q = int(match.group(1)), int(match.group(2))
    month_day = {1: (3, 31), 2: (6, 30), 3: (9, 30), 4: (12, 31)}[q]
    return f"{year:04d}-{month_day[0]:02d}-{month_day[1]:02d}"


def parse_official_list(
    raw: bytes, min_lines: int = 8_000, quarter: str | None = None,
    source_url: str | None = None,
) -> tuple[dict[str, list[dict[str, str]]], dict[str, Any]]:
    decoded = raw.decode("utf-8-sig", errors="replace")
    lines = decoded.splitlines()
    if len(lines) < min_lines:
        raise ValueError(f"official_list_appears_incomplete:{quarter}:{len(lines)}")
    records: dict[str, list[dict[str, str]]] = {}
    duplicate_ids = malformed = 0
    status_counts = Counter()
    for line in lines:
        if len(line) < 9:
            malformed += 1
            continue
        cusip = line[0:9].strip().upper()
        if not re.fullmatch(r"[A-Z0-9]{9}", cusip):
            malformed += 1
            continue
        record = {
            "cusip": cusip,
            "option_indicator": line[9:10].strip() if len(line) >= 10 else "",
            "issuer": clean_text(line[10:40]) if len(line) >= 40 else "",
            "description": clean_text(line[40:67]) if len(line) >= 67 else "",
            "status": clean_text(line[67:70]) if len(line) >= 70 else "",
        }
        status_counts[record["status"] or "CURRENT_UNMARKED"] += 1
        if cusip in records:
            duplicate_ids += 1
        records.setdefault(cusip, []).append(record)
    if len(records) < int(min_lines * 0.70):
        raise ValueError(f"official_list_unique_id_count_too_low:{quarter}:{len(records)}")
    active_cusips = sum(any(x["status"] != "*D*" for x in items) for items in records.values())
    deleted_only_cusips = sum(all(x["status"] == "*D*" for x in items) for items in records.values())
    mixed_status_cusips = sum(
        any(x["status"] == "*D*" for x in items) and any(x["status"] != "*D*" for x in items)
        for items in records.values()
    )
    conflicting_label_cusips = sum(
        len({(x["issuer"], x["description"]) for x in items}) > 1 for items in records.values()
    )
    return records, {
        "quarter": quarter,
        "url": source_url or OFFICIAL_LIST_URLS.get(str(quarter), ""),
        "page_url": OFFICIAL_LIST_PAGE_URL,
        "bytes": len(raw), "lines": len(lines), "unique_cusips": len(records),
        "duplicate_cusip_lines": duplicate_ids,
        "duplicate_cusip_groups": sum(len(items) > 1 for items in records.values()),
        "conflicting_duplicate_cusips": conflicting_label_cusips,
        "mixed_deleted_and_active_cusips": mixed_status_cusips,
        "active_cusips": active_cusips, "deleted_only_cusips": deleted_only_cusips,
        "status_counts": dict(sorted(status_counts.items())),
        "malformed_lines": malformed,
        "sha256": hashlib.sha256(raw).hexdigest(),
        "current_as_of": quarter_end_for_quarter(quarter) if quarter else None,
        "current_on_sec_official_page_at_audit": True,
        "exact_initial_publication_timestamp_certified": False,
    }

def parse_index_json(raw: bytes) -> list[dict[str, Any]]:
    payload = json.loads(raw.decode("utf-8"))
    items = payload.get("directory", {}).get("item", [])
    if not isinstance(items, list): raise ValueError("sec_index_json_directory_items_missing")
    return [item for item in items if isinstance(item, dict) and item.get("name")]

def extract_information_table_rows(raw: bytes) -> list[dict[str, str]]:
    root = ET.fromstring(raw)
    output: list[dict[str, str]] = []
    for node in root.iter():
        if local_name(node.tag) != "infotable": continue
        cusip_node = find_first(node, "cusip")
        issuer_node = find_first(node, "nameOfIssuer")
        title_node = find_first(node, "titleOfClass")
        if cusip_node is None or issuer_node is None or title_node is None: continue
        share_node, value_node = find_first(node, "sshPrnamt"), find_first(node, "value")
        share_type_node = find_first(node, "sshPrnamtType")
        voting_node = find_first(node, "votingAuthority")
        output.append({
            "cusip": clean_text(cusip_node.text).upper(),
            "issuer": clean_text(issuer_node.text), "title": clean_text(title_node.text),
            "put_call": first_text(node, "putCall"),
            "investment_discretion": first_text(node, "investmentDiscretion"),
            "other_manager": first_text(node, "otherManager"),
            "figi": first_text(node, "figi"),
            "share_type": clean_text(share_type_node.text if share_type_node is not None else ""),
            "voting_sole": first_text(voting_node, "sole"),
            "voting_shared": first_text(voting_node, "shared"),
            "voting_none": first_text(voting_node, "none"),
            "_share_amount": clean_text(share_node.text if share_node is not None else ""),
            "_value": clean_text(value_node.text if value_node is not None else ""),
        })
    return output

def build_row_audit(filing, source_row, row_number, xml_filename, xml_sha256, official_list):
    cusip = clean_text(source_row.get("cusip")).upper()
    if not re.fullmatch(r"[A-Z0-9]{9}", cusip):
        membership, candidates, check_digit_status = "INVALID_CUSIP", [], "INVALID_LENGTH_OR_CHARACTERS"
    else:
        raw_candidates = official_list.get(cusip, [])
        candidates = [raw_candidates] if isinstance(raw_candidates, dict) else list(raw_candidates)
        active_candidates = [x for x in candidates if x.get("status") != "*D*"]
        deleted_candidates = [x for x in candidates if x.get("status") == "*D*"]
        if active_candidates and deleted_candidates:
            membership = "LIST_STATUS_CONFLICT"
        elif active_candidates:
            membership = "LISTED_CURRENT"
        elif deleted_candidates:
            membership = "DELETED_AS_OF_LIST"
        else:
            membership = "NOT_LISTED_AS_FILED"
        check_digit_status = classify_cusip(cusip).get("status", "UNKNOWN")
    active_candidates = [x for x in candidates if x.get("status") != "*D*"]
    label_candidates = active_candidates or candidates
    official_issuers = sorted({x.get("issuer", "") for x in label_candidates if x.get("issuer")})
    official_descriptions = sorted({x.get("description", "") for x in label_candidates if x.get("description")})
    issuer, title = clean_text(source_row.get("issuer")), clean_text(source_row.get("title"))
    return {
        "accession": filing["accession"], "report_period": filing.get("report_period"),
        "official_list_quarter": filing.get("official_list_quarter"),
        "filing_date": filing.get("filing_date"),
        "availability_upper_bound_utc": filing.get("availability_upper_bound_utc"),
        "next_eligible_session_open_utc": filing.get("next_xnys_session_open_after_upper_bound_utc"),
        "xml_filename": xml_filename, "xml_sha256": xml_sha256, "row_number": row_number,
        "cusip_as_filed": cusip, "issuer_as_filed": issuer, "title_of_class_as_filed": title,
        "put_call": clean_text(source_row.get("put_call")),
        "investment_discretion": clean_text(source_row.get("investment_discretion")),
        "other_manager": clean_text(source_row.get("other_manager")),
        "figi_present": bool(clean_text(source_row.get("figi"))),
        "cusip_check_digit_status": check_digit_status, "official_list_status": membership,
        "official_list_issuer": " || ".join(official_issuers),
        "official_list_description": " || ".join(official_descriptions),
        "issuer_exact_match": bool(active_candidates) and any(norm_label(issuer) == norm_label(x.get("issuer")) for x in active_candidates),
        "title_exact_match": bool(active_candidates) and any(norm_label(title) == norm_label(x.get("description")) for x in active_candidates),
    }

def validate_frozen_inputs(phase755, phase756, phase755_raw):
    expected_hash = phase756.get("source", {}).get("phase755_json_sha256")
    if expected_hash != hashlib.sha256(phase755_raw).hexdigest():
        raise ValueError("phase755_json_hash_does_not_match_phase756_source")
    filings = [x for x in phase755.get("filings", []) if x.get("fetch_status") == "OK"]
    feed_rows = [x for x in phase756.get("records", []) if x.get("source_role") == "feed_observation"]
    if len(filings) != EXPECTED_FEED_FILINGS or len(feed_rows) != EXPECTED_FEED_FILINGS:
        raise ValueError("unexpected_frozen_feed_filing_count")
    if Counter(x.get("expected_form") for x in filings) != Counter(EXPECTED_FORMS):
        raise ValueError("unexpected_phase755_form_counts")
    if Counter(x.get("form") for x in feed_rows) != Counter(EXPECTED_FORMS):
        raise ValueError("unexpected_phase756_form_counts")
    clocks = {x["accession"]: x for x in feed_rows}
    if set(clocks) != {x["accession"] for x in filings}:
        raise ValueError("phase755_phase756_accession_sets_differ")
    output = []
    for filing in filings:
        clock = clocks[filing["accession"]]
        if clock.get("header_status") != "PASS" or not clock.get("first_seen_after_acceptance") or not clock.get("next_xnys_session_open_after_upper_bound_utc"):
            raise ValueError("phase756_pit_clock_not_passed:" + filing["accession"])
        report_quarter = quarter_for_report_period(filing.get("report_period"))
        if report_quarter not in OFFICIAL_LIST_URLS:
            raise ValueError("official_list_quarter_not_available:" + report_quarter)
        output.append({
            **filing,
            "official_list_quarter": report_quarter,
            "availability_upper_bound_utc": clock.get("availability_upper_bound_utc"),
            "next_xnys_session_open_after_upper_bound_utc": clock.get("next_xnys_session_open_after_upper_bound_utc"),
            "acceptance_datetime_utc": clock.get("acceptance_datetime_utc"),
        })
    return sorted(output, key=lambda x: (x.get("filing_date", ""), x["accession"]))

def fetch_json(url: str) -> bytes:
    return sec_transport.fetch_bytes(url, sec=True, timeout=60, retries=4)

def audit_one_filing(filing, official_list, official_list_quarter=None, official_list_meta=None, fetch_bytes=fetch_json):
    cik = re.sub(r"\D", "", str(filing.get("primary_filer_cik") or filing.get("feed_path_cik") or "")).zfill(10)
    accession = str(filing["accession"])
    if not re.fullmatch(r"\d{10}", cik) or not re.fullmatch(r"\d{10}-\d{2}-\d{6}", accession):
        raise ValueError("invalid_filer_or_accession_identity")
    accession_path = accession.replace("-", "")
    base = f"{SEC_ARCHIVES}/{int(cik)}/{accession_path}"
    index_url = f"{base}/index.json"
    index_raw = fetch_bytes(index_url)
    index_items = parse_index_json(index_raw)
    xml_items = [
        x for x in index_items
        if str(x.get("name", "")).lower().endswith(".xml")
        and str(x.get("name", "")).lower() != "index.xml"
        and int(x.get("size") or 0) > 0
    ]
    if not xml_items: raise ValueError("no_nonempty_xml_documents_in_sec_index")
    if len(xml_items) > 20: raise ValueError("unexpectedly_many_xml_documents_in_sec_index")
    table_files, xml_errors = [], []
    for item in xml_items:
        filename = str(item["name"])
        try:
            raw = fetch_bytes(f"{base}/{filename}")
            rows = extract_information_table_rows(raw)
            if rows: table_files.append((filename, raw, rows))
        except Exception as error:
            xml_errors.append(f"{filename}:{type(error).__name__}")
        time.sleep(0.15)
    if len(table_files) != 1:
        status = "NO_INFORMATION_TABLE_XML" if not table_files else "MULTIPLE_INFORMATION_TABLE_XML_FILES"
        raise ValueError(status + (":" + "|".join(xml_errors[:4]) if xml_errors else ""))
    filename, raw, source_rows = table_files[0]
    digest = hashlib.sha256(raw).hexdigest()
    row_audits = [build_row_audit(filing, row, i + 1, filename, digest, official_list) for i, row in enumerate(source_rows)]
    fingerprints = Counter(
        hashlib.sha256(json.dumps({
            "cusip": x.get("cusip"), "issuer": x.get("issuer"), "title": x.get("title"),
            "put_call": x.get("put_call"), "investment_discretion": x.get("investment_discretion"),
            "other_manager": x.get("other_manager"), "figi": x.get("figi"),
            "share_type": x.get("share_type"), "voting_sole": x.get("voting_sole"),
            "voting_shared": x.get("voting_shared"), "voting_none": x.get("voting_none"),
            "shares": x.get("_share_amount"), "value": x.get("_value"),
        }, sort_keys=True).encode("utf-8")).hexdigest()
        for x in source_rows
    )
    duplicates = sum(count - 1 for count in fingerprints.values() if count > 1)
    membership = Counter(x["official_list_status"] for x in row_audits)
    checks = Counter(x["cusip_check_digit_status"] for x in row_audits)
    summary = {
        "accession": accession, "form": filing.get("expected_form"),
        "filing_date": filing.get("filing_date"), "report_period": filing.get("report_period"),
        "official_list_quarter": official_list_quarter or filing.get("official_list_quarter"),
        "official_list_url": (official_list_meta or {}).get("url", ""),
        "official_list_sha256": (official_list_meta or {}).get("sha256", ""),
        "filer_cik": filing.get("primary_filer_cik"), "filing_manager_name": filing.get("filing_manager_name"),
        "form13f_file_number": filing.get("form13f_file_number"),
        "is_amendment": filing.get("is_amendment"), "amendment_no": filing.get("amendment_no"),
        "amendment_type": filing.get("amendment_type"),
        "acceptance_datetime_utc": filing.get("acceptance_datetime_utc"),
        "availability_upper_bound_utc": filing.get("availability_upper_bound_utc"),
        "next_eligible_session_open_utc": filing.get("next_xnys_session_open_after_upper_bound_utc"),
        "index_url": index_url, "index_sha256": hashlib.sha256(index_raw).hexdigest(),
        "index_bytes": len(index_raw), "xml_filename": filename, "xml_sha256": digest,
        "xml_bytes": len(raw), "xml_document_count": len(xml_items),
        "xml_fetch_error_count": len(xml_errors), "information_table_rows": len(row_audits),
        "unique_cusips": len({x["cusip_as_filed"] for x in row_audits if x["cusip_as_filed"]}),
        "figi_rows": sum(bool(x["figi_present"]) for x in row_audits),
        "option_rows": sum(bool(x["put_call"]) for x in row_audits),
        "repeated_position_fingerprint_rows": duplicates,
        "official_list_membership": dict(sorted(membership.items())),
        "cusip_check_digit_status": dict(sorted(checks.items())),
        "issuer_exact_match_rows": sum(x["issuer_exact_match"] for x in row_audits),
        "title_exact_match_rows": sum(x["title_exact_match"] for x in row_audits),
        "status": "PASS_INFORMATION_TABLE_FOUND",
    }
    return summary, row_audits

def render_report(result):
    s = result["summary"]
    list_meta = result["source"]["official_lists"]
    lines = [
        "# Phase 757 — SEC 13F information-table availability and identity coverage",
        "", f"Audit date: {result['as_of']}", f"Status: **{result['status']}**", "",
        "## Scope and point-in-time controls", "",
        "- Frozen denominator: 15 Phase 614 feed observations (13 13F-HR, 2 13F-HR/A), already reconciled to primary filer identity in Phase 755.",
        "- All 15 use the Phase 756 acceptance/collector upper-bound clock; eligibility is the next XNYS session open, not quarter-end.",
        "- Each filing is matched to the SEC Official List for its own report-period quarter (2024Q4–2026Q3), not to the latest list at filing date. The SEC describes each list as current as of quarter-end and suitable for filings for that quarter.",
        "- Exact initial public-release timestamps for the archived lists are not independently captured; the SEC's quarter-specific archive files and report-period applicability are preserved.",
        "- Official List rows marked *D* are treated as deleted for that quarter; *A* and unmarked rows remain current.",
        "- Repeated CUSIP lines are preserved. Exact issuer/class label comparisons are diagnostics, not identity corrections.",
        "- No raw XML, shares, values, or voting quantities are persisted. CSV output contains identity/coverage metadata only.", "",
        "## Results", "",
        f"- Information-table XML found: **{s['information_table_files_found']}/{s['feed_filings']}** filings.",
        f"- Information-table rows: **{s['information_table_rows']:,}** across **{s['unique_cusips']:,}** distinct as-filed CUSIPs.",
        f"- Report-period Official Lists used: **{s['official_list_quarter_count']}** distinct quarter versions.",
        f"- Current Official List status: **{s['listed_current_rows']:,} listed / {s['deleted_rows']:,} marked deleted / {s['not_listed_rows']:,} absent / {s['status_conflict_rows']:,} status conflicts / {s['invalid_cusip_rows']:,} invalid**.",
        f"- CUSIP check-digit status: **{s['check_digit_valid_rows']:,} matches / {s['check_digit_mismatch_rows']:,} mismatches / {s['check_digit_other_rows']:,} other**.",
        f"- FIGI populated: **{s['figi_rows']:,}/{s['information_table_rows']:,}** rows.",
        f"- Rows with nonblank PUTCALL: **{s['option_rows']:,}**.",
        f"- Repeated selected-field position fingerprints (not deduplicated): **{s['repeated_position_fingerprint_rows']:,}**.", "",
        "### Official List versions", "",
        "| Quarter | Current as of | Lines | Unique CUSIPs | Deleted-only CUSIPs | Repeated CUSIP lines |",
        "|---|---|---:|---:|---:|---:|",
    ]
    for quarter in sorted(list_meta):
        meta = list_meta[quarter]
        lines.append(
            f"| {quarter} | {meta['current_as_of']} | {meta['lines']:,} | "
            f"{meta['unique_cusips']:,} | {meta['deleted_only_cusips']:,} | "
            f"{meta['duplicate_cusip_lines']:,} |"
        )
    lines += [
        "", "### By filing", "",
        "| Accession | Form | Report period | List quarter | Rows | Unique CUSIPs | Current | Deleted | Absent | Conflict | Amendment |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    for item in result["filings"]:
        m = item["official_list_membership"]
        lines.append(
            f"| {item['accession']} | {item['form']} | {item['report_period']} | {item['official_list_quarter']} | "
            f"{item['information_table_rows']:,} | {item['unique_cusips']:,} | "
            f"{m.get('LISTED_CURRENT', 0):,} | {m.get('DELETED_AS_OF_LIST', 0):,} | "
            f"{m.get('NOT_LISTED_AS_FILED', 0):,} | {m.get('LIST_STATUS_CONFLICT', 0):,} | "
            f"{item.get('amendment_type') or '—'} |"
        )
    lines += [
        "", "## Interpretation and limits", "",
        "- Official List status is an exact CUSIP-as-filed test. A CUSIP on a *D* line is treated as deleted for that report-period quarter; repeated/conflicting CUSIP lines are preserved rather than resolved by overwriting.",
        "- The archived lists contain duplicate CUSIP lines and fixed-width/truncated labels. Issuer/title comparisons are exact-string diagnostics across candidate rows; no fuzzy matching or identifier repair is performed.",
        "- Repeated position fingerprints are selected-field matches, not proof of duplicate holdings; no rows were deduplicated.",
        "- Repeated quarterly snapshots from one filer on one filing date are not independent manager events. Amendments are not counted as new independent managers or trades.",
        "- Historical F80 membership, effective-dated ticker/security mapping, survivorship-free universe coverage, returns, incremental alpha, chronological OOS, bootstrap/LOO, and holdout remain untested.",
        "- Form 13F is a delayed quarterly holdings disclosure, not real-time order flow. No signal is eligible from this audit.", "",
        "## Disposition", "",
        "Continue only to effective-dated CUSIP/issuer/class mapping and historical-universe coverage. Manually adjudicate all deleted/absent/status-conflict CUSIPs and check-digit mismatches before any holdings-change feature. Do not calculate manager flow or promote a signal until identity, amendment state, report-quarter Official List eligibility, and conservative availability clocks all pass.",
        "", "No paid data; spend USD 0. No production or strategy change. F80 is a benchmark only, not a constraint.", "",
        "## Reproduction", "", "~~~bash",
        "python -m unittest -v research.test_phase757_sec13f_infotable_availability_coverage",
        "python -m research.phase757_sec13f_infotable_availability_coverage --output-dir research",
        "~~~", "",
    ]
    return "\n".join(lines)

def run_live_audit(phase755_path=PHASE755_JSON, phase756_path=PHASE756_JSON, output_dir=Path("research"), fetch_bytes=fetch_json):
    phase755_raw = phase755_path.read_bytes()
    phase755 = json.loads(phase755_raw.decode("utf-8"))
    phase756 = json.loads(phase756_path.read_text(encoding="utf-8"))
    filings = validate_frozen_inputs(phase755, phase756, phase755_raw)
    configure_sec_user_agent()
    quarters = sorted({quarter_for_report_period(x["report_period"]) for x in filings})
    official_lists: dict[str, dict[str, list[dict[str, str]]]] = {}
    official_meta_by_quarter: dict[str, dict[str, Any]] = {}
    for quarter in quarters:
        url = OFFICIAL_LIST_URLS.get(quarter)
        if not url:
            raise ValueError("official_list_url_missing_for_quarter:" + quarter)
        official_raw = fetch_bytes(url)
        official_lists[quarter], meta = parse_official_list(
            official_raw, quarter=quarter, source_url=url
        )
        official_meta_by_quarter[quarter] = meta
        time.sleep(0.15)
    output_dir.mkdir(parents=True, exist_ok=True)
    summaries, rows, failures = [], [], []
    for filing in filings:
        quarter = filing["official_list_quarter"]
        try:
            summary, row_audits = audit_one_filing(
                filing, official_lists[quarter], official_list_quarter=quarter,
                official_list_meta=official_meta_by_quarter[quarter], fetch_bytes=fetch_bytes
            )
            summaries.append(summary)
            rows.extend(row_audits)
        except Exception as error:
            failures.append({"accession": filing["accession"], "error_type": type(error).__name__, "error": str(error)[:300]})
        time.sleep(0.25)
    listed = sum(x["official_list_status"] == "LISTED_CURRENT" for x in rows)
    deleted = sum(x["official_list_status"] == "DELETED_AS_OF_LIST" for x in rows)
    not_listed = sum(x["official_list_status"] == "NOT_LISTED_AS_FILED" for x in rows)
    status_conflict = sum(x["official_list_status"] == "LIST_STATUS_CONFLICT" for x in rows)
    invalid = sum(x["official_list_status"] == "INVALID_CUSIP" for x in rows)
    check_valid = sum(x["cusip_check_digit_status"] == "CHECK_DIGIT_MATCH" for x in rows)
    check_mismatch = sum(x["cusip_check_digit_status"] == "CHECK_DIGIT_MISMATCH" for x in rows)
    summary = {
        "feed_filings": len(filings), "information_table_files_found": len(summaries),
        "information_table_rows": len(rows),
        "unique_cusips": len({x["cusip_as_filed"] for x in rows if x["cusip_as_filed"]}),
        "official_list_quarter_count": len(quarters),
        "listed_current_rows": listed, "deleted_rows": deleted, "not_listed_rows": not_listed,
        "status_conflict_rows": status_conflict, "invalid_cusip_rows": invalid,
        "check_digit_valid_rows": check_valid, "check_digit_mismatch_rows": check_mismatch,
        "check_digit_other_rows": len(rows) - check_valid - check_mismatch,
        "figi_rows": sum(x["figi_present"] for x in rows),
        "option_rows": sum(bool(x["put_call"]) for x in rows),
        "repeated_position_fingerprint_rows": sum(x["repeated_position_fingerprint_rows"] for x in summaries),
        "issuer_exact_match_rows": sum(x["issuer_exact_match_rows"] for x in summaries),
        "title_exact_match_rows": sum(x["title_exact_match_rows"] for x in summaries),
        "failure_count": len(failures),
    }
    complete = len(summaries) == EXPECTED_FEED_FILINGS and not failures
    result = {
        "phase": PHASE, "title": "SEC 13F information-table availability and identity coverage",
        "generated_utc": datetime.now(timezone.utc).isoformat(), "as_of": "2026-11-30",
        "status": "PASS_BOUNDED_INFORMATION_TABLE_COVERAGE" if complete else "PARTIAL_OR_REVIEW",
        "source": {
            "phase755_json": str(phase755_path),
            "phase755_json_sha256": hashlib.sha256(phase755_raw).hexdigest(),
            "phase756_json": str(phase756_path),
            "phase756_json_sha256": hashlib.sha256(phase756_path.read_bytes()).hexdigest(),
            "official_lists": official_meta_by_quarter,
            "official_list_rule": "Use the SEC Official List current as of the report-period quarter end; the SEC states it may be relied on for filings for that quarter. Exact initial publication timestamps are not captured.",
        },
        "summary": summary, "filings": summaries, "failures": failures,
        "limitations": [
            "Only the 15 frozen Phase 614 feed observations are covered; this is not a historical universe census.",
            "Each Official List is matched to the report-period quarter, not the later filing date; exact first-public release timestamps are not independently captured.",
            "Official List matching is exact CUSIP-as-filed status; deleted (*D*) rows are not current, and repeated/conflicting CUSIP lines are preserved.",
            "Repeated position fingerprints are selected-field matches only; no rows are deduplicated or treated as duplicate holdings.",
            "No effective-dated CUSIP-to-ticker/security-class master or historical F80 membership is created.",
            "No holdings-change feature, return test, incremental-alpha test, chronological OOS, bootstrap/LOO or holdout test is performed.",
        ],
        "guardrails": {
            "raw_xml_committed": False, "share_amounts_committed": False,
            "market_values_committed": False, "voting_quantities_committed": False,
            "cusip_repairs": False, "fuzzy_mapping": False,
            "historical_f80_membership_certified": False, "signal_eligible": False,
            "alpha_tested": False, "oos_tested": False, "bootstrap_loo": False,
            "holdout_used": False, "production_changed": False,
            "data_spend_usd": 0, "f80_is_constraint": False,
        },
    }
    (output_dir / "phase757_sec13f_infotable_availability_coverage_2026-11-30.json").write_text(json.dumps(result, indent=2, sort_keys=True), encoding="utf-8")
    with (output_dir / "phase757_sec13f_infotable_identity_rows_2026-11-30.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=ROW_FIELDS, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    (output_dir / "PHASE757_SEC13F_INFOTABLE_AVAILABILITY_COVERAGE_2026-11-30.md").write_text(render_report(result), encoding="utf-8")
    return result

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--phase755-json", default=str(PHASE755_JSON))
    parser.add_argument("--phase756-json", default=str(PHASE756_JSON))
    parser.add_argument("--output-dir", default="research")
    args = parser.parse_args()
    try:
        result = run_live_audit(Path(args.phase755_json), Path(args.phase756_json), Path(args.output_dir))
    except Exception as error:
        print(json.dumps({"phase": PHASE, "status": "BLOCKED_OR_REVIEW", "error_type": type(error).__name__, "error": str(error)[:500]}, indent=2))
        return 1
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["status"] == "PASS_BOUNDED_INFORMATION_TABLE_COVERAGE" else 1

if __name__ == "__main__":
    raise SystemExit(main())
