#!/usr/bin/env python3
"""Phase 746: probability-sample SEC Form 4 primary-source adjudication.

Uses a precommitted CSPRNG seed to draw accession-level stratified SRS samples
from the full 83-quarter Form 4 P/A frame. The target is source-semantic
classification accuracy only, not exchange execution, informed intent or alpha.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import time
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from research import phase713_sec_form4_bulk_six_quarter_audit as p713
from research import phase714_sec_form4_full_quarter_census as p714
from research import phase717_form4_purchase_footnote_semantics_census as p717
from research import phase733_form4_historical_primary_source_stratified_cohort as p733
from research import phase734_form4_sentence_context_validation as p734

PHASE = 746
ROOT = Path(__file__).resolve().parent

# Generated with an OS CSPRNG before this preregistration commit. Do not change
# after the live sample is drawn. SHA-256 commitment is recorded in the report.
SEED = "f09ce69692b51d1ac3c21e98be9e8de674af916214e652b963d2f435275a6bb6"
SEED_SHA256 = hashlib.sha256(SEED.encode("ascii")).hexdigest()

BUCKETS = {
    "POSITIVE_OPEN_MARKET_LEXICAL": "BUY_OPEN_MARKET_EXPLICIT",
    "CONTROL_BUY_WITHOUT_VENUE": "BUY_WITHOUT_VENUE",
    "CONTROL_PRIVATE_PURCHASE": "PRIVATE_PURCHASE_CONTEXT",
    "CONTROL_MIXED_AMBIGUOUS": "MIXED_OR_AMBIGUOUS",
}
TARGETS = {
    "POSITIVE_OPEN_MARKET_LEXICAL": 300,
    "CONTROL_BUY_WITHOUT_VENUE": 120,
    "CONTROL_PRIVATE_PURCHASE": 100,
    "CONTROL_MIXED_AMBIGUOUS": 100,
}
MINIMUMS = {
    "POSITIVE_OPEN_MARKET_LEXICAL": 20,
    "CONTROL_BUY_WITHOUT_VENUE": 10,
    "CONTROL_PRIVATE_PURCHASE": 10,
    "CONTROL_MIXED_AMBIGUOUS": 10,
}
TIME_BANDS = {
    "2006-2010": (2006, 2010),
    "2011-2015": (2011, 2015),
    "2016-2020": (2016, 2020),
    "2021-2026": (2021, 2026),
}
PASS_CORE = p733.PASS_CORE
EXACT_STATUS = "MATCH_BULK_AND_PRIMARY_XML"


def now_utc() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def norm_cik(value: Any) -> str:
    return str(value or "").strip().lstrip("0") or "0"


def time_stratum(quarter: str) -> str:
    year = int(str(quarter)[:4])
    for label, (start, end) in TIME_BANDS.items():
        if start <= year <= end:
            return label
    raise ValueError(f"quarter_outside_preregistered_time_bands:{quarter}")


def proportional_allocate(capacities: dict[str, int], slots: int) -> dict[str, int]:
    capacities = {k: max(0, int(v)) for k, v in capacities.items()}
    total_capacity = sum(capacities.values())
    slots = min(max(0, int(slots)), total_capacity)
    result = {k: 0 for k in capacities}
    if slots == 0 or total_capacity == 0:
        return result
    quotas = {k: slots * capacities[k] / total_capacity for k in capacities}
    for key in capacities:
        result[key] = min(capacities[key], int(quotas[key]))
    remaining = slots - sum(result.values())
    order = sorted(
        capacities,
        key=lambda key: (-(quotas[key] - int(quotas[key])), key),
    )
    while remaining:
        progressed = False
        for key in order:
            if remaining == 0:
                break
            if result[key] < capacities[key]:
                result[key] += 1
                remaining -= 1
                progressed = True
        if not progressed:
            raise ValueError("allocation_capacity_exhausted")
    return result


def allocate_counts(
    population_counts: dict[str, int],
    target: int,
    minimum_per_nonempty_stratum: int,
) -> dict[str, int]:
    counts = {k: int(v) for k, v in population_counts.items() if int(v) > 0}
    total = sum(counts.values())
    target = min(max(0, int(target)), total)
    if target == 0:
        return {k: 0 for k in population_counts}
    base = {k: min(v, minimum_per_nonempty_stratum) for k, v in counts.items()}
    if sum(base.values()) > target:
        allocated = proportional_allocate(counts, target)
    else:
        remaining_capacity = {k: counts[k] - base[k] for k in counts}
        extra = proportional_allocate(remaining_capacity, target - sum(base.values()))
        allocated = {k: base[k] + extra[k] for k in counts}
    return {k: allocated.get(k, 0) for k in population_counts}


def sampling_rank(seed: str, role: str, stratum: str, accession: str) -> str:
    token = "|".join((seed, role, stratum, accession))
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def select_probability_sample(
    filings: list[dict[str, Any]],
    seed: str = SEED,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Draw independent stratified SRSWOR samples; accession is the sampling unit.

    Issuer CIKs are deliberately not deduplicated: doing so would change the
    target population and inclusion probabilities. Repeated issuers are reported.
    """
    selected: list[dict[str, Any]] = []
    role_plans: dict[str, Any] = {}
    for role, bucket in BUCKETS.items():
        by_stratum: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for row in filings:
            if row.get("bucket") == bucket:
                by_stratum[time_stratum(row.get("quarter", ""))].append(row)
        counts = {label: len(rows) for label, rows in sorted(by_stratum.items())}
        allocation = allocate_counts(counts, TARGETS[role], MINIMUMS[role])
        stratum_plan = {}
        for label, rows in sorted(by_stratum.items()):
            population_n = len(rows)
            sample_n = allocation.get(label, 0)
            if sample_n <= 0:
                continue
            ranked = sorted(
                rows,
                key=lambda row: sampling_rank(seed, role, label, row["accession"]),
            )
            for row in ranked[:sample_n]:
                selected.append({
                    **row,
                    "sample_role": role,
                    "sample_bucket": bucket,
                    "sampling_stratum": label,
                    "population_stratum_count": population_n,
                    "sample_stratum_count": sample_n,
                    "inclusion_probability": sample_n / population_n,
                    "sampling_weight": population_n / sample_n,
                    "sampling_rank_sha256": sampling_rank(seed, role, label, row["accession"]),
                })
            stratum_plan[label] = {
                "population_count": population_n,
                "sample_count": sample_n,
                "inclusion_probability": sample_n / population_n,
                "sampling_weight": population_n / sample_n,
            }
        role_plans[role] = {
            "bucket": bucket,
            "population_total": sum(counts.values()),
            "target_sample_size": TARGETS[role],
            "minimum_per_nonempty_time_stratum": MINIMUMS[role],
            "sample_total": sum(x["sample_count"] for x in stratum_plan.values()),
            "strata": stratum_plan,
        }

    accessions = [x["accession"] for x in selected]
    if len(accessions) != len(set(accessions)):
        raise ValueError("duplicate_accession_across_probability_sample")
    issuer_ciks = [norm_cik(x.get("issuer_cik")) for x in selected]
    return selected, {
        "method": "stratified_simple_random_sampling_without_replacement_by_seeded_sha256_rank",
        "sampling_unit": "unique SEC accession-level Form 4 P/A filing",
        "seed": seed,
        "seed_sha256": hashlib.sha256(seed.encode("ascii")).hexdigest(),
        "probability_sample": True,
        "population_precision_estimate_authorized": True,
        "issuer_deduplicated": False,
        "time_strata": TIME_BANDS,
        "role_plans": role_plans,
        "selected_total": len(selected),
        "selected_count_by_role": dict(sorted(Counter(x["sample_role"] for x in selected).items())),
        "distinct_issuer_ciks": len(set(issuer_ciks)),
        "issuer_repeats_in_sample": len(issuer_ciks) - len(set(issuer_ciks)),
    }


