#!/usr/bin/env python3
"""Phase 734: sentence-level/context validation of SEC Form 4 purchase footnotes.

Rechecks the 12 Phase 733 positive-phrase filings, selects 24 additional
issuer-distinct positive candidates and 24 bucket-stratified contrast controls.
Raw XML and footnote text remain in memory only; the artifact stores hashes,
labels and counts, never text or reporting-owner names.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import re
import time
import xml.etree.ElementTree as ET
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from research import phase713_sec_form4_bulk_six_quarter_audit as p713
from research import phase714_sec_form4_full_quarter_census as p714
from research import phase717_form4_purchase_footnote_semantics_census as p717
from research import phase733_form4_historical_primary_source_stratified_cohort as p733

ROOT = Path(__file__).resolve().parent
POSITIVE = "BUY_OPEN_MARKET_EXPLICIT"
BUY_NO_VENUE = "BUY_WITHOUT_VENUE"
PRIVATE = "PRIVATE_PURCHASE_CONTEXT"
MIXED = "MIXED_OR_AMBIGUOUS"
PRIOR_N, NEW_N, CONTROL_N = 12, 24, 24

NEGATION_RE = re.compile(
    r"\b(?:not|never|no|without|except|other than)\b.{0,90}"
    r"\b(?:purchas\w*|bought|buy|acquir\w*|open|public)\b"
    r"|\b(?:purchas\w*|bought|buy|acquir\w*)\b.{0,90}"
    r"\b(?:not|never|no)\b.{0,45}\b(?:open|public)[\s-]+market\b", re.I,
)
MODAL_RE = re.compile(
    r"\b(?:will|would|may|might|could|should|expects?\s+to|intends?\s+to|plans?\s+to)\b", re.I
)
COMPENSATION_RE = re.compile(
    r"\b(?:award(?:ed)?|grant(?:ed)?|vesting|vested|restricted stock|"
    r"performance shares?|RSUs?|option exercise|exercise of options)\b", re.I,
)
CONFLICTS = {
    "NEGATED_PURCHASE_MARKET", "CONDITIONAL_OR_FUTURE",
    "MIXED_PURCHASE_MARKET_CONTEXT", "PRIVATE_PURCHASE_CONTEXT",
    "OPEN_MARKET_SALE_CONTEXT",
}


def now_utc() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def norm_cik(value: Any) -> str:
    return str(value or "").strip().lstrip("0") or "0"


def archive_url_map(links):
    mapping = dict(links)
    if len(mapping) != len(links):
        raise ValueError("duplicate_quarter_archive_link")
    return mapping


def rank(item: dict[str, Any]) -> str:
    return hashlib.sha256(
        f"phase734|{item['quarter']}|{item['bucket']}|{item['accession']}".encode()
    ).hexdigest()


def choose_one(candidates, used_accessions, used_issuers):
    for item in sorted(candidates, key=rank):
        cik = norm_cik(item.get("issuer_cik"))
        if item.get("accession") not in used_accessions and cik and cik not in used_issuers:
            return item
    return None


def select_validation_sample(filings):
    prior_sample, _ = p733.select_stratified_sample(filings)
    prior = [x for x in prior_sample if x.get("bucket") == POSITIVE]
    if len(prior) != PRIOR_N:
        raise ValueError(f"expected_12_prior_positive_candidates:{len(prior)}")
    selected = [{**x, "sample_role": "PRIOR_PHASE733_POSITIVE_RECHECK"} for x in prior]
    used_a = {x["accession"] for x in prior}
    used_c = {norm_cik(x["issuer_cik"]) for x in prior}

    new_positive = []
    for quarter in p733.SAMPLE_QUARTERS:
        candidates = [x for x in filings if x["quarter"] == quarter and x["bucket"] == POSITIVE]
        for _ in range(2):
            item = choose_one(candidates, used_a, used_c)
            if item is None:
                raise ValueError(f"insufficient_issuer_distinct_positive_candidates:{quarter}")
            new_positive.append(item)
            used_a.add(item["accession"])
            used_c.add(norm_cik(item["issuer_cik"]))
            candidates = [x for x in candidates if x["accession"] != item["accession"]]
    selected.extend({**x, "sample_role": "INDEPENDENT_POSITIVE_VALIDATION"} for x in new_positive)

    controls = []
    for index, quarter in enumerate(p733.SAMPLE_QUARTERS):
        candidates = [x for x in filings if x["quarter"] == quarter and x["bucket"] == BUY_NO_VENUE]
        item = choose_one(candidates, used_a, used_c)
        if item is None:
            raise ValueError(f"missing_buy_without_venue_control:{quarter}")
        controls.append({**item, "sample_role": "CONTRAST_BUY_WITHOUT_VENUE"})
        used_a.add(item["accession"])
        used_c.add(norm_cik(item["issuer_cik"]))

        preferred, alternate = (PRIVATE, MIXED) if index % 2 == 0 else (MIXED, PRIVATE)
        candidates = [x for x in filings if x["quarter"] == quarter and x["bucket"] == preferred]
        item = choose_one(candidates, used_a, used_c)
        bucket = preferred
        if item is None:
            candidates = [x for x in filings if x["quarter"] == quarter and x["bucket"] == alternate]
            item = choose_one(candidates, used_a, used_c)
            bucket = alternate
        if item is None:
            raise ValueError(f"missing_private_or_mixed_control:{quarter}")
        role = "CONTRAST_PRIVATE_CONTEXT" if bucket == PRIVATE else "CONTRAST_MIXED_CONTEXT"
        controls.append({**item, "sample_role": role})
        used_a.add(item["accession"])
        used_c.add(norm_cik(item["issuer_cik"]))

    selected.extend(controls)
    if len(selected) != 60 or len({x["accession"] for x in selected}) != 60:
        raise ValueError("phase734_sample_size_or_accession_duplicate")
    prior_ciks = {norm_cik(x["issuer_cik"]) for x in prior}
    incremental = new_positive + controls
    incremental_ciks = [norm_cik(x["issuer_cik"]) for x in incremental]
    if len(set(incremental_ciks)) != len(incremental_ciks):
        raise ValueError("phase734_incremental_issuer_duplicate")
    if set(incremental_ciks) & prior_ciks:
        raise ValueError("phase734_incremental_issuer_overlaps_prior_sample")
    ciks = [norm_cik(x["issuer_cik"]) for x in selected]
    return selected, {
        "selection": "deterministic_hash_rank_stratified_by_quarter_and_bucket",
        "prior_phase733_positive_count": len(prior),
        "new_positive_count": len(new_positive),
        "contrast_control_count": len(controls),
        "selected_total": len(selected),
        "distinct_issuer_ciks": len(set(ciks)),
        "prior_distinct_issuer_ciks": len(prior_ciks),
        "incremental_distinct_issuer_ciks": len(set(incremental_ciks)),
        "incremental_issuer_unique_and_disjoint_from_prior": True,
        "role_counts": dict(sorted(Counter(x["sample_role"] for x in selected).items())),
        "new_positive_per_quarter": 2,
        "controls_per_quarter": 2,
        "issuer_unique_across_sample": len(set(ciks)) == len(ciks),
        "not_random_population_sample": True,
    }


def split_sentences(text):
    normalized = p733.normalize_text(text)
    return [x.strip() for x in re.split(r"(?<=[.!?])\s+|;\s+|\n+", normalized) if x.strip()]


def classify_sentence(sentence):
    buy = bool(p733.BUY_RE.search(sentence))
    market = bool(p733.MARKET_RE.search(sentence))
    sale = bool(p733.SELL_RE.search(sentence))
    private = bool(p733.PRIVATE_RE.search(sentence))
    if buy and market:
        if NEGATION_RE.search(sentence):
            return "NEGATED_PURCHASE_MARKET"
        if MODAL_RE.search(sentence):
            return "CONDITIONAL_OR_FUTURE"
        if sale or private:
            return "MIXED_PURCHASE_MARKET_CONTEXT"
        return "SAME_SENTENCE_EXPLICIT_PURCHASE_MARKET"
    if buy and private:
        return "PRIVATE_PURCHASE_CONTEXT"
    if sale and market:
        return "OPEN_MARKET_SALE_CONTEXT"
    if buy:
        return "BUY_WITHOUT_MARKET"
    if market:
        return "MARKET_WITHOUT_BUY"
    return "OTHER"


def aggregate_labels(labels):
    if not labels:
        return "NO_TRANSACTION_FOOTNOTE_REFERENCE"
    if "SAME_SENTENCE_EXPLICIT_PURCHASE_MARKET" in labels:
        return (
            "MIXED_OR_CONFLICTING_CONTEXT"
            if any(x in CONFLICTS for x in labels)
            else "SAME_SENTENCE_EXPLICIT_PURCHASE_MARKET"
        )
    for label in (
        "NEGATED_PURCHASE_MARKET", "CONDITIONAL_OR_FUTURE",
        "PRIVATE_PURCHASE_CONTEXT", "OPEN_MARKET_SALE_CONTEXT",
    ):
        if label in labels:
            return label
    if "BUY_WITHOUT_MARKET" in labels and "MARKET_WITHOUT_BUY" in labels:
        return "PURCHASE_AND_MARKET_SEPARATE_SENTENCES"
    if "BUY_WITHOUT_MARKET" in labels:
        return "BUY_WITHOUT_MARKET"
    if "MARKET_WITHOUT_BUY" in labels:
        return "MARKET_WITHOUT_BUY"
    if "MIXED_PURCHASE_MARKET_CONTEXT" in labels:
        return "MIXED_PURCHASE_MARKET_CONTEXT"
    return "OTHER_TRANSACTION_FOOTNOTE"


def footnote_context(text, footnote_id):
    sentences = split_sentences(text)
    labels = [classify_sentence(x) for x in sentences]
    positive_hashes = [
        hashlib.sha256(p733.normalize_text(sentence).encode()).hexdigest()
        for sentence, label in zip(sentences, labels)
        if label == "SAME_SENTENCE_EXPLICIT_PURCHASE_MARKET"
    ]
    return {
        "footnote_id": footnote_id,
        "footnote_sha256": p733.sha256_text(text),
        "context_label": aggregate_labels(labels),
        "sentence_count": len(sentences),
        "sentence_label_counts": dict(sorted(Counter(labels).items())),
        "positive_sentence_sha256": sorted(positive_hashes),
        "plan_context_mention": bool(p733.PLAN_RE.search(text)),
        "compensation_context_mention": bool(COMPENSATION_RE.search(text)),
    }


def local_name(tag):
    return tag.rsplit("}", 1)[-1]


def child(node, name):
    if node is None:
        return None
    for item in list(node):
        if local_name(item.tag) == name:
            return item
    return None


def extract_context_rows(raw, accession, issuer_cik):
    decoded = raw.decode("utf-8", errors="replace")
    blocks = re.findall(r"<XML>\s*(.*?)\s*</XML>", decoded, flags=re.I | re.S)
    xml_block = next((x for x in blocks if "<ownershipDocument" in x), None)
    if xml_block is None:
        match = re.search(r"(<ownershipDocument\b.*?</ownershipDocument>)", decoded, flags=re.I | re.S)
        xml_block = match.group(1) if match else None
    if xml_block is None:
        raise ValueError("ownership_document_xml_not_found")
    root = ET.fromstring(xml_block.encode("utf-8"))
    document_type = p733.value_text(child(root, "documentType"))
    issuer = child(root, "issuer")
    xml_cik = p733.value_text(child(issuer, "issuerCik"))
    if document_type != "4" or (xml_cik and norm_cik(xml_cik) != norm_cik(issuer_cik)):
        raise ValueError("primary_document_identity_mismatch")
    header = re.search(r"ACCESSION NUMBER:\s*([0-9-]+)", decoded, re.I)
    if header and header.group(1) != accession:
        raise ValueError("accession_header_mismatch")

    footnotes, ambiguous = {}, set()
    for node in root.iter():
        if local_name(node.tag) != "footnote":
            continue
        fid = str(node.attrib.get("id", "")).strip()
        if not fid:
            continue
        value = p733.normalize_text("".join(node.itertext()))
        if fid in footnotes or fid in ambiguous:
            ambiguous.add(fid)
            footnotes.pop(fid, None)
        else:
            footnotes[fid] = value

    rows = []
    for tx in root.iter():
        if local_name(tx.tag) != "nonDerivativeTransaction":
            continue
        coding = child(tx, "transactionCoding")
        amounts = child(tx, "transactionAmounts")
        if (
            p733.value_text(child(coding, "transactionCode")) != "P"
            or p733.value_text(child(amounts, "transactionAcquiredDisposedCode")) != "A"
        ):
            continue
        date_value = p733.normalize_sec_date(p733.value_text(child(tx, "transactionDate")))
        ownership = child(tx, "ownershipNature")
        direct = p733.value_text(child(ownership, "directOrIndirectOwnership"))
        pairs = p733.transaction_field_reference_pairs(tx)
        ids = sorted({fid for field, fid in pairs if p733.is_transaction_field(field)})
        summaries, unresolved = [], False
        for fid in ids:
            if fid in ambiguous or fid not in footnotes or not footnotes[fid]:
                unresolved = True
                summaries.append({"footnote_id": fid, "context_label": "UNRESOLVED_REFERENCE"})
            else:
                summaries.append(footnote_context(footnotes[fid], fid))
        labels = [x["context_label"] for x in summaries]
        row_label = "UNRESOLVED_REFERENCE" if unresolved else aggregate_labels(labels)
        rows.append({
            "transaction_date": date_value,
            "direct_indirect_code": direct,
            "transaction_footnote_ids": ids,
            "context_label": row_label,
            "footnotes": summaries,
        })
    return {
        "p_a_row_count": len(rows),
        "row_context_counts": dict(sorted(Counter(x["context_label"] for x in rows).items())),
        "row_contexts": rows,
        "plan_context_mention": any(
            f.get("plan_context_mention", False) for row in rows for f in row["footnotes"]
        ),
        "compensation_context_mention": any(
            f.get("compensation_context_mention", False) for row in rows for f in row["footnotes"]
        ),
        "unresolved_footnote_reference_count": sum(
            1 for row in rows for f in row["footnotes"]
            if f.get("context_label") == "UNRESOLVED_REFERENCE"
        ),
    }


def bulk_primary_component_matches(filing, primary):
    """Return privacy-safe component flags for bulk/primary reconciliation."""
    bulk_pairs = {(x["field"], x["footnote_id"]) for x in filing["transaction_field_reference_pairs"]}
    primary_pairs = {(x["field"], x["footnote_id"]) for x in primary["transaction_field_reference_pairs"]}
    return {
        "p_a_row_count": primary["p_a_row_count"] == filing["p_a_row_count"],
        "transaction_dates": primary["transaction_dates"] == filing["transaction_dates"],
        "transaction_field_reference_pairs": primary_pairs == bulk_pairs,
        "footnote_text_hashes": primary["footnote_text_sha256_by_id"] == filing["bulk_footnote_text_sha256_by_id"],
        "row_bucket_counts": primary["row_bucket_counts"] == filing["row_bucket_counts"],
        "filing_bucket": primary["bucket"] == filing["bucket"],
        "issuer_cik": norm_cik(primary["issuer_cik"]) == norm_cik(filing["issuer_cik"]),
    }


def adjudicate_one(filing, user_agent):
    result = {
        "sample_role": filing["sample_role"],
        "quarter": filing["quarter"],
        "accession": filing["accession"],
        "issuer_cik": filing["issuer_cik"],
        "issuer_symbol_as_reported": filing["issuer_symbol"],
        "filing_date": filing["filing_date"],
        "bulk_bucket": filing["bucket"],
        "bulk_p_a_row_count": filing["p_a_row_count"],
        "bulk_transaction_dates": filing["transaction_dates"],
        "bulk_transaction_field_reference_pairs": filing["transaction_field_reference_pairs"],
        "bulk_footnote_sha256_by_id": filing["bulk_footnote_text_sha256_by_id"],
    }
    try:
        raw, url, started, received = p733.download_primary_submission(
            filing["accession"], filing["issuer_cik"], user_agent
        )
        primary = p733.extract_primary_xml(raw, filing["accession"], filing["issuer_cik"])
        context = extract_context_rows(raw, filing["accession"], filing["issuer_cik"])
        component_matches = bulk_primary_component_matches(filing, primary)
        exact = all(component_matches.values())
        labels = [x["context_label"] for x in context["row_contexts"]]
        result.update({
            "primary_status": "MATCH_BULK_AND_PRIMARY_XML" if exact else "QUARANTINE_BULK_PRIMARY_MISMATCH",
            "primary_submission_url": url,
            "primary_submission_sha256": hashlib.sha256(raw).hexdigest(),
            "primary_xml_sha256": primary["xml_sha256"],
            "primary_retrieval_started_utc": started,
            "primary_retrieval_received_utc": received,
            "primary_bulk_exact_match": exact,
            "primary_context_label": aggregate_labels(labels),
            "primary_row_context_counts": context["row_context_counts"],
            "primary_row_contexts": context["row_contexts"],
            "plan_context_mention": context["plan_context_mention"],
            "compensation_context_mention": context["compensation_context_mention"],
            "unresolved_footnote_reference_count": context["unresolved_footnote_reference_count"],
            "same_sentence_positive_row_count": sum(
                1 for x in context["row_contexts"]
                if x["context_label"] == "SAME_SENTENCE_EXPLICIT_PURCHASE_MARKET"
            ),
            "bulk_primary_component_matches": component_matches,
            "p_a_row_count_match": component_matches["p_a_row_count"],
            "transaction_date_set_match": component_matches["transaction_dates"],
            "transaction_field_reference_pair_set_match": component_matches["transaction_field_reference_pairs"],
            "footnote_hashes_match": component_matches["footnote_text_hashes"],
            "row_bucket_counts_match": component_matches["row_bucket_counts"],
            "filing_bucket_match": component_matches["filing_bucket"],
            "issuer_cik_match": component_matches["issuer_cik"],
        })
    except Exception as exc:
        result.update({
            "primary_status": "PRIMARY_FETCH_OR_PARSE_FAILED",
            "primary_error": f"{type(exc).__name__}:{str(exc)[:160]}",
        })
    return result


def run_live():
    from research.phase614_sec_13f_first_seen_capture import configure_sec_user_agent

    frozen = p733.verify_frozen_inputs()
    user_agent = configure_sec_user_agent()
    universe = p713.load_universe(str(p733.UNIVERSE_PATH))
    _catalog, expected, catalog_sha = p717.load_phase714_hash_catalog(str(p733.CATALOG_PATH))
    if catalog_sha != frozen["phase714_catalog_sha256"]:
        raise ValueError("phase714_catalog_sha256_changed")
    html, listing_meta = p714.fetch_listing(user_agent)
    links = p714.parse_archive_links(html, require_full=True)
    if len(links) != 83:
        raise ValueError(f"live_SEC_listing_quarter_count_changed:{len(links)}")
    p717.configure_phase713_archive_urls(links)
    urls = archive_url_map(links)

    filings, archives = [], []
    for index, quarter in enumerate(p733.SAMPLE_QUARTERS):
        if index:
            time.sleep(1.1)
        payload, download_meta = p713.download_archive(quarter, urls[quarter], user_agent)
        archive_sha = hashlib.sha256(payload).hexdigest()
        if archive_sha != expected[quarter]:
            raise ValueError(f"phase714_archive_hash_mismatch:{quarter}")
        core = p713.audit_archive_bytes(quarter, payload, universe, download_meta)
        core_status = core.get("integrity", {}).get("status", "")
        if core_status not in p733.PASS_CORE:
            raise ValueError(f"core_archive_integrity_failed:{quarter}:{core_status}")
        quarter_filings, diagnostics = p733.extract_quarter_filings(quarter, payload)
        filings.extend(quarter_filings)
        archives.append({
            "quarter": quarter,
            "archive_sha256": archive_sha,
            "phase714_archive_sha256": expected[quarter],
            "archive_hash_match": True,
            "archive_bytes": len(payload),
            "core_integrity_status": core_status,
            "candidate_diagnostics": diagnostics,
        })
        del payload

    selected, plan = select_validation_sample(filings)
    results = []
    for index, filing in enumerate(selected):
        if index:
            time.sleep(1.1)
        item = adjudicate_one(filing, user_agent)
        results.append(item)
        print(
            f"PHASE734_RESULT {filing['sample_role']} {filing['accession']} "
            f"{item.get('primary_status')} {item.get('primary_context_label', '')}",
            flush=True,
        )

    status_counts = Counter(x.get("primary_status", "MISSING") for x in results)
    role_counts = Counter(x["sample_role"] for x in results)
    labels_by_role = {
        role: dict(sorted(Counter(
            x.get("primary_context_label", "PRIMARY_UNAVAILABLE")
            for x in results if x["sample_role"] == role
        ).items()))
        for role in sorted(role_counts)
    }
    same_sentence_by_role = {
        role: sum(
            1 for x in results
            if x["sample_role"] == role and x.get("same_sentence_positive_row_count", 0) > 0
        )
        for role in sorted(role_counts)
    }
    matched = status_counts.get("MATCH_BULK_AND_PRIMARY_XML", 0)
    failed = status_counts.get("PRIMARY_FETCH_OR_PARSE_FAILED", 0)
    quarantined = status_counts.get("QUARANTINE_BULK_PRIMARY_MISMATCH", 0)
    retrieved = len(results) - failed
    status = (
        "PASS_SENTENCE_CONTEXT_VALIDATION" if matched == len(selected)
        else "COMPLETE_WITH_QUARANTINE" if retrieved >= 48
        else "INCOMPLETE_PRIMARY_SOURCE_SAMPLE"
    )
    return {
        "phase": 734,
        "title": "SEC Form 4 sentence-level purchase/open-market footnote context validation",
        "generated_utc": now_utc(),
        "status": status,
        "source": {
            "name": "SEC Insider Transactions Data Sets and original EDGAR Form 4 submissions",
            "listing_url": p714.SOURCE_PAGE,
            "listing_snapshot": listing_meta,
            "selected_quarters": list(p733.SAMPLE_QUARTERS),
            "archive_hashes_match_phase714": all(x["archive_hash_match"] for x in archives),
            "raw_archives_persisted": False,
            "raw_filing_xml_persisted": False,
            "raw_footnote_text_persisted": False,
            "reporting_owner_names_persisted": False,
        },
        "frozen_inputs": frozen,
        "sample_plan": plan,
        "coverage": {
            "original_form4_p_a_accessions": len(filings),
            "candidate_bucket_counts": dict(sorted(Counter(x["bucket"] for x in filings).items())),
            "primary_documents_requested": len(selected),
            "primary_documents_retrieved_and_parsed": retrieved,
            "primary_fetch_or_parse_failures": failed,
            "bulk_primary_exact_matches": matched,
            "bulk_primary_quarantines": quarantined,
            "primary_status_counts": dict(sorted(status_counts.items())),
            "sample_role_counts": dict(sorted(role_counts.items())),
            "context_labels_by_role": labels_by_role,
            "documents_with_same_sentence_positive_by_role": same_sentence_by_role,
            "contrast_controls_with_same_sentence_positive": sum(
                same_sentence_by_role.get(role, 0)
                for role in (
                    "CONTRAST_BUY_WITHOUT_VENUE",
                    "CONTRAST_PRIVATE_CONTEXT",
                    "CONTRAST_MIXED_CONTEXT",
                )
            ),
            "plan_context_documents": sum(1 for x in results if x.get("plan_context_mention")),
            "compensation_context_documents": sum(1 for x in results if x.get("compensation_context_mention")),
            "unresolved_footnote_references": sum(
                x.get("unresolved_footnote_reference_count", 0) for x in results
            ),
        },
        "archives": archives,
        "primary_results": results,
        "controls": {
            "lexical_bucket_treated_as_venue_truth": False,
            "sentence_level_phrase_treated_as_exchange_execution_proof": False,
            "discretion_or_informed_status_inferred": False,
            "reporting_owner_to_transaction_attribution_invented": False,
            "historical_public_availability_certified": False,
            "acceptance_or_filing_date_used_as_exact_first_public_receipt": False,
            "security_class_identity_verified": False,
            "historical_f80_membership_verified": False,
            "historical_f80_static_335_file_used_as_membership": False,
            "prices_or_forward_returns_accessed": False,
            "event_study_or_alpha_tested": False,
            "chronological_oos_tested": False,
            "bootstrap_loo_tested": False,
            "holdout_used": False,
            "signal_promoted": False,
            "production_changed": False,
            "f80_baseline_frozen": True,
            "data_spend_usd": 0,
        },
        "next_gate": (
            "Use sentence/context labels only to adjudicate the lexical cohort. Require effective-dated "
            "issuer/security/class identity, historical F80 membership and conservative public-availability "
            "clocks before any return or alpha test."
        ),
    }


def validate_result(result):
    if result.get("phase") != 734:
        raise ValueError("wrong_phase")
    if len(result.get("archives", [])) != len(p733.SAMPLE_QUARTERS):
        raise ValueError("incomplete_archive_sample")
    if not result.get("source", {}).get("archive_hashes_match_phase714"):
        raise ValueError("archive_hash_drift")
    plan = result.get("sample_plan", {})
    if (
        plan.get("prior_phase733_positive_count") != PRIOR_N
        or plan.get("new_positive_count") != NEW_N
        or plan.get("contrast_control_count") != CONTROL_N
    ):
        raise ValueError("sample_design_incomplete")
    coverage = result.get("coverage", {})
    if coverage.get("primary_documents_requested") != 60:
        raise ValueError("expected_60_primary_documents")
    if coverage.get("primary_documents_retrieved_and_parsed", 0) < 48:
        raise ValueError("primary_retrieval_below_80_percent")
    controls = result.get("controls", {})
    forbidden = [
        "lexical_bucket_treated_as_venue_truth",
        "sentence_level_phrase_treated_as_exchange_execution_proof",
        "discretion_or_informed_status_inferred",
        "reporting_owner_to_transaction_attribution_invented",
        "historical_public_availability_certified",
        "acceptance_or_filing_date_used_as_exact_first_public_receipt",
        "security_class_identity_verified",
        "historical_f80_membership_verified",
        "historical_f80_static_335_file_used_as_membership",
        "prices_or_forward_returns_accessed",
        "event_study_or_alpha_tested",
        "chronological_oos_tested",
        "bootstrap_loo_tested",
        "holdout_used",
        "signal_promoted",
        "production_changed",
    ]
    if any(controls.get(key) for key in forbidden):
        raise ValueError("research_guardrail_violation")
    if controls.get("f80_baseline_frozen") is not True or controls.get("data_spend_usd") != 0:
        raise ValueError("baseline_or_budget_guardrail_violation")
    rendered = json.dumps(result, sort_keys=True)
    for forbidden_key in ('"footnote_text":', '"raw_xml":', '"owner_name":', '"sentence_text":'):
        if forbidden_key in rendered:
            raise ValueError("raw_text_or_owner_name_persisted")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not args.live:
        raise SystemExit("SEC requests require explicit --live")
    result = run_live()
    validate_result(result)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "phase": result["phase"],
        "status": result["status"],
        "sample_plan": result["sample_plan"],
        "coverage": result["coverage"],
        "controls": result["controls"],
    }, sort_keys=True))
    if result["status"] == "INCOMPLETE_PRIMARY_SOURCE_SAMPLE":
        raise SystemExit(3)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
