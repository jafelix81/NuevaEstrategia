#!/usr/bin/env python3
"""Phase 774: source-level adjudication of six SEC 13F Summary Page/table value mismatches."""
from __future__ import annotations
import argparse, csv, hashlib, json, re, xml.etree.ElementTree as ET
from collections import Counter
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path
from research import phase401_form144a_full_parent_identity_census as transport
from research.phase614_sec_13f_first_seen_capture import configure_sec_user_agent

ROOT = Path(__file__).resolve().parents[1]
FILINGS = ROOT / "research/phase765_sec13f_vintage_filings_2026-12-01.csv"
HOLDINGS = ROOT / "research/phase765_sec13f_vintage_holdings_2026-12-01.csv"
OUT = ROOT / "research/phase774_sec13f_cover_table_value_mismatch_adjudication_2026-12-01.json"
REPORT = ROOT / "research/PHASE774_SEC13F_COVER_TABLE_VALUE_MISMATCH_ADJUDICATION_2026-12-01.md"

TARGETS = {
    "0001056559-26-000004": {"manager": "NORTH STAR ASSET MANAGEMENT INC", "structural_state": "STRUCTURALLY_CLEAN", "prior_disposition": "VALUE_WEIGHT_QUARANTINE"},
    "0001849529-26-000017": {"manager": "Revere Asset Management, Inc", "structural_state": "STRUCTURALLY_CLEAN", "prior_disposition": "VALUE_WEIGHT_QUARANTINE"},
    "0001729254-26-000004": {"manager": "Front Row Advisors LLC", "structural_state": "ENTRY_TOTAL_QUARANTINE", "prior_disposition": "STRUCTURAL_AND_VALUE_WEIGHT_QUARANTINE"},
    "0001132699-26-000008": {"manager": "VESTOR CAPITAL, LLC", "structural_state": "RESTATEMENT_ENTRY_TOTAL_QUARANTINE", "prior_disposition": "STRUCTURAL_AND_VALUE_WEIGHT_QUARANTINE"},
    "0000902219-26-000399": {"manager": "WELLINGTON MANAGEMENT GROUP LLP", "structural_state": "RESTATEMENT_DUPLICATE_KEY_QUARANTINE", "prior_disposition": "STRUCTURAL_AND_VALUE_WEIGHT_QUARANTINE"},
    "0001781919-26-000007": {"manager": "Core Capital Management & Research, inc.", "structural_state": "STRUCTURALLY_CLEAN", "prior_disposition": "VALUE_WEIGHT_QUARANTINE"},
}
ROW_FIELDS = ["issuer_as_filed", "title_as_filed", "cusip_as_filed", "put_call", "value_raw", "shares_raw", "share_type", "investment_discretion", "other_manager", "voting_sole", "voting_shared", "voting_none", "figi"]
KEY_FIELDS = ["issuer_as_filed", "title_as_filed", "cusip_as_filed", "put_call", "share_type", "investment_discretion", "other_manager"]


def clean(value):
    return " ".join(str(value or "").split())


def lname(tag):
    return str(tag).rsplit("}", 1)[-1].lower()


def find_node(parent, name):
    if parent is None:
        return None
    return next((node for node in parent.iter() if lname(node.tag) == name.lower()), None)


def node_text(parent, name):
    node = find_node(parent, name)
    return clean(node.text if node is not None else "")


def norm_cik(value):
    digits = re.sub(r"\D", "", value or "")
    return digits.zfill(10) if digits else ""


def norm_period(value):
    raw = clean(value)
    for fmt in ("%m-%d-%Y", "%Y-%m-%d", "%m/%d/%Y"):
        try:
            return datetime.strptime(raw, fmt).date().isoformat()
        except ValueError:
            pass
    return raw


def as_int(value, field):
    raw = clean(value).replace(",", "")
    if not re.fullmatch(r"-?\d+", raw):
        raise ValueError("non_integer_" + field + ":" + raw)
    return int(raw)


