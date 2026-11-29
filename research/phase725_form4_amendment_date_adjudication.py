#!/usr/bin/env python3
"""Phase 725: XML-level adjudication of seven Form 4 / Form 4/A candidate pairs.

The script verifies the original and amendment XMLs, compares complete P/A row
sets, and tests whether candidate replacement transaction dates move the
previously future-dated rows to on/before the original filing date. Raw owner
identifiers/names, transaction dates, shares, prices, remarks and footnote text
are used only in memory. Only filing-level timestamps, row counts, match
counts, and boolean text-context flags are persisted.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import time
from collections import Counter, defaultdict
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any
import xml.etree.ElementTree as ET

from research import phase715_sec_form4_edgar_acceptance_header_pit_audit as p715
from research import phase718_form4_primary_filing_adjudication as p718
from research import phase722_form4_after_filing_date_adjudication as p722
from research import phase724_form4_correction_lineage_audit as p724

PHASE = 725
CORRECTION_RE = re.compile(
    r"\b(amend(?:ed|ment)?|correct(?:ed|ion)?|incorrect(?:ly)?|error|erroneous|"
    r"clerical|typographical|typo|mistake|inaccurate|inadvertent)\b", re.I
)
DATE_RE = re.compile(
    r"\b(transaction\s+date|date\s+of\s+(?:the\s+)?transaction|"
    r"execution\s+date|trade\s+date|date\s+should\s+have\s+been|date)\b", re.I
)
TRANSACTION_DATE_RE = re.compile(
    r"\b(transaction\s+date|date\s+of\s+(?:the\s+)?transaction|"
    r"execution\s+date|trade\s+date)\b", re.I
)


def now_utc() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def owner_node_count(xml: bytes) -> int:
    root = ET.fromstring(xml)
    return len(p718.direct_children(root, "reportingOwner"))


def correction_text_context(xml: bytes) -> dict[str, Any]:
    root = ET.fromstring(xml)
    footnote_map: dict[str, str] = {}
    for node in root.iter():
        if p718.local_name(node.tag) == "footnote":
            fid = str(node.attrib.get("id") or node.attrib.get("footnoteId") or "").strip()
            value = p718.clean_text(" ".join(node.itertext()))
            if fid:
                footnote_map[fid] = value
    remarks_parts = []
    for node in root.iter():
        if p718.local_name(node.tag) == "remarks":
            value = p718.clean_text(" ".join(node.itertext()))
            if value:
                remarks_parts.append(value)
    referenced_ids = set()
    table = p718.direct_child(root, "nonDerivativeTable")
    for row in p718.direct_children(table, "nonDerivativeTransaction"):
        coding = p718.direct_child(row, "transactionCoding")
        amounts = p718.direct_child(row, "transactionAmounts")
        code = p718.child_text(coding, "transactionCode").upper()
        acquired = p718.child_text(amounts, "transactionAcquiredDisposedCode").upper()
        if code != "P" or acquired != "A":
            continue
        for node in row.iter():
            if p718.local_name(node.tag) == "footnoteid":
                fid = str(node.attrib.get("id") or "").strip()
                if fid:
                    referenced_ids.add(fid)
    referenced_texts = [footnote_map[x] for x in referenced_ids if x in footnote_map]
    remarks_text = " ".join(remarks_parts)
    footnote_text = " ".join(referenced_texts)
    combined = " ".join(x for x in [remarks_text, footnote_text] if x)
    return {
        "remarks_present": bool(remarks_text),
        "total_footnotes": len(footnote_map),
        "referenced_footnote_count": len(referenced_ids),
        "referenced_footnote_text_count": len(referenced_texts),
        "unresolved_referenced_footnote_count": len(referenced_ids) - len(referenced_texts),
        "correction_language_present": bool(CORRECTION_RE.search(combined)),
        "date_language_present": bool(DATE_RE.search(combined)),
        "transaction_date_language_present": bool(TRANSACTION_DATE_RE.search(combined)),
        "date_correction_language_present": bool(CORRECTION_RE.search(combined) and TRANSACTION_DATE_RE.search(combined)),
        "correction_language_in_remarks": bool(CORRECTION_RE.search(remarks_text)),
        "date_correction_language_in_remarks": bool(CORRECTION_RE.search(remarks_text) and TRANSACTION_DATE_RE.search(remarks_text)),
        "correction_language_in_referenced_footnotes": bool(CORRECTION_RE.search(footnote_text)),
        "date_correction_language_in_referenced_footnotes": bool(CORRECTION_RE.search(footnote_text) and TRANSACTION_DATE_RE.search(footnote_text)),
        "raw_remarks_or_footnotes_persisted": False,
        "footnote_ids_persisted": False,
    }


def compare_complete_row_sets(original_rows: list[dict[str, str]],
                              candidate_rows: list[dict[str, str]],
                              original_filing_date: str) -> dict[str, Any]:
    cutoff = p724.parse_date(original_filing_date)
    if cutoff is None:
        raise ValueError("original_filing_date_invalid")
    original_by_key: dict[str, list[dict[str, str]]] = defaultdict(list)
    candidate_by_key: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in original_rows:
        original_by_key[row["date_agnostic_fingerprint"]].append(row)
    for row in candidate_rows:
        candidate_by_key[row["date_agnostic_fingerprint"]].append(row)
    original_keys = Counter({key: len(rows) for key, rows in original_by_key.items()})
    candidate_keys = Counter({key: len(rows) for key, rows in candidate_by_key.items()})
    full_nondate_set_equal = original_keys == candidate_keys
    date_agnostic_matches = sum((original_keys & candidate_keys).values())
    strict_matches = p724.multiset_overlap(
        [x["strict_fingerprint"] for x in original_rows],
        [x["strict_fingerprint"] for x in candidate_rows],
    )
    original_future = [
        row for row in original_rows
        if p724.parse_date(row["transaction_date"]) and p724.parse_date(row["transaction_date"]) > cutoff
    ]
    matched_future_unambiguous = 0
    matched_future_ambiguous = 0
    unmatched_future = 0
    corrected_on_or_before = 0
    still_after = 0
    unknown_candidate_date = 0
    changed_date_matches = 0
    ambiguous_groups = 0
    for key, original_group in original_by_key.items():
        candidate_group = candidate_by_key.get(key, [])
        future_group = [
            row for row in original_group
            if p724.parse_date(row["transaction_date"]) and p724.parse_date(row["transaction_date"]) > cutoff
        ]
        if not future_group:
            continue
        if not candidate_group:
            unmatched_future += len(future_group)
            continue
        if len(original_group) == 1 and len(candidate_group) == 1:
            original_row = original_group[0]
            if original_row not in future_group:
                continue
            candidate_row = candidate_group[0]
            matched_future_unambiguous += 1
            original_date = p724.parse_date(original_row["transaction_date"])
            candidate_date = p724.parse_date(candidate_row["transaction_date"])
            if original_date != candidate_date:
                changed_date_matches += 1
            if candidate_date is None:
                unknown_candidate_date += 1
            elif candidate_date <= cutoff:
                corrected_on_or_before += 1
            else:
                still_after += 1
        else:
            ambiguous_groups += 1
            possible = min(len(future_group), len(candidate_group))
            matched_future_ambiguous += possible
            unmatched_future += len(future_group) - possible
    all_future_rows_unambiguously_matched = (
        matched_future_unambiguous == len(original_future)
        and matched_future_ambiguous == 0
        and unmatched_future == 0
    )
    full_set_date_only_changed = (
        full_nondate_set_equal
        and len(original_rows) == len(candidate_rows)
        and strict_matches < len(original_rows)
    )
    if not date_agnostic_matches:
        classification = "NO_ECONOMIC_ROW_MATCH"
    elif full_set_date_only_changed and all_future_rows_unambiguously_matched and corrected_on_or_before == len(original_future):
        classification = "FULL_DATE_ONLY_ROW_SET_MATCH_RESOLVES_ALL_FUTURE_DATE_ANOMALIES"
    elif full_set_date_only_changed and still_after > 0:
        classification = "FULL_DATE_ONLY_ROW_SET_MATCH_BUT_FUTURE_DATES_REMAIN"
    elif all_future_rows_unambiguously_matched and corrected_on_or_before == len(original_future) and changed_date_matches > 0:
        classification = "PARTIAL_DATE_CORRECTION_MATCH_RESOLVES_ALL_MATCHED_FUTURE_ROWS"
    elif matched_future_ambiguous > 0:
        classification = "ROW_OVERLAP_WITH_AMBIGUOUS_DUPLICATE_PAIRING"
    elif date_agnostic_matches > 0:
        classification = "PARTIAL_OR_UNRESOLVED_ROW_OVERLAP"
    else:
        classification = "UNRESOLVED"
    return {
        "original_pa_row_count": len(original_rows),
        "candidate_pa_row_count": len(candidate_rows),
        "original_future_pa_row_count": len(original_future),
        "candidate_future_pa_row_count": sum(
            1 for row in candidate_rows
            if p724.parse_date(row["transaction_date"]) and p724.parse_date(row["transaction_date"]) > cutoff
        ),
        "strict_full_row_matches": strict_matches,
        "date_agnostic_full_row_matches": date_agnostic_matches,
        "full_nondate_row_set_equal": full_nondate_set_equal,
        "full_set_differs_only_in_transaction_dates": full_set_date_only_changed,
        "matched_future_rows_unambiguous": matched_future_unambiguous,
        "matched_future_rows_ambiguous": matched_future_ambiguous,
        "unmatched_future_rows": unmatched_future,
        "matched_future_rows_candidate_date_on_or_before_original_filing": corrected_on_or_before,
        "matched_future_rows_candidate_date_after_original_filing": still_after,
        "matched_future_rows_candidate_date_unknown": unknown_candidate_date,
        "matched_future_rows_with_changed_date": changed_date_matches,
        "ambiguous_duplicate_fingerprint_groups": ambiguous_groups,
        "all_future_rows_unambiguously_matched": all_future_rows_unambiguously_matched,
        "classification": classification,
    }


def validate_result(result: dict[str, Any]) -> None:
    if result.get("phase") != PHASE or result.get("status") != "PASS_XML_PAIR_ADJUDICATION_COMPLETE":
        raise ValueError("phase725_result_status_invalid")
    if len(result.get("pairs", [])) != 7:
        raise ValueError("phase725_pair_count_invalid")
    controls = result.get("controls", {})
    for key in (
        "owner_ciks_persisted", "owner_names_persisted", "transaction_dates_persisted",
        "shares_or_prices_persisted", "raw_xml_persisted", "raw_remarks_persisted",
        "raw_footnote_text_persisted", "footnote_ids_persisted", "returns_tested",
        "alpha_tested", "oos_tested", "bootstrap_loo_tested", "holdout_used",
        "signal_promoted", "production_changed",
    ):
        if controls.get(key):
            raise ValueError("phase725_guardrail_violation")
    if controls.get("f80_baseline_frozen") is not True or controls.get("data_spend_usd") != 0:
        raise ValueError("phase725_baseline_or_spend_guardrail")
    serialized = json.dumps(result, sort_keys=True).lower()
    for forbidden in (
        '"owner_cik":', '"rptownercik":', '"reporting_owner_name":',
        '"transaction_date":', '"shares":', '"price":', '"footnote_id":',
        '"footnote_text":', '"raw_xml":', '"raw_remarks":',
    ):
        if forbidden in serialized:
            raise ValueError("phase725_raw_or_identity_field_persisted")


def run_live(pair_manifest_path: str, target_manifest_path: str, user_agent: str) -> dict[str, Any]:
    pair_manifest = json.loads(Path(pair_manifest_path).read_text(encoding="utf-8"))
    if pair_manifest.get("phase") != 724 or pair_manifest.get("status") != "PASS_HISTORY_SEARCH_COMPLETE":
        raise ValueError("phase724_manifest_not_validated")
    target_manifest = p722.load_manifest(target_manifest_path)
    targets = {x["accession"]: x for x in target_manifest["targets"]}
    pairs = []
    for i, candidate in enumerate(pair_manifest["relevant_candidates"]):
        target_accession = candidate["target_accession"]
        target = targets.get(target_accession)
        if target is None:
            raise ValueError("phase722_target_missing_for_candidate")
        if i:
            time.sleep(0.25)
        original_submission, _ = p718.fetch_complete_submission(
            target_accession, user_agent, target["issuer_cik"]
        )
        candidate_submission, _ = p718.fetch_complete_submission(
            candidate["candidate_accession"], user_agent, target["issuer_cik"]
        )
        original_header = p715.parse_acceptance_header(
            original_submission.decode("latin-1", "replace"), target_accession, target["filing_date"]
        )
        candidate_header = p724.parse_candidate_header(
            candidate_submission.decode("latin-1", "replace"),
            candidate["candidate_accession"], candidate["filing_date"],
        )
        original_xml = p718.p496_extract_ownership_xml(original_submission)
        candidate_xml = p718.p496_extract_ownership_xml(candidate_submission)
        if original_xml is None or candidate_xml is None:
            raise ValueError("pair_ownership_xml_missing")
        original_hash = hashlib.sha256(original_xml).hexdigest()
        candidate_hash = hashlib.sha256(candidate_xml).hexdigest()
        if original_hash != target["expected_xml_sha256"]:
            raise ValueError("original_xml_hash_mismatch_phase722")
        if original_header.get("header_status") != "PASS" or original_header.get("header_form_type") != "4":
            raise ValueError("original_form4_header_invalid")
        if candidate_header.get("header_status") != "PASS" or candidate_header.get("header_form_type") != "4/A":
            raise ValueError("candidate_form4a_header_invalid")
        original_root = ET.fromstring(original_xml)
        candidate_root = ET.fromstring(candidate_xml)
        original_issuer = p718.direct_child(original_root, "issuer")
        candidate_issuer = p718.direct_child(candidate_root, "issuer")
        original_issuer_cik = p718.normalize_cik(p718.child_text(original_issuer, "issuerCik"))
        candidate_issuer_cik = p718.normalize_cik(p718.child_text(candidate_issuer, "issuerCik"))
        if original_issuer_cik != target["issuer_cik"] or candidate_issuer_cik != target["issuer_cik"]:
            raise ValueError("pair_issuer_cik_mismatch")
        original_owners = p724.owner_ciks_from_xml(original_xml)
        candidate_owners = p724.owner_ciks_from_xml(candidate_xml)
        owner_exact = set(original_owners) == set(candidate_owners)
        if not owner_exact:
            raise ValueError("pair_reporting_owner_set_mismatch")
        original_owner_nodes = owner_node_count(original_xml)
        candidate_owner_nodes = owner_node_count(candidate_xml)
        original_period = p718.normalize_date(p718.child_text(original_root, "periodOfReport"))
        candidate_period = p718.normalize_date(p718.child_text(candidate_root, "periodOfReport"))
        period_match = bool(original_period and candidate_period and original_period == candidate_period)
        if not period_match or original_period != candidate["period_of_report"]:
            raise ValueError("pair_period_of_report_mismatch")
        original_rows = p724.pa_rows_from_xml(original_xml)
        candidate_rows = p724.pa_rows_from_xml(candidate_xml)
        if len(original_rows) != target["expected_pa_rows"]:
            raise ValueError("original_pa_row_count_mismatch")
        if sum(
            1 for row in original_rows
            if p722.date_relation(row["transaction_date"], target["filing_date"]) == "AFTER"
        ) != target["expected_after_filing_rows"]:
            raise ValueError("original_future_pa_row_count_mismatch")
        row_metrics = compare_complete_row_sets(original_rows, candidate_rows, target["filing_date"])
        text_flags = correction_text_context(candidate_xml)
        pairs.append({
            "target_accession": target_accession,
            "candidate_accession": candidate["candidate_accession"],
            "original_filing_date": target["filing_date"],
            "original_acceptance_datetime_et": original_header.get("acceptance_datetime_et"),
            "candidate_filing_date": candidate["filing_date"],
            "candidate_acceptance_datetime_et": candidate_header.get("acceptance_datetime_et"),
            "original_xml_sha256": original_hash,
            "candidate_xml_sha256": candidate_hash,
            "issuer_match": True,
            "original_owner_node_count": original_owner_nodes,
            "candidate_owner_node_count": candidate_owner_nodes,
            "unique_owner_set_exact_match": owner_exact,
            "period_of_report": original_period,
            "period_match": period_match,
            "original_header_valid": True,
            "candidate_header_valid": True,
            **row_metrics,
            "candidate_text_context": text_flags,
            "candidate_lineage_authoritative": False,
            "transaction_dates_or_row_values_persisted": False,
        })
        print(
            f"PHASE725_PAIR {target_accession} -> {candidate['candidate_accession']} "
            f"rows={row_metrics['original_pa_row_count']}/{row_metrics['candidate_pa_row_count']} "
            f"future_matched={row_metrics['matched_future_rows_unambiguous']} "
            f"resolved={row_metrics['matched_future_rows_candidate_date_on_or_before_original_filing']} "
            f"still_after={row_metrics['matched_future_rows_candidate_date_after_original_filing']} "
            f"class={row_metrics['classification']}",
            flush=True,
        )
    result = {
        "phase": PHASE,
        "title": "SEC Form 4/A XML-level date correction adjudication",
        "generated_utc": now_utc(),
        "status": "PASS_XML_PAIR_ADJUDICATION_COMPLETE",
        "source": {
            "phase724_live_run_id": 46325369769,
            "phase724_artifact_id": 15335806953,
            "correction_text_context_parser_version": "1.1.0",
            "candidate_acceptance_timestamp_semantics": "EDGAR_ACCEPTANCE_DATETIME_ET",
            "phase724_candidate_pairs": 7,
            "phase722_target_manifest": "phase722_form4_after_filing_date_target_manifest_2026-11-29.json",
            "original_and_candidate_xml_documents": 14,
            "all_original_xml_hashes_revalidated": True,
            "all_candidate_headers_validated_as_form4a": True,
        },
        "summary": {
            "candidate_pairs": len(pairs),
            "pairs_with_full_nondate_row_set_equality": sum(x["full_nondate_row_set_equal"] for x in pairs),
            "pairs_with_full_set_date_only_changes": sum(x["full_set_differs_only_in_transaction_dates"] for x in pairs),
            "pairs_with_no_economic_row_match": sum(x["classification"] == "NO_ECONOMIC_ROW_MATCH" for x in pairs),
            "total_original_future_rows": sum(x["original_future_pa_row_count"] for x in pairs),
            "total_unambiguous_future_rows_matched": sum(x["matched_future_rows_unambiguous"] for x in pairs),
            "total_ambiguous_future_rows_matched": sum(x["matched_future_rows_ambiguous"] for x in pairs),
            "total_unmatched_future_rows": sum(x["unmatched_future_rows"] for x in pairs),
            "total_future_rows_candidate_date_on_or_before_original_filing": sum(x["matched_future_rows_candidate_date_on_or_before_original_filing"] for x in pairs),
            "total_future_rows_candidate_date_after_original_filing": sum(x["matched_future_rows_candidate_date_after_original_filing"] for x in pairs),
            "total_future_rows_candidate_date_unknown": sum(x["matched_future_rows_candidate_date_unknown"] for x in pairs),
            "pairs_with_explicit_date_correction_language": sum(x["candidate_text_context"]["date_correction_language_present"] for x in pairs),
            "pairs_with_any_correction_language": sum(x["candidate_text_context"]["correction_language_present"] for x in pairs),
        },
        "pairs": pairs,
        "controls": {
            "owner_ciks_persisted": False,
            "owner_names_persisted": False,
            "transaction_dates_persisted": False,
            "shares_or_prices_persisted": False,
            "raw_xml_persisted": False,
            "raw_remarks_persisted": False,
            "raw_footnote_text_persisted": False,
            "footnote_ids_persisted": False,
            "candidate_lineage_declared_authoritative": False,
            "row_overlap_treated_as_proof": False,
            "legal_violation_or_compliance_inferred": False,
            "returns_tested": False,
            "alpha_tested": False,
            "oos_tested": False,
            "bootstrap_loo_tested": False,
            "holdout_used": False,
            "signal_promoted": False,
            "production_changed": False,
            "f80_baseline_frozen": True,
            "data_spend_usd": 0,
        },
    }
    validate_result(result)
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--pair-manifest", required=True)
    parser.add_argument("--target-manifest", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    if not args.live:
        raise SystemExit("Phase 725 requires explicit --live")
    from research.phase614_sec_13f_first_seen_capture import configure_sec_user_agent
    user_agent = configure_sec_user_agent()
    result = run_live(args.pair_manifest, args.target_manifest, user_agent)
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    Path(args.output).write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"phase": PHASE, "status": result["status"], "summary": result["summary"]}, sort_keys=True))
    if result["status"] != "PASS_XML_PAIR_ADJUDICATION_COMPLETE":
        raise SystemExit(2)


if __name__ == "__main__":
    main()
