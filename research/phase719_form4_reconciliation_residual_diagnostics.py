#!/usr/bin/env python3
"""Phase 719: field-level diagnosis of Phase 718 SEC Form 4 primary-source residuals.

Only the 67 accession-level residuals from the Phase 718 deterministic sample are
re-fetched. The 12 original quarterly bulk archives are re-hashed and re-parsed to
reconstruct the exact source rows. The output contains metadata, normalized-field
match flags and counts only; no owner names, raw XML, footnote prose or transaction
values are persisted. This is a source-reconciliation phase, not an alpha test.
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
from research import phase718_form4_primary_filing_adjudication as p718

PHASE = 719
EXPECTED_TARGETS = 67


def now_utc() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def load_manifest(path: str) -> dict[str, Any]:
    manifest = json.loads(Path(path).read_text(encoding="utf-8"))
    validate_manifest(manifest)
    return manifest


def candidate_with_selected_reasons(
    candidate: dict[str, Any],
    selected_item: dict[str, Any],
    manifest_reasons: list[str],
) -> dict[str, Any]:
    selected_reasons = list(selected_item.get("sample_reasons", []))
    if selected_reasons != manifest_reasons:
        raise ValueError("phase718_deterministic_sample_reason_drift")
    enriched = dict(candidate)
    enriched["sample_reasons"] = selected_reasons
    return enriched


def validate_manifest(manifest: dict[str, Any]) -> None:
    if manifest.get("phase") != PHASE or manifest.get("source_phase") != 718:
        raise ValueError("invalid_phase719_target_manifest")
    if manifest.get("expected_phase718_sample_size") != 170:
        raise ValueError("phase718_sample_size_manifest_mismatch")
    if manifest.get("expected_row_matches") != 116:
        raise ValueError("phase718_row_match_manifest_mismatch")
    if manifest.get("expected_footnote_reference_matches") != 114:
        raise ValueError("phase718_footnote_match_manifest_mismatch")
    if manifest.get("expected_row_mismatches") != 54:
        raise ValueError("phase718_row_mismatch_manifest_mismatch")
    if manifest.get("expected_footnote_reference_mismatches") != 56:
        raise ValueError("phase718_footnote_mismatch_manifest_mismatch")
    targets = manifest.get("targets")
    if not isinstance(targets, list) or len(targets) != EXPECTED_TARGETS:
        raise ValueError("phase719_target_count_mismatch")
    accessions = [x[1] for x in targets if isinstance(x, list) and len(x) == 5]
    if len(accessions) != EXPECTED_TARGETS or len(accessions) != len(set(accessions)):
        raise ValueError("phase719_target_accession_duplicate_or_shape_error")
    row_mismatches = sum(not bool(x[2]) for x in targets)
    ref_mismatches = sum(not bool(x[3]) for x in targets)
    if row_mismatches != 54 or ref_mismatches != 56:
        raise ValueError("phase719_target_union_counts_mismatch")
    if len(set(x[0] for x in targets)) > len(p718.SAMPLE_QUARTERS):
        raise ValueError("phase719_target_quarter_unexpected")
    for quarter, accession, row_match, ref_match, reasons in targets:
        if quarter not in p718.SAMPLE_QUARTERS or not isinstance(reasons, list):
            raise ValueError("phase719_target_quarter_or_reason_invalid")
        if not isinstance(row_match, bool) or not isinstance(ref_match, bool):
            raise ValueError("phase719_prior_match_flag_invalid")


def summarize(
    manifest: dict[str, Any],
    listing_meta: dict[str, Any],
    quarter_results: list[dict[str, Any]],
    selected_count: int,
    results: list[dict[str, Any]],
) -> dict[str, Any]:
    retrieved = [x for x in results if x.get("xml_parse_status") == "PASS" and isinstance(x.get("comparison"), dict)]
    comparisons = [x["comparison"] for x in retrieved]
    field_names = list(p718.FIELD_NAMES)
    numeric_diagnostics = [x.get("numeric_precision_diagnostics", {}) for x in comparisons]
    def median_or_none(values: list[float]) -> float | None:
        ordered = sorted(values)
        if not ordered:
            return None
        middle = len(ordered) // 2
        if len(ordered) % 2:
            return round(ordered[middle], 12)
        return round((ordered[middle - 1] + ordered[middle]) / 2, 12)
    def numeric_field_summary(field: str, places: tuple[int, ...]) -> dict[str, Any]:
        prefix = field
        diff_summaries = [x.get(f"{prefix}_sorted_abs_diff_summary", {}) for x in numeric_diagnostics]
        medians = [x["median"] for x in diff_summaries if x.get("median") is not None]
        maxima = [x["max"] for x in diff_summaries if x.get("max") is not None]
        return {
            "exact_group_matches": sum(x.get(f"{prefix}_exact_group_matches", 0) for x in numeric_diagnostics),
            "group_mismatches": sum(x.get(f"{prefix}_group_mismatches", 0) for x in numeric_diagnostics),
            "rounding_group_matches_by_dp": {
                str(dp): sum(x.get(f"{prefix}_rounding_group_matches_by_dp", {}).get(str(dp), 0) for x in numeric_diagnostics)
                for dp in places
            },
            "sorted_abs_diff_value_count": sum(x.get("count", 0) for x in diff_summaries),
            "median_of_accession_medians": median_or_none(medians),
            "max_of_accession_maxima": max(maxima) if maxima else None,
        }
    numeric_summary = {
        "accessions_with_matching_non_numeric_key_multisets": sum(
            x.get("non_numeric_key_multiset_match") is True for x in numeric_diagnostics
        ),
        "non_numeric_key_groups_compared": sum(x.get("groups_compared", 0) for x in numeric_diagnostics),
        "price": numeric_field_summary("price", (0, 2, 3, 4, 6)),
        "shares": numeric_field_summary("shares", (0, 2, 4, 6)),
    }
    mismatch_counts = Counter(
        field for comp in comparisons for field in comp.get("bulk_xml_field_mismatch_names", [])
    )
    xml_only_counts = Counter()
    unmapped_counts = Counter()
    for comp in comparisons:
        xml_only_counts.update(comp.get("xml_only_footnote_reference_counts", {}))
        unmapped_counts.update(comp.get("unmapped_xml_footnote_reference_counts", {}))
    after_filing = [x for x in retrieved if "AFTER_FILING_DATE" in x.get("sample_reasons", [])]
    summary = {
        "phase718_original_sample_size": manifest["expected_phase718_sample_size"],
        "phase719_diagnostic_targets": len(manifest["targets"]),
        "phase719_targets_retrieved_and_parsed": len(retrieved),
        "phase719_retrieval_or_parse_failures": len(results) - len(retrieved),
        "phase718_prior_row_matches_within_target_union": sum(bool(x[2]) for x in manifest["targets"]),
        "phase718_prior_row_mismatches_within_target_union": sum(not bool(x[2]) for x in manifest["targets"]),
        "phase718_prior_footnote_matches_within_target_union": sum(bool(x[3]) for x in manifest["targets"]),
        "phase718_prior_footnote_mismatches_within_target_union": sum(not bool(x[3]) for x in manifest["targets"]),
        "rechecked_exact_row_fingerprint_matches": sum(c.get("bulk_xml_row_fingerprint_multiset_match") is True for c in comparisons),
        "rechecked_exact_row_fingerprint_mismatches": sum(c.get("bulk_xml_row_fingerprint_multiset_match") is False for c in comparisons),
        "rechecked_exact_footnote_reference_matches": sum(c.get("bulk_xml_footnote_reference_multiset_match") is True for c in comparisons),
        "rechecked_exact_footnote_reference_field_id_matches": sum(c.get("bulk_xml_footnote_reference_field_id_multiset_match") is True for c in comparisons),
        "rechecked_all_individual_field_multisets_match": sum(c.get("all_individual_field_multisets_match") is True for c in comparisons),
        "individual_field_multiset_matches": {
            name: sum(c.get("bulk_xml_field_multiset_match", {}).get(name) is True for c in comparisons)
            for name in field_names
        },
        "individual_field_multiset_mismatches": dict(sorted(mismatch_counts.items())),
        "numeric_precision_diagnostics": numeric_summary,
        "xml_only_footnote_reference_counts": dict(sorted(xml_only_counts.items())),
        "unmapped_xml_footnote_reference_counts": dict(sorted(unmapped_counts.items())),
        "unmapped_xml_footnote_reference_total": sum(unmapped_counts.values()),
        "bucket_changed_on_primary_xml": sum(c.get("bucket_changed_on_primary_xml") is True for c in comparisons),
        "after_filing_anomaly_targets_rechecked": len(after_filing),
        "after_filing_date_count_matches_in_rechecked_targets": sum(c.get("after_filing_date_count_match") is True for c in (x["comparison"] for x in after_filing)),
        "after_filing_anomalies_confirmed_by_date_count": sum(c.get("after_filing_anomaly_confirmed_in_primary_xml") is True for c in (x["comparison"] for x in after_filing)),
        "after_filing_row_identity_reconciled": sum(c.get("after_filing_row_identity_reconciled") is True for c in (x["comparison"] for x in after_filing)),
        "phase718_original_after_filing_sample": manifest["expected_after_filing_anomaly_sample"],
        "phase718_original_after_filing_date_count_matches": manifest["expected_after_filing_date_count_matches"],
        "open_market_transaction_field_mentions": sum(c.get("primary_xml_open_market_transaction_field_mention") is True for c in comparisons),
        "open_market_context_field_mentions": sum(c.get("primary_xml_open_market_context_field_mention") is True for c in comparisons),
        "private_transaction_field_mentions": sum(c.get("primary_xml_private_transaction_field_mention") is True for c in comparisons),
        "private_context_field_mentions": sum(c.get("primary_xml_private_context_field_mention") is True for c in comparisons),
        "remarks_open_market_mentions": sum(c.get("primary_xml_remarks_open_market_mention") is True for c in comparisons),
        "remarks_private_mentions": sum(c.get("primary_xml_remarks_private_mention") is True for c in comparisons),
        "issuer_cik_matches": sum(c.get("issuer_cik_match") is True for c in comparisons),
        "reporting_owner_count_matches": sum(c.get("reporting_owner_count_match") is True for c in comparisons),
        "selected_sample_count_reconstructed": selected_count,
    }
    hashes_match = all(x.get("archive_sha256_matches_phase714") is True for x in quarter_results)
    archives_pass = len(quarter_results) == len(p718.SAMPLE_QUARTERS) and all(x.get("download_status") == "PASS" for x in quarter_results)
    full_targets = len(retrieved) == len(manifest["targets"])
    identity_pass = (
        summary["issuer_cik_matches"] == len(manifest["targets"])
        and summary["reporting_owner_count_matches"] == len(manifest["targets"])
    )
    status = (
        "PASS_FIELD_LEVEL_DIAGNOSTIC_COMPLETED"
        if hashes_match and archives_pass and selected_count == 170 and full_targets and identity_pass
        else "REVIEW_REQUIRED_PHASE719_COVERAGE_OR_IDENTITY_GAP"
    )
    return {
        "phase": PHASE,
        "title": "SEC Form 4 Phase 718 primary-source reconciliation residual diagnosis",
        "generated_utc": now_utc(),
        "status": status,
        "source": {
            "listing_snapshot": listing_meta,
            "quarter_count": len(quarter_results),
            "archive_bytes": sum(x.get("archive_bytes", 0) for x in quarter_results),
            "archives_match_phase714_hash_catalog": hashes_match,
            "raw_archives_persisted": False,
            "raw_submission_persisted": False,
            "raw_xml_persisted": False,
            "raw_footnote_or_remarks_text_persisted": False,
            "reporting_owner_names_persisted": False,
        },
        "summary": summary,
        "quarters": quarter_results,
        "sample": results,
        "controls": {
            "p_code_treated_as_open_market_proof": False,
            "footnote_mentions_treated_as_truth_or_polarity": False,
            "remarks_mentions_treated_as_truth_or_polarity": False,
            "transaction_date_used_as_public_availability": False,
            "acceptance_datetime_treated_as_exact_first_public_receipt": False,
            "multi_owner_transactions_attributed_to_individual_owner": False,
            "historical_f80_membership_inferred_from_current_symbol": False,
            "returns_tested": False,
            "alpha_tested": False,
            "chronological_oos_tested": False,
            "bootstrap_loo_tested": False,
            "holdout_used": False,
            "signal_promoted": False,
            "production_changed": False,
            "f80_baseline_frozen": True,
            "data_spend_usd": 0,
        },
    }


def run_live(hash_catalog_path: str, target_manifest_path: str) -> dict[str, Any]:
    from research.phase614_sec_13f_first_seen_capture import configure_sec_user_agent

    user_agent = configure_sec_user_agent()
    manifest = load_manifest(target_manifest_path)
    catalog = json.loads(Path(hash_catalog_path).read_text(encoding="utf-8"))
    expected_hashes = p717.validate_phase714_hash_catalog(catalog)
    html, listing_meta = p714.fetch_listing(user_agent)
    links = p714.parse_archive_links(html, require_full=True)
    url_map = dict(links)
    p713.SAMPLE_URLS = url_map

    quarter_results = []
    candidates_by_quarter: dict[str, dict[str, dict[str, Any]]] = {}
    required_quarters = sorted({x[0] for x in manifest["targets"]}, key=p718.SAMPLE_QUARTERS.index)
    for index, quarter in enumerate(required_quarters):
        if index:
            time.sleep(1.1)
        if quarter not in url_map or quarter not in expected_hashes:
            raise ValueError(f"target_quarter_missing_from_listing_or_catalog:{quarter}")
        payload, meta = p713.download_archive(quarter, url_map[quarter], user_agent)
        digest = hashlib.sha256(payload).hexdigest()
        matches = digest == expected_hashes[quarter]
        if not matches:
            raise ValueError(f"phase714_archive_hash_drift:{quarter}")
        candidates = p718.build_accession_candidates(quarter, payload)
        candidates_by_quarter[quarter] = candidates
        quarter_results.append({
            "quarter": quarter,
            "url": url_map[quarter],
            "download_status": "PASS",
            "http_status": meta.get("http_status"),
            "archive_bytes": len(payload),
            "archive_sha256": digest,
            "phase714_sha256": expected_hashes[quarter],
            "archive_sha256_matches_phase714": matches,
            "candidate_accessions": len(candidates),
            "candidate_pa_rows": sum(x["bulk_pa_rows"] for x in candidates.values()),
        })
        print(f"PHASE719_ARCHIVE_PASS {quarter} hash_match={matches}", flush=True)

    selected = p718.select_sample(candidates_by_quarter)
    selected_by_accession = {x["accession"]: x for x in selected}
    selected_accessions = set(selected_by_accession)
    target_accessions = {x[1] for x in manifest["targets"]}
    if len(selected) != manifest["expected_phase718_sample_size"]:
        raise ValueError(f"phase718_deterministic_sample_size_changed:{len(selected)}")
    if not target_accessions.issubset(selected_accessions):
        raise ValueError("phase719_target_not_in_reconstructed_phase718_sample")

    results = []
    for index, target in enumerate(manifest["targets"]):
        quarter, accession, old_row_match, old_ref_match, reasons = target
        candidate = candidates_by_quarter[quarter].get(accession)
        if candidate is None:
            raise ValueError(f"phase719_target_accession_missing_from_bulk:{accession}")
        candidate = candidate_with_selected_reasons(
            candidate, selected_by_accession[accession], reasons
        )
        if index:
            time.sleep(0.20)
        result = p718.adjudicate_sample(candidate, user_agent)
        result["phase718_prior_row_match"] = bool(old_row_match)
        result["phase718_prior_footnote_reference_match"] = bool(old_ref_match)
        result["diagnostic_required"] = True
        results.append(result)
        print(
            f"PHASE719_PRIMARY {quarter} {accession} "
            f"status={result.get('xml_parse_status', result.get('retrieval_or_parse_status'))}",
            flush=True,
        )

    result = summarize(manifest, listing_meta, quarter_results, len(selected), results)
    validate_result(result, manifest)
    return result


def validate_result(result: dict[str, Any], manifest: dict[str, Any]) -> None:
    if result.get("phase") != PHASE:
        raise ValueError("wrong_phase")
    if result.get("source", {}).get("quarter_count") != len({x[0] for x in manifest["targets"]}):
        raise ValueError("target_archive_coverage_incomplete")
    if result.get("summary", {}).get("phase719_diagnostic_targets") != EXPECTED_TARGETS:
        raise ValueError("target_count_not_preserved")
    forbidden = (
        "p_code_treated_as_open_market_proof",
        "footnote_mentions_treated_as_truth_or_polarity",
        "remarks_mentions_treated_as_truth_or_polarity",
        "transaction_date_used_as_public_availability",
        "acceptance_datetime_treated_as_exact_first_public_receipt",
        "multi_owner_transactions_attributed_to_individual_owner",
        "historical_f80_membership_inferred_from_current_symbol",
        "returns_tested", "alpha_tested", "chronological_oos_tested",
        "bootstrap_loo_tested", "holdout_used", "signal_promoted", "production_changed",
    )
    if any(result.get("controls", {}).get(key) for key in forbidden):
        raise ValueError("research_guardrail_violation")
    if not result.get("controls", {}).get("f80_baseline_frozen"):
        raise ValueError("baseline_not_frozen")
    if result.get("controls", {}).get("data_spend_usd") != 0:
        raise ValueError("data_spend_guardrail_violation")
    serialized = json.dumps(result, sort_keys=True).lower()
    for forbidden_text in ('"footnote_text":', '"remarks_text":', '"reporting_owner_name":'):
        if forbidden_text in serialized:
            raise ValueError("raw_or_personal_text_persisted")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--hash-catalog", required=True)
    parser.add_argument("--target-manifest", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    if not args.live:
        raise SystemExit("Phase 719 requires explicit --live")
    result = run_live(args.hash_catalog, args.target_manifest)
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    Path(args.output).write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "phase": result["phase"], "status": result["status"],
        "summary": result["summary"],
    }, sort_keys=True))
    if result["status"] != "PASS_FIELD_LEVEL_DIAGNOSTIC_COMPLETED":
        raise SystemExit(2)


if __name__ == "__main__":
    main()