def parse_cover(raw):
    root = ET.fromstring(raw)
    header = find_node(root, "headerData")
    filer_info = find_node(header, "filerInfo")
    filer = find_node(filer_info, "filer")
    credentials = find_node(filer, "credentials")
    cover = find_node(root, "coverPage")
    manager = find_node(cover, "filingManager")
    summary = find_node(root, "summaryPage")
    entry_raw, value_raw = node_text(summary, "tableEntryTotal"), node_text(summary, "tableValueTotal")
    return {
        "form": node_text(header, "submissionType").upper(),
        "cik": norm_cik(node_text(credentials, "cik")),
        "manager": node_text(manager, "name"),
        "file_number": node_text(cover, "form13FFileNumber"),
        "report_period": norm_period(node_text(filer_info, "periodOfReport") or node_text(cover, "reportCalendarOrQuarter")),
        "summary_page_present": summary is not None,
        "entry_total_raw": entry_raw, "value_total_raw": value_raw,
        "entry_total": as_int(entry_raw, "entry_total") if entry_raw else None,
        "value_total": as_int(value_raw, "value_total") if value_raw else None,
        "confidential_omitted": node_text(summary, "isConfidentialOmitted").lower() == "true",
    }


def parse_table(raw):
    root = ET.fromstring(raw)
    rows = []
    for node in root.iter():
        if lname(node.tag) != "infotable":
            continue
        voting = find_node(node, "votingAuthority")
        rows.append({
            "issuer_as_filed": node_text(node, "nameOfIssuer"),
            "title_as_filed": node_text(node, "titleOfClass"),
            "cusip_as_filed": node_text(node, "cusip").upper(),
            "put_call": node_text(node, "putCall").upper(),
            "value_raw": node_text(node, "value"),
            "shares_raw": node_text(node, "sshPrnamt"),
            "share_type": node_text(node, "sshPrnamtType").upper(),
            "investment_discretion": node_text(node, "investmentDiscretion").upper(),
            "other_manager": node_text(node, "otherManager"),
            "voting_sole": node_text(voting, "sole"),
            "voting_shared": node_text(voting, "shared"),
            "voting_none": node_text(voting, "none"),
            "figi": node_text(node, "figi"),
        })
    return rows


def sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def value_rounding_diagnostic(delta, row_count):
    """Sensitivity bound only; not an SEC-approved reconciliation tolerance."""
    bound = Decimal(row_count) / Decimal(2) + Decimal("0.5")
    if delta == 0:
        status = "EXACT_MATCH"
    elif abs(Decimal(delta)) <= bound:
        status = "WITHIN_INDEPENDENT_ROUNDING_BOUND_NOT_PROOF"
    else:
        status = "EXCEEDS_INDEPENDENT_ROUNDING_BOUND"
    return {"delta_table_minus_cover_usd": delta, "independent_rounding_bound_usd": str(bound), "status": status}


def signatures(rows, fields):
    return Counter(tuple(clean(row.get(field, "")) for field in fields) for row in rows)


def compare_artifact_rows(parsed, artifact):
    artifact = sorted(artifact, key=lambda row: int(row["row_no"]))
    if len(parsed) != len(artifact):
        raise ValueError("artifact_row_count_mismatch")
    mismatch = None
    for index, (raw_row, stored_row) in enumerate(zip(parsed, artifact), start=1):
        for field in ROW_FIELDS:
            expected, actual = clean(stored_row.get(field, "")), clean(raw_row.get(field, ""))
            if field in {"cusip_as_filed", "put_call", "share_type", "investment_discretion"}:
                expected, actual = expected.upper(), actual.upper()
            if expected != actual:
                mismatch = {"row_no": index, "field": field, "artifact": expected, "source": actual}
                break
        if mismatch:
            break
    return {"row_count": len(parsed), "exact_ordered_row_match": mismatch is None, "first_mismatch": mismatch}


def read_csv(path):
    with path.open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def accession_urls(cik, accession, table_filename):
    numeric_cik = str(int(cik))
    accession_digits = re.sub(r"\D", "", accession)
    base = f"https://www.sec.gov/Archives/edgar/data/{numeric_cik}/{accession_digits}"
    return base + "/primary_doc.xml", base + "/" + table_filename


