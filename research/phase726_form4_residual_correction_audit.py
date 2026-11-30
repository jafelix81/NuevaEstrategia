#!/usr/bin/env python3
"""Phase 726: residual Form 4/A correction audit across all issuer-level amendments.

Rechecks the nine remaining future-dated P/A rows from Phase 722, including the
unmatched row in the 2020 pair. It reuses the Phase 724 issuer-level Form 4/A
candidate census, retries one prior retrieval failure, and compares each target
P/A row against every non-derivative transaction in candidate amendments. The
comparison is layered: full non-date fingerprint, then a deliberately relaxed
security/shares/price fingerprint to detect possible code, acquired/disposed or
ownership corrections. Text evidence is tied to remarks or footnotes referenced
by matched candidate rows. Raw owner identifiers/names, transaction dates,
shares, prices, remarks, footnote IDs/text and XML are never persisted.

A row overlap is a lead, not proof of amendment lineage or executed trading.
Corrected facts become knowable only at the candidate Form 4/A EDGAR acceptance
clock; no correction is backdated to the original filing or transaction date.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import time
import unicodedata
import xml.etree.ElementTree as ET
from collections import defaultdict
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path
from typing import Any

from research import phase715_sec_form4_edgar_acceptance_header_pit_audit as p715
from research import phase718_form4_primary_filing_adjudication as p718
from research import phase724_form4_correction_lineage_audit as p724
from research import phase616_sec_13dg_global_index_discovery as p616

PHASE = 726
CORRECTION_RE = re.compile(
    r"\b(amend(?:ed|ment)?|correct(?:ed|ion)?|incorrect(?:ly)?|error|erroneous|"
    r"clerical|typographical|typo|mistake|inaccurate|inadvertent)\b", re.I
)
DATE_RE = re.compile(
    r"\b(transaction\s+date|date\s+of\s+(?:the\s+)?transaction|"
    r"execution\s+date|trade\s+date|date)\b", re.I
)
TRANSACTION_DATE_RE = re.compile(
    r"\b(transaction\s+date|date\s+of\s+(?:the\s+)?transaction|"
    r"execution\s+date|trade\s+date)\b", re.I
)
STRICT_FIELDS = ("transaction_code", "acquired_disposed", "security_title", "shares_2dp", "price_2dp", "ownership")
RELAXED_FIELDS = ("security_title", "shares_2dp", "price_2dp")


def configure_user_agent() -> str:
    """Use the shared SEC resolver: valid secret first, established project contact fallback."""
    return p616.configure_user_agent()


def now_utc() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def normalized_text(value: Any) -> str:
    token = unicodedata.normalize("NFKC", str(value or "")).casefold()
    return re.sub(r"\s+", " ", token).strip()


def amount_2dp(value: Any) -> str:
    token = str(value or "").strip().replace(",", "").replace("$", "")
    if not token:
        return ""
    negative = token.startswith("(") and token.endswith(")")
    if negative:
        token = token[1:-1]
    try:
        number = Decimal(token)
    except InvalidOperation:
        return normalized_text(token)
    if negative:
        number = -number
    return format(number.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP), "f")


def fingerprint(row: dict[str, Any], fields: tuple[str, ...]) -> str:
    payload = {key: row.get(key, "") for key in fields}
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def transaction_rows_from_xml(xml: bytes) -> list[dict[str, Any]]:
    root = ET.fromstring(xml)
    table = p718.direct_child(root, "nonDerivativeTable")
    out: list[dict[str, Any]] = []
    for index, node in enumerate(p718.direct_children(table, "nonDerivativeTransaction")):
        coding = p718.direct_child(node, "transactionCoding")
        amounts = p718.direct_child(node, "transactionAmounts")
        nature = p718.direct_child(node, "ownershipNature")
        row: dict[str, Any] = {
            "_index": index,
            "transaction_date": p718.normalize_date(p718.child_text(node, "transactionDate")),
            "transaction_code": p718.child_text(coding, "transactionCode").upper(),
            "acquired_disposed": p718.child_text(amounts, "transactionAcquiredDisposedCode").upper(),
            "security_title": normalized_text(p718.child_text(node, "securityTitle")),
            "shares_2dp": amount_2dp(p718.child_text(amounts, "transactionShares")),
            "price_2dp": amount_2dp(p718.child_text(amounts, "transactionPricePerShare")),
            "ownership": p718.child_text(nature, "directOrIndirectOwnership").upper(),
            "footnote_ids": sorted({
                str(child.attrib.get("id") or "").strip()
                for child in node.iter()
                if p718.local_name(child.tag) == "footnoteid" and str(child.attrib.get("id") or "").strip()
            }),
        }
        row["strict_no_date"] = fingerprint(row, STRICT_FIELDS)
        row["strict_with_date"] = fingerprint(row, ("transaction_date",) + STRICT_FIELDS)
        row["relaxed_no_date"] = fingerprint(row, RELAXED_FIELDS)
        out.append(row)
    return out


def future_pa_rows(xml: bytes, filing_date: str) -> list[dict[str, Any]]:
    cutoff = p724.parse_date(filing_date)
    if cutoff is None:
        raise ValueError("target_filing_date_invalid")
    rows = transaction_rows_from_xml(xml)
    return [
        row for row in rows
        if row["transaction_code"] == "P"
        and row["acquired_disposed"] == "A"
        and p724.parse_date(row["transaction_date"]) is not None
        and p724.parse_date(row["transaction_date"]) > cutoff
    ]


def match_by_fingerprint(original_rows: list[dict[str, Any]], candidate_rows: list[dict[str, Any]],
                         key: str) -> dict[str, Any]:
    left: dict[str, list[dict[str, Any]]] = defaultdict(list)
    right: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in original_rows:
        left[row[key]].append(row)
    for row in candidate_rows:
        right[row[key]].append(row)
    matched = ambiguous_groups = unmatched = 0
    unique_pairs: list[tuple[dict[str, Any], dict[str, Any]]] = []
    matched_candidate_rows: dict[int, dict[str, Any]] = {}
    for token, originals in left.items():
        candidates = right.get(token, [])
        count = min(len(originals), len(candidates))
        matched += count
        unmatched += len(originals) - count
        if count and len(originals) == 1 and len(candidates) == 1:
            unique_pairs.append((originals[0], candidates[0]))
            matched_candidate_rows[candidates[0]["_index"]] = candidates[0]
        elif count:
            ambiguous_groups += 1
            for row in candidates[:count]:
                matched_candidate_rows[row["_index"]] = row
    return {
        "matched": matched,
        "ambiguous_groups": ambiguous_groups,
        "unmatched_original": unmatched,
        "unique_pairs": unique_pairs,
        "matched_candidate_rows": list(matched_candidate_rows.values()),
    }


def correction_context(xml: bytes, matched_rows: list[dict[str, Any]]) -> dict[str, Any]:
    root = ET.fromstring(xml)
    footnotes: dict[str, str] = {}
    for node in root.iter():
        if p718.local_name(node.tag) == "footnote":
            fid = str(node.attrib.get("id") or node.attrib.get("footnoteId") or "").strip()
            value = p718.clean_text(" ".join(node.itertext()))
            if fid:
                footnotes[fid] = value
    remarks = " ".join(
        p718.clean_text(" ".join(node.itertext()))
        for node in root.iter() if p718.local_name(node.tag) == "remarks"
    ).strip()
    referenced = {fid for row in matched_rows for fid in row.get("footnote_ids", []) if fid}
    matched_texts = [footnotes[fid] for fid in referenced if fid in footnotes]
    all_footnote_text = " ".join(footnotes.values())
    matched_text = " ".join(matched_texts)

    def flags(value: str) -> tuple[bool, bool, bool]:
        return (
            bool(CORRECTION_RE.search(value)),
            bool(DATE_RE.search(value)),
            bool(CORRECTION_RE.search(value) and TRANSACTION_DATE_RE.search(value)),
        )

    remarks_flags = flags(remarks)
    matched_flags = flags(matched_text)
    all_flags = flags(all_footnote_text)
    return {
        "remarks_present": bool(remarks),
        "remarks_correction_language": remarks_flags[0],
        "remarks_date_language": remarks_flags[1],
        "remarks_transaction_date_correction_language": remarks_flags[2],
        "matched_row_footnote_reference_count": len(referenced),
        "matched_row_footnote_text_count": len(matched_texts),
        "matched_row_footnote_correction_language": matched_flags[0],
        "matched_row_footnote_date_language": matched_flags[1],
        "matched_row_footnote_transaction_date_correction_language": matched_flags[2],
        "any_footnote_correction_language_unlinked": all_flags[0] and not matched_flags[0],
        "any_footnote_date_correction_language_unlinked": all_flags[2] and not matched_flags[2],
        "unresolved_matched_row_footnote_count": len(referenced) - len(matched_texts),
        "raw_remarks_or_footnotes_persisted": False,
        "footnote_ids_persisted": False,
    }


def compare_future_rows(original_future: list[dict[str, Any]], candidate_rows: list[dict[str, Any]],
                        original_filing_date: str) -> dict[str, Any]:
    cutoff = p724.parse_date(original_filing_date)
    if cutoff is None:
        raise ValueError("original_filing_date_invalid")
    strict = match_by_fingerprint(original_future, candidate_rows, "strict_no_date")
    strict_with_date = match_by_fingerprint(original_future, candidate_rows, "strict_with_date")
    relaxed = match_by_fingerprint(original_future, candidate_rows, "relaxed_no_date")
    unique_pairs = relaxed["unique_pairs"]
    on_or_before = after = unknown = code_changed = acqdisp_changed = ownership_changed = 0
    for original, candidate in unique_pairs:
        candidate_date = p724.parse_date(candidate["transaction_date"])
        if candidate_date is None:
            unknown += 1
        elif candidate_date <= cutoff:
            on_or_before += 1
        else:
            after += 1
        code_changed += original["transaction_code"] != candidate["transaction_code"]
        acqdisp_changed += original["acquired_disposed"] != candidate["acquired_disposed"]
        ownership_changed += original["ownership"] != candidate["ownership"]
    return {
        "target_future_pa_rows": len(original_future),
        "candidate_nonderivative_rows": len(candidate_rows),
        "strict_nondate_matches": strict["matched"],
        "strict_nondate_ambiguous_groups": strict["ambiguous_groups"],
        "strict_with_date_matches": strict_with_date["matched"],
        "relaxed_economic_matches": relaxed["matched"],
        "relaxed_ambiguous_groups": relaxed["ambiguous_groups"],
        "relaxed_unique_matches": len(unique_pairs),
        "relaxed_unmatched_target_rows": relaxed["unmatched_original"],
        "relaxed_matches_candidate_date_on_or_before_original_filing": on_or_before,
        "relaxed_matches_candidate_date_after_original_filing": after,
        "relaxed_matches_candidate_date_unknown": unknown,
        "relaxed_matches_with_transaction_code_change": code_changed,
        "relaxed_matches_with_acquired_disposed_change": acqdisp_changed,
        "relaxed_matches_with_ownership_change": ownership_changed,
        "matched_candidate_rows_for_text_context": relaxed["matched_candidate_rows"],
    }


def classify_candidate(metrics: dict[str, Any], owner_overlap: int, owner_exact: bool,
                       period_match: bool, text_flags: dict[str, Any]) -> str:
    if (
        metrics["strict_nondate_matches"] == metrics["target_future_pa_rows"]
        and metrics["relaxed_unique_matches"] == metrics["target_future_pa_rows"]
        and metrics["relaxed_matches_candidate_date_on_or_before_original_filing"] == metrics["target_future_pa_rows"]
        and metrics["relaxed_matches_with_transaction_code_change"] == 0
        and metrics["relaxed_matches_with_acquired_disposed_change"] == 0
        and metrics["relaxed_matches_with_ownership_change"] == 0
        and owner_exact and period_match
    ):
        return "SAME_OWNER_PERIOD_ROW_MATCH_CORRECTION_CANDIDATE"
    if metrics["relaxed_unique_matches"] and (
        metrics["relaxed_matches_with_transaction_code_change"]
        or metrics["relaxed_matches_with_acquired_disposed_change"]
        or metrics["relaxed_matches_with_ownership_change"]
    ):
        return "POTENTIAL_CROSS_CODE_OR_OWNERSHIP_CORRECTION_REQUIRES_REVIEW"
    if metrics["relaxed_ambiguous_groups"]:
        return "AMBIGUOUS_ECONOMIC_OVERLAP"
    if metrics["relaxed_unique_matches"]:
        return "UNIQUE_ECONOMIC_OVERLAP_WITHOUT_FULL_CORRECTION_LINK"
    if owner_overlap and (
        text_flags.get("remarks_transaction_date_correction_language")
        or text_flags.get("matched_row_footnote_transaction_date_correction_language")
    ):
        return "ROW_UNMATCHED_BUT_OWNER_LINKED_DATE_CORRECTION_TEXT"
    if text_flags.get("any_footnote_date_correction_language_unlinked"):
        return "UNLINKED_DATE_CORRECTION_TEXT_ONLY"
    return "NO_ROW_LEVEL_CORRECTION_EVIDENCE"


def candidate_archive_cik(candidate: dict[str, Any], target: dict[str, Any]) -> str:
    value = str(candidate.get("candidate_issuer_cik") or target["issuer_cik"]).strip()
    if not value.isdigit() or len(value) > 10:
        raise ValueError("phase726_candidate_archive_cik_invalid")
    return value.zfill(10)


def documented_cross_issuer(candidate: dict[str, Any], target: dict[str, Any], actual_issuer_cik: str) -> bool:
    documented = p718.normalize_cik(candidate.get("candidate_issuer_cik"))
    actual = p718.normalize_cik(actual_issuer_cik)
    expected = p718.normalize_cik(target.get("issuer_cik"))
    return bool(documented and actual and documented == actual and actual != expected)


def validate_manifest(manifest: dict[str, Any]) -> None:
    if manifest.get("phase") != PHASE or len(manifest.get("targets", [])) != 9:
        raise ValueError("phase726_manifest_target_count_invalid")
    if len(manifest.get("candidates", [])) != 38:
        raise ValueError("phase726_manifest_candidate_count_invalid")
    target_ids = {x.get("accession") for x in manifest["targets"]}
    if len(target_ids) != 9 or any(x.get("target_accession") not in target_ids for x in manifest["candidates"]):
        raise ValueError("phase726_manifest_target_linkage_invalid")
    keys = [(x.get("target_accession"), x.get("candidate_accession")) for x in manifest["candidates"]]
    if len(keys) != len(set(keys)):
        raise ValueError("phase726_manifest_candidate_duplicate")
    if any(x.get("form") != "4/A" for x in manifest["candidates"]):
        raise ValueError("phase726_manifest_candidate_form_invalid")
    target_map = {x["accession"]: x for x in manifest["targets"]}
    for target_accession, target in target_map.items():
        rows = [x for x in manifest["candidates"] if x["target_accession"] == target_accession]
        if len(rows) != target.get("expected_candidate_4a_count"):
            raise ValueError("phase726_manifest_target_candidate_count_mismatch")
        if any(x.get("expected_issuer_cik") != target.get("issuer_cik") for x in rows):
            raise ValueError("phase726_manifest_candidate_issuer_mismatch")
        for candidate in rows:
            candidate_issuer = candidate.get("candidate_issuer_cik")
            if candidate_issuer is not None:
                token = str(candidate_issuer).strip()
                source_url = str(candidate.get("candidate_issuer_cik_source_url") or "")
                if not token.isdigit() or len(token) > 10 or not source_url.startswith(
                    f"https://www.sec.gov/Archives/edgar/data/{int(token)}/"
                ):
                    raise ValueError("phase726_manifest_documented_candidate_issuer_invalid")
        if any(p724.parse_date(x.get("filing_date")) <= p724.parse_date(target.get("filing_date")) for x in rows):
            raise ValueError("phase726_manifest_candidate_not_later_than_target")
    if sum(x.get("expected_future_pa_rows", 0) for x in manifest["targets"]) != 9:
        raise ValueError("phase726_manifest_future_row_total_invalid")


def validate_result(result: dict[str, Any]) -> None:
    if result.get("phase") != PHASE or result.get("status") not in {"PASS_RESIDUAL_AUDIT_COMPLETE", "INCOMPLETE_CANDIDATE_FETCHES"}:
        raise ValueError("phase726_result_status_invalid")
    if len(result.get("targets", [])) != 9 or len(result.get("candidates", [])) != 38:
        raise ValueError("phase726_result_counts_invalid")
    controls = result.get("controls", {})
    forbidden_true = (
        "reporting_owner_ids_persisted", "reporting_owner_names_persisted",
        "transaction_dates_or_values_persisted", "raw_xml_persisted",
        "raw_remarks_or_footnotes_persisted", "footnote_ids_or_text_persisted",
        "returns_tested", "alpha_tested", "oos_tested", "bootstrap_loo_tested",
        "holdout_used", "signal_promoted", "production_changed",
    )
    if any(controls.get(key) for key in forbidden_true):
        raise ValueError("phase726_guardrail_violation")
    if controls.get("f80_baseline_frozen") is not True or controls.get("data_spend_usd") != 0:
        raise ValueError("phase726_baseline_or_spend_guardrail")
    serialized = json.dumps(result, sort_keys=True).lower()
    for forbidden in (
        '"owner_cik":', '"rptownercik":', '"reporting_owner_name":',
        '"transaction_date":', '"shares":', '"price":', '"footnote_id":',
        '"footnote_text":', '"raw_xml":', '"raw_remarks":',
    ):
        if forbidden in serialized:
            raise ValueError("phase726_raw_or_identity_field_persisted")


def run_live(manifest_path: str, user_agent: str, sleep_seconds: float = 0.25) -> dict[str, Any]:
    manifest = json.loads(Path(manifest_path).read_text(encoding="utf-8"))
    validate_manifest(manifest)
    targets = {x["accession"]: x for x in manifest["targets"]}
    candidates_by_target: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for candidate in manifest["candidates"]:
        candidates_by_target[candidate["target_accession"]].append(candidate)
    target_results = []
    candidate_results = []
    target_cache: dict[str, dict[str, Any]] = {}
    failures = 0

    for target_accession, target in targets.items():
        original_submission, _ = p718.fetch_complete_submission(target_accession, user_agent, target["issuer_cik"])
        original_header = p715.parse_acceptance_header(
            original_submission.decode("latin-1", "replace"), target_accession, target["filing_date"]
        )
        if original_header.get("header_status") != "PASS" or original_header.get("header_form_type") != "4":
            raise ValueError("phase726_original_header_invalid")
        original_xml = p718.p496_extract_ownership_xml(original_submission)
        if original_xml is None:
            raise ValueError("phase726_original_ownership_xml_missing")
        original_hash = hashlib.sha256(original_xml).hexdigest()
        if original_hash != target["expected_xml_sha256"]:
            raise ValueError("phase726_original_xml_hash_mismatch")
        root = ET.fromstring(original_xml)
        issuer = p718.direct_child(root, "issuer")
        issuer_cik = p718.normalize_cik(p718.child_text(issuer, "issuerCik"))
        if issuer_cik != target["issuer_cik"]:
            raise ValueError("phase726_original_issuer_mismatch")
        owners = p724.owner_ciks_from_xml(original_xml)
        if len(p718.direct_children(root, "reportingOwner")) != target["expected_owner_nodes"]:
            raise ValueError("phase726_original_owner_node_count_mismatch")
        period = p718.normalize_date(p718.child_text(root, "periodOfReport"))
        if period != target.get("period_of_report"):
            raise ValueError("phase726_original_period_of_report_mismatch")
        future = future_pa_rows(original_xml, target["filing_date"])
        if len(future) != target["expected_future_pa_rows"]:
            raise ValueError("phase726_original_future_pa_count_mismatch")
        target_cache[target_accession] = {
            "target": target, "xml": original_xml, "owners": owners,
            "period": period, "future": future,
            "acceptance": original_header.get("acceptance_datetime_et"),
        }
        print(f"PHASE726_TARGET {target_accession} future_rows={len(future)} candidates={len(candidates_by_target[target_accession])} hash=PASS", flush=True)

    for candidate in manifest["candidates"]:
        if candidate_results:
            time.sleep(sleep_seconds)
        target_accession = candidate["target_accession"]
        cached = target_cache[target_accession]
        target = cached["target"]
        try:
            archive_cik = candidate_archive_cik(candidate, target)
            submission, _ = p718.fetch_complete_submission(
                candidate["candidate_accession"], user_agent, archive_cik
            )
            header = p724.parse_candidate_header(
                submission.decode("latin-1", "replace"),
                candidate["candidate_accession"], candidate["filing_date"],
            )
            if header.get("header_status") != "PASS" or header.get("header_form_type") != "4/A":
                raise ValueError("candidate_form4a_header_invalid")
            xml = p718.p496_extract_ownership_xml(submission)
            if xml is None:
                raise ValueError("candidate_ownership_xml_missing")
            xml_hash = hashlib.sha256(xml).hexdigest()
            root = ET.fromstring(xml)
            issuer = p718.direct_child(root, "issuer")
            issuer_cik = p718.normalize_cik(p718.child_text(issuer, "issuerCik"))
            if issuer_cik != target["issuer_cik"]:
                if documented_cross_issuer(candidate, target, issuer_cik):
                    candidate_results.append({
                        "target_accession": target_accession,
                        "candidate_accession": candidate["candidate_accession"],
                        "candidate_filing_date": candidate["filing_date"],
                        "candidate_acceptance_datetime_et": header.get("acceptance_datetime_et"),
                        "candidate_xml_sha256": xml_hash,
                        "candidate_header_valid": True,
                        "issuer_match": False,
                        "candidate_issuer_cik": issuer_cik,
                        "candidate_issuer_cik_source_url": candidate.get("candidate_issuer_cik_source_url"),
                        "record_status": "CROSS_ISSUER_CANDIDATE_EXCLUDED",
                        "classification": "NOT_SAME_ISSUER_CANDIDATE",
                        "candidate_lineage_authoritative": False,
                        "transaction_dates_or_values_persisted": False,
                    })
                    print(
                        f"PHASE726_CANDIDATE_EXCLUDED_CROSS_ISSUER {target_accession} -> "
                        f"{candidate['candidate_accession']} issuer={issuer_cik}",
                        flush=True,
                    )
                    continue
                raise ValueError("candidate_issuer_mismatch")
            candidate_owners = p724.owner_ciks_from_xml(xml)
            owner_overlap = len(set(cached["owners"]) & set(candidate_owners))
            owner_exact = set(cached["owners"]) == set(candidate_owners)
            period = p718.normalize_date(p718.child_text(root, "periodOfReport"))
            period_match = bool(cached["period"] and period and cached["period"] == period)
            candidate_rows = transaction_rows_from_xml(xml)
            metrics = compare_future_rows(cached["future"], candidate_rows, target["filing_date"])
            matched_rows = metrics.pop("matched_candidate_rows_for_text_context")
            text_flags = correction_context(xml, matched_rows)
            classification = classify_candidate(metrics, owner_overlap, owner_exact, period_match, text_flags)
            item = {
                "target_accession": target_accession,
                "candidate_accession": candidate["candidate_accession"],
                "candidate_filing_date": candidate["filing_date"],
                "candidate_acceptance_datetime_et": header.get("acceptance_datetime_et"),
                "candidate_xml_sha256": xml_hash,
                "candidate_header_valid": True,
                "issuer_match": True,
                "candidate_owner_node_count": len(p718.direct_children(root, "reportingOwner")),
                "owner_overlap_count": owner_overlap,
                "owner_set_exact_match": owner_exact,
                "period_of_report": period or None,
                "period_match": period_match,
                "candidate_pa_row_count": sum(1 for row in candidate_rows if row["transaction_code"] == "P" and row["acquired_disposed"] == "A"),
                **metrics,
                "candidate_text_context": text_flags,
                "classification": classification,
                "phase724_prior_record_status": candidate.get("phase724_record_status"),
                "candidate_lineage_authoritative": False,
                "transaction_dates_or_values_persisted": False,
            }
            candidate_results.append(item)
            print(
                f"PHASE726_CANDIDATE {target_accession} -> {candidate['candidate_accession']} "
                f"owner_overlap={owner_overlap} period_match={period_match} "
                f"strict={metrics['strict_nondate_matches']} relaxed={metrics['relaxed_economic_matches']} "
                f"unique={metrics['relaxed_unique_matches']} class={classification}", flush=True
            )
        except Exception as exc:
            failures += 1
            candidate_results.append({
                "target_accession": target_accession,
                "candidate_accession": candidate["candidate_accession"],
                "candidate_filing_date": candidate["filing_date"],
                "candidate_header_valid": False,
                "record_status": "FETCH_OR_PARSE_FAILED",
                "error_type": type(exc).__name__,
                "phase724_prior_record_status": candidate.get("phase724_record_status"),
                "raw_xml_persisted": False,
            })
            print(f"PHASE726_CANDIDATE_FAILED {candidate['candidate_accession']} error={type(exc).__name__}", flush=True)

    for target_accession, cached in target_cache.items():
        rows = [x for x in candidate_results if x.get("target_accession") == target_accession]
        target_results.append({
            "target_accession": target_accession,
            "original_filing_date": cached["target"]["filing_date"],
            "original_acceptance_datetime_et": cached["acceptance"],
            "original_xml_sha256": hashlib.sha256(cached["xml"]).hexdigest(),
            "original_xml_hash_matches_manifest": True,
            "future_pa_row_count": len(cached["future"]),
            "candidate_4a_count": len(candidates_by_target[target_accession]),
            "candidate_4a_retrieved": sum(x.get("candidate_header_valid") is True for x in rows),
            "candidate_4a_failed": sum(x.get("record_status") == "FETCH_OR_PARSE_FAILED" for x in rows),
            "candidate_4a_with_strict_nondate_match": sum(x.get("strict_nondate_matches", 0) > 0 for x in rows),
            "candidate_4a_with_relaxed_economic_match": sum(x.get("relaxed_economic_matches", 0) > 0 for x in rows),
            "candidate_4a_with_row_linked_date_correction_text": sum(
                bool(x.get("candidate_text_context", {}).get("remarks_transaction_date_correction_language")
                     or x.get("candidate_text_context", {}).get("matched_row_footnote_transaction_date_correction_language"))
                for x in rows
            ),
        })

    successful = len(candidate_results) - failures
    result = {
        "phase": PHASE,
        "title": "SEC Form 4/A residual anomaly cross-code and footnote-context adjudication",
        "generated_utc": now_utc(),
        "status": "PASS_RESIDUAL_AUDIT_COMPLETE" if failures == 0 else "INCOMPLETE_CANDIDATE_FETCHES",
        "source": {
            "phase722_source_run_id": 46318921610,
            "phase722_target_manifest": "phase722_form4_after_filing_date_target_manifest_2026-11-29.json",
            "phase724_source_run_id": 46325369769,
            "phase724_artifact_id": 15335806953,
            "phase724_artifact_sha256": "sha256:fb6ed2ec84f2e7743064e88822d3c5b9054dcc7817d93a865fcfebcfde1a5715",
            "phase725_source_run_id": 46326086038,
            "phase725_artifact_id": 15335572298,
            "candidate_manifest": "phase726_form4_residual_correction_candidate_manifest_2026-11-30.json",
            "targets": len(target_results),
            "candidate_4a_documents": len(candidate_results),
            "candidate_documents_retrieved": successful,
            "candidate_documents_failed": failures,
            "all_original_xml_hashes_match": True,
            "candidate_row_scope": "ALL_NONDERIVATIVE_TRANSACTION_ROWS",
            "relaxed_match_fields": list(RELAXED_FIELDS),
            "strict_match_fields": list(STRICT_FIELDS),
            "numeric_normalization": "TWO_DECIMAL_HALF_UP",
        },
        "summary": {
            "target_filings": len(target_results),
            "future_pa_rows": sum(x["future_pa_row_count"] for x in target_results),
            "candidate_4a_documents": len(candidate_results),
            "candidate_documents_retrieved": successful,
            "candidate_documents_failed": failures,
            "candidates_with_strict_nondate_match": sum(x.get("strict_nondate_matches", 0) > 0 for x in candidate_results),
            "candidates_with_relaxed_economic_match": sum(x.get("relaxed_economic_matches", 0) > 0 for x in candidate_results),
            "candidates_with_unique_relaxed_match": sum(x.get("relaxed_unique_matches", 0) > 0 for x in candidate_results),
            "cross_issuer_candidates_excluded": sum(
                x.get("record_status") == "CROSS_ISSUER_CANDIDATE_EXCLUDED" for x in candidate_results
            ),
            "candidates_with_cross_code_or_ownership_change": sum(
                x.get("relaxed_matches_with_transaction_code_change", 0)
                + x.get("relaxed_matches_with_acquired_disposed_change", 0)
                + x.get("relaxed_matches_with_ownership_change", 0) > 0 for x in candidate_results
            ),
            "candidates_with_row_linked_date_correction_text": sum(
                bool(x.get("candidate_text_context", {}).get("remarks_transaction_date_correction_language")
                     or x.get("candidate_text_context", {}).get("matched_row_footnote_transaction_date_correction_language"))
                for x in candidate_results
            ),
            "targets_without_later_form4a_candidate": sum(x["candidate_4a_count"] == 0 for x in target_results),
            "all_nine_rows_resolved": False,
        },
        "targets": target_results,
        "candidates": candidate_results,
        "controls": {
            "reporting_owner_ids_persisted": False,
            "reporting_owner_names_persisted": False,
            "transaction_dates_or_values_persisted": False,
            "raw_xml_persisted": False,
            "raw_remarks_or_footnotes_persisted": False,
            "footnote_ids_or_text_persisted": False,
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
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--manifest", default="research/phase726_form4_residual_correction_candidate_manifest_2026-11-30.json")
    parser.add_argument("--output", default="phase726_output/phase726_form4_residual_correction_audit.json")
    args = parser.parse_args()
    if not args.live:
        raise SystemExit("use --live for SEC retrieval; offline tests are separate")
    try:
        user_agent = configure_user_agent()
    except RuntimeError as exc:
        raise SystemExit(str(exc)) from None
    result = run_live(args.manifest, user_agent)
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"phase": PHASE, "status": result["status"], "summary": result["summary"]}, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
