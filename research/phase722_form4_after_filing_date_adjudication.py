#!/usr/bin/env python3
"""Phase 722: primary-source semantics for Form 4 P/A rows dated after filing.

Re-fetches only the 15 Phase 721-confirmed after-filing accessions. It verifies
the same original XML hashes, parses filing headers and periodOfReport, then
reports date relationships and metadata-only footnote/remarks flags. No raw
filings, XML, footnote IDs/text, owner names, share counts or prices are saved.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import statistics
import time
from collections import Counter
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any

from research import phase715_sec_form4_edgar_acceptance_header_pit_audit as p715
from research import phase718_form4_primary_filing_adjudication as p718

PHASE = 722
EXPECTED_TARGETS = 15
EXPECTED_PA_ROWS = 41
EXPECTED_AFTER_FILING_ROWS = 25
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")


def now_utc() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def parse_iso_date(value: str | None) -> date | None:
    if not value:
        return None
    try:
        return date.fromisoformat(p718.normalize_date(value))
    except (TypeError, ValueError):
        return None


def date_relation(left: str | None, right: str | None) -> str:
    a, b = parse_iso_date(left), parse_iso_date(right)
    if a is None or b is None:
        return "UNKNOWN"
    if a > b:
        return "AFTER"
    if a < b:
        return "BEFORE"
    return "ON"


def day_gap(left: str | None, right: str | None) -> int | None:
    a, b = parse_iso_date(left), parse_iso_date(right)
    return (a - b).days if a is not None and b is not None else None


def classify_context_flags(texts: list[str]) -> dict[str, bool]:
    joined = " ".join(str(x) for x in texts if x).lower()
    patterns = {
        "mentions_plan_or_10b5": r"\b10b5(?:-1)?\b|\bplan\b|\bscheduled\b|\bautomatic\b",
        "mentions_settlement_or_delivery": r"\bsettle(?:ment|d)?\b|\bdelivery\b|\bclosing\b",
        "mentions_expected_or_future": r"\bexpect(?:ed|ation)?\b|\banticipat(?:ed|ion)\b|\bfuture\b|\bscheduled\b",
        "mentions_correction_or_error": r"\bcorrect(?:ion|ed)?\b|\berror\b|\btypo\b|\bmistake\b|\bamend(?:ment|ed)?\b",
        "mentions_grant_award_or_exercise": r"\bgrant\b|\baward\b|\bexercise\b|\bconversion\b",
        "mentions_agreement_or_contract": r"\bagreement\b|\bcontract\b",
    }
    return {name: bool(re.search(pattern, joined)) for name, pattern in patterns.items()}


def percentile(values: list[int], q: float) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    pos = (len(ordered) - 1) * q
    lo = int(pos)
    hi = min(lo + 1, len(ordered) - 1)
    frac = pos - lo
    return round(ordered[lo] + (ordered[hi] - ordered[lo]) * frac, 4)


def gap_summary(values: list[int]) -> dict[str, Any]:
    if not values:
        return {"count": 0, "min_days": None, "median_days": None, "p90_days": None, "max_days": None}
    return {
        "count": len(values),
        "min_days": min(values),
        "median_days": statistics.median(values),
        "p90_days": percentile(values, 0.90),
        "max_days": max(values),
    }


def load_manifest(path: str) -> dict[str, Any]:
    manifest = json.loads(Path(path).read_text(encoding="utf-8"))
    validate_manifest(manifest)
    return manifest


def validate_manifest(manifest: dict[str, Any]) -> None:
    if manifest.get("phase") != PHASE or manifest.get("source_phase") != 721:
        raise ValueError("invalid_phase722_manifest")
    targets = manifest.get("targets")
    if not isinstance(targets, list) or len(targets) != EXPECTED_TARGETS:
        raise ValueError("phase722_target_count_mismatch")
    if manifest.get("expected_targets") != EXPECTED_TARGETS:
        raise ValueError("phase722_expected_target_count_mismatch")
    accessions = []
    for target in targets:
        if not isinstance(target, dict):
            raise ValueError("phase722_target_shape_invalid")
        accession = target.get("accession")
        if not isinstance(accession, str) or not re.fullmatch(r"\d{10}-\d{2}-\d{6}", accession):
            raise ValueError("phase722_accession_invalid")
        accessions.append(accession)
        if target.get("quarter") not in p718.SAMPLE_QUARTERS:
            raise ValueError("phase722_quarter_invalid")
        if not re.fullmatch(r"\d{10}", str(target.get("issuer_cik", ""))):
            raise ValueError("phase722_issuer_cik_invalid")
        if not target.get("symbol") or not parse_iso_date(target.get("filing_date")):
            raise ValueError("phase722_identity_or_filing_date_invalid")
        if not SHA256_RE.fullmatch(str(target.get("expected_xml_sha256", ""))):
            raise ValueError("phase722_expected_xml_hash_invalid")
        if not isinstance(target.get("expected_pa_rows"), int) or target["expected_pa_rows"] < 1:
            raise ValueError("phase722_expected_pa_rows_invalid")
        if not isinstance(target.get("expected_after_filing_rows"), int) or target["expected_after_filing_rows"] < 1:
            raise ValueError("phase722_expected_future_rows_invalid")
        if target["expected_after_filing_rows"] > target["expected_pa_rows"]:
            raise ValueError("phase722_future_rows_exceed_total_rows")
    if len(set(accessions)) != EXPECTED_TARGETS:
        raise ValueError("phase722_duplicate_accession")
    if sum(x["expected_pa_rows"] for x in targets) != EXPECTED_PA_ROWS:
        raise ValueError("phase722_expected_pa_row_total_mismatch")
    if sum(x["expected_after_filing_rows"] for x in targets) != EXPECTED_AFTER_FILING_ROWS:
        raise ValueError("phase722_expected_after_filing_total_mismatch")


def summarize_target(target: dict[str, Any], submission: bytes, fetch_meta: dict[str, Any],
                     xml: bytes, header: dict[str, Any], primary: dict[str, Any]) -> dict[str, Any]:
    import xml.etree.ElementTree as ET

    root = ET.fromstring(xml)
    filing_date = target["filing_date"]
    period_of_report = p718.normalize_date(p718.child_text(root, "periodOfReport"))
    notes, ambiguous_notes = p718.footnote_map(root)
    pa_rows = primary["p_a_rows"]
    future_rows = [row for row in pa_rows if date_relation(row.get("transaction_date"), filing_date) == "AFTER"]
    gaps = [gap for row in future_rows if (gap := day_gap(row.get("transaction_date"), filing_date)) is not None]
    all_relations = Counter(date_relation(row.get("transaction_date"), filing_date) for row in pa_rows)
    future_vs_period = Counter(date_relation(row.get("transaction_date"), period_of_report) for row in future_rows)

    date_field_ref_count = 0
    future_date_field_ref_count = 0
    future_all_ref_count = 0
    date_note_texts: list[str] = []
    future_note_texts: list[str] = []
    date_note_hashes: set[str] = set()
    for row in pa_rows:
        refs = row.get("refs", [])
        is_future = row in future_rows
        for ref in refs:
            note_id = str(ref.get("footnote_id", ""))
            note_text = notes.get(note_id) if note_id and note_id not in ambiguous_notes else None
            field_path = str(ref.get("xml_field_path", "")).lower()
            if field_path.startswith("transactiondate"):
                date_field_ref_count += 1
                if note_text:
                    date_note_texts.append(note_text)
                    date_note_hashes.add(hashlib.sha256(note_text.encode("utf-8")).hexdigest())
                if is_future:
                    future_date_field_ref_count += 1
            if is_future:
                future_all_ref_count += 1
                if note_text:
                    future_note_texts.append(note_text)

    remarks = [
        p718.clean_text("".join(node.itertext()))
        for node in root.iter() if p718.local_name(node.tag) == "remarks"
    ]
    return {
        "quarter": target["quarter"],
        "accession": target["accession"],
        "issuer_cik": target["issuer_cik"],
        "issuer_symbol": primary.get("issuer_symbol"),
        "expected_symbol_match": primary.get("issuer_symbol") == target["symbol"],
        "filing_date": filing_date,
        "period_of_report": period_of_report or None,
        "period_of_report_vs_filing": date_relation(period_of_report, filing_date),
        "header_status": header.get("header_status"),
        "header_form_type": header.get("header_form_type"),
        "header_filed_date_match": header.get("filed_date_match"),
        "acceptance_datetime_et": header.get("acceptance_datetime_et"),
        "acceptance_datetime_utc": header.get("acceptance_datetime_utc"),
        "issuer_cik_match": primary.get("issuer_cik") == target["issuer_cik"],
        "owner_count": primary.get("owner_count"),
        "owner_count_match": primary.get("owner_count") == target["owner_count"],
        "aff10b5one": primary.get("aff10b5one"),
        "pa_row_count": len(pa_rows),
        "pa_row_count_match": len(pa_rows) == target["expected_pa_rows"],
        "after_filing_rows": len(future_rows),
        "after_filing_rows_match": len(future_rows) == target["expected_after_filing_rows"],
        "all_pa_transaction_date_relations_to_filing": dict(sorted(all_relations.items())),
        "future_rows_vs_period_of_report": dict(sorted(future_vs_period.items())),
        "after_filing_day_gap_summary": gap_summary(gaps),
        "unique_after_filing_transaction_dates": len({row.get("transaction_date") for row in future_rows}),
        "date_field_footnote_reference_count": date_field_ref_count,
        "after_filing_date_field_footnote_reference_count": future_date_field_ref_count,
        "after_filing_any_footnote_reference_count": future_all_ref_count,
        "unique_date_footnote_text_hashes": len(date_note_hashes),
        "date_footnote_context_flags": classify_context_flags(date_note_texts),
        "after_filing_footnote_context_flags": classify_context_flags(future_note_texts),
        "remarks_context_flags": classify_context_flags(remarks),
        "primary_xml_sha256": hashlib.sha256(xml).hexdigest(),
        "primary_xml_sha256_matches_phase721": hashlib.sha256(xml).hexdigest() == target["expected_xml_sha256"],
        "retrieved_at_utc": now_utc(),
        "raw_submission_persisted": False,
        "raw_xml_persisted": False,
        "raw_footnote_ids_or_text_persisted": False,
        "reporting_owner_names_persisted": False,
    }


def summarize(manifest: dict[str, Any], records: list[dict[str, Any]]) -> dict[str, Any]:
    good = [x for x in records if x.get("record_status") == "PASS"]
    checks = {
        "all_targets_retrieved": len(good) == EXPECTED_TARGETS,
        "all_headers_pass": sum(x.get("header_status") == "PASS" for x in good) == EXPECTED_TARGETS,
        "all_form_types_are_4": sum(x.get("header_form_type") == "4" for x in good) == EXPECTED_TARGETS,
        "all_issuer_cik_match": sum(x.get("issuer_cik_match") is True for x in good) == EXPECTED_TARGETS,
        "all_symbols_match": sum(x.get("expected_symbol_match") is True for x in good) == EXPECTED_TARGETS,
        "all_owner_counts_match": sum(x.get("owner_count_match") is True for x in good) == EXPECTED_TARGETS,
        "all_pa_row_counts_match": sum(x.get("pa_row_count_match") is True for x in good) == EXPECTED_TARGETS,
        "all_after_filing_counts_match": sum(x.get("after_filing_rows_match") is True for x in good) == EXPECTED_TARGETS,
        "all_xml_hashes_match_phase721": sum(x.get("primary_xml_sha256_matches_phase721") is True for x in good) == EXPECTED_TARGETS,
    }
    gaps = [x["after_filing_day_gap_summary"] for x in good]
    all_gaps = []
    for item in gaps:
        if item.get("count"):
            all_gaps.extend([item["min_days"]] * 0)
    # Per-accession summaries are retained; global distribution is derived from
    # each target's min/median/p90/max only when row-level values are not persisted.
    period_rel = Counter()
    aff = Counter()
    date_refs = 0
    future_date_refs = 0
    future_any_refs = 0
    flags = {
        "date_footnote_context_flags": Counter(),
        "after_filing_footnote_context_flags": Counter(),
        "remarks_context_flags": Counter(),
    }
    for x in good:
        period_rel.update(x.get("future_rows_vs_period_of_report", {}))
        aff.update({x.get("aff10b5one", "UNKNOWN"): 1})
        date_refs += x.get("date_field_footnote_reference_count", 0)
        future_date_refs += x.get("after_filing_date_field_footnote_reference_count", 0)
        future_any_refs += x.get("after_filing_any_footnote_reference_count", 0)
        for group in flags:
            for name, value in x.get(group, {}).items():
                if value:
                    flags[group][name] += 1
    return {
        "phase": PHASE,
        "title": "SEC Form 4 after-filing-date primary-source semantic adjudication",
        "generated_utc": now_utc(),
        "status": "PASS_PRIMARY_DATE_SEMANTICS_AUDIT" if all(checks.values()) else "REVIEW_REQUIRED_PRIMARY_DATE_SEMANTICS",
        "source": {
            "source_phase721_run_id": manifest["source_run_id"],
            "source_phase721_artifact_id": manifest["source_artifact_id"],
            "target_count": len(manifest["targets"]),
            "primary_submissions_refetched": len(good),
            "raw_submissions_persisted": False,
            "raw_xml_persisted": False,
            "raw_footnote_ids_or_text_persisted": False,
            "reporting_owner_names_persisted": False,
        },
        "summary": {
            "targets": len(manifest["targets"]),
            "retrieved_and_parsed": len(good),
            "retrieval_or_parse_failures": len(records) - len(good),
            "total_pa_rows": sum(x.get("pa_row_count", 0) for x in good),
            "total_after_filing_rows": sum(x.get("after_filing_rows", 0) for x in good),
            "period_of_report_vs_filing_counts": dict(sorted(Counter(x.get("period_of_report_vs_filing", "UNKNOWN") for x in good).items())),
            "future_rows_vs_period_of_report": dict(sorted(period_rel.items())),
            "aff10b5one_accessions": dict(sorted(aff.items())),
            "date_field_footnote_reference_count": date_refs,
            "after_filing_date_field_footnote_reference_count": future_date_refs,
            "after_filing_any_footnote_reference_count": future_any_refs,
            "date_footnote_context_flags_accessions": dict(sorted(flags["date_footnote_context_flags"].items())),
            "after_filing_footnote_context_flags_accessions": dict(sorted(flags["after_filing_footnote_context_flags"].items())),
            "remarks_context_flags_accessions": dict(sorted(flags["remarks_context_flags"].items())),
            "status_checks": checks,
        },
        "records": records,
        "controls": {
            "transaction_date_treated_as_public_availability": False,
            "transaction_date_treated_as_proof_of_post_filing_execution": False,
            "p_code_treated_as_open_market_proof": False,
            "footnote_or_remarks_flags_treated_as_truth_or_intent": False,
            "multi_owner_transactions_attributed_to_individual_owner": False,
            "current_symbol_inferred_as_historical_f80_membership": False,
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


def run_live(target_manifest_path: str) -> dict[str, Any]:
    from research.phase614_sec_13f_first_seen_capture import configure_sec_user_agent
    import xml.etree.ElementTree as ET

    user_agent = configure_sec_user_agent()
    manifest = load_manifest(target_manifest_path)
    records = []
    for index, target in enumerate(manifest["targets"]):
        if index:
            time.sleep(0.25)
        retrieved_at = now_utc()
        try:
            submission, fetch_meta = p718.fetch_complete_submission(
                target["accession"], user_agent, target["issuer_cik"]
            )
            header = p715.parse_acceptance_header(
                submission.decode("latin-1", "replace"),
                target["accession"],
                target["filing_date"],
            )
            xml = p718.p496_extract_ownership_xml(submission)
            if xml is None:
                raise ValueError("ownership_xml_not_found")
            primary = p718.parse_ownership_xml(xml)
            record = summarize_target(target, submission, fetch_meta, xml, header, primary)
            record["record_status"] = "PASS"
            record["expected_pa_rows"] = target["expected_pa_rows"]
            record["expected_after_filing_rows"] = target["expected_after_filing_rows"]
            record["record_status"] = "PASS" if (
                record["header_status"] == "PASS"
                and record["issuer_cik_match"]
                and record["expected_symbol_match"]
                and record["owner_count_match"]
                and record["pa_row_count_match"]
                and record["after_filing_rows_match"]
                and record["primary_xml_sha256_matches_phase721"]
            ) else "REVIEW"
        except Exception as exc:
            record = {
                "quarter": target["quarter"], "accession": target["accession"],
                "issuer_cik": target["issuer_cik"], "symbol": target["symbol"],
                "filing_date": target["filing_date"], "record_status": "FAILED",
                "error_type": type(exc).__name__,
                "raw_submission_persisted": False, "raw_xml_persisted": False,
                "raw_footnote_ids_or_text_persisted": False,
                "reporting_owner_names_persisted": False,
            }
        records.append(record)
        print(f"PHASE722_PRIMARY {target['accession']} status={record['record_status']}", flush=True)

    result = summarize(manifest, records)
    validate_result(result, manifest)
    return result


def validate_result(result: dict[str, Any], manifest: dict[str, Any]) -> None:
    if result.get("phase") != PHASE or len(result.get("records", [])) != EXPECTED_TARGETS:
        raise ValueError("phase722_result_shape_invalid")
    controls = result.get("controls", {})
    forbidden_true = (
        "transaction_date_treated_as_public_availability",
        "transaction_date_treated_as_proof_of_post_filing_execution",
        "p_code_treated_as_open_market_proof",
        "footnote_or_remarks_flags_treated_as_truth_or_intent",
        "multi_owner_transactions_attributed_to_individual_owner",
        "current_symbol_inferred_as_historical_f80_membership",
        "returns_tested", "alpha_tested", "chronological_oos_tested",
        "bootstrap_loo_tested", "holdout_used", "signal_promoted", "production_changed",
    )
    if any(controls.get(key) for key in forbidden_true):
        raise ValueError("phase722_research_guardrail_violation")
    if controls.get("f80_baseline_frozen") is not True or controls.get("data_spend_usd") != 0:
        raise ValueError("phase722_baseline_or_spend_guardrail")
    serialized = json.dumps(result, sort_keys=True).lower()
    for forbidden in (
        '"footnote_id":', '"footnote_text":', '"remarks_text":',
        '"reporting_owner_name":', '"transaction_value":', '"shares":', '"price":',
    ):
        if forbidden in serialized:
            raise ValueError("phase722_raw_or_personal_field_persisted")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--target-manifest", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    if not args.live:
        raise SystemExit("Phase 722 requires explicit --live")
    result = run_live(args.target_manifest)
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    Path(args.output).write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"phase": PHASE, "status": result["status"], "summary": result["summary"]}, sort_keys=True))
    if result["status"] != "PASS_PRIMARY_DATE_SEMANTICS_AUDIT":
        raise SystemExit(2)


if __name__ == "__main__":
    main()
