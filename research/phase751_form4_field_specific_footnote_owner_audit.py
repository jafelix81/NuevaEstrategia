#!/usr/bin/env python3
"""Phase 751: field-specific Form 4 footnote/owner candidate diagnostic.

Reprocesses only the 18 multi-owner filings in the frozen Phase 750 sample.
This is a targeted diagnostic census, not a new probability sample.
No reporting-owner names/CIKs, footnote text or raw XML are persisted.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import time
import zipfile
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from xml.etree import ElementTree as ET

from research.phase614_sec_13f_first_seen_capture import configure_sec_user_agent
from research import phase750_form4_owner_attribution_sample_audit as p750

PHASE = 751
PHASE750_RUN_ID = 46522132859
PHASE750_ARTIFACT_ID = 15427722782
PHASE750_ARTIFACT_SHA256 = "233bcd0c857390483d8785778d53f89c04202b58ac4ebb6ba4b035d0a49c90c0"
PHASE750_MANIFEST_SHA256 = "a82f86ce088366b2fe6e98cf0489c1b32026b98283500eaa6f82a9445344fa45"
PHASE746_RUN_ID = 46478165613
PHASE746_ARTIFACT_ID = 15407438094
PHASE746_ARTIFACT_SHA256 = "4f0cc01e5e5e67f1c44f422815a793d84c46d6f03bac7b18dbdb7658e1a7a0ea"
PHASE746_MANIFEST_SHA256 = "722b7241aca21eb53f7ec4987318c31372955e40b6701a3d91e6e5134e92cb52"

KNOWN_ORDER_INVERSION_ACCESSION = "0001144692-12-000017"
KNOWN_DIRECT_HOLDER_ACCESSION = "0000899243-15-004270"

CONTEXT_PATTERNS = {
    "TRANSACTION_ACTOR": [
        r"\b(purchased|acquired|sold|disposed|executed|transferred)\b.{0,100}\bby\b",
        r"\bby\b.{0,100}\b(purchased|acquired|sold|disposed|executed|transferred)\b",
    ],
    "DIRECT_HOLDER": [
        r"\bowned directly by\b",
        r"\bdirectly held by\b",
        r"\bshares? (?:are )?directly held by\b",
        r"\bshares? owned directly by\b",
    ],
    "BENEFICIAL_OR_INDIRECT": [
        r"\bbeneficial owner\b",
        r"\bbeneficially owned\b",
        r"\bmay be deemed\b",
        r"\bindirectly owned\b",
        r"\bindirectly held\b",
        r"\bvoting and investment power\b",
        r"\btrustee\b",
        r"\bfor the benefit of\b",
    ],
    "PLAN_CONTEXT": [
        r"\b10b5[- ]1\b",
        r"\btrading plan\b",
        r"\bpreviously adopted plan\b",
        r"\bplan adopted\b",
    ],
    "PRICE_QUANTITY_CONTEXT": [
        r"\baverage purchase price\b",
        r"\baverage price\b",
        r"\brange of prices\b",
        r"\bweighted average\b",
        r"\baggregate number of shares\b",
    ],
}

def now_utc() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")

def sha256_bytes(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()

def local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]

def node_text(node: ET.Element) -> str:
    return " ".join(x.strip() for x in node.itertext() if x and x.strip())

def name_tokens(value: str) -> list[str]:
    normalized = p750.normalize_name(value)
    return re.findall(r"[a-z0-9]+", normalized)

def exact_sequence_match(text: str, owner_name_norm: str) -> bool:
    return bool(owner_name_norm) and p750.token_contains(text, owner_name_norm)

def order_invariant_name_match(text: str, owner_name_norm: str) -> bool:
    owner = Counter(name_tokens(owner_name_norm))
    body = Counter(name_tokens(text))
    return bool(owner) and sum(owner.values()) >= 2 and all(body[token] >= count for token, count in owner.items())

def cik_match(text: str, owner_cik: str) -> bool:
    cik = p750.normalize_cik(owner_cik)
    return bool(cik) and bool(re.search(rf"(?<!\d)0*{re.escape(cik)}(?!\d)", text or ""))

def classify_context(text: str) -> list[str]:
    normalized = (text or "").casefold()
    return [
        label for label, patterns in CONTEXT_PATTERNS.items()
        if any(re.search(pattern, normalized, flags=re.IGNORECASE | re.DOTALL) for pattern in patterns)
    ]

def parse_reporting_owners(root: ET.Element) -> list[dict]:
    owners = []
    for node in root.iter():
        if local_name(node.tag) != "reportingOwner":
            continue
        cik = ""
        name = ""
        for child in node.iter():
            tag = local_name(child.tag)
            if tag == "rptOwnerCik" and not cik:
                cik = node_text(child)
            elif tag == "rptOwnerName" and not name:
                name = node_text(child)
        if not name:
            parts = []
            for child in node.iter():
                if local_name(child.tag) in {
                    "rptOwnerFirstName", "rptOwnerMiddleName", "rptOwnerLastName", "rptOwnerSuffix"
                }:
                    value = node_text(child)
                    if value:
                        parts.append(value)
            name = " ".join(parts)
        owners.append({
            "name_norm": p750.normalize_name(name),
            "cik": p750.normalize_cik(cik),
        })
    return owners

def parse_footnotes(root: ET.Element) -> dict[str, str]:
    result = {}
    for node in root.iter():
        if local_name(node.tag) == "footnote":
            fid = node.attrib.get("id", "").strip()
            if fid:
                result[fid] = node_text(node)
    return result

def field_footnote_groups(transaction: ET.Element, footnotes: dict[str, str]) -> tuple[dict[str, list[str]], int]:
    parent = {child: node for node in transaction.iter() for child in node}
    groups: dict[str, list[str]] = defaultdict(list)
    unresolved = 0
    for node in transaction.iter():
        if local_name(node.tag) != "footnoteId":
            continue
        fid = node.attrib.get("id", "").strip() or node_text(node)
        if not fid:
            continue
        chain = []
        current = parent.get(node)
        while current is not None and current is not transaction:
            chain.append(local_name(current.tag))
            current = parent.get(current)
        field_path = ".".join(reversed(chain)) or "UNKNOWN_FIELD"
        if fid in footnotes:
            groups[field_path].append(footnotes[fid])
        else:
            unresolved += 1
    return groups, unresolved

def match_owner_indices(texts: list[str], owners: list[dict]) -> dict:
    exact = set()
    order_invariant = set()
    cik = set()
    contexts = set()
    for text in texts:
        contexts.update(classify_context(text))
        for idx, owner in enumerate(owners):
            if exact_sequence_match(text, owner["name_norm"]):
                exact.add(idx)
            if order_invariant_name_match(text, owner["name_norm"]):
                order_invariant.add(idx)
            if cik_match(text, owner["cik"]):
                cik.add(idx)
    return {
        "exact_order_owner_count": len(exact),
        "order_invariant_owner_count": len(order_invariant),
        "cik_owner_count": len(cik),
        "combined_order_invariant_owner_count": len(order_invariant | cik),
        "context_flags": sorted(contexts),
    }

def analyze_transaction(tx: ET.Element, owners: list[dict], footnotes: dict[str, str], line_index: int) -> dict:
    groups, unresolved = field_footnote_groups(tx, footnotes)
    fields = []
    row_exact = set()
    row_order = set()
    row_cik = set()
    actor_unique_fields = 0
    direct_holder_unique_fields = 0
    beneficial_ambiguous_fields = 0
    for field_path, texts in sorted(groups.items()):
        match = match_owner_indices(texts, owners)
        # Reconstruct internal owner-index sets for row-level sensitivity only; never persist indices.
        exact_set = set()
        order_set = set()
        cik_set = set()
        for text in texts:
            for idx, owner in enumerate(owners):
                if exact_sequence_match(text, owner["name_norm"]):
                    exact_set.add(idx)
                if order_invariant_name_match(text, owner["name_norm"]):
                    order_set.add(idx)
                if cik_match(text, owner["cik"]):
                    cik_set.add(idx)
        row_exact.update(exact_set)
        row_order.update(order_set)
        row_cik.update(cik_set)
        combined_n = len(order_set | cik_set)
        contexts = set(match["context_flags"])
        if "TRANSACTION_ACTOR" in contexts and combined_n == 1:
            actor_unique_fields += 1
        if "DIRECT_HOLDER" in contexts and combined_n == 1:
            direct_holder_unique_fields += 1
        if "BENEFICIAL_OR_INDIRECT" in contexts and combined_n > 1:
            beneficial_ambiguous_fields += 1
        fields.append({
            "field_path": field_path,
            "footnote_count": len(texts),
            "exact_order_owner_match_count": match["exact_order_owner_count"],
            "order_invariant_owner_match_count": match["order_invariant_owner_count"],
            "cik_owner_match_count": match["cik_owner_count"],
            "combined_order_invariant_owner_match_count": combined_n,
            "unique_candidate_only": combined_n == 1,
            "ambiguous_candidate_only": combined_n > 1,
            "context_flags": sorted(contexts),
        })
    row_combined = row_order | row_cik
    return {
        "transaction_line_index": line_index,
        "field_count_with_footnotes": len(fields),
        "unresolved_footnote_reference_count": unresolved,
        "row_union_exact_order_owner_match_count": len(row_exact),
        "row_union_order_invariant_owner_match_count": len(row_order),
        "row_union_cik_owner_match_count": len(row_cik),
        "row_union_combined_order_invariant_owner_match_count": len(row_combined),
        "row_level_order_sensitive_false_unique": len(row_exact) == 1 and len(row_combined) > 1,
        "transaction_actor_unique_candidate_field_count": actor_unique_fields,
        "direct_holder_unique_candidate_field_count": direct_holder_unique_fields,
        "beneficial_or_indirect_ambiguous_field_count": beneficial_ambiguous_fields,
        "fields": fields,
        "owner_assignment_performed": False,
    }

def analyze_document(root: ET.Element) -> dict:
    owners = parse_reporting_owners(root)
    footnotes = parse_footnotes(root)
    transactions = []
    for node in root.iter():
        if local_name(node.tag) in {"nonDerivativeTransaction", "derivativeTransaction"}:
            transactions.append(analyze_transaction(node, owners, footnotes, len(transactions) + 1))
    return {
        "schema_version": next((node_text(x) for x in root if local_name(x.tag) == "schemaVersion"), None),
        "reporting_owner_count": len(owners),
        "transaction_line_count": len(transactions),
        "transaction_lines_with_field_footnotes": sum(1 for x in transactions if x["field_count_with_footnotes"] > 0),
        "transaction_lines_with_order_sensitive_false_unique": sum(1 for x in transactions if x["row_level_order_sensitive_false_unique"]),
        "transaction_actor_unique_candidate_fields": sum(x["transaction_actor_unique_candidate_field_count"] for x in transactions),
        "direct_holder_unique_candidate_fields": sum(x["direct_holder_unique_candidate_field_count"] for x in transactions),
        "beneficial_or_indirect_ambiguous_fields": sum(x["beneficial_or_indirect_ambiguous_field_count"] for x in transactions),
        "unresolved_footnote_reference_count": sum(x["unresolved_footnote_reference_count"] for x in transactions),
        "transactions": transactions,
        "owner_assignment_performed": False,
        "multi_owner_lines_admitted": False,
    }

def read_artifact_json(path: Path, expected_zip_sha: str, expected_manifest_sha: str) -> dict:
    raw = path.read_bytes()
    if zipfile.is_zipfile(path):
        if sha256_bytes(raw) != expected_zip_sha:
            raise ValueError("artifact_zip_sha256_mismatch")
        with zipfile.ZipFile(path) as archive:
            names = [x for x in archive.namelist() if x.endswith(".json")]
            if len(names) != 1:
                raise ValueError("artifact_json_member_count_mismatch")
            payload = archive.read(names[0])
    else:
        # actions/download-artifact verifies the ZIP digest and extracts the single
        # JSON member before this script runs. Verify the immutable member digest here.
        payload = raw
    if sha256_bytes(payload) != expected_manifest_sha:
        raise ValueError("artifact_manifest_sha256_mismatch")
    return json.loads(payload.decode("utf-8"))

def join_multi_owner_filings(phase750: dict, phase746: dict) -> list[dict]:
    if phase750.get("phase") != 750 or phase750.get("status") != "PASS_PHASE750_SOURCE_AND_OWNER_AUDIT":
        raise ValueError("phase750_artifact_not_accepted")
    if phase750.get("coverage", {}).get("primary_exact_hash_and_owner_parse") != 100:
        raise ValueError("phase750_primary_coverage_not_complete")
    p746 = {x["accession"]: x for x in phase746.get("primary_results", [])}
    selected = []
    for row in phase750.get("primary_results", []):
        if row.get("status") != "PASS_EXACT_HASH_AND_OWNER_PARSE" or int(row.get("reporting_owner_count", 0)) <= 1:
            continue
        source = p746.get(row["accession"])
        if not source:
            raise ValueError("phase746_accession_join_missing")
        if source.get("sample_role") != "POSITIVE_OPEN_MARKET_LEXICAL":
            raise ValueError("phase746_role_mismatch")
        if source.get("primary_status") != p750.EXACT_STATUS or source.get("primary_bulk_exact_match") is not True:
            raise ValueError("phase746_primary_reconciliation_not_exact")
        selected.append({
            "accession": row["accession"],
            "issuer_cik": row["issuer_cik"],
            "filing_date": row["filing_date"],
            "sample_stratum": row["sample_stratum"],
            "phase750_reporting_owner_count": int(row["reporting_owner_count"]),
            "expected_primary_submission_sha256": source["primary_submission_sha256"],
            "primary_submission_url": source["primary_submission_url"],
        })
    selected.sort(key=lambda x: (x["sample_stratum"], x["accession"]))
    if len(selected) != 18 or len({x["accession"] for x in selected}) != 18:
        raise ValueError("phase751_multi_owner_target_count_mismatch")
    if KNOWN_ORDER_INVERSION_ACCESSION not in {x["accession"] for x in selected}:
        raise ValueError("known_order_inversion_case_missing")
    if KNOWN_DIRECT_HOLDER_ACCESSION not in {x["accession"] for x in selected}:
        raise ValueError("known_direct_holder_case_missing")
    return selected

def aggregate_field_metrics(filings: list[dict]) -> dict:
    transactions = [
        tx for filing in filings for tx in filing.get("transactions", [])
    ]
    fields = [
        field for tx in transactions for field in tx.get("fields", [])
    ]
    def has_context(field: dict, context: str) -> bool:
        return context in field.get("context_flags", [])
    def unique(field: dict) -> bool:
        return int(field.get("combined_order_invariant_owner_match_count", 0)) == 1
    actor_unique_rows = 0
    direct_unique_rows = 0
    actor_and_beneficial_unique_rows = 0
    for tx in transactions:
        actor = any(has_context(f, "TRANSACTION_ACTOR") and unique(f) for f in tx.get("fields", []))
        direct = any(has_context(f, "DIRECT_HOLDER") and unique(f) for f in tx.get("fields", []))
        beneficial = any(has_context(f, "BENEFICIAL_OR_INDIRECT") and unique(f) for f in tx.get("fields", []))
        actor_unique_rows += int(actor)
        direct_unique_rows += int(direct)
        actor_and_beneficial_unique_rows += int(actor and beneficial)
    return {
        "field_context_counts": dict(sorted(Counter(
            context for field in fields for context in field.get("context_flags", [])
        ).items())),
        "beneficial_or_indirect_unique_candidate_fields": sum(
            1 for field in fields if has_context(field, "BENEFICIAL_OR_INDIRECT") and unique(field)
        ),
        "transaction_rows_with_actor_unique_candidate": actor_unique_rows,
        "transaction_rows_with_direct_holder_unique_candidate": direct_unique_rows,
        "transaction_rows_with_actor_and_beneficial_unique_candidates": actor_and_beneficial_unique_rows,
    }

def persist(result: dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")

def run_live(phase750_path: Path, phase746_path: Path, output_path: Path) -> dict:
    phase750 = read_artifact_json(phase750_path, PHASE750_ARTIFACT_SHA256, PHASE750_MANIFEST_SHA256)
    phase746 = read_artifact_json(phase746_path, PHASE746_ARTIFACT_SHA256, PHASE746_MANIFEST_SHA256)
    selected = join_multi_owner_filings(phase750, phase746)
    user_agent = configure_sec_user_agent()
    result = {
        "phase": PHASE,
        "title": "SEC Form 4 field-specific footnote and order-invariant owner-match diagnostic",
        "status": "RUNNING",
        "generated_utc": now_utc(),
        "inputs": {
            "phase750_run_id": PHASE750_RUN_ID,
            "phase750_artifact_id": PHASE750_ARTIFACT_ID,
            "phase750_artifact_zip_sha256": PHASE750_ARTIFACT_SHA256,
            "phase750_manifest_sha256": PHASE750_MANIFEST_SHA256,
            "phase746_run_id": PHASE746_RUN_ID,
            "phase746_artifact_id": PHASE746_ARTIFACT_ID,
            "phase746_artifact_zip_sha256": PHASE746_ARTIFACT_SHA256,
            "phase746_manifest_sha256": PHASE746_MANIFEST_SHA256,
        },
        "design": {
            "method": "targeted_census_of_all_18_multi_owner_filings_in_phase750_nested_probability_sample",
            "sample_size": 18,
            "population_inference": False,
            "sampling_unit": "Form 4 accession",
            "issuer_deduplication": False,
            "name_matching": "exact normalized sequence plus order-invariant full-token containment; candidate only",
            "field_specific_footnote_refs": True,
            "remarks_and_signature_blocks_used": False,
        },
        "selected_accessions": [
            {k: v for k, v in x.items() if k not in {"primary_submission_url", "expected_primary_submission_sha256"}}
            for x in selected
        ],
        "primary_results": [],
        "guardrails": {
            "raw_xml_persisted": False,
            "owner_names_or_ciks_persisted": False,
            "footnote_text_persisted": False,
            "prices_or_share_quantities_persisted": False,
            "remarks_or_signature_order_used": False,
            "owner_assignment_performed": False,
            "multi_owner_lines_admitted": False,
            "prices_or_returns_accessed": False,
            "event_study_or_alpha_tested": False,
            "chronological_oos_tested": False,
            "bootstrap_loo_tested": False,
            "holdout_used": False,
            "signal_promoted": False,
            "production_changed": False,
            "paid_data_spend_usd": 0,
            "f80_baseline_frozen": "F80_TOP20_PARTIAL50_BASELINE_C20",
        },
    }
    persist(result, output_path)
    for i, row in enumerate(selected, start=1):
        raw, meta = p750.fetch_submission(
            row["primary_submission_url"],
            row["expected_primary_submission_sha256"],
            user_agent,
            attempts=3,
        )
        item = {
            "accession": row["accession"],
            "issuer_cik": row["issuer_cik"],
            "filing_date": row["filing_date"],
            "sample_stratum": row["sample_stratum"],
            "phase750_reporting_owner_count": row["phase750_reporting_owner_count"],
            **meta,
        }
        if raw is not None:
            try:
                root = p750.extract_ownership_xml(raw)
                analysis = analyze_document(root)
                if analysis["reporting_owner_count"] != row["phase750_reporting_owner_count"]:
                    raise ValueError("phase750_reporting_owner_count_mismatch")
                item.update(analysis)
                item["status"] = "PASS_EXACT_HASH_FIELD_FOOTNOTE_PARSE"
            except Exception as exc:
                item["status"] = "FIELD_FOOTNOTE_PARSE_FAILED"
                item["parse_error_type"] = type(exc).__name__
        else:
            item["status"] = meta.get("status", "FETCH_FAILED")
        result["primary_results"].append(item)
        result["generated_utc"] = now_utc()
        persist(result, output_path)
        if i < len(selected):
            time.sleep(0.20)

    exact = [x for x in result["primary_results"] if x.get("status") == "PASS_EXACT_HASH_FIELD_FOOTNOTE_PARSE"]
    order_case = next((x for x in exact if x["accession"] == KNOWN_ORDER_INVERSION_ACCESSION), None)
    direct_case = next((x for x in exact if x["accession"] == KNOWN_DIRECT_HOLDER_ACCESSION), None)
    order_detected = bool(order_case and any(
        tx.get("row_level_order_sensitive_false_unique") for tx in order_case.get("transactions", [])
    ))
    direct_detected = bool(direct_case and any(
        "DIRECT_HOLDER" in field.get("context_flags", [])
        and field.get("combined_order_invariant_owner_match_count") == 1
        for tx in direct_case.get("transactions", [])
        for field in tx.get("fields", [])
    ))
    result["coverage"] = {
        "selected_multi_owner_filings": len(selected),
        "exact_source_hash_and_field_parse": len(exact),
        "fetch_or_parse_incomplete": len(selected) - len(exact),
        "transaction_line_count": sum(x.get("transaction_line_count", 0) for x in exact),
        "transaction_lines_with_order_sensitive_false_unique": sum(x.get("transaction_lines_with_order_sensitive_false_unique", 0) for x in exact),
        "transaction_actor_unique_candidate_fields": sum(x.get("transaction_actor_unique_candidate_fields", 0) for x in exact),
        "direct_holder_unique_candidate_fields": sum(x.get("direct_holder_unique_candidate_fields", 0) for x in exact),
        "beneficial_or_indirect_ambiguous_fields": sum(x.get("beneficial_or_indirect_ambiguous_fields", 0) for x in exact),
        "unresolved_footnote_reference_count": sum(x.get("unresolved_footnote_reference_count", 0) for x in exact),
        **aggregate_field_metrics(exact),
        "known_order_inversion_case_detected": order_detected,
        "known_direct_holder_case_detected": direct_detected,
        "owner_assignment_performed": False,
    }
    result["status"] = (
        "PASS_PHASE751_FIELD_SPECIFIC_DIAGNOSTIC"
        if len(exact) == len(selected) and order_detected and direct_detected
        else "INCOMPLETE_PHASE751_DIAGNOSTIC"
    )
    result["generated_utc"] = now_utc()
    persist(result, output_path)
    return result

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--phase750", required=True, type=Path)
    parser.add_argument("--phase746", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    if not args.live:
        raise SystemExit("explicit --live is required")
    result = run_live(args.phase750, args.phase746, args.output)
    print(json.dumps({
        "phase": result["phase"],
        "status": result["status"],
        "coverage": result.get("coverage"),
    }, sort_keys=True), flush=True)
    if result["status"] != "PASS_PHASE751_FIELD_SPECIFIC_DIAGNOSTIC":
        raise SystemExit("phase751_diagnostic_incomplete; inspect partial artifact")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
