#!/usr/bin/env python3
"""Phase 721: precision-aware SEC Form 4 bulk-to-primary reconciliation.

The Phase 718/719 exact fingerprint included price and share precision that the
SEC bulk tables may round relative to the primary XML. This phase rechecks the
same 67 residual accessions plus seven exact-match after-filing controls. It
compares stable non-numeric row keys, numeric row multisets at two decimals,
and footnote references grouped by stable row key. It persists metadata and
counts only; no values, footnote IDs/text, XML, submissions, or owner names.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import time
from collections import Counter
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path
from typing import Any

from research import phase713_sec_form4_bulk_six_quarter_audit as p713
from research import phase714_sec_form4_full_quarter_census as p714
from research import phase717_form4_purchase_footnote_semantics_census as p717
from research import phase718_form4_primary_filing_adjudication as p718

PHASE = 721
EXPECTED_SAMPLE = 170
EXPECTED_RESIDUALS = 67
EXPECTED_CONTROLS = 7
EXPECTED_TARGETS = EXPECTED_RESIDUALS + EXPECTED_CONTROLS
EXPECTED_AFTER_FILING = 15
NON_NUMERIC_FIELDS = (
    "transaction_date", "transaction_code", "acquired_disposed",
    "security_title", "direct_indirect",
)
ROUNDING_PLACES = 2


def now_utc() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def load_manifest(path: str) -> dict[str, Any]:
    manifest = json.loads(Path(path).read_text(encoding="utf-8"))
    validate_manifest(manifest)
    return manifest


def validate_manifest(manifest: dict[str, Any]) -> None:
    if manifest.get("phase") != PHASE or manifest.get("source_phase") != 719:
        raise ValueError("invalid_phase721_manifest")
    targets = manifest.get("targets")
    if not isinstance(targets, list) or len(targets) != EXPECTED_TARGETS:
        raise ValueError("phase721_target_count_mismatch")
    accessions = []
    after_filing = 0
    for item in targets:
        if not isinstance(item, list) or len(item) != 5:
            raise ValueError("phase721_target_shape_invalid")
        quarter, accession, old_row_match, old_ref_match, reasons = item
        if quarter not in p718.SAMPLE_QUARTERS or not isinstance(accession, str):
            raise ValueError("phase721_target_quarter_or_accession_invalid")
        if not isinstance(old_row_match, bool) or not isinstance(old_ref_match, bool):
            raise ValueError("phase721_prior_match_flags_invalid")
        if not isinstance(reasons, list):
            raise ValueError("phase721_target_reasons_invalid")
        accessions.append(accession)
        if "AFTER_FILING_DATE" in reasons:
            after_filing += 1
    residual_accessions = manifest.get("residual_accessions", [])
    control_accessions = manifest.get("control_accessions", [])
    if len(residual_accessions) != EXPECTED_RESIDUALS or len(set(residual_accessions)) != EXPECTED_RESIDUALS:
        raise ValueError("phase721_residual_accession_manifest_mismatch")
    if len(control_accessions) != EXPECTED_CONTROLS or len(set(control_accessions)) != EXPECTED_CONTROLS:
        raise ValueError("phase721_control_accession_manifest_mismatch")
    if set(residual_accessions) & set(control_accessions):
        raise ValueError("phase721_target_strata_overlap")
    if set(accessions) != set(residual_accessions) | set(control_accessions):
        raise ValueError("phase721_target_strata_do_not_cover_sample")
    if len(set(accessions)) != EXPECTED_TARGETS:
        raise ValueError("phase721_duplicate_accession")
    if after_filing != EXPECTED_AFTER_FILING:
        raise ValueError("phase721_after_filing_sample_mismatch")
    if manifest.get("expected_phase718_sample_size") != EXPECTED_SAMPLE:
        raise ValueError("phase721_phase718_sample_size_mismatch")


def stable_non_numeric_key(row: dict[str, Any]) -> tuple[str, ...]:
    fields = row.get("normalized_fields", {})
    return tuple(str(fields.get(name, "") or "") for name in NON_NUMERIC_FIELDS)


def round_decimal_token(value: Any, places: int = ROUNDING_PLACES) -> str:
    token = str(value or "").strip()
    if not token:
        return "<BLANK>"
    try:
        number = Decimal(token)
    except InvalidOperation as exc:
        raise ValueError("invalid_numeric_token") from exc
    if not number.is_finite():
        raise ValueError("non_finite_numeric_token")
    quantum = Decimal("1").scaleb(-places)
    return format(number.quantize(quantum, rounding=ROUND_HALF_UP), "f")


def precision_row_key(row: dict[str, Any]) -> tuple[str, ...]:
    fields = row.get("normalized_fields", {})
    return (
        *stable_non_numeric_key(row),
        round_decimal_token(fields.get("shares")),
        round_decimal_token(fields.get("price")),
    )


def stable_key_counter(rows: list[dict[str, Any]]) -> Counter[tuple[str, ...]]:
    return Counter(stable_non_numeric_key(row) for row in rows)


def precision_row_counter(rows: list[dict[str, Any]]) -> Counter[tuple[str, ...]]:
    return Counter(precision_row_key(row) for row in rows)


def stable_reference_counter(rows: list[dict[str, Any]], source: str) -> Counter[tuple[tuple[str, ...], str, str]]:
    result: Counter[tuple[tuple[str, ...], str, str]] = Counter()
    for row in rows:
        key = stable_non_numeric_key(row)
        for ref in row.get("refs", []):
            if source == "bulk":
                field, footnote_id = ref
            else:
                field = str(ref.get("bulk_field", "UNMAPPED_XML_FIELD"))
                if field == "UNMAPPED_XML_FIELD":
                    field = field + ":" + str(ref.get("xml_field_path", ""))
                elif field.startswith("XML_ONLY_FIELD:"):
                    field = field
                footnote_id = str(ref.get("footnote_id", ""))
            if footnote_id:
                result[(key, field, footnote_id)] += 1
    return result


def after_filing_rows(rows: list[dict[str, Any]], filing_date: str) -> list[dict[str, Any]]:
    return [
        row for row in rows
        if row.get("transaction_date") and filing_date
        and row["transaction_date"] > filing_date
    ]


def compare_precision_aware(candidate: dict[str, Any], primary: dict[str, Any]) -> dict[str, Any]:
    bulk_rows = candidate["bulk_rows"]
    xml_rows = primary["p_a_rows"]
    bulk_stable = stable_key_counter(bulk_rows)
    xml_stable = stable_key_counter(xml_rows)
    bulk_precision = precision_row_counter(bulk_rows)
    xml_precision = precision_row_counter(xml_rows)
    bulk_refs = stable_reference_counter(bulk_rows, "bulk")
    xml_refs = stable_reference_counter(xml_rows, "xml")
    bulk_field_ids = candidate.get("bulk_ref_field_id_counter") or Counter()
    xml_field_ids = primary.get("bulk_field_reference_field_id_counter") or Counter()
    bulk_after = after_filing_rows(bulk_rows, candidate["filing_date"])
    xml_after = after_filing_rows(xml_rows, candidate["filing_date"])
    bulk_after_precision = precision_row_counter(bulk_after)
    xml_after_precision = precision_row_counter(xml_after)
    numeric = p718.numeric_precision_diagnostics(bulk_rows, xml_rows)
    xml_bucket = p718.bucket_from_flags(
        bool(primary.get("bulk_field_reference_counter"))
        or bool(primary.get("xml_only_field_reference_counter"))
        or bool(primary.get("unmapped_xml_field_reference_counter")),
        primary["all_flags"],
    )
    return {
        "bulk_row_count": len(bulk_rows),
        "primary_xml_row_count": len(xml_rows),
        "row_count_match": len(bulk_rows) == len(xml_rows),
        "non_numeric_row_key_multiset_match": bulk_stable == xml_stable,
        "precision_aware_row_multiset_match_2dp": bulk_precision == xml_precision,
        "precision_aware_rounding_places": ROUNDING_PLACES,
        "exact_full_fingerprint_match_secondary": (
            Counter(tuple(x["fingerprint"]) for x in bulk_rows)
            == Counter(tuple(x["fingerprint"]) for x in xml_rows)
        ),
        "non_numeric_key_groups": len(bulk_stable),
        "stable_key_footnote_reference_multiset_match": bulk_refs == xml_refs,
        "stable_key_footnote_reference_instances_bulk": sum(bulk_refs.values()),
        "stable_key_footnote_reference_instances_primary": sum(xml_refs.values()),
        "mapped_footnote_field_id_multiset_match": bulk_field_ids == xml_field_ids,
        "mapped_footnote_field_id_instances_bulk": sum(bulk_field_ids.values()),
        "mapped_footnote_field_id_instances_primary": sum(xml_field_ids.values()),
        "unmapped_xml_footnote_reference_count": sum(primary.get("unmapped_xml_field_reference_counter", {}).values()),
        "xml_only_footnote_reference_count": sum(primary.get("xml_only_field_reference_counter", {}).values()),
        "numeric_precision_diagnostics": numeric,
        "bulk_after_filing_rows": len(bulk_after),
        "primary_after_filing_rows": len(xml_after),
        "after_filing_date_count_match": len(bulk_after) == len(xml_after),
        "after_filing_precision_aware_row_multiset_match_2dp": bulk_after_precision == xml_after_precision,
        "bulk_bucket": candidate["bulk_bucket"],
        "primary_xml_bucket": xml_bucket,
        "bucket_changed_on_primary_xml": xml_bucket != candidate["bulk_bucket"],
        "issuer_cik_match": primary["issuer_cik"] == candidate["issuer_cik"],
        "issuer_symbol_match": (
            primary["issuer_symbol"] == candidate["issuer_symbol"]
            if primary["issuer_symbol"] and candidate["issuer_symbol"] else None
        ),
        "reporting_owner_count_match": primary["owner_count"] == candidate["owner_count"],
        "primary_open_market_transaction_field_mention": bool(primary["transaction_field_flags"].get("open_market_mention")),
        "primary_open_market_context_field_mention": bool(primary["context_field_flags"].get("open_market_mention")),
        "primary_private_transaction_field_mention": bool(primary["transaction_field_flags"].get("private_purchase_or_placement_mention")),
        "primary_private_context_field_mention": bool(primary["context_field_flags"].get("private_purchase_or_placement_mention")),
        "primary_remarks_open_market_mention": bool(primary["remarks_flags"].get("open_market_mention")),
        "primary_remarks_private_mention": bool(primary["remarks_flags"].get("private_purchase_or_placement_mention")),
        "unique_footnote_text_hash_count": len(primary["unique_footnote_text_hashes"]),
    }


def summarize(manifest: dict[str, Any], listing_meta: dict[str, Any],
              quarter_results: list[dict[str, Any]], selected_count: int,
              results: list[dict[str, Any]]) -> dict[str, Any]:
    retrieved = [x for x in results if x.get("xml_parse_status") == "PASS" and isinstance(x.get("comparison"), dict)]
    comparisons = [x["comparison"] for x in retrieved]
    after = [x for x in retrieved if "AFTER_FILING_DATE" in x.get("sample_reasons", [])]
    numeric = [x.get("comparison", {}).get("numeric_precision_diagnostics", {}) for x in retrieved]
    price_max = [x.get("price_sorted_abs_diff_summary", {}).get("max") for x in numeric if x.get("price_sorted_abs_diff_summary", {}).get("max") is not None]
    shares_max = [x.get("shares_sorted_abs_diff_summary", {}).get("max") for x in numeric if x.get("shares_sorted_abs_diff_summary", {}).get("max") is not None]
    status_checks = {
        "all_archives_hash_match": len(quarter_results) == len(p718.SAMPLE_QUARTERS) and all(x.get("archive_sha256_matches_phase714") is True for x in quarter_results),
        "sample_reconstructed": selected_count == EXPECTED_SAMPLE,
        "all_targets_retrieved": len(retrieved) == EXPECTED_TARGETS,
        "issuer_identity_matches": sum(c.get("issuer_cik_match") is True for c in comparisons) == EXPECTED_TARGETS,
        "owner_counts_match": sum(c.get("reporting_owner_count_match") is True for c in comparisons) == EXPECTED_TARGETS,
        "non_numeric_row_keys_match": sum(c.get("non_numeric_row_key_multiset_match") is True for c in comparisons) == EXPECTED_TARGETS,
        "precision_aware_rows_match_2dp": sum(c.get("precision_aware_row_multiset_match_2dp") is True for c in comparisons) == EXPECTED_TARGETS,
        "stable_key_footnote_refs_match": sum(c.get("stable_key_footnote_reference_multiset_match") is True for c in comparisons) == EXPECTED_TARGETS,
        "mapped_footnote_field_ids_match": sum(c.get("mapped_footnote_field_id_multiset_match") is True for c in comparisons) == EXPECTED_TARGETS,
        "buckets_unchanged": sum(c.get("bucket_changed_on_primary_xml") is False for c in comparisons) == EXPECTED_TARGETS,
        "no_unmapped_or_xml_only_fields": sum(c.get("unmapped_xml_footnote_reference_count", 0) + c.get("xml_only_footnote_reference_count", 0) for c in comparisons) == 0,
        "all_after_filing_dates_match": len(after) == EXPECTED_AFTER_FILING and all(c["comparison"].get("after_filing_date_count_match") is True for c in after),
        "all_after_filing_rows_match_2dp": len(after) == EXPECTED_AFTER_FILING and all(c["comparison"].get("after_filing_precision_aware_row_multiset_match_2dp") is True for c in after),
    }
    status = "PASS_PRECISION_AWARE_PRIMARY_RECONCILIATION" if all(status_checks.values()) else "REVIEW_REQUIRED_PRECISION_AWARE_RECONCILIATION"
    return {
        "phase": PHASE,
        "title": "SEC Form 4 precision-aware bulk-to-primary reconciliation",
        "generated_utc": now_utc(),
        "status": status,
        "source": {
            "listing_snapshot": listing_meta,
            "quarter_count": len(quarter_results),
            "archive_bytes": sum(x.get("archive_bytes", 0) for x in quarter_results),
            "archives_match_phase714_hash_catalog": status_checks["all_archives_hash_match"],
            "raw_archives_persisted": False,
            "raw_submission_persisted": False,
            "raw_xml_persisted": False,
            "raw_footnote_ids_or_text_persisted": False,
            "reporting_owner_names_persisted": False,
        },
        "summary": {
            "phase718_sample_reconstructed": selected_count,
            "phase719_residual_targets_rechecked": len(manifest["residual_accessions"]),
            "phase718_exact_match_controls_rechecked": len(manifest["control_accessions"]),
            "targets": len(manifest["targets"]),
            "retrieved_and_parsed": len(retrieved),
            "retrieval_or_parse_failures": len(results) - len(retrieved),
            "issuer_cik_matches": sum(c.get("issuer_cik_match") is True for c in comparisons),
            "reporting_owner_count_matches": sum(c.get("reporting_owner_count_match") is True for c in comparisons),
            "non_numeric_row_key_multiset_matches": sum(c.get("non_numeric_row_key_multiset_match") is True for c in comparisons),
            "precision_aware_row_multiset_matches_2dp": sum(c.get("precision_aware_row_multiset_match_2dp") is True for c in comparisons),
            "exact_full_fingerprint_matches_secondary": sum(c.get("exact_full_fingerprint_match_secondary") is True for c in comparisons),
            "stable_key_footnote_reference_multiset_matches": sum(c.get("stable_key_footnote_reference_multiset_match") is True for c in comparisons),
            "mapped_footnote_field_id_multiset_matches": sum(c.get("mapped_footnote_field_id_multiset_match") is True for c in comparisons),
            "unmapped_xml_footnote_references": sum(c.get("unmapped_xml_footnote_reference_count", 0) for c in comparisons),
            "xml_only_footnote_references": sum(c.get("xml_only_footnote_reference_count", 0) for c in comparisons),
            "bucket_changed_on_primary_xml": sum(c.get("bucket_changed_on_primary_xml") is True for c in comparisons),
            "after_filing_targets": len(after),
            "after_filing_date_count_matches": sum(c.get("after_filing_date_count_match") is True for c in (x["comparison"] for x in after)),
            "after_filing_precision_aware_row_multiset_matches_2dp": sum(c.get("after_filing_precision_aware_row_multiset_match_2dp") is True for c in (x["comparison"] for x in after)),
            "price_sorted_abs_difference_max": max(price_max) if price_max else None,
            "shares_sorted_abs_difference_max": max(shares_max) if shares_max else None,
            "status_checks": status_checks,
            "primary_open_market_transaction_field_mentions": sum(c.get("primary_open_market_transaction_field_mention") is True for c in comparisons),
            "primary_open_market_context_field_mentions": sum(c.get("primary_open_market_context_field_mention") is True for c in comparisons),
            "primary_private_transaction_field_mentions": sum(c.get("primary_private_transaction_field_mention") is True for c in comparisons),
            "primary_private_context_field_mentions": sum(c.get("primary_private_context_field_mention") is True for c in comparisons),
            "primary_remarks_open_market_mentions": sum(c.get("primary_remarks_open_market_mention") is True for c in comparisons),
            "primary_remarks_private_mentions": sum(c.get("primary_remarks_private_mention") is True for c in comparisons),
        },
        "quarters": quarter_results,
        "sample": results,
        "controls": {
            "exact_two_decimal_equivalence_claimed_as_full_precision_identity": False,
            "stable_key_footnote_match_claimed_as_unique_transaction_owner_attribution": False,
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
    url_map = dict(p714.parse_archive_links(html, require_full=True))
    p713.SAMPLE_URLS = url_map
    required_quarters = list(p718.SAMPLE_QUARTERS)
    quarter_results = []
    candidates_by_quarter: dict[str, dict[str, dict[str, Any]]] = {}
    for index, quarter in enumerate(required_quarters):
        if index:
            time.sleep(1.1)
        if quarter not in url_map or quarter not in expected_hashes:
            raise ValueError(f"target_quarter_missing_from_listing_or_catalog:{quarter}")
        payload, meta = p713.download_archive(quarter, url_map[quarter], user_agent)
        digest = hashlib.sha256(payload).hexdigest()
        if digest != expected_hashes[quarter]:
            raise ValueError(f"phase714_archive_hash_drift:{quarter}")
        candidates = p718.build_accession_candidates(quarter, payload)
        candidates_by_quarter[quarter] = candidates
        quarter_results.append({
            "quarter": quarter, "url": url_map[quarter], "download_status": "PASS",
            "http_status": meta.get("http_status"), "archive_bytes": len(payload),
            "archive_sha256": digest, "phase714_sha256": expected_hashes[quarter],
            "archive_sha256_matches_phase714": True,
            "candidate_accessions": len(candidates),
            "candidate_pa_rows": sum(x["bulk_pa_rows"] for x in candidates.values()),
        })
        print(f"PHASE721_ARCHIVE_PASS {quarter} hash_match=True", flush=True)

    selected = p718.select_sample(candidates_by_quarter)
    selected_by_accession = {x["accession"]: x for x in selected}
    if len(selected) != EXPECTED_SAMPLE:
        raise ValueError(f"phase718_deterministic_sample_size_changed:{len(selected)}")
    results = []
    for index, target in enumerate(manifest["targets"]):
        quarter, accession, old_row_match, old_ref_match, reasons = target
        candidate = candidates_by_quarter[quarter].get(accession)
        if candidate is None or accession not in selected_by_accession:
            raise ValueError(f"phase721_target_not_in_reconstructed_sample:{accession}")
        selected_reasons = list(selected_by_accession[accession].get("sample_reasons", []))
        if selected_reasons != reasons:
            raise ValueError(f"phase721_sample_reason_drift:{accession}")
        candidate = dict(candidate)
        candidate["sample_reasons"] = selected_reasons
        retrieved_at = now_utc()
        try:
            submission, fetch_meta = p718.fetch_complete_submission(accession, user_agent, candidate["issuer_cik"])
            header = p718.p715.parse_acceptance_header(
                submission.decode("latin-1", "replace"), accession, candidate["filing_date"]
            )
            xml = p718.p496_extract_ownership_xml(submission)
            if xml is None:
                raise ValueError("ownership_xml_not_found")
            primary = p718.parse_ownership_xml(xml)
            comparison = compare_precision_aware(candidate, primary)
            item = {
                "quarter": quarter, "accession": accession, "sample_reasons": reasons,
                "phase718_prior_row_match": old_row_match,
                "phase718_prior_footnote_reference_match": old_ref_match,
                "issuer_cik": candidate["issuer_cik"], "issuer_symbol": candidate["issuer_symbol"],
                "filing_date": candidate["filing_date"], "bulk_bucket": candidate["bulk_bucket"],
                "bulk_pa_rows": candidate["bulk_pa_rows"], "bulk_owner_count": candidate["owner_count"],
                "bulk_after_filing_rows": candidate["bulk_after_filing_rows"],
                "primary_submission_url": fetch_meta["url"], "retrieved_at_utc": retrieved_at,
                "acceptance_datetime_utc": header.get("acceptance_datetime_utc"),
                "acceptance_header_status": header.get("header_status"),
                "acceptance_is_exact_first_public_receipt": False,
                "http_status": fetch_meta["http_status"],
                "response_content_encoding": fetch_meta.get("content_encoding"),
                "response_content_type": fetch_meta.get("content_type"),
                "primary_submission_sha256": fetch_meta["sha256"],
                "primary_submission_decoded_sha256": fetch_meta["decoded_sha256"],
                "primary_xml_sha256": hashlib.sha256(xml).hexdigest(),
                "primary_submission_wire_bytes": fetch_meta["wire_bytes"],
                "primary_submission_bytes": fetch_meta["bytes"],
                "xml_parse_status": "PASS",
                "comparison": comparison,
                "raw_submission_persisted": False, "raw_xml_persisted": False,
                "raw_footnote_or_remarks_text_persisted": False,
                "reporting_owner_names_persisted": False,
            }
        except Exception as exc:
            item = {
                "quarter": quarter, "accession": accession, "sample_reasons": reasons,
                "phase718_prior_row_match": old_row_match,
                "phase718_prior_footnote_reference_match": old_ref_match,
                "issuer_cik": candidate["issuer_cik"], "issuer_symbol": candidate["issuer_symbol"],
                "filing_date": candidate["filing_date"], "bulk_bucket": candidate["bulk_bucket"],
                "bulk_pa_rows": candidate["bulk_pa_rows"], "bulk_owner_count": candidate["owner_count"],
                "bulk_after_filing_rows": candidate["bulk_after_filing_rows"],
                "retrieved_at_utc": retrieved_at, "xml_parse_status": "FAILED",
                "error": f"{type(exc).__name__}:{str(exc)[:160]}",
                "raw_submission_persisted": False, "raw_xml_persisted": False,
                "raw_footnote_or_remarks_text_persisted": False,
                "reporting_owner_names_persisted": False,
            }
        results.append(item)
        print(f"PHASE721_PRIMARY {quarter} {accession} status={item['xml_parse_status']}", flush=True)

    result = summarize(manifest, listing_meta, quarter_results, len(selected), results)
    validate_result(result, manifest)
    return result


def validate_result(result: dict[str, Any], manifest: dict[str, Any]) -> None:
    if result.get("phase") != PHASE:
        raise ValueError("wrong_phase")
    if len(result.get("quarters", [])) != len(p718.SAMPLE_QUARTERS):
        raise ValueError("phase721_quarter_coverage_gap")
    if len(result.get("sample", [])) != EXPECTED_TARGETS:
        raise ValueError("phase721_sample_count_gap")
    controls = result.get("controls", {})
    forbidden = (
        "exact_two_decimal_equivalence_claimed_as_full_precision_identity",
        "stable_key_footnote_match_claimed_as_unique_transaction_owner_attribution",
        "p_code_treated_as_open_market_proof", "footnote_mentions_treated_as_truth_or_polarity",
        "remarks_mentions_treated_as_truth_or_polarity", "transaction_date_used_as_public_availability",
        "acceptance_datetime_treated_as_exact_first_public_receipt",
        "multi_owner_transactions_attributed_to_individual_owner",
        "historical_f80_membership_inferred_from_current_symbol", "returns_tested", "alpha_tested",
        "chronological_oos_tested", "bootstrap_loo_tested", "holdout_used", "signal_promoted",
        "production_changed",
    )
    if any(controls.get(key) for key in forbidden):
        raise ValueError("phase721_guardrail_violation")
    if controls.get("f80_baseline_frozen") is not True or controls.get("data_spend_usd") != 0:
        raise ValueError("phase721_baseline_or_spend_guardrail")
    serialized = json.dumps(result, sort_keys=True).lower()
    for forbidden_text in (
        '"footnote_id":', '"footnote_text":', '"remarks_text":',
        '"reporting_owner_name":', '"transaction_value":',
    ):
        if forbidden_text in serialized:
            raise ValueError("phase721_raw_or_personal_data_persisted")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--hash-catalog", required=True)
    parser.add_argument("--target-manifest", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    if not args.live:
        raise SystemExit("Phase 721 requires explicit --live")
    result = run_live(args.hash_catalog, args.target_manifest)
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    Path(args.output).write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"phase": PHASE, "status": result["status"], "summary": result["summary"]}, sort_keys=True))
    if result["status"] != "PASS_PRECISION_AWARE_PRIMARY_RECONCILIATION":
        raise SystemExit(2)


if __name__ == "__main__":
    main()
