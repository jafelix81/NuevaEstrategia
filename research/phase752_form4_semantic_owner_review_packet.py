#!/usr/bin/env python3
"""Phase 752: create a short-lived, de-identified Form 4 footnote review packet.

This is a targeted census of the 18 multi-owner filings in the frozen Phase 750
sample. It does not assign owners or admit multi-owner transactions. Redacted
context excerpts are written only to a one-day GitHub Actions artifact so a
semantic adjudication can be performed; no raw XML, raw footnote text, names,
owner CIKs, prices or quantities are persisted.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import time
from pathlib import Path
from xml.etree import ElementTree as ET

from research.phase614_sec_13f_first_seen_capture import configure_sec_user_agent
from research import phase750_form4_owner_attribution_sample_audit as p750
from research import phase751_form4_field_specific_footnote_owner_audit as p751

PHASE = 752
ROLE_PHRASES = [
    "transaction actor", "purchased by", "acquired by", "sold by", "disposed by",
    "on behalf of", "for the benefit of", "beneficial owner", "beneficially owned",
    "directly held", "owned directly", "direct holder", "indirectly held",
    "indirectly owned", "voting and investment power", "investment power",
    "general partner", "limited partner", "managing member", "member of",
    "trustee", "co-trustee", "beneficiary", "family trust", "living trust",
    "revocable trust", "irrevocable trust", "joint tenants", "tenants in common",
    "spouse", "husband", "wife", "son", "daughter", "children", "parent",
    "brother", "sister", "grandchild", "estate", "custodian", "guardian",
    "investment manager", "investment adviser", "attorney-in-fact",
    "power of attorney", "10b5-1", "trading plan", "previously adopted plan",
    "plan adopted", "held by", "owned by", "shares held by",
]
STOP_OWNER_TOKENS = {
    "the", "and", "for", "trust", "family", "company", "inc", "llc", "lp",
    "limited", "corporation", "corp", "holdings", "group", "partners",
}

def now_utc() -> str:
    from datetime import datetime, timezone
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")

def sha256_bytes(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()

def persist(result: dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")

def parse_raw_reporting_owners(root: ET.Element) -> list[dict]:
    owners = []
    for node in root.iter():
        if p751.local_name(node.tag) != "reportingOwner":
            continue
        cik = ""
        name = ""
        parts = []
        for child in node.iter():
            tag = p751.local_name(child.tag)
            value = p751.node_text(child)
            if tag == "rptOwnerCik" and not cik:
                cik = value
            elif tag == "rptOwnerName" and not name:
                name = value
            elif tag in {"rptOwnerFirstName", "rptOwnerMiddleName", "rptOwnerLastName", "rptOwnerSuffix"} and value:
                parts.append(value)
        if not name:
            name = " ".join(parts)
        owners.append({
            "name_raw": name.strip(),
            "name_norm": p750.normalize_name(name),
            "cik": p750.normalize_cik(cik),
        })
    return owners

def owner_labels_in_text(text: str, owners: list[dict]) -> list[str]:
    labels = []
    for idx, owner in enumerate(owners, start=1):
        name_match = (
            p751.exact_sequence_match(text, owner["name_norm"])
            or p751.order_invariant_name_match(text, owner["name_norm"])
        )
        cik_match = p751.cik_match(text, owner["cik"])
        if name_match or cik_match:
            labels.append("OWNER_" + str(idx))
    return labels

def _protect_role_phrases(text: str) -> tuple[str, dict[str, str]]:
    protected = {}
    result = text
    for idx, phrase in enumerate(sorted(ROLE_PHRASES, key=len, reverse=True), start=1):
        token = "__ROLE_" + str(idx) + "__"
        pattern = r"\b" + re.escape(phrase).replace(r"\ ", r"\s+") + r"\b"
        result = re.sub(pattern, token, result, flags=re.IGNORECASE)
        protected[token.casefold()] = phrase.casefold()
    return result, protected

def redact_footnote_text(text: str, owners: list[dict]) -> str:
    """Return a de-identified, price/quantity-free excerpt; never return raw text."""
    result = text or ""
    # Replace full owner names and their distinctive tokens with opaque labels.
    for idx, owner in enumerate(owners, start=1):
        token = "__OWNER_" + str(idx) + "__"
        raw_name = owner.get("name_raw", "").strip()
        name_matched = p751.order_invariant_name_match(result, owner.get("name_norm", ""))
        if name_matched:
            for name_token in sorted(set(p751.name_tokens(owner.get("name_norm", ""))), key=len, reverse=True):
                if len(name_token) >= 4 and name_token not in STOP_OWNER_TOKENS:
                    result = re.sub(r"\\b" + re.escape(name_token) + r"\\b", token, result, flags=re.IGNORECASE)
        if raw_name:
            result = re.sub(re.escape(raw_name), token, result, flags=re.IGNORECASE)
        cik = owner.get("cik", "")
        if cik:
            result = re.sub(r"(?<!\d)0*" + re.escape(cik) + r"(?!\d)", token, result)

    result, role_map = _protect_role_phrases(result)
    result = re.sub(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", "[EMAIL]", result, flags=re.IGNORECASE)
    result = re.sub(r"https?://\S+", "[URL]", result, flags=re.IGNORECASE)
    result = re.sub(r"\b\d{3}[-.)]\s*\d{3}[-.\s]\d{4}\b", "[PHONE]", result)
    result = re.sub(
        r"\b\d{1,6}\s+(?:[A-Z0-9.'-]+\s+){0,4}(?:Street|St|Avenue|Ave|Road|Rd|Boulevard|Blvd|Lane|Ln|Drive|Dr|Court|Ct|Way|Suite|Ste)\b[^,;\n]*",
        "[ADDRESS]", result, flags=re.IGNORECASE,
    )
    result = re.sub(r"\$\s*\d[\d,]*(?:\.\d+)?", "[AMOUNT]", result)
    result = re.sub(r"\b\d[\d,]*(?:\.\d+)?\s+(?:shares?|options?|units?|contracts?)\b", "[QUANTITY]", result, flags=re.IGNORECASE)
    result = re.sub(r"\b\d+(?:\.\d+)?\s*%", "[PERCENT]", result)
    result = re.sub(r"\b(?:CIK\s*)?0*\d{8,10}\b", "[ID]", result, flags=re.IGNORECASE)
    result = re.sub(
        r"\b(?:Mr|Mrs|Ms|Miss|Dr|Prof)\.?\s+(?:[A-Z][A-Za-z'’-]+\s+){0,3}[A-Z][A-Za-z'’-]+\b",
        "[PERSON]", result,
    )
    result = re.sub(
        r"\b[A-Z][a-z'’-]{2,}(?:\s+[A-Z][a-z'’-]{2,}){1,3}\b",
        "[ENTITY]", result,
    )
    result = re.sub(r"\b[A-Z]{2,}(?:\s+[A-Z]{2,})+\b", "[ENTITY]", result)

    result = result.casefold()
    for token, phrase in role_map.items():
        result = result.replace(token, phrase)
    result = re.sub(r"__owner_(\d+)__", lambda m: "OWNER_" + m.group(1), result)
    result = re.sub(r"\s+", " ", result).strip()
    return result

def redact_leak_check(redacted: str, owners: list[dict]) -> bool:
    value = redacted.casefold()
    for owner in owners:
        raw_name = owner.get("name_raw", "").strip().casefold()
        if raw_name and len(raw_name) >= 4 and raw_name in value:
            return False
        cik = owner.get("cik", "")
        if cik and cik in value:
            return False
    if re.search(r"\$\s*\d", redacted):
        return False
    if re.search(r"\b\d[\d,]*(?:\.\d+)?\s+(?:shares?|options?|units?|contracts?)\b", redacted, flags=re.I):
        return False
    return True

def relevant_excerpt(text: str, owners: list[dict]) -> dict:
    labels = owner_labels_in_text(text, owners)
    redacted = redact_footnote_text(text, owners)
    if not redact_leak_check(redacted, owners):
        return {"owner_labels": labels, "text": "[REDACTION_FAILED]", "redaction_pass": False}
    sentences = re.split(r"(?<=[.!?])\s+|\n+", redacted)
    keep_terms = (
        "purchas", "acquir", "sold", "dispos", "direct", "indirect", "beneficial",
        "trust", "trustee", "benefit", "behalf", "voting", "investment power",
        "spouse", "husband", "wife", "family", "estate", "plan", "held by",
        "owned by", "general partner", "limited partner", "custodian", "guardian",
    )
    chosen = [
        sentence.strip() for sentence in sentences
        if sentence.strip() and (
            re.search(r"\bOWNER_\d+\b", sentence)
            or any(term in sentence for term in keep_terms)
        )
    ]
    if not chosen:
        chosen = [redacted[:360]]
    excerpt = " ".join(chosen)[:720]
    return {"owner_labels": labels, "text": excerpt, "redaction_pass": redact_leak_check(excerpt, owners)}

def analyze_document(root: ET.Element, filing: dict) -> tuple[dict, bool]:
    owners = parse_raw_reporting_owners(root)
    footnotes = p751.parse_footnotes(root)
    transactions = []
    redaction_pass = True
    for node in root.iter():
        if p751.local_name(node.tag) not in {"nonDerivativeTransaction", "derivativeTransaction"}:
            continue
        line_index = len(transactions) + 1
        groups, unresolved = p751.field_footnote_groups(node, footnotes)
        fields = []
        for field_path, texts in sorted(groups.items()):
            snippets = [relevant_excerpt(text, owners) for text in texts]
            if any(not item["redaction_pass"] for item in snippets):
                redaction_pass = False
            labels = sorted({label for item in snippets for label in item["owner_labels"]})
            contexts = sorted({flag for text in texts for flag in p751.classify_context(text)})
            fields.append({
                "field_path": field_path,
                "footnote_count": len(texts),
                "candidate_owner_labels": labels,
                "context_flags": contexts,
                "redacted_context_excerpts": [item["text"] for item in snippets],
                "manual_adjudication": "PENDING",
            })
        transactions.append({
            "transaction_line_index": line_index,
            "field_count_with_footnotes": len(fields),
            "unresolved_footnote_reference_count": unresolved,
            "fields": fields,
        })
    item = {
        "accession": filing["accession"],
        "filing_date": filing["filing_date"],
        "sample_stratum": filing["sample_stratum"],
        "reporting_owner_count": len(owners),
        "transaction_line_count": len(transactions),
        "transaction_lines_with_footnotes": sum(1 for tx in transactions if tx["field_count_with_footnotes"] > 0),
        "unresolved_footnote_reference_count": sum(tx["unresolved_footnote_reference_count"] for tx in transactions),
        "transactions": transactions,
        "manual_adjudication": "PENDING",
        "owner_assignment_performed": False,
        "multi_owner_line_admitted": False,
    }
    return item, redaction_pass

def run_live(phase750_path: Path, phase746_path: Path, output_path: Path) -> dict:
    phase750 = p751.read_artifact_json(
        phase750_path, p751.PHASE750_ARTIFACT_SHA256, p751.PHASE750_MANIFEST_SHA256
    )
    phase746 = p751.read_artifact_json(
        phase746_path, p751.PHASE746_ARTIFACT_SHA256, p751.PHASE746_MANIFEST_SHA256
    )
    selected = p751.join_multi_owner_filings(phase750, phase746)
    user_agent = configure_sec_user_agent()
    result = {
        "phase": PHASE,
        "title": "De-identified SEC Form 4 multi-owner semantic review packet",
        "status": "RUNNING",
        "generated_utc": now_utc(),
        "design": {
            "method": "targeted_census_of_18_multi_owner_filings_from_frozen_phase750_sample",
            "sample_size": 18,
            "transaction_line_count_expected": 32,
            "population_inference": False,
            "sampling_unit": "Form 4 accession",
            "review_unit": "field-specific footnote group within transaction line",
            "owner_labels": "within-filing ordinal placeholders only; no owner identity mapping persisted",
            "manual_adjudication_required": True,
            "permitted_labels": [
                "TRANSACTION_ACTOR", "DIRECT_HOLDER", "BENEFICIAL_OWNER",
                "INDIRECT_HOLDER", "TRUSTEE_OR_RELATED_PERSON", "PLAN_OR_FAMILY_CONTEXT",
                "NON_OWNER", "AMBIGUOUS", "NOT_ADJUDICABLE",
            ],
        },
        "inputs": {
            "phase750_run_id": p751.PHASE750_RUN_ID,
            "phase750_artifact_id": p751.PHASE750_ARTIFACT_ID,
            "phase750_manifest_sha256": p751.PHASE750_MANIFEST_SHA256,
            "phase746_run_id": p751.PHASE746_RUN_ID,
            "phase746_artifact_id": p751.PHASE746_ARTIFACT_ID,
            "phase746_manifest_sha256": p751.PHASE746_MANIFEST_SHA256,
        },
        "selected_accessions": [
            {
                "accession": x["accession"],
                "filing_date": x["filing_date"],
                "sample_stratum": x["sample_stratum"],
                "reporting_owner_count": x["phase750_reporting_owner_count"],
            }
            for x in selected
        ],
        "primary_results": [],
        "guardrails": {
            "raw_xml_persisted": False,
            "raw_footnote_text_persisted": False,
            "redacted_excerpts_in_ephemeral_artifact": True,
            "artifact_retention_days": 1,
            "owner_names_or_ciks_persisted": False,
            "owner_identity_mapping_persisted": False,
            "prices_or_share_quantities_persisted": False,
            "issuer_ciks_persisted": False,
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
    for idx, row in enumerate(selected, start=1):
        raw, meta = p750.fetch_submission(
            row["primary_submission_url"],
            row["expected_primary_submission_sha256"],
            user_agent,
            attempts=3,
        )
        item = {
            "accession": row["accession"],
            "filing_date": row["filing_date"],
            "sample_stratum": row["sample_stratum"],
            "expected_reporting_owner_count": row["phase750_reporting_owner_count"],
            "attempts": meta.get("attempts"),
            "response_sha256": meta.get("response_sha256"),
        }
        if raw is not None:
            try:
                root = p750.extract_ownership_xml(raw)
                analysis, redaction_pass = analyze_document(root, row)
                if analysis["reporting_owner_count"] != row["phase750_reporting_owner_count"]:
                    raise ValueError("phase750_reporting_owner_count_mismatch")
                item.update(analysis)
                item["status"] = "PASS_HASH_PARSE_AND_REDACTION" if redaction_pass else "REDACTION_FAILED"
            except Exception as exc:
                item["status"] = "PARSE_FAILED"
                item["parse_error_type"] = type(exc).__name__
        else:
            item["status"] = meta.get("status", "FETCH_FAILED")
        result["primary_results"].append(item)
        result["generated_utc"] = now_utc()
        persist(result, output_path)
        if idx < len(selected):
            time.sleep(0.20)

    exact = [x for x in result["primary_results"] if x.get("status") == "PASS_HASH_PARSE_AND_REDACTION"]
    fields = [
        field for filing in exact
        for tx in filing.get("transactions", [])
        for field in tx.get("fields", [])
    ]
    result["coverage"] = {
        "selected_filings": len(selected),
        "exact_hash_parse_and_redaction": len(exact),
        "fetch_parse_or_redaction_incomplete": len(selected) - len(exact),
        "transaction_line_count": sum(x.get("transaction_line_count", 0) for x in exact),
        "field_footnote_group_count": len(fields),
        "field_groups_with_owner_candidate": sum(1 for x in fields if x.get("candidate_owner_labels")),
        "field_groups_with_context_flags": sum(1 for x in fields if x.get("context_flags")),
        "unresolved_footnote_reference_count": sum(x.get("unresolved_footnote_reference_count", 0) for x in exact),
        "manual_adjudication_completed": False,
        "owner_assignment_performed": False,
    }
    result["status"] = (
        "PASS_PHASE752_REDACTED_REVIEW_PACKET"
        if len(exact) == len(selected)
        and result["coverage"]["transaction_line_count"] == 32
        and result["coverage"]["unresolved_footnote_reference_count"] == 0
        else "INCOMPLETE_PHASE752_REVIEW_PACKET"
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
    print(json.dumps({"phase": PHASE, "status": result["status"], "coverage": result.get("coverage")}, sort_keys=True), flush=True)
    if result["status"] != "PASS_PHASE752_REDACTED_REVIEW_PACKET":
        raise SystemExit("phase752_review_packet_incomplete; inspect partial artifact")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