def audit_one(accession, filing, stored_rows, fetcher):
    target = TARGETS[accession]
    if filing["manager"] != target["manager"] or filing["cover_status"] != "PASS":
        raise ValueError("phase765_filing_identity_or_cover_gate_failed:" + accession)
    if len(stored_rows) != int(filing["table_rows"]):
        raise ValueError("stored_row_count_mismatch:" + accession)
    table_names = sorted({row["table_filename"] for row in stored_rows})
    table_hashes = sorted({row["table_sha256"] for row in stored_rows})
    filing_hashes = sorted(x for x in (filing.get("table_xml_sha256s") or "").split(";") if x)
    if len(table_names) != 1 or len(table_hashes) != 1 or table_hashes != filing_hashes:
        raise ValueError("phase765_table_source_manifest_inconsistent:" + accession)

    primary_url, table_url = accession_urls(filing["cik"], accession, table_names[0])
    primary_raw, table_raw = fetcher(primary_url), fetcher(table_url)
    primary_hash, table_hash = sha256(primary_raw), sha256(table_raw)
    if primary_hash != filing["cover_sha256"]:
        raise ValueError("primary_doc_hash_changed:" + accession)
    if table_hash != table_hashes[0]:
        raise ValueError("information_table_hash_changed:" + accession)

    cover, parsed_rows = parse_cover(primary_raw), parse_table(table_raw)
    checks = {
        "form": cover["form"] == filing["form"],
        "cik": cover["cik"] == norm_cik(filing["cik"]),
        "manager": cover["manager"] == filing["manager"],
        "file_number": cover["file_number"] == filing["file_number"],
        "report_period": cover["report_period"] == norm_period(filing["report_period"]),
        "summary_page_present": cover["summary_page_present"],
        "confidential_omitted_false": not cover["confidential_omitted"],
    }
    if not all(checks.values()):
        raise ValueError("primary_cover_identity_or_completeness_mismatch:" + accession)
    if cover["entry_total"] != int(filing["table_entry_total"]) or cover["value_total"] != int(filing["table_value_total"]):
        raise ValueError("primary_cover_totals_changed:" + accession)

    row_match = compare_artifact_rows(parsed_rows, stored_rows)
    if not row_match["exact_ordered_row_match"]:
        raise ValueError("source_vs_phase765_row_mismatch:" + accession)
    values = [as_int(row["value_raw"], "row_value") for row in parsed_rows]
    shares = [as_int(row["shares_raw"], "row_shares") for row in parsed_rows]
    table_sum, cover_value = sum(values), int(cover["value_total"])
    if table_sum != int(filing["table_value_sum"]) or len(parsed_rows) != int(filing["table_rows"]):
        raise ValueError("source_table_totals_changed:" + accession)

    key_counts, full_counts = signatures(parsed_rows, KEY_FIELDS), signatures(parsed_rows, ROW_FIELDS)
    duplicate_key_groups = sum(count > 1 for count in key_counts.values())
    duplicate_key_extras = sum(count - 1 for count in key_counts.values() if count > 1)
    exact_duplicate_groups = sum(count > 1 for count in full_counts.values())
    exact_duplicate_extras = sum(count - 1 for count in full_counts.values() if count > 1)
    rounding = value_rounding_diagnostic(table_sum - cover_value, len(parsed_rows))

    if accession == "0001781919-26-000007":
        adjudication = "ROUNDING_BOUND_COMPATIBLE_BUT_NOT_EXACT; RETAIN_DIAGNOSTIC_ONLY"
    elif accession == "0000902219-26-000399":
        adjudication = "ROUNDING_BOUND_COMPATIBLE_BUT_DUPLICATE_KEY_QUARANTINE_REMAINS"
    elif accession == "0001729254-26-000004":
        adjudication = "ROUNDING_BOUND_COMPATIBLE_BUT_ENTRY_TOTAL_QUARANTINE_REMAINS"
    elif accession == "0001132699-26-000008":
        adjudication = "EXCEEDS_ROUNDING_BOUND_AND_ENTRY_TOTAL_QUARANTINE_REMAINS"
    else:
        adjudication = "EXCEEDS_ROUNDING_BOUND; RETAIN_VALUE_WEIGHT_QUARANTINE"

    return {
        "accession": accession, "manager": filing["manager"], "cik": filing["cik"],
        "form": filing["form"], "report_period": filing["report_period"], "filing_date": filing["filing_date"],
        "table_filename": table_names[0], "source_urls": {"primary_doc": primary_url, "information_table": table_url},
        "source_hashes": {"primary_doc_sha256": primary_hash, "information_table_sha256": table_hash},
        "phase765_hashes_match": True, "identity_checks": checks,
        "summary_page": {"entry_total": cover["entry_total"], "value_total_usd": cover_value,
                         "table_entry_total_raw": cover["entry_total_raw"], "table_value_total_raw": cover["value_total_raw"],
                         "confidential_omitted": cover["confidential_omitted"]},
        "information_table": {
            "parsed_rows": len(parsed_rows), "entry_delta_rows": len(parsed_rows) - int(cover["entry_total"]),
            "value_sum_usd": table_sum, "value_rounding_diagnostic": rounding, "shares_sum": sum(shares),
            "all_values_integer": True, "all_shares_integer": True,
            "zero_value_rows": [
                {"row_no": index, "issuer": row["issuer_as_filed"], "cusip": row["cusip_as_filed"], "shares": row["shares_raw"]}
                for index, row in enumerate(parsed_rows, start=1) if int(row["value_raw"]) == 0
            ],
            "duplicate_key_groups": duplicate_key_groups, "duplicate_key_extras": duplicate_key_extras,
            "exact_duplicate_full_row_groups": exact_duplicate_groups, "exact_duplicate_full_row_extras": exact_duplicate_extras,
            "phase765_ordered_row_reconciliation": row_match,
        },
        "structural_state": target["structural_state"], "prior_disposition": target["prior_disposition"],
        "adjudication": adjudication, "value_weight_promotion": False, "signal_eligible": False,
    }


