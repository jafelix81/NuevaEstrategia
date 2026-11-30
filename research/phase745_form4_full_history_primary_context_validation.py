#!/usr/bin/env python3
"""Phase 745: full-history SEC Form 4 primary-source context validation.

Rebuilds the original Form 4 P/A purchase-footnote cohort across all 83
quarterly SEC archives, then retrieves a deterministic, quarter-stratified
sample of lexical open-market candidates and contrast controls. Raw XML and
footnote text remain in memory only. This is source-semantics validation,
not evidence of execution venue, informed intent, PIT availability or alpha.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from research import phase713_sec_form4_bulk_six_quarter_audit as p713
from research import phase714_sec_form4_full_quarter_census as p714
from research import phase717_form4_purchase_footnote_semantics_census as p717
from research import phase733_form4_historical_primary_source_stratified_cohort as p733
from research import phase734_form4_sentence_context_validation as p734

PHASE = 745
ROOT = Path(__file__).resolve().parent
POSITIVE = "BUY_OPEN_MARKET_EXPLICIT"
BUY_NO_VENUE = "BUY_WITHOUT_VENUE"
PRIVATE = "PRIVATE_PURCHASE_CONTEXT"
MIXED = "MIXED_OR_AMBIGUOUS"
CONTROL_ROLES = {"CONTROL_BUY_WITHOUT_VENUE", "CONTROL_PRIVATE_OR_MIXED"}
SAMPLE_ROLES = {"POSITIVE_OPEN_MARKET_LEXICAL"} | CONTROL_ROLES
PASS_CORE = p733.PASS_CORE


def now_utc() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def norm_cik(value: Any) -> str:
    return str(value or "").strip().lstrip("0") or "0"


def deterministic_rank(quarter: str, bucket: str, accession: str) -> str:
    token = f"phase745|{quarter}|{bucket}|{accession}"
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def choose_one(
    filings: list[dict[str, Any]],
    quarter: str,
    bucket: str,
    used_accessions: set[str],
    used_issuers: set[str],
) -> dict[str, Any] | None:
    candidates = [
        row for row in filings
        if row.get("quarter") == quarter
        and row.get("bucket") == bucket
        and row.get("accession")
        and norm_cik(row.get("issuer_cik")) != "0"
        and row.get("accession") not in used_accessions
    ]
    for item in sorted(
        candidates,
        key=lambda row: deterministic_rank(quarter, bucket, row["accession"]),
    ):
        cik = norm_cik(item.get("issuer_cik"))
        if cik not in used_issuers:
            return item
    return None


def select_quarter_sample(
    quarter: str,
    quarter_index: int,
    filings: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Select at most one positive and two distinct-issuer controls per quarter."""
    candidate_counts = Counter(row.get("bucket", "MISSING") for row in filings)
    selected: list[dict[str, Any]] = []
    used_accessions: set[str] = set()
    used_issuers: set[str] = set()

    positive = choose_one(filings, quarter, POSITIVE, used_accessions, used_issuers)
    if positive is not None:
        selected.append({**positive, "sample_role": "POSITIVE_OPEN_MARKET_LEXICAL"})
        used_accessions.add(positive["accession"])
        used_issuers.add(norm_cik(positive["issuer_cik"]))

    buy_control = choose_one(filings, quarter, BUY_NO_VENUE, used_accessions, used_issuers)
    if buy_control is not None:
        selected.append({**buy_control, "sample_role": "CONTROL_BUY_WITHOUT_VENUE"})
        used_accessions.add(buy_control["accession"])
        used_issuers.add(norm_cik(buy_control["issuer_cik"]))

    preferred = PRIVATE if quarter_index % 2 == 0 else MIXED
    alternate = MIXED if preferred == PRIVATE else PRIVATE
    contextual = choose_one(filings, quarter, preferred, used_accessions, used_issuers)
    contextual_bucket = preferred
    if contextual is None:
        contextual = choose_one(filings, quarter, alternate, used_accessions, used_issuers)
        contextual_bucket = alternate
    if contextual is not None:
        selected.append({
            **contextual,
            "sample_role": "CONTROL_PRIVATE_OR_MIXED",
            "selected_control_bucket": contextual_bucket,
        })
        used_accessions.add(contextual["accession"])
        used_issuers.add(norm_cik(contextual["issuer_cik"]))

    if len({x["accession"] for x in selected}) != len(selected):
        raise ValueError(f"duplicate_accession_in_quarter_sample:{quarter}")
    if len({norm_cik(x["issuer_cik"]) for x in selected}) != len(selected):
        raise ValueError(f"duplicate_issuer_in_quarter_sample:{quarter}")

    return selected, {
        "quarter": quarter,
        "candidate_counts_by_bucket": dict(sorted(candidate_counts.items())),
        "selected_count_by_role": dict(sorted(Counter(x["sample_role"] for x in selected).items())),
        "selected_accessions": [x["accession"] for x in selected],
        "selected_distinct_issuer_ciks": len({norm_cik(x["issuer_cik"]) for x in selected}),
        "positive_candidate_count": int(candidate_counts.get(POSITIVE, 0)),
        "positive_selected_count": sum(x["sample_role"] == "POSITIVE_OPEN_MARKET_LEXICAL" for x in selected),
    }


