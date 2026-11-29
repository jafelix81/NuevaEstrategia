#!/usr/bin/env python3
"""Phase 720: diagnose mapped SEC Form 4 footnote-reference residuals.

Only the 18 accessions whose mapped footnote field/ID multisets did not match in
Phase 719 are re-fetched. The 12 hash-pinned source archives reconstruct the bulk
rows. Output reports field names and reference-count directions only; no footnote
IDs, prose, XML, owner names or transaction values are persisted.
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

PHASE = 720
EXPECTED_TARGETS = 18


def now_utc() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def load_manifest(path: str) -> dict[str, Any]:
    manifest = json.loads(Path(path).read_text(encoding="utf-8"))
    validate_manifest(manifest)
    return manifest


def sample_reconstruction_quarters(manifest: dict[str, Any]) -> list[str]:
    """All Phase 718 sample quarters are required, even if a residual target is absent."""
    return list(p718.SAMPLE_QUARTERS)


def validate_manifest(manifest: dict[str, Any]) -> None:
    if manifest.get("phase") != PHASE or manifest.get("source_phase") != 719:
        raise ValueError("invalid_phase720_target_manifest")
    targets = manifest.get("targets")
    if not isinstance(targets, list) or len(targets) != EXPECTED_TARGETS:
        raise ValueError("phase720_target_count_mismatch")
    if manifest.get("expected_targets") != EXPECTED_TARGETS:
        raise ValueError("phase720_manifest_expected_count_mismatch")
    if len({x[1] for x in targets if isinstance(x, list) and len(x) == 2}) != EXPECTED_TARGETS:
        raise ValueError("phase720_target_accession_duplicate_or_shape_error")
    for quarter, accession in targets:
        if quarter not in p718.SAMPLE_QUARTERS or not isinstance(accession, str):
            raise ValueError("phase720_target_quarter_or_accession_invalid")


def summarize(
    manifest: dict[str, Any],
    listing_meta: dict[str, Any],
    quarter_results: list[dict[str, Any]],
    selected_count: int,
    results: list[dict[str, Any]],
) -> dict[str, Any]:
    retrieved = [x for x in results if x.get("xml_parse_status") == "PASS" and isinstance(x.get("comparison"), dict)]
    comparisons = [x["comparison"] for x in retrieved]
    field_mismatch_accessions = Counter()
    direction_counts: dict[str, Counter[str]] = {}
    xml_only_counts = Counter()
    unmapped_counts = Counter()
    for comp in comparisons:
        for field in comp.get("bulk_xml_footnote_reference_field_id_mismatch_fields", []):
            field_mismatch_accessions[field] += 1
        for field, counts in comp.get("bulk_xml_footnote_reference_field_id_mismatch_counts", {}).items():
            bucket = direction_counts.setdefault(field, Counter())
            bucket.update({
                "bulk_reference_instances": counts.get("bulk_reference_instances", 0),
                "xml_reference_instances": counts.get("xml_reference_instances", 0),
                "bulk_extra_reference_instances": counts.get("bulk_extra_reference_instances", 0),
                "xml_extra_reference_instances": counts.get("xml_extra_reference_instances", 0),
            })
        xml_only_counts.update(comp.get("xml_only_footnote_reference_counts", {}))
        unmapped_counts.update(comp.get("unmapped_xml_footnote_reference_counts", {}))
    hashes_match = all(x.get("archive_sha256_matches_phase714") is True for x in quarter_results)
    archives_pass = len(quarter_results) == len(p718.SAMPLE_QUARTERS) and all(x.get("download_status") == "PASS" for x in quarter_results)
    full_targets = len(retrieved) == len(manifest["targets"])
    identity_pass = (
        sum(x["comparison"].get("issuer_cik_match") is True for x in retrieved) == len(manifest["targets"])
        and sum(x["comparison"].get("reporting_owner_count_match") is True for x in retrieved) == len(manifest["targets"])
    )
    status = (
        "PASS_FOOTNOTE_FIELD_MISMATCH_DIAGNOSTIC_COMPLETED"
        if hashes_match and archives_pass and selected_count == 170 and full_targets and identity_pass
        else "REVIEW_REQUIRED_PHASE720_COVERAGE_OR_IDENTITY_GAP"
    )
    return {
        "phase": PHASE,
        "title": "SEC Form 4 mapped footnote-reference field mismatch diagnosis",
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
            "raw_footnote_ids_or_text_persisted": False,
            "reporting_owner_names_persisted": False,
        },
        "summary": {
            "phase718_sample_reconstructed": selected_count,
            "phase720_diagnostic_targets": len(manifest["targets"]),
            "targets_retrieved_and_parsed": len(retrieved),
            "retrieval_or_parse_failures": len(results) - len(retrieved),
            "mapped_footnote_field_id_matches": sum(c.get("bulk_xml_footnote_reference_field_id_multiset_match") is True for c in comparisons),
            "mapped_footnote_field_id_mismatches": sum(c.get("bulk_xml_footnote_reference_field_id_multiset_match") is False for c in comparisons),
            "mismatch_accessions_by_bulk_field": dict(sorted(field_mismatch_accessions.items())),
            "reference_instance_counts_by_mismatched_field": {
                field: dict(sorted(counts.items()))
                for field, counts in sorted(direction_counts.items())
            },
            "xml_only_footnote_reference_counts": dict(sorted(xml_only_counts.items())),
            "unmapped_xml_footnote_reference_counts": dict(sorted(unmapped_counts.items())),
            "unmapped_xml_footnote_reference_total": sum(unmapped_counts.values()),
            "exact_row_fingerprint_matches": sum(c.get("bulk_xml_row_fingerprint_multiset_match") is True for c in comparisons),
            "all_individual_field_multisets_match": sum(c.get("all_individual_field_multisets_match") is True for c in comparisons),
            "bucket_changed_on_primary_xml": sum(c.get("bucket_changed_on_primary_xml") is True for c in comparisons),
            "issuer_cik_matches": sum(c.get("issuer_cik_match") is True for c in comparisons),
            "reporting_owner_count_matches": sum(c.get("reporting_owner_count_match") is True for c in comparisons),
        },
        "quarters": quarter_results,
        "sample": results,
        "controls": {
            "footnote_ids_persisted": False,
            "footnote_prose_persisted": False,
            "owner_names_persisted": False,
            "xml_only_fields_counted_as_bulk_mismatches": False,
            "unmapped_fields_silently_ignored": False,
            "p_code_treated_as_open_market_proof": False,
            "footnote_mentions_treated_as_truth_or_polarity": False,
            "transaction_date_used_as_public_availability": False,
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
    # Reconstruct the full 170-accession Phase 718 sample, not just target quarters.
    # A target-free quarter can still contribute selected rows to that deterministic sample.
    required_quarters = sample_reconstruction_quarters(manifest)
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
            "quarter": quarter, "url": url_map[quarter], "download_status": "PASS",
            "http_status": meta.get("http_status"), "archive_bytes": len(payload),
            "archive_sha256": digest, "phase714_sha256": expected_hashes[quarter],
            "archive_sha256_matches_phase714": matches,
            "candidate_accessions": len(candidates),
            "candidate_pa_rows": sum(x["bulk_pa_rows"] for x in candidates.values()),
        })
        print(f"PHASE720_ARCHIVE_PASS {quarter} hash_match={matches}", flush=True)

    selected = p718.select_sample(candidates_by_quarter)
    if len(selected) != 170:
        raise ValueError(f"phase718_deterministic_sample_size_changed:{len(selected)}")
    selected_by_accession = {x["accession"]: x for x in selected}
    if not {x[1] for x in manifest["targets"]}.issubset(selected_by_accession):
        raise ValueError("phase720_target_not_in_reconstructed_phase718_sample")

    results = []
    for index, (quarter, accession) in enumerate(manifest["targets"]):
        candidate = candidates_by_quarter[quarter].get(accession)
        if candidate is None:
            raise ValueError(f"phase720_target_accession_missing_from_bulk:{accession}")
        selected_item = selected_by_accession[accession]
        candidate = dict(candidate)
        candidate["sample_reasons"] = list(selected_item.get("sample_reasons", []))
        if index:
            time.sleep(0.20)
        result = p718.adjudicate_sample(candidate, user_agent)
        results.append(result)
        print(
            f"PHASE720_PRIMARY {quarter} {accession} "
            f"status={result.get('xml_parse_status', result.get('retrieval_or_parse_status'))}",
            flush=True,
        )

    result = summarize(manifest, listing_meta, quarter_results, len(selected), results)
    validate_result(result, manifest)
    return result


def validate_result(result: dict[str, Any], manifest: dict[str, Any]) -> None:
    if result.get("phase") != PHASE:
        raise ValueError("wrong_phase")
    if result.get("summary", {}).get("phase720_diagnostic_targets") != EXPECTED_TARGETS:
        raise ValueError("phase720_target_count_not_preserved")
    if result.get("summary", {}).get("unmapped_xml_footnote_reference_total", 0) != 0:
        raise ValueError("unmapped_xml_footnote_fields_remain")
    forbidden = (
        "footnote_ids_persisted", "footnote_prose_persisted", "owner_names_persisted",
        "xml_only_fields_counted_as_bulk_mismatches", "p_code_treated_as_open_market_proof",
        "footnote_mentions_treated_as_truth_or_polarity", "transaction_date_used_as_public_availability",
        "returns_tested", "alpha_tested", "chronological_oos_tested",
        "bootstrap_loo_tested", "holdout_used", "signal_promoted", "production_changed",
    )
    if any(result.get("controls", {}).get(key) for key in forbidden):
        raise ValueError("research_guardrail_violation")
    if not result.get("controls", {}).get("f80_baseline_frozen") or result.get("controls", {}).get("data_spend_usd") != 0:
        raise ValueError("baseline_or_data_spend_guardrail_violation")
    serialized = json.dumps(result, sort_keys=True).lower()
    for forbidden_text in ('"footnote_id":', '"footnote_text":', '"remarks_text":', '"reporting_owner_name":'):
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
        raise SystemExit("Phase 720 requires explicit --live")
    result = run_live(args.hash_catalog, args.target_manifest)
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    Path(args.output).write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"phase": result["phase"], "status": result["status"], "summary": result["summary"]}, sort_keys=True))
    if result["status"] != "PASS_FOOTNOTE_FIELD_MISMATCH_DIAGNOSTIC_COMPLETED":
        raise SystemExit(2)


if __name__ == "__main__":
    main()