def run_live():
    configure_sec_user_agent()
    if not FILINGS.exists() or not HOLDINGS.exists():
        raise FileNotFoundError("phase765_filing_and_holdings_artifacts_required")
    filings = {row["accession"]: row for row in read_csv(FILINGS)}
    holdings = read_csv(HOLDINGS)
    missing = sorted(set(TARGETS) - set(filings))
    if missing:
        raise ValueError("phase765_target_filings_missing:" + ";".join(missing))
    results = []
    for accession in TARGETS:
        stored_rows = [row for row in holdings if row["accession"] == accession]
        results.append(audit_one(accession, filings[accession], stored_rows,
            lambda url: transport.fetch_bytes(url, sec=True, timeout=60, retries=4)))

    expected_deltas = {
        "0001056559-26-000004": 4779403, "0001849529-26-000017": 500250,
        "0001729254-26-000004": 10, "0001132699-26-000008": -340,
        "0000902219-26-000399": -1, "0001781919-26-000007": -5,
    }
    for item in results:
        delta = item["information_table"]["value_rounding_diagnostic"]["delta_table_minus_cover_usd"]
        if delta != expected_deltas[item["accession"]]:
            raise ValueError("expected_delta_changed:" + item["accession"])

    manifest = {
        "phase": 774, "audit_date_utc": datetime.now(timezone.utc).date().isoformat(),
        "status": "PASS_SIX_SOURCE_HASHES_AND_ROW_VINTAGES_REPRODUCED",
        "source_artifacts": {"phase765_filings_sha256": sha256(FILINGS.read_bytes()),
                             "phase765_holdings_sha256": sha256(HOLDINGS.read_bytes())},
        "summary": {
            "target_filings": len(results),
            "source_hashes_matched": sum(item["phase765_hashes_match"] for item in results),
            "ordered_rows_matched_to_phase765": sum(item["information_table"]["phase765_ordered_row_reconciliation"]["exact_ordered_row_match"] for item in results),
            "exact_cover_table_value_matches": sum(item["information_table"]["value_rounding_diagnostic"]["status"] == "EXACT_MATCH" for item in results),
            "within_independent_rounding_bound_not_proof": sum(item["information_table"]["value_rounding_diagnostic"]["status"] == "WITHIN_INDEPENDENT_ROUNDING_BOUND_NOT_PROOF" for item in results),
            "exceeds_independent_rounding_bound": sum(item["information_table"]["value_rounding_diagnostic"]["status"] == "EXCEEDS_INDEPENDENT_ROUNDING_BOUND" for item in results),
            "value_weight_promotions": 0, "signal_eligible": 0, "production_changed": False, "paid_data_spend_usd": 0,
        },
        "filings": results,
        "interpretation": [
            "All six current SEC primary documents and Information Tables reproduce the Phase 765 SHA-256 hashes and ordered parsed rows.",
            "The three deltas within the independent-rounding sensitivity bound are not treated as a regulatory tolerance or proof of reconciliation.",
            "North Star, Revere and Vestor exceed the conservative independent-rounding bound; source-level cause remains unresolved.",
            "Front Row and Vestor retain entry-count quarantines; Wellington retains its duplicate-key quarantine.",
            "Core Capital is within the independent-rounding sensitivity bound but is not promoted because the cover/table total is not exact and no tolerance policy has been approved.",
            "No raw filing, row, value, share count, eligibility field, or production setting is modified.",
        ],
        "guardrails": {
            "raw_source_files_modified": False, "phase765_rows_modified": False,
            "automatic_value_rescaling": False, "automatic_value_correction": False, "quarantine_promotions": 0,
            "public_availability_certified": False, "signal_eligible": False, "production_changed": False, "paid_data_spend_usd": 0,
        },
        "sources": [
            "https://www.sec.gov/about/forms/form13f.pdf",
            "https://www.sec.gov/submit-filings/technical-specifications",
            "https://www.sec.gov/rules-regulations/staff-guidance/frequently-asked-questions-about-form-13f",
        ],
    }
    OUT.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    write_report(manifest)
    return manifest


