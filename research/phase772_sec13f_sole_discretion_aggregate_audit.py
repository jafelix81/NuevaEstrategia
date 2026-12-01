#!/usr/bin/env python3
"""Phase 772: conservative aggregate-key views for sole-discretion SEC 13F quarantine states."""
from __future__ import annotations

import csv
import gzip
import hashlib
import io
import json
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation
from pathlib import Path

from research.phase771_sec13f_row_content_hash_audit import (
    field, position_key, row_content_hash, sha_file, read_csv, write_csv, write_gzip_csv,
)

ROOT = Path(__file__).resolve().parents[1]
P765_ROWS = ROOT / "research/phase765_sec13f_vintage_holdings_2026-12-01.csv"
P765_FILINGS = ROOT / "research/phase765_sec13f_vintage_filings_2026-12-01.csv"
P768_EVENTS = ROOT / "research/phase768_sec13f_state_reconstruction_events_2026-12-01.csv"
P768_QUAR = ROOT / "research/phase768_sec13f_state_reconstruction_quarantines_2026-12-01.csv"
P771_OVERLAY = ROOT / "research/phase771_sec13f_row_content_hash_overlay_2026-12-01.csv.gz"
P771_JSON = ROOT / "research/phase771_sec13f_row_content_hash_audit_2026-12-01.json"

ALL_OUT = ROOT / "research/phase772_sec13f_sole_discretion_key_aggregate_2026-12-01.csv.gz"
SENS_OUT = ROOT / "research/phase772_sec13f_sole_discretion_exact_duplicate_sensitivity_2026-12-01.csv.gz"
JSON_OUT = ROOT / "research/phase772_sec13f_sole_discretion_aggregate_audit_2026-12-01.json"
REPORT_OUT = ROOT / "research/PHASE772_SEC13F_SOLE_DISCRETION_KEY_AGGREGATION_AUDIT_2026-12-01.md"

TARGETS = {
    "0001580642-26-007949": "NewEdge Wealth, LLC",
    "0002058915-26-000007": "Kilter Group LLC",
}
AGG_FIELDS = [
    "state_id", "manager", "cik", "file_number", "report_period", "accession",
    "issuer_as_filed", "title_as_filed", "cusip_as_filed", "put_call", "share_type",
    "investment_discretion", "other_manager", "value_sum", "shares_sum",
    "voting_sole_sum", "voting_shared_sum", "voting_none_sum",
    "source_line_count", "distinct_full_row_count", "exact_duplicate_line_extras",
    "exact_duplicate_content_flag", "source_row_nos", "aggregation_rule", "signal_eligible",
]
SENS_FIELDS = AGG_FIELDS + ["included_line_count", "excluded_exact_duplicate_row_nos"]

def dec(value: str) -> Decimal:
    try:
        return Decimal(str(value or "0").replace(",", "").strip() or "0")
    except InvalidOperation as exc:
        raise ValueError("non_numeric_13f_field:" + str(value)) from exc

def fmt(value: Decimal) -> str:
    if value == value.to_integral_value():
        return str(value.quantize(Decimal("1")))
    return format(value.normalize(), "f")

def add(rows: list[dict[str, str]], key: str) -> Decimal:
    return sum((dec(r.get(key, "")) for r in rows), Decimal("0"))

def file_sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

def exact_content_sensitivity(rows: list[dict[str, str]]) -> tuple[list[dict[str, str]], list[dict[str, str]]]:
    seen = set()
    included = []
    excluded = []
    for row in rows:
        digest = row_content_hash(row)
        if digest in seen:
            excluded.append(row)
        else:
            seen.add(digest)
            included.append(row)
    return included, excluded