def build_sample_plan(quarter_plans: list[dict[str, Any]], selected: list[dict[str, Any]]) -> dict[str, Any]:
    role_counts = Counter(x["sample_role"] for x in selected)
    candidate_totals = Counter()
    for item in quarter_plans:
        candidate_totals.update(item["candidate_counts_by_bucket"])
    ciks = [norm_cik(x.get("issuer_cik")) for x in selected]
    quarters_by_role = {
        role: sum(1 for item in quarter_plans if item["selected_count_by_role"].get(role, 0))
        for role in sorted(SAMPLE_ROLES)
    }
    return {
        "selection": "deterministic_sha256_rank_within_each_quarter_and_bucket",
        "quarter_count": len(quarter_plans),
        "max_per_quarter": 3,
        "max_sample_size": len(quarter_plans) * 3,
        "selected_total": len(selected),
        "selected_count_by_role": dict(sorted(role_counts.items())),
        "candidate_accessions_by_bucket": dict(sorted(candidate_totals.items())),
        "quarters_with_candidates_by_bucket": {
            bucket: sum(1 for item in quarter_plans if item["candidate_counts_by_bucket"].get(bucket, 0) > 0)
            for bucket in (POSITIVE, BUY_NO_VENUE, PRIVATE, MIXED)
        },
        "quarters_selected_by_role": quarters_by_role,
        "distinct_issuer_ciks_across_sample": len(set(ciks)),
        "issuer_repeats_across_quarters": len(ciks) - len(set(ciks)),
        "issuer_unique_within_each_quarter": True,
        "population_precision_estimate_authorized": False,
        "probability_sample": False,
        "quarter_plans": quarter_plans,
    }


def summarize_primary_results(results: list[dict[str, Any]]) -> dict[str, Any]:
    status_counts = Counter(x.get("primary_status", "MISSING") for x in results)
    role_counts = Counter(x.get("sample_role", "MISSING") for x in results)
    exact = [x for x in results if x.get("primary_status") == "MATCH_BULK_AND_PRIMARY_XML"]
    context_by_role: dict[str, dict[str, int]] = {}
    positive_hits_by_role: dict[str, int] = {}
    exact_by_role: dict[str, int] = {}
    for role in sorted(SAMPLE_ROLES):
        rows = [x for x in results if x.get("sample_role") == role]
        exact_rows = [x for x in rows if x.get("primary_status") == "MATCH_BULK_AND_PRIMARY_XML"]
        context_by_role[role] = dict(sorted(Counter(
            x.get("primary_context_label", "PRIMARY_UNAVAILABLE") for x in exact_rows
        ).items()))
        positive_hits_by_role[role] = sum(
            1 for x in exact_rows if x.get("same_sentence_positive_row_count", 0) > 0
        )
        exact_by_role[role] = len(exact_rows)

    positive_exact = [
        x for x in exact if x.get("sample_role") == "POSITIVE_OPEN_MARKET_LEXICAL"
    ]
    controls_exact = [x for x in exact if x.get("sample_role") in CONTROL_ROLES]
    return {
        "primary_status_counts": dict(sorted(status_counts.items())),
        "sample_role_counts": dict(sorted(role_counts.items())),
        "exact_matches_by_role": exact_by_role,
        "context_labels_by_role": context_by_role,
        "same_sentence_positive_filings_by_role": positive_hits_by_role,
        "positive_lexical_candidates_without_same_sentence_confirmation": sum(
            1 for x in positive_exact if x.get("same_sentence_positive_row_count", 0) == 0
        ),
        "contrast_controls_with_same_sentence_positive": sum(
            1 for x in controls_exact if x.get("same_sentence_positive_row_count", 0) > 0
        ),
        "exact_bulk_primary_matches": len(exact),
        "primary_fetch_or_parse_failures": status_counts.get("PRIMARY_FETCH_OR_PARSE_FAILED", 0),
        "primary_bulk_primary_quarantines": status_counts.get("QUARANTINE_BULK_PRIMARY_MISMATCH", 0),
        "plan_context_documents": sum(1 for x in exact if x.get("plan_context_mention")),
        "compensation_context_documents": sum(1 for x in exact if x.get("compensation_context_mention")),
        "unresolved_footnote_references": sum(
            x.get("unresolved_footnote_reference_count", 0) for x in exact
        ),
    }