def write_report(manifest):
    lines = [
        "# Phase 774 — SEC 13F cover/table value-mismatch source adjudication", "",
        "Status: " + manifest["status"], "", "## Result", "",
        "- Six filings were independently re-fetched from SEC Archives.",
        "- All six primary-document and Information Table SHA-256 hashes match Phase 765.",
        "- All six ordered Information Table row sets match the immutable Phase 765 holdings rows.",
        "- No value mismatch was silently corrected, scaled, or promoted.", "",
        "| Manager | Rows | Cover value | Table sum | Table minus cover | Rounding sensitivity | Disposition |",
        "|---|---:|---:|---:|---:|---|---|",
    ]
    for item in manifest["filings"]:
        info, diag = item["information_table"], item["information_table"]["value_rounding_diagnostic"]
        lines.append(
            f"| {item['manager']} | {info['parsed_rows']:,} | "
            f"USD {item['summary_page']['value_total_usd']:,} | USD {info['value_sum_usd']:,} | "
            f"USD {diag['delta_table_minus_cover_usd']:+,} | "
            f"{diag['status']} (bound USD {diag['independent_rounding_bound_usd']}) | {item['adjudication']} |"
        )
    lines += [
        "", "## Interpretation", "",
        "The current Form 13F instructions define the Summary Page value total as the aggregate fair market value, i.e. the total for Column 4, and require the individual Information Table values to be rounded to the nearest dollar (Special Instructions 6(c) and 8). The calculated n/2 + 0.5 dollar bound is only a conservative sensitivity diagnostic for independent rounding of n rows and the aggregate; it is not an SEC-approved tolerance and does not override the instruction that the Summary Page total is the total for Column 4.",
        "", "- North Star, Revere and Vestor exceed that sensitivity bound. Their source-level discrepancy remains unexplained.",
        "- Front Row, Wellington and Core Capital fall within the sensitivity bound, but none is promoted by this phase.",
        "- Front Row and Vestor remain quarantined for entry-count mismatches.",
        "- Wellington remains quarantined for duplicate position keys; no exact duplicate full rows were found.",
        "- Core Capital remains excluded from value-weight features until an explicit exact-vs-tolerance policy is independently approved.",
        "- North Star and Revere remain excluded from value-weight/portfolio-denominator features.",
        "", "## Reproducibility and controls", "",
        "- Primary-document and table hashes are compared to the frozen Phase 765 manifest.",
        "- Raw parsed rows are compared in filing order to every stored Phase 765 row field.",
        "- No row deletion, deduplication, CUSIP repair, value scaling, value correction, or quarantine promotion occurs.",
        "- Public availability remains uncertified; signal eligibility remains zero.",
        "- No prices, returns, alpha, chronological OOS, bootstrap, LOO, or production tests are performed.",
        "- Paid data spend: USD 0.", "", "## Primary sources", "",
        "- [SEC Form 13F](https://www.sec.gov/about/forms/form13f.pdf) — Special Instructions 6(c) and 8.",
        "- [SEC Form 13F XML technical specifications](https://www.sec.gov/submit-filings/technical-specifications).",
        "- [SEC Form 13F FAQ](https://www.sec.gov/rules-regulations/staff-guidance/frequently-asked-questions-about-form-13f).",
        "", "## Filing-level source evidence", "",
    ]
    for item in manifest["filings"]:
        accession_digits = re.sub(r"\D", "", item["accession"])
        index_url = f"https://www.sec.gov/Archives/edgar/data/{int(item['cik'])}/{accession_digits}/{item['accession']}-index.htm"
        lines.append(f"- [{item['manager']} — {item['accession']}]({index_url})")
        lines.append(f"  - Primary SHA-256: {item['source_hashes']['primary_doc_sha256']}")
        lines.append(f"  - Information Table SHA-256: {item['source_hashes']['information_table_sha256']}")
    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true")
    args = parser.parse_args()
    if not args.live:
        parser.error("use --live in the bounded SEC Actions job")
    manifest = run_live()
    print(json.dumps(manifest["summary"], indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