def build() -> dict:
    required = [P765_ROWS, P765_FILINGS, P768_EVENTS, P768_QUAR, P771_OVERLAY, P771_JSON]
    missing = [str(p) for p in required if not p.exists()]
    if missing:
        raise FileNotFoundError("missing_phase_inputs:" + ";".join(missing))

    p765 = read_csv(P765_ROWS)
    filings = read_csv(P765_FILINGS)
    events = read_csv(P768_EVENTS)
    quarantines = read_csv(P768_QUAR)
    overlay = read_csv(P771_OVERLAY, compressed=True)
    p771_manifest = json.loads(P771_JSON.read_text(encoding="utf-8"))

    if len(p765) != 84292:
        raise ValueError("unexpected_phase765_cohort_rows")
    if len(overlay) != 154933:
        raise ValueError("unexpected_phase771_overlay_rows")
    if file_sha(P771_OVERLAY) != p771_manifest["output_hashes"][P771_OVERLAY.name]:
        raise ValueError("phase771_overlay_hash_mismatch")
    if file_sha(P765_ROWS) != p771_manifest["source_hashes"]["phase765_holdings_csv"]:
        raise ValueError("phase765_source_hash_changed_after_phase771")
    if p771_manifest["summary"]["final_positions_joined"] != 28549:
        raise ValueError("phase771_final_position_join_not_complete")

    overlay_by_key = {
        (field(r, "source_accession"), field(r, "source_row_no")): field(r, "row_content_sha256")
        for r in overlay
    }
    event_by_accession = {field(r, "accession"): r for r in events}
    filing_by_accession = {field(r, "accession"): r for r in filings}
    quarantine_by_accession = {field(r, "last_accession"): r for r in quarantines}

    all_output = []
    sensitivity_output = []
    state_summaries = []
    for accession, expected_manager in TARGETS.items():
        rows = [r for r in p765 if field(r, "accession") == accession]
        if not rows:
            raise ValueError("target_filing_missing:" + accession)
        manager = field(rows[0], "manager")
        if manager != expected_manager:
            raise ValueError("target_manager_mismatch:" + accession)
        if {field(r, "investment_discretion").upper() for r in rows} != {"SOLE"}:
            raise ValueError("target_not_exclusively_sole_discretion:" + accession)
        if {field(r, "other_manager") for r in rows} != {""}:
            raise ValueError("target_has_other_manager:" + accession)
        if len({field(r, "cik") for r in rows}) != 1 or len({field(r, "file_number") for r in rows}) != 1:
            raise ValueError("target_identity_not_unique:" + accession)
        event = event_by_accession.get(accession, {})
        filing = filing_by_accession.get(accession, {})
        quarantine = quarantine_by_accession.get(accession, {})
        if field(event, "entry_total_match") != "True":
            raise ValueError("target_summary_entry_total_not_matched:" + accession)
        if int(field(event, "table_rows") or -1) != len(rows):
            raise ValueError("target_event_row_count_mismatch:" + accession)
        if int(field(event, "summary_entry_total") or -1) != len(rows):
            raise ValueError("target_cover_entry_count_mismatch:" + accession)
        if field(filing, "cover_status") != "PASS":
            raise ValueError("target_cover_status_not_pass:" + accession)
        if json.loads(field(filing, "list_status_counts") or "{}") != {"LISTED_CURRENT": len(rows)}:
            raise ValueError("target_not_fully_listed:" + accession)
        if json.loads(field(filing, "cusip_check_counts") or "{}") != {"CHECK_DIGIT_MATCH": len(rows)}:
            raise ValueError("target_cusip_check_not_clean:" + accession)

        for row in rows:
            k = (accession, field(row, "row_no"))
            if overlay_by_key.get(k) != row_content_hash(row):
                raise ValueError("target_row_content_hash_mismatch:" + "|".join(k))

        key_groups: dict[tuple[str, ...], list[dict[str, str]]] = defaultdict(list)
        for row in rows:
            key_groups[position_key(row)].append(row)

        state_id = field(quarantine, "state_id")
        for key, group in key_groups.items():
            group = sorted(group, key=lambda r: int(field(r, "row_no") or "0"))
            hashes = [row_content_hash(r) for r in group]
            counts = Counter(hashes)
            distinct_full = len(counts)
            exact_extras = sum(n - 1 for n in counts.values() if n > 1)
            included, excluded = exact_content_sensitivity(group)
            first = group[0]
            common = {
                "state_id": state_id,
                "manager": manager,
                "cik": field(first, "cik"),
                "file_number": field(first, "file_number"),
                "report_period": field(first, "report_period"),
                "accession": accession,
                "issuer_as_filed": field(first, "issuer_as_filed"),
                "title_as_filed": field(first, "title_as_filed"),
                "cusip_as_filed": field(first, "cusip_as_filed"),
                "put_call": field(first, "put_call"),
                "share_type": field(first, "share_type"),
                "investment_discretion": field(first, "investment_discretion"),
                "other_manager": field(first, "other_manager"),
                "source_line_count": str(len(group)),
                "distinct_full_row_count": str(distinct_full),
                "exact_duplicate_line_extras": str(exact_extras),
                "exact_duplicate_content_flag": str(exact_extras > 0).lower(),
                "source_row_nos": ";".join(field(r, "row_no") for r in group),
                "aggregation_rule": "SEC_FAQ_Q38_SOLE_WITHIN_EXACT_CLASS_AND_REPORTING_KEY",
                "signal_eligible": "false",
            }
            all_output.append({
                **common,
                "value_sum": fmt(add(group, "value_raw")),
                "shares_sum": fmt(add(group, "shares_raw")),
                "voting_sole_sum": fmt(add(group, "voting_sole")),
                "voting_shared_sum": fmt(add(group, "voting_shared")),
                "voting_none_sum": fmt(add(group, "voting_none")),
            })
            sensitivity_output.append({
                **common,
                "value_sum": fmt(add(included, "value_raw")),
                "shares_sum": fmt(add(included, "shares_raw")),
                "voting_sole_sum": fmt(add(included, "voting_sole")),
                "voting_shared_sum": fmt(add(included, "voting_shared")),
                "voting_none_sum": fmt(add(included, "voting_none")),
                "included_line_count": str(len(included)),
                "excluded_exact_duplicate_row_nos": ";".join(field(r, "row_no") for r in excluded),
            })

        duplicate_groups = [g for g in key_groups.values() if len(g) > 1]
        exact_extra_total = sum(
            sum(n - 1 for n in Counter(row_content_hash(r) for r in g).values() if n > 1)
            for g in duplicate_groups
        )
        vote_mismatch_rows = 0
        vote_delta_shares_minus_votes = Decimal("0")
        vote_delta_abs_max = Decimal("0")
        for row in rows:
            shares = dec(field(row, "shares_raw"))
            votes = dec(field(row, "voting_sole")) + dec(field(row, "voting_shared")) + dec(field(row, "voting_none"))
            delta = shares - votes
            if delta != 0:
                vote_mismatch_rows += 1
                vote_delta_shares_minus_votes += delta
                vote_delta_abs_max = max(vote_delta_abs_max, abs(delta))
        raw_totals = {
            "value_sum": fmt(add(rows, "value_raw")),
            "shares_sum": fmt(add(rows, "shares_raw")),
            "voting_sole_sum": fmt(add(rows, "voting_sole")),
            "voting_shared_sum": fmt(add(rows, "voting_shared")),
            "voting_none_sum": fmt(add(rows, "voting_none")),
        }
        aggregate_rows = [r for r in all_output if r["accession"] == accession]
        sensitivity_rows = [r for r in sensitivity_output if r["accession"] == accession]
        for metric in ("value_sum", "shares_sum", "voting_sole_sum", "voting_shared_sum", "voting_none_sum"):
            if sum((dec(r[metric]) for r in aggregate_rows), Decimal("0")) != dec(raw_totals[metric]):
                raise ValueError("aggregate_total_not_conserved:" + accession + ":" + metric)
        if len({tuple(r[k] for k in ("issuer_as_filed","title_as_filed","cusip_as_filed","put_call","share_type","investment_discretion","other_manager")) for r in aggregate_rows}) != len(aggregate_rows):
            raise ValueError("aggregate_keys_not_unique:" + accession)
        state_summaries.append({
            "state_id": state_id,
            "manager": manager,
            "accession": accession,
            "raw_rows": len(rows),
            "aggregate_keys": len(key_groups),
            "duplicate_key_groups": len(duplicate_groups),
            "excess_rows_aggregated": len(rows) - len(key_groups),
            "exact_duplicate_full_row_extras": exact_extra_total,
            "vote_mismatch_rows": vote_mismatch_rows,
            "shares_minus_voting_total": fmt(vote_delta_shares_minus_votes),
            "vote_delta_abs_max": fmt(vote_delta_abs_max),
            "raw_totals": raw_totals,
            "all_lines_aggregate_rows": len(aggregate_rows),
            "exact_duplicate_sensitivity_rows": len(sensitivity_rows),
            "exact_duplicate_sensitivity_excluded_lines": sum(int(r["exact_duplicate_line_extras"]) for r in sensitivity_rows),
            "cover_entry_total_matched": True,
            "all_rows_sole_discretion": True,
            "all_rows_other_manager_blank": True,
            "all_rows_listed_current": True,
            "all_cusip_check_digits_match": True,
            "signal_eligible": False,
        })

    if len(all_output) != 3436 or len(sensitivity_output) != 3436:
        raise ValueError("unexpected_aggregate_output_count")
    if sum(int(s["exact_duplicate_full_row_extras"]) for s in state_summaries) != 18:
        raise ValueError("unexpected_exact_duplicate_sensitivity_count")
    if sum(int(s["vote_mismatch_rows"]) for s in state_summaries) != 117:
        raise ValueError("unexpected_voting_authority_mismatch_count")

    all_output.sort(key=lambda r: (r["manager"], r["cusip_as_filed"], r["put_call"], r["share_type"]))
    sensitivity_output.sort(key=lambda r: (r["manager"], r["cusip_as_filed"], r["put_call"], r["share_type"]))
    write_gzip_csv(ALL_OUT, all_output, AGG_FIELDS)
    write_gzip_csv(SENS_OUT, sensitivity_output, SENS_FIELDS)
    all_value_total = sum((dec(r["value_sum"]) for r in all_output), Decimal("0"))
    sensitivity_value_total = sum((dec(r["value_sum"]) for r in sensitivity_output), Decimal("0"))
    all_shares_total = sum((dec(r["shares_sum"]) for r in all_output), Decimal("0"))
    sensitivity_shares_total = sum((dec(r["shares_sum"]) for r in sensitivity_output), Decimal("0"))
    value_sensitivity_reduction = all_value_total - sensitivity_value_total
    shares_sensitivity_reduction = all_shares_total - sensitivity_shares_total
    if value_sensitivity_reduction != Decimal("3478497") or shares_sensitivity_reduction != Decimal("15200"):
        raise ValueError("exact_duplicate_sensitivity_delta_changed")

    summary = {
        "phase": 772,
        "sole_discretion_states_derived": 2,
        "raw_line_rows": sum(s["raw_rows"] for s in state_summaries),
        "aggregate_key_rows": len(all_output),
        "line_rows_represented_by_aggregate_keys": sum(s["raw_rows"] for s in state_summaries),
        "excess_line_rows_represented_within_aggregate_keys": sum(s["excess_rows_aggregated"] for s in state_summaries),
        "exact_duplicate_full_row_extras": sum(s["exact_duplicate_full_row_extras"] for s in state_summaries),
        "exact_duplicate_sensitivity_excluded_lines": sum(s["exact_duplicate_sensitivity_excluded_lines"] for s in state_summaries),
        "exact_duplicate_sensitivity_value_reduction": fmt(value_sensitivity_reduction),
        "exact_duplicate_sensitivity_shares_reduction": fmt(shares_sensitivity_reduction),
        "newedge_voting_mismatch_rows": next(s["vote_mismatch_rows"] for s in state_summaries if s["manager"] == "NewEdge Wealth, LLC"),
        "combined_shares_minus_voting_total": fmt(sum((dec(s["shares_minus_voting_total"]) for s in state_summaries), Decimal("0"))),
        "quarantines_promoted_or_removed": 0,
        "raw_rows_modified_or_deleted": 0,
        "public_availability_certified_count": 0,
        "signal_eligible_count": 0,
        "production_changed": False,
        "paid_data_spend_usd": 0,
    }
    manifest = {
        "phase": 772,
        "status": "PASS_SOLE_DISCRETION_AGGREGATE_VIEW_AND_EXACT_DUPLICATE_SENSITIVITY",
        "audit_date": "2026-12-01",
        "source_hashes": {
            P765_ROWS.name: file_sha(P765_ROWS),
            P765_FILINGS.name: file_sha(P765_FILINGS),
            P768_EVENTS.name: file_sha(P768_EVENTS),
            P768_QUAR.name: file_sha(P768_QUAR),
            P771_OVERLAY.name: file_sha(P771_OVERLAY),
            P771_JSON.name: file_sha(P771_JSON),
        },
        "summary": summary,
        "states": state_summaries,
        "rules": {
            "aggregation_scope": "Exact issuer/title/class/CUSIP/put-call/share-type/investment-discretion/other-manager key only",
            "allowed_basis": "SEC Form 13F FAQ Q38 permits aggregation within the same class for sole investment discretion; this derived view is stricter than issuer-only aggregation.",
            "exact_duplicate_treatment": "All-lines view includes every filed line; sensitivity view keeps one row per exact full-row content hash. Neither view modifies or deletes raw rows.",
            "non_sole_discretion": "No aggregation for DFND/OTHER rows or Column 7 included-manager cases.",
            "entry_total_mismatches": "Vestor and Front Row remain quarantined and are not included.",
        },
        "guardrails": {
            "raw_phase768_state_statuses_unchanged": True,
            "no_raw_row_deleted": True,
            "no_raw_row_deduplicated": True,
            "no_original_position_overwritten": True,
            "aggregate_views_are_research_only": True,
            "public_availability_certified": False,
            "signal_eligible": False,
            "production_changed": False,
            "paid_data_spend_usd": 0,
        },
        "limitations": [
            "The SEC FAQ is staff guidance, not a Commission rule; aggregation is used only for SOLE rows and within an exact class/reporting key.",
            "Exact repeated full rows may represent separate reported account lines or filing-level duplicate entries. Both all-lines and exact-content sensitivity views are retained.",
            "NewEdge has 117 line rows with voting-authority totals differing from shares by exactly plus or minus one; the net shares-minus-votes difference is 7. No values are corrected.",
            "The derived aggregate views are not certified point-in-time and are not eligible for predictive signals.",
            "The five other duplicate-key states and two entry-total mismatch states remain quarantined.",
        ],
    }
    manifest["output_hashes"] = {
        ALL_OUT.name: file_sha(ALL_OUT),
        SENS_OUT.name: file_sha(SENS_OUT),
    }
    manifest["output_sizes_bytes"] = {
        ALL_OUT.name: ALL_OUT.stat().st_size,
        SENS_OUT.name: SENS_OUT.stat().st_size,
    }
    JSON_OUT.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    table = [
        "| Manager | Raw lines | Aggregate keys | Duplicate-key groups | Exact duplicate extras | Voting mismatch rows |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for s in state_summaries:
        table.append(
            f"| {s['manager']} | {s['raw_rows']:,} | {s['aggregate_keys']:,} | "
            f"{s['duplicate_key_groups']} | {s['exact_duplicate_full_row_extras']} | {s['vote_mismatch_rows']} |"
        )
    report = [
        "# Phase 772 — SEC 13F sole-discretion key aggregation audit",
        "",
        "Status: PASS_SOLE_DISCRETION_AGGREGATE_VIEW_AND_EXACT_DUPLICATE_SENSITIVITY",
        "",
        "## Scope and legal/data rule",
        "",
        "Phase 771 showed that two duplicate-key quarantine states (NewEdge and Kilter) report only SOLE "
        "investment discretion with blank Column 7 Other Manager. SEC Form 13F FAQ Q38 says a manager with "
        "sole investment discretion can aggregate positions within the same class; Q35 explains why separate "
        "line items exist when class or discretion differs. This derived view uses a stricter exact key "
        "(issuer, title/class, CUSIP, put/call, share type, discretion and other manager). The SEC FAQ is staff "
        "guidance, not a Commission rule.",
        "",
        "## Results",
        "",
        *table,
        "",
        "Combined: 3,495 as-filed lines become 3,436 exact-key aggregate rows, representing 59 excess line rows "
        "without deleting any raw line. The all-lines view preserves every filed value/share/voting amount.",
        "",
        "NewEdge's 18 duplicate-key groups include 18 exact repeated full-row extras across 7 keys. The "
        "exact-content sensitivity view excludes those 18 occurrences only in a separate diagnostic file; "
        "it does not alter the all-lines view or raw source. The sensitivity exclusion reduces NewEdge's "
        "reported value sum by $" + f"{int(value_sensitivity_reduction):,}" + " and shares by " +
        f"{int(shares_sensitivity_reduction):,}" + ". These rows may be separate reported account lines or "
        "filing-level duplicates; no preferred interpretation is imposed.",
        "",
        "NewEdge also has 117 line rows where voting_sole + voting_shared + voting_none differs from shares "
        "by exactly plus or minus one; net shares minus voting totals is 7. Kilter has no such mismatch. "
        "The vote fields are preserved, not forced to reconcile.",
        "",
        "The three DFND/Column 7 duplicate-key states (Morgan Stanley, Wellington and Inspire) are not "
        "aggregated. Vestor (198 declared / 194 parsed) and Front Row (570 declared / 571 parsed) remain "
        "quarantined for entry-total mismatch.",
        "",
        "## Output semantics",
        "",
        "- All-lines aggregate: sums every row within the exact reporting key and preserves line counts/provenance.",
        "- Exact-duplicate sensitivity: keeps one occurrence per identical full-row content hash, as a diagnostic only.",
        "- Neither output replaces the original filing or changes Phase 768 state status.",
        "- No aggregation across CUSIPs/classes, put/call, share type, discretion or Other Manager values.",
        "",
        "Official SEC guidance:",
        "- FAQ Q35: https://www.sec.gov/rules-regulations/staff-guidance/frequently-asked-questions-about-form-13f",
        "- FAQ Q38: https://www.sec.gov/rules-regulations/staff-guidance/frequently-asked-questions-about-form-13f",
        "",
        "## Controls",
        "",
        "- Two derived aggregate views only; raw rows and seven Phase 768 quarantines unchanged.",
        "- Public availability certified: 0; signal eligible: 0.",
        "- No price/return/alpha/OOS/bootstrap/LOO/holdout test or production change.",
        "- Paid data spend: USD 0.",
        "",
        "## Evidence files",
        "",
        f"- All-lines aggregate: {ALL_OUT.name}",
        f"- Exact-duplicate sensitivity: {SENS_OUT.name}",
        f"- Manifest: {JSON_OUT.name}",
        "",
    ]
    REPORT_OUT.write_text("\n".join(report), encoding="utf-8")
    return manifest

if __name__ == "__main__":
    result = build()
    print(json.dumps({"status": result["status"], "summary": result["summary"]}, sort_keys=True))