def run_live() -> dict[str, Any]:
    from research.phase614_sec_13f_first_seen_capture import configure_sec_user_agent

    frozen = p733.verify_frozen_inputs()
    user_agent = configure_sec_user_agent()
    universe = p713.load_universe(str(p733.UNIVERSE_PATH))
    _catalog, expected_hashes, catalog_sha = p717.load_phase714_hash_catalog(str(p733.CATALOG_PATH))
    if catalog_sha != frozen["phase714_catalog_sha256"]:
        raise ValueError("phase714_catalog_sha256_changed")

    html, listing_meta = p714.fetch_listing(user_agent)
    links = p714.parse_archive_links(html, require_full=True)
    quarters = p714.expected_quarters()
    if len(links) != 83 or len(quarters) != 83:
        raise ValueError(f"full_history_quarter_count_changed:links={len(links)}:expected={len(quarters)}")
    p717.configure_phase713_archive_urls(links)
    urls = dict(links)

    selected: list[dict[str, Any]] = []
    archive_results: list[dict[str, Any]] = []
    quarter_plans: list[dict[str, Any]] = []
    for index, quarter in enumerate(quarters):
        if index:
            time.sleep(1.1)
        url = urls.get(quarter)
        if not url:
            raise ValueError(f"quarter_missing_from_live_SEC_listing:{quarter}")
        print(f"PHASE745_ARCHIVE_START {quarter}", flush=True)
        payload, download_meta = p713.download_archive(quarter, url, user_agent)
        archive_sha = hashlib.sha256(payload).hexdigest()
        expected_sha = expected_hashes.get(quarter)
        if not expected_sha or archive_sha != expected_sha:
            raise ValueError(f"phase714_archive_hash_mismatch:{quarter}")
        core = p713.audit_archive_bytes(quarter, payload, universe, download_meta)
        core_status = core.get("integrity", {}).get("status", "")
        if core_status not in PASS_CORE:
            raise ValueError(f"core_archive_integrity_failed:{quarter}:{core_status}")

        quarter_filings, diagnostics = p733.extract_quarter_filings(quarter, payload)
        quarter_selected, quarter_plan = select_quarter_sample(quarter, index, quarter_filings)
        selected.extend(quarter_selected)
        quarter_plans.append(quarter_plan)
        archive_results.append({
            "quarter": quarter,
            "source_url": url,
            "archive_bytes": len(payload),
            "archive_sha256": archive_sha,
            "phase714_archive_sha256": expected_sha,
            "archive_hash_match": True,
            "core_integrity_status": core_status,
            "core_integrity_issue_count": len(core.get("integrity", {}).get("issues", [])),
            "core_integrity_warning_count": len(core.get("integrity", {}).get("warnings", [])),
            "candidate_diagnostics": diagnostics,
            "candidate_counts_by_bucket": quarter_plan["candidate_counts_by_bucket"],
            "selected_count_by_role": quarter_plan["selected_count_by_role"],
        })
        print(
            f"PHASE745_ARCHIVE_PASS {quarter} bytes={len(payload)} "
            f"filings={len(quarter_filings)} selected={len(quarter_selected)} sha256={archive_sha}",
            flush=True,
        )
        del payload, quarter_filings

    sample_plan = build_sample_plan(quarter_plans, selected)
    if not selected:
        raise ValueError("empty_full_history_primary_source_sample")

    primary_results: list[dict[str, Any]] = []
    for index, filing in enumerate(selected):
        if index:
            time.sleep(1.1)
        print(
            f"PHASE745_PRIMARY_START {filing['quarter']} {filing['accession']} "
            f"role={filing['sample_role']} bucket={filing['bucket']}",
            flush=True,
        )
        item = p734.adjudicate_one(filing, user_agent)
        primary_results.append(item)
        print(
            f"PHASE745_PRIMARY_RESULT {filing['accession']} "
            f"{item.get('primary_status')} "
            f"same_sentence_rows={item.get('same_sentence_positive_row_count', 0)}",
            flush=True,
        )

    primary_summary = summarize_primary_results(primary_results)
    requested = len(primary_results)
    failed = primary_summary["primary_fetch_or_parse_failures"]
    retrieved = requested - failed
    exact = primary_summary["exact_bulk_primary_matches"]
    status = (
        "PASS_FULL_HISTORY_PRIMARY_CONTEXT_VALIDATION"
        if retrieved >= requested * 0.80 and exact == retrieved and requested >= 100
        else "PASS_LIMITED_SAMPLE_COVERAGE"
        if retrieved >= requested * 0.80 and exact == retrieved
        else "COMPLETE_WITH_PRIMARY_SOURCE_QUARANTINE"
        if retrieved >= requested * 0.80
        else "INCOMPLETE_PRIMARY_SOURCE_SAMPLE"
    )
    return {
        "phase": PHASE,
        "title": "SEC Form 4 full-history primary-source sentence/context validation",
        "generated_utc": now_utc(),
        "status": status,
        "source": {
            "name": "SEC Insider Transactions Data Sets and original EDGAR Form 4 submissions",
            "listing_url": p714.SOURCE_PAGE,
            "listing_snapshot": listing_meta,
            "quarter_count": len(archive_results),
            "first_quarter": quarters[0],
            "last_quarter": quarters[-1],
            "phase714_hash_catalog_sha256": catalog_sha,
            "all_83_archive_hashes_match_phase714": all(x["archive_hash_match"] for x in archive_results),
            "raw_archives_persisted": False,
            "raw_filing_xml_persisted": False,
            "raw_footnote_text_persisted": False,
            "reporting_owner_names_persisted": False,
        },
        "frozen_inputs": frozen,
        "sample_plan": sample_plan,
        "coverage": {
            "original_form4_p_a_accessions_across_83_quarters": sum(
                x["candidate_diagnostics"]["original_form4_p_a_accessions"] for x in archive_results
            ),
            "original_form4_p_a_rows_across_83_quarters": sum(
                x["candidate_diagnostics"]["original_form4_p_a_rows"] for x in archive_results
            ),
            "candidate_accessions_by_bucket": sample_plan["candidate_accessions_by_bucket"],
            "primary_documents_requested": requested,
            "primary_documents_retrieved_and_parsed": retrieved,
            "primary_fetch_or_parse_failures": failed,
            "bulk_primary_exact_matches": exact,
            "bulk_primary_quarantines": primary_summary["primary_bulk_primary_quarantines"],
            "primary_summary": primary_summary,
        },
        "archives": archive_results,
        "primary_results": primary_results,
        "controls": {
            "transaction_code_p_treated_as_open_market_proof": False,
            "lexical_bucket_treated_as_venue_truth": False,
            "same_sentence_phrase_treated_as_exchange_execution_proof": False,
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
            "Use the full-history sample only to quantify source-semantic stability. "
            "Before any return test, resolve transaction-to-owner attribution, effective-dated "
            "issuer/security/class identity, historical F80 membership and conservative public-availability clocks."
        ),
    }


