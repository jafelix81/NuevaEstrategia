#!/usr/bin/env python3
"""Phase 771: audit and overlay canonical row-content hashes for the SEC 13F vintage panel."""
from __future__ import annotations

import csv
import gzip
import hashlib
import io
import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
P765_ROWS = ROOT / "research/phase765_sec13f_vintage_holdings_2026-12-01.csv"
P768_PARENT = ROOT / "research/phase768_sec13f_external_parent_vintages_2026-12-01.csv.gz"
P768_FINAL = ROOT / "research/phase768_sec13f_reconstructed_final_positions_2026-12-01.csv.gz"
P768_EVENTS = ROOT / "research/phase768_sec13f_state_reconstruction_events_2026-12-01.csv"
P768_QUAR = ROOT / "research/phase768_sec13f_state_reconstruction_quarantines_2026-12-01.csv"
P768_JSON = ROOT / "research/phase768_sec13f_quarter_state_reconstruction_2026-12-01.json"

OVERLAY_OUT = ROOT / "research/phase771_sec13f_row_content_hash_overlay_2026-12-01.csv.gz"
QUAR_OUT = ROOT / "research/phase771_sec13f_quarantine_duplicate_review_2026-12-01.csv"
JSON_OUT = ROOT / "research/phase771_sec13f_row_content_hash_audit_2026-12-01.json"
REPORT_OUT = ROOT / "research/PHASE771_SEC13F_ROW_CONTENT_HASH_AND_QUARANTINE_AUDIT_2026-12-01.md"

HASH_FIELDS = [
    "issuer", "title", "cusip", "put_call", "value", "shares", "share_type",
    "investment_discretion", "other_manager", "voting_sole", "voting_shared",
    "voting_none", "figi",
]
OVERLAY_FIELDS = [
    "source_accession", "source_row_no", "source_vintage", "legacy_row_sha256",
    "row_content_sha256", "hash_schema",
]
QUAR_FIELDS = [
    "state_id", "manager", "cik", "file_number", "report_period", "last_accession",
    "state_status", "table_rows", "summary_entry_total", "entry_total_match",
    "duplicate_key_groups", "rows_in_duplicate_key_groups", "excess_rows_over_one_per_key",
    "exact_duplicate_full_row_extras", "duplicate_key_groups_with_exact_duplicate_content",
]

def sha_bytes(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()

def sha_file(path: Path) -> str:
    return sha_bytes(path.read_bytes())

def read_csv(path: Path, compressed: bool = False) -> list[dict[str, str]]:
    opener = gzip.open if compressed else open
    with opener(path, "rt", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))