def binary_sample_variance(successes: int, sample_n: int) -> float:
    if sample_n <= 1:
        return 0.0
    p = successes / sample_n
    return sample_n / (sample_n - 1) * p * (1.0 - p)


def estimate_role_bounds(
    role: str,
    role_plan: dict[str, Any],
    primary_results: list[dict[str, Any]],
) -> dict[str, Any]:
    role_rows = [x for x in primary_results if x.get("sample_role") == role]
    total_population = int(role_plan["population_total"])
    total_sample = int(role_plan["sample_total"])
    if total_population <= 0 or total_sample <= 0:
        return {
            "population_total": total_population,
            "sample_total": total_sample,
            "status": "NO_ELIGIBLE_FRAME",
        }

    lower_point = upper_point = 0.0
    lower_variance = upper_variance = worst_case_variance = 0.0
    total_observed = total_missing = total_positive = 0
    stratum_results = {}
    for label, frame in role_plan["strata"].items():
        population_n = int(frame["population_count"])
        sample_n = int(frame["sample_count"])
        rows = [x for x in role_rows if x.get("sampling_stratum") == label]
        if len(rows) != sample_n:
            raise ValueError(f"sample_count_mismatch:{role}:{label}")
        exact = [x for x in rows if x.get("primary_status") == EXACT_STATUS]
        missing = sample_n - len(exact)
        positives = sum(
            1 for x in exact if int(x.get("same_sentence_positive_row_count", 0)) > 0
        )
        lower_successes = positives
        upper_successes = positives + missing
        p_lower = lower_successes / sample_n
        p_upper = upper_successes / sample_n
        weight = population_n / total_population
        fpc = 1.0 - sample_n / population_n
        lower_point += weight * p_lower
        upper_point += weight * p_upper
        lower_sample_variance = binary_sample_variance(lower_successes, sample_n)
        upper_sample_variance = binary_sample_variance(upper_successes, sample_n)
        lower_variance += weight * weight * fpc * lower_sample_variance / sample_n
        upper_variance += weight * weight * fpc * upper_sample_variance / sample_n
        # Missing outcomes can make the within-stratum variance peak away from
        # either all-negative or all-positive nonresponse endpoint. Maximize over
        # every feasible integer positive count in [lower_successes, upper_successes].
        feasible_midpoints = {
            min(max(sample_n // 2, lower_successes), upper_successes),
            min(max((sample_n + 1) // 2, lower_successes), upper_successes),
        }
        worst_case_successes = max(
            feasible_midpoints,
            key=lambda k: binary_sample_variance(k, sample_n),
        )
        worst_case_sample_variance = binary_sample_variance(worst_case_successes, sample_n)
        worst_case_variance += weight * weight * fpc * worst_case_sample_variance / sample_n
        total_observed += len(exact)
        total_missing += missing
        total_positive += positives
        stratum_results[label] = {
            "population_count": population_n,
            "sample_count": sample_n,
            "exact_primary_matches": len(exact),
            "missing_or_quarantined": missing,
            "same_sentence_positive": positives,
            "nonresponse_lower_rate": p_lower,
            "nonresponse_upper_rate": p_upper,
            "worst_case_variance_successes": worst_case_successes,
            "worst_case_sample_variance": worst_case_sample_variance,
            "inclusion_probability": frame["inclusion_probability"],
            "sampling_weight": frame["sampling_weight"],
        }

    lower_se = lower_variance ** 0.5
    upper_se = upper_variance ** 0.5
    worst_case_se = worst_case_variance ** 0.5
    no_nonresponse = total_missing == 0
    return {
        "population_total": total_population,
        "sample_total": total_sample,
        "exact_primary_matches": total_observed,
        "missing_or_quarantined": total_missing,
        "same_sentence_positive": total_positive,
        "response_rate_unweighted": total_observed / total_sample,
        "point_estimate": lower_point if no_nonresponse else None,
        "point_estimate_available": no_nonresponse,
        "nonresponse_lower_bound": lower_point,
        "nonresponse_upper_bound": upper_point,
        "design_based_95pct_worst_case_interval": {
            "lower": max(0.0, lower_point - 1.96 * worst_case_se),
            "upper": min(1.0, upper_point + 1.96 * worst_case_se),
            "normal_approximation": True,
            "finite_population_correction": True,
            "variance_maximized_over_all_feasible_missing_outcomes": True,
        },
        "sampling_standard_error_lower_scenario": lower_se,
        "sampling_standard_error_upper_scenario": upper_se,
        "sampling_standard_error_worst_case": worst_case_se,
        "missing_treated_as": {
            "lower_scenario": "all missing or quarantined sampled filings are non-positive",
            "upper_scenario": "all missing or quarantined sampled filings are positive",
        },
        "strata": stratum_results,
    }


def summarize_results(sample_design: dict[str, Any], primary_results: list[dict[str, Any]]) -> dict[str, Any]:
    status_counts = Counter(x.get("primary_status", "MISSING") for x in primary_results)
    by_role = {}
    for role, plan in sample_design["role_plans"].items():
        rows = [x for x in primary_results if x.get("sample_role") == role]
        by_role[role] = {
            "primary_status_counts": dict(sorted(Counter(x.get("primary_status", "MISSING") for x in rows).items())),
            "context_labels": dict(sorted(Counter(
                x.get("primary_context_label", "PRIMARY_UNAVAILABLE")
                for x in rows if x.get("primary_status") == EXACT_STATUS
            ).items())),
            "plan_context_documents": sum(
                1 for x in rows if x.get("primary_status") == EXACT_STATUS and x.get("plan_context_mention")
            ),
            "compensation_context_documents": sum(
                1 for x in rows if x.get("primary_status") == EXACT_STATUS and x.get("compensation_context_mention")
            ),
            "population_rate_estimate": estimate_role_bounds(role, plan, primary_results),
        }
    return {
        "primary_status_counts": dict(sorted(status_counts.items())),
        "exact_bulk_primary_matches": status_counts.get(EXACT_STATUS, 0),
        "primary_fetch_or_parse_failures": status_counts.get("PRIMARY_FETCH_OR_PARSE_FAILED", 0),
        "primary_bulk_primary_quarantines": status_counts.get("QUARANTINE_BULK_PRIMARY_MISMATCH", 0),
        "by_role": by_role,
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

    all_filings: list[dict[str, Any]] = []
    archive_results: list[dict[str, Any]] = []
    for index, quarter in enumerate(quarters):
        if index:
            time.sleep(1.1)
        url = urls.get(quarter)
        if not url:
            raise ValueError(f"quarter_missing_from_live_SEC_listing:{quarter}")
        print(f"PHASE746_ARCHIVE_START {quarter}", flush=True)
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
        all_filings.extend(quarter_filings)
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
        })
        print(
            f"PHASE746_ARCHIVE_PASS {quarter} bytes={len(payload)} "
            f"filings={len(quarter_filings)} sha256={archive_sha}",
            flush=True,
        )
        del payload, quarter_filings

    selected, sample_design = select_probability_sample(all_filings)
    expected_total = sum(min(TARGETS[role], sample_design["role_plans"][role]["population_total"]) for role in BUCKETS)
    if len(selected) != expected_total or len(selected) < 500:
        raise ValueError(f"probability_sample_size_mismatch:{len(selected)}:{expected_total}")
    primary_results: list[dict[str, Any]] = []
    for index, filing in enumerate(selected):
        if index:
            time.sleep(1.1)
        print(
            f"PHASE746_PRIMARY_START {filing['quarter']} {filing['accession']} "
            f"role={filing['sample_role']} stratum={filing['sampling_stratum']}",
            flush=True,
        )
        item = p734.adjudicate_one(filing, user_agent)
        item.update({
            "sample_bucket": filing["sample_bucket"],
            "sampling_stratum": filing["sampling_stratum"],
            "population_stratum_count": filing["population_stratum_count"],
            "sample_stratum_count": filing["sample_stratum_count"],
            "inclusion_probability": filing["inclusion_probability"],
            "sampling_weight": filing["sampling_weight"],
            "sampling_rank_sha256": filing["sampling_rank_sha256"],
        })
        primary_results.append(item)
        print(
            f"PHASE746_PRIMARY_RESULT {filing['accession']} "
            f"{item.get('primary_status')} "
            f"same_sentence_rows={item.get('same_sentence_positive_row_count', 0)}",
            flush=True,
        )
        if item.get("primary_status") == "QUARANTINE_BULK_PRIMARY_MISMATCH":
            component_matches = item.get("bulk_primary_component_matches", {})
            failed_components = sorted(k for k, matched in component_matches.items() if not matched)
            print(
                f"PHASE746_MISMATCH_COMPONENTS {filing['accession']} "
                f"failed={','.join(failed_components) or 'UNREPORTED'}",
                flush=True,
            )

    primary_summary = summarize_results(sample_design, primary_results)
    print(
        "PHASE746_PRIMARY_SUMMARY "
        + json.dumps(primary_summary["primary_status_counts"], sort_keys=True),
        flush=True,
    )
    requested = len(primary_results)
    retrieved = primary_summary["exact_bulk_primary_matches"]
    quarantines = primary_summary["primary_bulk_primary_quarantines"]
    failed = primary_summary["primary_fetch_or_parse_failures"]
    status = (
        "PASS_PROBABILITY_SAMPLE_PRIMARY_ADJUDICATION"
        if retrieved >= requested * 0.95 and quarantines == 0 and requested >= 500
        else "INCOMPLETE_PROBABILITY_SAMPLE_PRIMARY_ADJUDICATION"
    )
    return {
        "phase": PHASE,
        "title": "SEC Form 4 full-history probability-sample primary-source adjudication",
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
        "sample_design": sample_design,
        "coverage": {
            "original_form4_p_a_accessions_across_83_quarters": sum(
                x["candidate_diagnostics"]["original_form4_p_a_accessions"] for x in archive_results
            ),
            "original_form4_p_a_rows_across_83_quarters": sum(
                x["candidate_diagnostics"]["original_form4_p_a_rows"] for x in archive_results
            ),
            "primary_documents_requested": requested,
            "primary_documents_retrieved_and_parsed": retrieved,
            "primary_fetch_or_parse_failures": failed,
            "primary_bulk_primary_quarantines": quarantines,
            "primary_summary": primary_summary,
        },
        "archives": archive_results,
        "primary_results": primary_results,
        "controls": {
            "probability_sample_design_used": True,
            "sampling_seed_committed_before_live_adjudication": True,
            "sampling_unit_is_accession_not_issuer": True,
            "issuer_deduplication_used": False,
            "sec_xsd_date_timezone_offsets_preserved_as_calendar_dates": True,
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
            "Use the probability-sample estimate only for accession-level source-semantic accuracy. "
            "Before any return test, resolve transaction-to-owner attribution, effective-dated "
            "issuer/security/class identity, historical F80 membership and conservative public-availability clocks."
        ),
    }


def _walk_keys(value: Any):
    if isinstance(value, dict):
        for key, child_value in value.items():
            yield str(key).lower()
            yield from _walk_keys(child_value)
    elif isinstance(value, list):
        for child_value in value:
            yield from _walk_keys(child_value)


def validate_result(result: dict[str, Any]) -> None:
    if result.get("phase") != PHASE:
        raise ValueError("wrong_phase")
    archives = result.get("archives", [])
    if len(archives) != 83 or not result.get("source", {}).get("all_83_archive_hashes_match_phase714"):
        raise ValueError("incomplete_or_changed_83_quarter_history")
    design = result.get("sample_design", {})
    if design.get("probability_sample") is not True:
        raise ValueError("probability_sample_required")
    if design.get("seed_sha256") != SEED_SHA256 or design.get("seed") != SEED:
        raise ValueError("sampling_seed_commitment_mismatch")
    if design.get("issuer_deduplicated") is not False:
        raise ValueError("issuer_deduplication_changes_sampling_frame")
    if design.get("population_precision_estimate_authorized") is not True:
        raise ValueError("probability_sample_estimator_not_authorized")
    selected = result.get("primary_results", [])
    coverage = result.get("coverage", {})
    requested = int(coverage.get("primary_documents_requested", 0))
    retrieved = int(coverage.get("primary_documents_retrieved_and_parsed", 0))
    if requested != len(selected) or requested < 500:
        raise ValueError("probability_sample_size_mismatch")
    if retrieved < requested * 0.95:
        raise ValueError("primary_document_response_rate_below_95_percent")
    if int(coverage.get("primary_bulk_primary_quarantines", 0)) != 0:
        raise ValueError("bulk_primary_mismatch_quarantine_present")
    accessions = [x.get("accession") for x in selected]
    if len(accessions) != len(set(accessions)):
        raise ValueError("duplicate_primary_accession")
    for row in selected:
        n = int(row.get("sample_stratum_count", 0))
        N = int(row.get("population_stratum_count", 0))
        pi = float(row.get("inclusion_probability", 0))
        weight = float(row.get("sampling_weight", 0))
        if n <= 0 or N < n or abs(pi - n / N) > 1e-12 or abs(weight - N / n) > 1e-12:
            raise ValueError("invalid_inclusion_probability_or_weight")
        if row.get("sample_role") not in BUCKETS:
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
    forbidden_keys = {
        "footnote_text", "sentence_text", "owner_name", "reporting_owner_name",
        "raw_xml", "raw_text", "transaction_price", "transaction_shares", "shares",
    }
    if forbidden_keys.intersection(set(_walk_keys(result))):
        raise ValueError("raw_text_owner_or_trade_size_persisted")
    if result.get("status") != "PASS_PROBABILITY_SAMPLE_PRIMARY_ADJUDICATION":
        raise ValueError("probability_sample_primary_adjudication_not_passed")


def persist_manifest_then_validate(result: dict[str, Any], output_path: Path) -> None:
    """Persist complete or incomplete metadata before acceptance checks can fail."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    validate_result(result)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not args.live:
        raise SystemExit("SEC requests require explicit --live")
    result = run_live()
    persist_manifest_then_validate(result, args.output)
    print(json.dumps({
        "phase": result["phase"],
        "status": result["status"],
        "sample_design": {
            "selected_total": result["sample_design"]["selected_total"],
            "selected_count_by_role": result["sample_design"]["selected_count_by_role"],
            "role_plans": result["sample_design"]["role_plans"],
        },
        "coverage": result["coverage"],
        "population_rate_estimates": {
            role: detail["population_rate_estimate"]
            for role, detail in result["coverage"]["primary_summary"]["by_role"].items()
        },
        "controls": result["controls"],
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