def validate_result(result: dict[str, Any]) -> None:
    if result.get("phase") != PHASE:
        raise ValueError("wrong_phase")
    archives = result.get("archives", [])
    if len(archives) != 83:
        raise ValueError("incomplete_83_quarter_archive_history")
    if not result.get("source", {}).get("all_83_archive_hashes_match_phase714"):
        raise ValueError("phase714_archive_hash_drift")
    plan = result.get("sample_plan", {})
    if plan.get("quarter_count") != 83:
        raise ValueError("sample_plan_quarter_count_mismatch")
    selected = result.get("primary_results", [])
    coverage = result.get("coverage", {})
    requested = coverage.get("primary_documents_requested", 0)
    retrieved = coverage.get("primary_documents_retrieved_and_parsed", 0)
    if requested != len(selected) or requested <= 0:
        raise ValueError("primary_sample_count_mismatch")
    if retrieved < requested * 0.80:
        raise ValueError("primary_source_retrieval_below_80_percent")
    accessions = [x.get("accession") for x in selected]
    if len(accessions) != len(set(accessions)):
        raise ValueError("duplicate_primary_accession")
    if not plan.get("issuer_unique_within_each_quarter"):
        raise ValueError("issuer_not_unique_within_quarter")
    if not plan.get("population_precision_estimate_authorized") is False:
        raise ValueError("population_precision_estimate_must_remain_unauthorized")
    if any(x.get("sample_role") not in SAMPLE_ROLES for x in selected):
        raise ValueError("unknown_sample_role")
    controls = result.get("controls", {})
    forbidden = [
        "transaction_code_p_treated_as_open_market_proof",
        "lexical_bucket_treated_as_venue_truth",
        "same_sentence_phrase_treated_as_exchange_execution_proof",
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
    for forbidden_text in (
        '"footnote_text":', '"sentence_text":', '"owner_name":', '"reporting_owner_name":', '"raw_xml":'
    ):
        if forbidden_text in rendered:
            raise ValueError("raw_text_or_owner_name_persisted")


def main() -> int:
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
        "sample_plan": {
            key: value for key, value in result["sample_plan"].items()
            if key != "quarter_plans"
        },
        "coverage": result["coverage"],
        "controls": result["controls"],
    }, sort_keys=True))
    if result["status"] == "INCOMPLETE_PRIMARY_SOURCE_SAMPLE":
        raise SystemExit(3)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