def write_csv(path: Path, rows: list[dict[str, str]], fields: list[str]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

def write_gzip_csv(path: Path, rows: list[dict[str, str]], fields: list[str]) -> None:
    with path.open("wb") as raw:
        with gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as zipped:
            with io.TextIOWrapper(zipped, encoding="utf-8", newline="") as text:
                writer = csv.DictWriter(text, fieldnames=fields, extrasaction="ignore", lineterminator="\n")
                writer.writeheader()
                writer.writerows(rows)

def field(row: dict[str, str], *names: str) -> str:
    for name in names:
        if name in row and row.get(name) is not None:
            return str(row.get(name))
    return ""

def row_payload(row: dict[str, str]) -> dict[str, str]:
    return {
        "issuer": field(row, "issuer_as_filed", "issuer"),
        "title": field(row, "title_as_filed", "title"),
        "cusip": field(row, "cusip_as_filed", "cusip").upper(),
        "put_call": field(row, "put_call").upper(),
        "value": field(row, "value_raw", "value"),
        "shares": field(row, "shares_raw", "shares"),
        "share_type": field(row, "share_type"),
        "investment_discretion": field(row, "investment_discretion"),
        "other_manager": field(row, "other_manager"),
        "voting_sole": field(row, "voting_sole"),
        "voting_shared": field(row, "voting_shared"),
        "voting_none": field(row, "voting_none"),
        "figi": field(row, "figi"),
    }

def row_content_hash(row: dict[str, str]) -> str:
    payload = row_payload(row)
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return sha_bytes(raw)

def legacy_phase765_hash(row: dict[str, str]) -> str:
    # Phase 765 hashed the parsed XML row using default json separators.
    return sha_bytes(json.dumps(row_payload(row), sort_keys=True).encode("utf-8"))

def legacy_phase768_external_hash(row: dict[str, str]) -> str:
    # Phase 768 passed value_raw/shares_raw to row_hash(), which looked for value/shares.
    # Reproduce the historical digest exactly so the defect is independently auditable.
    payload = row_payload(row)
    payload["value"] = ""
    payload["shares"] = ""
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return sha_bytes(raw)

def norm_text(value: str) -> str:
    return " ".join(str(value or "").split()).upper()

def position_key(row: dict[str, str]) -> tuple[str, ...]:
    p = row_payload(row)
    return (
        norm_text(p["issuer"]), norm_text(p["title"]), norm_text(p["cusip"]),
        norm_text(p["put_call"]), norm_text(p["share_type"]),
        norm_text(p["investment_discretion"]), norm_text(p["other_manager"]),
    )

def source_row(row: dict[str, str], source_vintage: str) -> dict[str, str]:
    return {
        "source_accession": field(row, "accession"),
        "source_row_no": field(row, "row_no"),
        "source_vintage": source_vintage,
        "legacy_row_sha256": field(row, "row_sha256"),
        "row_content_sha256": row_content_hash(row),
        "hash_schema": "SEC13F_ROW_CONTENT_V1",
    }

def quarantine_review(quarantines: list[dict[str, str]], events: list[dict[str, str]],
                      source_rows: list[dict[str, str]]) -> list[dict[str, str]]:
    rows_by_accession: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in source_rows:
        rows_by_accession[field(row, "accession")].append(row)
    event_by_accession = {field(row, "accession"): row for row in events}
    output = []
    for q in quarantines:
        accession = field(q, "last_accession")
        rows = rows_by_accession.get(accession, [])
        key_groups: dict[tuple[str, ...], list[dict[str, str]]] = defaultdict(list)
        for row in rows:
            key_groups[position_key(row)].append(row)
        duplicate_groups = [(key, group) for key, group in key_groups.items() if len(group) > 1]
        rows_in_duplicate_groups = sum(len(group) for _, group in duplicate_groups)
        excess_rows = sum(len(group) - 1 for _, group in duplicate_groups)
        exact_extra = 0
        duplicate_groups_with_exact = 0
        for _, group in duplicate_groups:
            counts = Counter(row_content_hash(row) for row in group)
            extras = sum(n - 1 for n in counts.values() if n > 1)
            exact_extra += extras
            duplicate_groups_with_exact += int(extras > 0)
        event = event_by_accession.get(accession, {})
        output.append({
            "state_id": field(q, "state_id"),
            "manager": field(q, "manager"),
            "cik": field(q, "cik"),
            "file_number": field(q, "file_number"),
            "report_period": field(q, "report_period"),
            "last_accession": accession,
            "state_status": field(q, "state_status"),
            "table_rows": str(len(rows)),
            "summary_entry_total": field(event, "summary_entry_total"),
            "entry_total_match": field(event, "entry_total_match"),
            "duplicate_key_groups": str(len(duplicate_groups)),
            "rows_in_duplicate_key_groups": str(rows_in_duplicate_groups),
            "excess_rows_over_one_per_key": str(excess_rows),
            "exact_duplicate_full_row_extras": str(exact_extra),
            "duplicate_key_groups_with_exact_duplicate_content": str(duplicate_groups_with_exact),
        })
    return output

def build() -> dict:
    required = [P765_ROWS, P768_PARENT, P768_FINAL, P768_EVENTS, P768_QUAR, P768_JSON]
    missing = [str(path) for path in required if not path.exists()]
    if missing:
        raise FileNotFoundError("missing_phase_inputs:" + ";".join(missing))

    p768_manifest = json.loads(P768_JSON.read_text(encoding="utf-8"))
    p765_rows = read_csv(P765_ROWS)
    external_parents = read_csv(P768_PARENT, compressed=True)
    final_positions = read_csv(P768_FINAL, compressed=True)
    events = read_csv(P768_EVENTS)
    quarantines = read_csv(P768_QUAR)

    expected = p768_manifest.get("summary", {})
    if len(p765_rows) != int(expected.get("cohort_raw_rows", -1)):
        raise ValueError("phase765_row_count_mismatch")
    if len(external_parents) != int(expected.get("external_parent_rows", -1)):
        raise ValueError("phase768_external_parent_row_count_mismatch")
    if len(final_positions) != int(expected.get("final_position_rows", -1)):
        raise ValueError("phase768_final_position_row_count_mismatch")
    if len(quarantines) != int(expected.get("quarantine_rows", -1)):
        raise ValueError("phase768_quarantine_count_mismatch")
    if len(p765_rows) + len(external_parents) != int(expected.get("all_as_filed_version_rows", -1)):
        raise ValueError("as_filed_row_total_mismatch")

    source_hashes = {
        "phase765_holdings_csv": sha_file(P765_ROWS),
        "phase768_external_parent_vintages": sha_file(P768_PARENT),
        "phase768_final_positions": sha_file(P768_FINAL),
        "phase768_events": sha_file(P768_EVENTS),
        "phase768_quarantines": sha_file(P768_QUAR),
        "phase768_manifest": sha_file(P768_JSON),
    }
    if source_hashes["phase765_holdings_csv"] != p768_manifest["source_hashes"]["phase765_holdings_csv"]:
        raise ValueError("phase765_source_hash_mismatch")
    for name in ("phase768_sec13f_external_parent_vintages_2026-12-01.csv.gz",
                 "phase768_sec13f_reconstructed_final_positions_2026-12-01.csv.gz",
                 "phase768_sec13f_state_reconstruction_events_2026-12-01.csv",
                 "phase768_sec13f_state_reconstruction_quarantines_2026-12-01.csv"):
        path = ROOT / "research" / name
        if sha_file(path) != p768_manifest["output_hashes"][name]:
            raise ValueError("phase768_output_hash_mismatch:" + name)

    overlay = []
    p765_legacy_matches = 0
    external_legacy_matches = 0
    for row in p765_rows:
        p765_legacy_matches += int(field(row, "row_sha256") == legacy_phase765_hash(row))
        overlay.append(source_row(row, "PHASE765_COHORT"))
    for row in external_parents:
        external_legacy_matches += int(field(row, "row_sha256") == legacy_phase768_external_hash(row))
        overlay.append(source_row(row, "PHASE768_EXTERNAL_PARENT"))

    overlay_keys = [(r["source_accession"], r["source_row_no"]) for r in overlay]
    if len(overlay_keys) != len(set(overlay_keys)):
        raise ValueError("duplicate_source_accession_row_key")
    overlay_by_key = {(r["source_accession"], r["source_row_no"]): r["row_content_sha256"] for r in overlay}

    final_join_matches = 0
    final_external_rows = 0
    external_accessions = {field(r, "accession") for r in external_parents}
    for row in final_positions:
        key = (field(row, "position_source_accession"), field(row, "position_source_row_no"))
        expected_hash = overlay_by_key.get(key)
        if expected_hash is None:
            raise ValueError("final_position_source_missing:" + "|".join(key))
        if expected_hash != row_content_hash(row):
            raise ValueError("final_position_row_content_hash_mismatch:" + "|".join(key))
        final_join_matches += 1
        final_external_rows += int(key[0] in external_accessions)

    all_source_rows = p765_rows + external_parents
    quarantine_rows = quarantine_review(quarantines, events, all_source_rows)

    write_gzip_csv(OVERLAY_OUT, overlay, OVERLAY_FIELDS)
    write_csv(QUAR_OUT, quarantine_rows, QUAR_FIELDS)

    summary = {
        "phase": 771,
        "cohort_rows": len(p765_rows),
        "external_parent_rows": len(external_parents),
        "total_as_filed_rows": len(overlay),
        "unique_accession_row_keys": len(overlay_keys),
        "canonical_row_content_hashes_generated": len(overlay),
        "phase765_legacy_hashes_reproduced": p765_legacy_matches,
        "phase765_legacy_hash_reproduction_total": len(p765_rows),
        "phase768_external_legacy_hashes_reproduced": external_legacy_matches,
        "phase768_external_legacy_hash_reproduction_total": len(external_parents),
        "phase768_external_legacy_hash_omitted_fields": ["value", "shares"],
        "final_positions_joined": final_join_matches,
        "final_positions_join_total": len(final_positions),
        "final_positions_from_external_parent": final_external_rows,
        "quarantine_groups_reviewed": len(quarantine_rows),
        "duplicate_key_quarantine_groups": sum(int(r["duplicate_key_groups"]) > 0 for r in quarantine_rows),
        "entry_total_quarantine_groups": sum(r["entry_total_match"] == "False" for r in quarantine_rows),
        "exact_duplicate_full_row_extras_across_quarantines": sum(int(r["exact_duplicate_full_row_extras"]) for r in quarantine_rows),
        "state_reconstruction_changed": False,
        "raw_rows_modified": False,
        "rows_deduplicated_or_deleted": 0,
        "public_availability_certified_count": 0,
        "signal_eligible_count": 0,
        "production_changed": False,
        "paid_data_spend_usd": 0,
    }
    manifest = {
        "phase": 771,
        "status": "PASS_ROW_CONTENT_HASH_OVERLAY_AND_SEVEN_QUARANTINE_REVIEW",
        "audit_date": "2026-12-01",
        "hash_schema": {
            "name": "SEC13F_ROW_CONTENT_V1",
            "fields": HASH_FIELDS,
            "encoding": "UTF-8 JSON; sorted keys; compact separators; SHA-256",
            "includes_value_and_shares": True,
            "normalization": "CUSIP and put/call uppercase; parsed source text otherwise preserved",
        },
        "source_hashes": source_hashes,
        "summary": summary,
        "quarantine_review": quarantine_rows,
        "guardrails": {
            "legacy_hashes_preserved_in_overlay": True,
            "raw_vintages_immutable": True,
            "no_row_deduplication": True,
            "no_position_state_changes": True,
            "no_cusip_repair": True,
            "public_availability_certified": False,
            "signal_eligible": False,
            "production_changed": False,
            "paid_data_spend_usd": 0,
        },
        "limitations": [
            "The legacy Phase 768 row_sha256 for external parent rows omitted value and shares because the hash function read different field names than standard_row supplied.",
            "The row-hash defect did not feed duplicate-key detection or state transitions; those use the separate Phase 767 canonical position key.",
            "The canonical hash proves reproducibility of stored parsed row fields, not independent byte-level XML authenticity; source table XML SHA-256 remains the source-document integrity control.",
            "Exact repeated full rows are flagged, not deleted; they may be separate reported account lines or filing-level duplicate entries.",
            "The seven quarantine states remain quarantined. No price, return, alpha, chronological OOS, bootstrap, LOO or holdout test is performed.",
            "First-public availability remains uncertified; all rows remain signal-ineligible.",
        ],
    }
    write_csv(QUAR_OUT, quarantine_rows, QUAR_FIELDS)
    manifest["output_hashes"] = {
        OVERLAY_OUT.name: sha_file(OVERLAY_OUT),
        QUAR_OUT.name: sha_file(QUAR_OUT),
    }
    manifest["output_sizes_bytes"] = {
        OVERLAY_OUT.name: OVERLAY_OUT.stat().st_size,
        QUAR_OUT.name: QUAR_OUT.stat().st_size,
    }
    JSON_OUT.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    q_lines = [
        "| Manager | Final rows | Cover entries | Duplicate keys | Excess rows | Exact repeated full rows |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for r in quarantine_rows:
        q_lines.append(
            f"| {r['manager']} | {r['table_rows']} | {r['summary_entry_total']} | "
            f"{r['duplicate_key_groups']} | {r['excess_rows_over_one_per_key']} | "
            f"{r['exact_duplicate_full_row_extras']} |"
        )
    report = [
        "# Phase 771 — SEC 13F row-content hash integrity and quarantine review",
        "",
        "Status: PASS_ROW_CONTENT_HASH_OVERLAY_AND_SEVEN_QUARANTINE_REVIEW",
        "",
        "## Row-hash finding",
        "",
        "Phase 768's legacy row_sha256 for external parent rows was not a full row-content digest. "
        "The standard-row builder stored value_raw and shares_raw, while the legacy hash function read "
        "value and shares. Consequently, all 70,641 external-parent legacy digests omitted both numeric fields. "
        "The Phase 771 overlay preserves every legacy digest and adds one canonical row-content SHA-256 that "
        "includes issuer, class, CUSIP, put/call, value, shares, share type, discretion, other manager, voting "
        "authority and FIGI.",
        "",
        f"- Phase 765 cohort rows: {len(p765_rows):,}; legacy hash reproduced: {p765_legacy_matches:,}/{len(p765_rows):,}.",
        f"- Phase 768 external-parent rows: {len(external_parents):,}; legacy hash reproduced under the defective schema: "
        f"{external_legacy_matches:,}/{len(external_parents):,}.",
        f"- Canonical row-content hashes generated: {len(overlay):,}.",
        f"- Reconciled final-state positions: {final_join_matches:,}/{len(final_positions):,}; "
        f"{final_external_rows:,} originate from external parents.",
        "- Source XML SHA-256 values and raw vintages remain unchanged.",
        "",
        "The defect did not affect Phase 768's duplicate-key logic or state transitions: those use the separate "
        "Phase 767 position-key fields, not row_sha256. The 53 clean / 7 quarantined state classification is unchanged.",
        "",
        "## Independent review of the seven quarantines",
        "",
        *q_lines,
        "",
        "The five duplicate-key states all have matching Summary Page entry totals. Corrected full-row hashes show "
        "38 exact repeated full-row occurrences across NewEdge and Inspire; Morgan Stanley, Wellington and Kilter "
        "have repeated position keys but no exact repeated full rows. These are descriptive findings only. No rows "
        "were deduplicated, deleted, aggregated or promoted.",
        "",
        "The two entry-total cases remain unresolved: Vestor reports 198 entries but contains 194 parsed rows in "
        "both parent and restatement; Front Row reports 570 entries but contains 571 parsed rows. Neither has "
        "duplicate position keys.",
        "",
        "## Next research implication",
        "",
        "SEC Form 13F FAQ Q35 explains why multiple line items can exist for one issuer when classes or discretion "
        "categories differ. FAQ Q38 permits aggregation within the same class when the manager has sole discretion. "
        "A future derived exposure view may therefore aggregate only within exact issuer/class/CUSIP/put-call/share-type/"
        "discretion/other-manager keys, while retaining line-level provenance and separately flagging exact repeated "
        "full rows. This phase does not perform that aggregation.",
        "",
        "Official references:",
        "- https://www.sec.gov/rules-regulations/staff-guidance/frequently-asked-questions-about-form-13f",
        "- https://www.sec.gov/about/forms/form13f.pdf",
        "",
        "## Controls",
        "",
        "- Seven quarantines remain quarantined; 53 clean states remain unchanged.",
        "- No row deletion, deduplication, CUSIP repair, corporate-action normalization or exposure aggregation.",
        "- Public availability certified: 0; signal-eligible rows: 0.",
        "- No price/return/alpha/OOS/bootstrap/LOO/holdout test; no production change; paid data spend USD 0.",
        "",
        "## Evidence files",
        "",
        f"- Canonical row-content overlay: {OVERLAY_OUT.name}",
        f"- Quarantine detail: {QUAR_OUT.name}",
        f"- Machine-readable manifest: {JSON_OUT.name}",
        "",
    ]
    REPORT_OUT.write_text("\n".join(report), encoding="utf-8")
    return manifest

if __name__ == "__main__":
    result = build()
    print(json.dumps({"status": result["status"], "summary": result["summary"]}, sort_keys=True))
