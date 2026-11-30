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
    "transaction actor", "purchased", "acquired", "sold", "disposed", "purchased by", "acquired by", "sold by", "disposed by",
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
    """Match only a full contiguous owner name (forward/reversed) or exact CIK.

    The broader order-invariant token-set matcher is intentionally excluded:
    it can match a shared surname plus an unrelated token elsewhere in a
    sentence and is not strong enough for transaction-actor candidate review.
    """
    labels = []
    for idx, owner in enumerate(owners, start=1):
        tokens = p751.name_tokens(owner["name_norm"])
        variants = []
        if owner.get("name_norm"):
            variants.append(owner["name_norm"])
        if len(tokens) > 1:
            variants.append(" ".join(reversed(tokens)))
        name_match = any(
            p751.exact_sequence_match(text, variant)
            for variant in variants if variant
        )
        cik_match = p751.cik_match(text, owner["cik"])
        if name_match or cik_match:
            labels.append("OWNER_" + str(idx))
    return labels

def transaction_actor_owner_labels(text: str, owners: list[dict]) -> list[str]:
    """Return only full owner names immediately occupying a 'by <owner>' actor slot.

    This is a conservative candidate rule, not a legal/beneficial-ownership
    assignment. Generic owner mentions elsewhere in the same sentence do not
    qualify. Negated transaction sentences are quarantined.
    """
    verbs = r"(?:purchased|acquired|sold|disposed|executed|transferred)"
    if re.search(r"\\b(?:not|never|no)\\b.{0,60}\\b" + verbs + r"\\b", text, re.I):
        return []
    labels = []
    for idx, owner in enumerate(owners, start=1):
        tokens = p751.name_tokens(owner["name_norm"])
        variants = []
        if owner.get("name_norm"):
            variants.append(owner["name_norm"])
        if len(tokens) > 1:
            variants.append(" ".join(reversed(tokens)))
        matched = False
        for variant in variants:
            name_pattern = r"[\\s,]+".join(re.escape(part) for part in p751.name_tokens(variant))
            if not name_pattern:
                continue
            patterns = (
                r"\\b" + verbs + r"\\b.{0,80}\\bby\\s+" + name_pattern + r"\\b",
                r"\\bby\\s+" + name_pattern + r"\\b.{0,80}\\b" + verbs + r"\\b",
            )
            if any(re.search(pattern, text, re.I | re.S) for pattern in patterns):
                matched = True
                break
        if not matched and p751.cik_match(text, owner["cik"]):
            # A CIK is an exact identity token; retain it as a candidate only
            # when it appears in the actor clause rather than elsewhere.
            if re.search(r"\\b" + verbs + r"\\b.{0,80}\\bby\\b.{0,40}" + re.escape(p750.normalize_cik(owner["cik"])) + r"\\b", text, re.I | re.S):
                matched = True
        if matched:
            labels.append("OWNER_" + str(idx))
    return labels


def semantic_evidence_for_text(text: str, owners: list[dict]) -> list[dict]:
    """Emit an allowlisted semantic feature record; never emit source text.

    This deliberately avoids free-text de-identification. The source sentence,
    issuer/entity names, dates, quantities and all unrecognized tokens are
    discarded before the artifact is constructed.
    """
    evidence = []
    sentences = re.split(r"(?<=[.!?])\s+|\n+", text or "")
    for sentence_index, sentence in enumerate(sentences, start=1):
        if not sentence.strip():
            continue
        labels = owner_labels_in_text(sentence, owners)
        actor_labels = transaction_actor_owner_labels(sentence, owners)
        role_hits = []
        for phrase in ROLE_PHRASES:
            pattern = r"\b" + r"\s+".join(re.escape(part) for part in phrase.split()) + r"\b"
            if re.search(pattern, sentence, flags=re.IGNORECASE):
                role_hits.append(phrase)
        context_flags = sorted(set(p751.classify_context(sentence)))
        if labels or role_hits or context_flags:
            evidence.append({
                "sentence_index": sentence_index,
                "candidate_owner_labels": labels,
                "transaction_actor_owner_candidates": actor_labels,
                "role_phrases": sorted(role_hits),
                "context_flags": context_flags,
            })
    return evidence


def semantic_evidence_is_allowlisted(evidence: list[dict]) -> bool:
    allowed_keys = {"sentence_index", "candidate_owner_labels", "transaction_actor_owner_candidates", "role_phrases", "context_flags"}
    allowed_roles = set(ROLE_PHRASES)
    allowed_flags = {
        "TRANSACTION_ACTOR", "DIRECT_HOLDER", "BENEFICIAL_OR_INDIRECT",
        "PLAN_CONTEXT", "PRICE_QUANTITY_CONTEXT",
    }
    for item in evidence:
        if set(item) != allowed_keys:
            return False
        if not isinstance(item["sentence_index"], int) or item["sentence_index"] < 1:
            return False
        if any(not re.fullmatch(r"OWNER_\d+", label) for label in item["candidate_owner_labels"]):
            return False
        if any(phrase not in allowed_roles for phrase in item["role_phrases"]):
            return False
        if any(flag not in allowed_flags for flag in item["context_flags"]):
            return False
    return True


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
            evidence = [
                item
                for source_text in texts
                for item in semantic_evidence_for_text(source_text, owners)
            ]
            if not semantic_evidence_is_allowlisted(evidence):
                redaction_pass = False
            labels = sorted({
                label for item in evidence for label in item["candidate_owner_labels"]
            })
            contexts = sorted({
                flag for item in evidence for flag in item["context_flags"]
            })
            fields.append({
                "field_path": field_path,
                "footnote_count": len(texts),
                "candidate_owner_labels": labels,
                "context_flags": contexts,
                "semantic_evidence": evidence,
                "manual_adjudication": "PENDING",
            })
        transactions.append({
            "transaction_line_index": line_index,
            "field_count_with_footnotes": len(fields),
            "unresolved_footnote_reference_count": unresolved,
            "fields": fields,
        })
    item = {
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
            "owner_labels": "within-filing ordinal candidates only; no owner identity mapping persisted",
            "output_policy": "allowlisted sentence-level semantic cues only; no source text, accession, filing date, source hash, owner/entity name or CIK persisted",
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
        "selected_cases": [
            {
                "case_id": "CASE_" + str(idx).zfill(3),
                "sample_stratum": x["sample_stratum"],
                "reporting_owner_count": x["phase750_reporting_owner_count"],
            }
            for idx, x in enumerate(selected, start=1)
        ],
        "primary_results": [],
        "guardrails": {
            "raw_xml_persisted": False,
            "raw_footnote_text_persisted": False,
            "redacted_excerpts_in_ephemeral_artifact": False,
            "structured_semantic_evidence_only": True,
            "accessions_or_filing_dates_persisted": False,
            "source_hashes_persisted": False,
            "issuer_or_other_entity_names_persisted": False,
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
            "case_id": "CASE_" + str(idx).zfill(3),
            "sample_stratum": row["sample_stratum"],
            "expected_reporting_owner_count": row["phase750_reporting_owner_count"],
            "attempts": meta.get("attempts"),
            "source_hash_match": bool(
                raw is not None
                and meta.get("response_sha256") == row["expected_primary_submission_sha256"]
            ),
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
