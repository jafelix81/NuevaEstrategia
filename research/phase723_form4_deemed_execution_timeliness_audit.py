#!/usr/bin/env python3
"""Phase 723: audit Form 4 deemedExecutionDate and transactionTimeliness fields.

Reuses the 15 Phase 722 accessions and their pinned original-XML hashes. It
classifies only metadata for the 25 P/A rows whose transactionDate is after
filing_date. No dates, owner identities, footnote text/IDs, shares or prices
are persisted at row level.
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
import xml.etree.ElementTree as ET

from research import phase715_sec_form4_edgar_acceptance_header_pit_audit as p715
from research import phase718_form4_primary_filing_adjudication as p718
from research import phase722_form4_after_filing_date_adjudication as p722

PHASE = 723


def now_utc() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def field_value(parent: ET.Element, tag: str) -> tuple[str, str | None]:
    node = p718.direct_child(parent, tag)
    if node is None:
        return "ABSENT", None
    value_node = p718.direct_child(node, "value")
    source = value_node if value_node is not None else node
    value = p718.clean_text("".join(source.itertext()))
    return ("PRESENT_VALUE", value) if value else ("PRESENT_EMPTY", None)


def direct_text(parent: ET.Element | None, tag: str) -> str | None:
    if parent is None:
        return None
    node = p718.direct_child(parent, tag)
    if node is None:
        return None
    value = p718.clean_text("".join(node.itertext()))
    return value or None


def timeliness_category(value: str | None) -> str:
    if not value:
        return "NOT_REPORTED"
    token = value.strip().upper()
    if token in {"L", "LATE"}:
        return "LATE"
    if token in {"E", "EARLY"}:
        return "EARLY"
    return "OTHER_PRESENT"


def equity_swap_category(value: str | None) -> str:
    if value is None:
        return "UNKNOWN"
    token = value.strip().lower()
    if token in {"0", "false", "no"}:
        return "NO"
    if token in {"1", "true", "yes"}:
        return "YES"
    return "OTHER"


def security_category(value: str | None) -> str:
    if not value:
        return "UNKNOWN"
    token = value.lower()
    if "common stock" in token:
        return "COMMON_STOCK"
    if "preferred" in token:
        return "PREFERRED"
    if any(x in token for x in ("unit", "depositary", "fund share")):
        return "UNIT_OR_FUND_SHARE"
    return "OTHER"


def extract_future_row_metadata(xml: bytes, filing_date: str) -> list[dict[str, Any]]:
    root = ET.fromstring(xml)
    table = p718.direct_child(root, "nonDerivativeTable")
    if table is None:
        return []
    out = []
    for row in p718.direct_children(table, "nonDerivativeTransaction"):
        coding = p718.direct_child(row, "transactionCoding")
        amounts = p718.direct_child(row, "transactionAmounts")
        code = direct_text(coding, "transactionCode")
        acquired_status, acquired = field_value(amounts, "transactionAcquiredDisposedCode") if amounts is not None else ("ABSENT", None)
        date_status, transaction_date = field_value(row, "transactionDate")
        if code != "P" or acquired != "A" or date_status != "PRESENT_VALUE":
            continue
        if p722.date_relation(transaction_date, filing_date) != "AFTER":
            continue

        deemed_status, deemed_date = field_value(row, "deemedExecutionDate")
        timely_status, timely_value = field_value(row, "transactionTimeliness")
        security_status, security = field_value(row, "securityTitle")
        nature = p718.direct_child(row, "ownershipNature")
        ownership_status, ownership = field_value(nature, "directOrIndirectOwnership") if nature is not None else ("ABSENT", None)
        form_type = direct_text(coding, "transactionFormType")
        swap = direct_text(coding, "equitySwapInvolved")
        out.append({
            "deemed_execution_date_status": deemed_status,
            "deemed_execution_date_vs_transaction_date": p722.date_relation(deemed_date, transaction_date),
            "deemed_execution_date_vs_filing_date": p722.date_relation(deemed_date, filing_date),
            "transaction_timeliness_status": timely_status,
            "transaction_timeliness_category": timeliness_category(timely_value),
            "transaction_form_type_is_4": form_type == "4",
            "equity_swap_category": equity_swap_category(swap),
            "ownership_form": ownership if ownership in {"D", "I"} else "UNKNOWN",
            "security_category": security_category(security if security_status == "PRESENT_VALUE" else None),
        })
    return out


def count_field(rows: list[dict[str, Any]], field: str) -> dict[str, int]:
    return dict(sorted(Counter(x.get(field, "UNKNOWN") for x in rows).items()))


def summarize_accession(target: dict[str, Any], submission: bytes, xml: bytes,
                        header: dict[str, Any], primary: dict[str, Any]) -> dict[str, Any]:
    rows = extract_future_row_metadata(xml, target["filing_date"])
    xml_hash = hashlib.sha256(xml).hexdigest()
    return {
        "quarter": target["quarter"],
        "accession": target["accession"],
        "issuer_cik": target["issuer_cik"],
        "filing_date": target["filing_date"],
        "header_status": header.get("header_status"),
        "header_form_type": header.get("header_form_type"),
        "header_filed_date_match": header.get("filed_date_match"),
        "issuer_cik_match": primary.get("issuer_cik") == target["issuer_cik"],
        "owner_count_match": primary.get("owner_count") == target["owner_count"],
        "pa_row_count_match": len(primary.get("p_a_rows", [])) == target["expected_pa_rows"],
        "future_row_count": len(rows),
        "future_row_count_match": len(rows) == target["expected_after_filing_rows"],
        "primary_xml_sha256": xml_hash,
        "primary_xml_sha256_matches_phase722": xml_hash == target["expected_xml_sha256"],
        "deemed_execution_date_status_counts": count_field(rows, "deemed_execution_date_status"),
        "deemed_execution_date_vs_transaction_date_counts": count_field(rows, "deemed_execution_date_vs_transaction_date"),
        "deemed_execution_date_vs_filing_date_counts": count_field(rows, "deemed_execution_date_vs_filing_date"),
        "transaction_timeliness_status_counts": count_field(rows, "transaction_timeliness_status"),
        "transaction_timeliness_category_counts": count_field(rows, "transaction_timeliness_category"),
        "transaction_form_type_4_count": sum(x["transaction_form_type_is_4"] for x in rows),
        "equity_swap_category_counts": count_field(rows, "equity_swap_category"),
        "ownership_form_counts": count_field(rows, "ownership_form"),
        "security_category_counts": count_field(rows, "security_category"),
        "raw_submission_persisted": False,
        "raw_xml_persisted": False,
        "raw_row_dates_persisted": False,
        "raw_transaction_values_persisted": False,
        "reporting_owner_names_or_ids_persisted": False,
        "footnote_ids_or_text_persisted": False,
    }


def summarize(manifest: dict[str, Any], records: list[dict[str, Any]]) -> dict[str, Any]:
    parsed = [x for x in records if "future_row_count" in x]
    checks = {
        "all_targets_parsed": len(parsed) == 15,
        "all_headers_pass": sum(x.get("header_status") == "PASS" for x in parsed) == 15,
        "all_form_types_are_4": sum(x.get("header_form_type") == "4" for x in parsed) == 15,
        "all_issuer_cik_match": sum(x.get("issuer_cik_match") is True for x in parsed) == 15,
        "all_owner_counts_match": sum(x.get("owner_count_match") is True for x in parsed) == 15,
        "all_pa_row_counts_match": sum(x.get("pa_row_count_match") is True for x in parsed) == 15,
        "all_future_row_counts_match": sum(x.get("future_row_count_match") is True for x in parsed) == 15,
        "all_xml_hashes_match_phase722": sum(x.get("primary_xml_sha256_matches_phase722") is True for x in parsed) == 15,
    }
    aggregate_fields = (
        "deemed_execution_date_status_counts",
        "deemed_execution_date_vs_transaction_date_counts",
        "deemed_execution_date_vs_filing_date_counts",
        "transaction_timeliness_status_counts",
        "transaction_timeliness_category_counts",
        "equity_swap_category_counts",
        "ownership_form_counts",
        "security_category_counts",
    )
    aggregate = {field: Counter() for field in aggregate_fields}
    form_type_4 = 0
    for record in parsed:
        for field in aggregate_fields:
            aggregate[field].update(record.get(field, {}))
        form_type_4 += record.get("transaction_form_type_4_count", 0)
    return {
        "phase": PHASE,
        "title": "SEC Form 4 deemed execution and transaction timeliness field audit",
        "generated_utc": now_utc(),
        "status": "PASS_DEEMED_EXECUTION_FIELD_AUDIT" if all(checks.values()) else "REVIEW_REQUIRED_DEEMED_EXECUTION_FIELD_AUDIT",
        "source": {
            "source_phase722_run_id": 46318921610,
            "target_count": len(manifest["targets"]),
            "primary_submissions_refetched": len(parsed),
            "raw_submissions_persisted": False,
            "raw_xml_persisted": False,
        },
        "summary": {
            "filings": len(parsed),
            "future_p_a_rows": sum(x.get("future_row_count", 0) for x in parsed),
            "transaction_form_type_4_rows": form_type_4,
            **{field: dict(sorted(counter.items())) for field, counter in aggregate.items()},
            "status_checks": checks,
        },
        "records": records,
        "controls": {
            "deemed_execution_date_assumed_from_transaction_date": False,
            "transaction_timeliness_assumed_from_date_gap": False,
            "future_transaction_date_treated_as_public_availability": False,
            "p_code_treated_as_open_market_proof": False,
            "footnote_or_remarks_flags_treated_as_truth_or_intent": False,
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


def validate_result(result: dict[str, Any]) -> None:
    if result.get("phase") != PHASE or len(result.get("records", [])) != 15:
        raise ValueError("phase723_result_shape_invalid")
    controls = result.get("controls", {})
    if any(controls.get(k) for k in (
        "deemed_execution_date_assumed_from_transaction_date",
        "transaction_timeliness_assumed_from_date_gap",
        "future_transaction_date_treated_as_public_availability",
        "p_code_treated_as_open_market_proof",
        "footnote_or_remarks_flags_treated_as_truth_or_intent",
        "returns_tested", "alpha_tested", "chronological_oos_tested",
        "bootstrap_loo_tested", "holdout_used", "signal_promoted", "production_changed",
    )):
        raise ValueError("phase723_guardrail_violation")
    if controls.get("f80_baseline_frozen") is not True or controls.get("data_spend_usd") != 0:
        raise ValueError("phase723_baseline_or_spend_guardrail")
    serialized = json.dumps(result, sort_keys=True).lower()
    for forbidden in ('"transaction_date":', '"deemed_execution_date":', '"footnote_id":',
                      '"footnote_text":', '"reporting_owner_name":', '"shares":', '"price":'):
        if forbidden in serialized:
            raise ValueError("phase723_raw_field_persisted")


def run_live(target_manifest_path: str) -> dict[str, Any]:
    from research.phase614_sec_13f_first_seen_capture import configure_sec_user_agent
    user_agent = configure_sec_user_agent()
    manifest = p722.load_manifest(target_manifest_path)
    records = []
    for i, target in enumerate(manifest["targets"]):
        if i:
            time.sleep(0.25)
        try:
            submission, _meta = p718.fetch_complete_submission(
                target["accession"], user_agent, target["issuer_cik"]
            )
            header = p715.parse_acceptance_header(
                submission.decode("latin-1", "replace"), target["accession"], target["filing_date"]
            )
            xml = p718.p496_extract_ownership_xml(submission)
            if xml is None:
                raise ValueError("ownership_xml_not_found")
            primary = p718.parse_ownership_xml(xml)
            record = summarize_accession(target, submission, xml, header, primary)
            record["record_status"] = "PASS" if (
                record["header_status"] == "PASS"
                and record["header_form_type"] == "4"
                and record["issuer_cik_match"]
                and record["owner_count_match"]
                and record["pa_row_count_match"]
                and record["future_row_count_match"]
                and record["primary_xml_sha256_matches_phase722"]
            ) else "REVIEW"
        except Exception as exc:
            record = {
                "quarter": target["quarter"], "accession": target["accession"],
                "record_status": "FAILED", "error_type": type(exc).__name__,
                "raw_submission_persisted": False, "raw_xml_persisted": False,
            }
        records.append(record)
        print(f"PHASE723_PRIMARY {target['accession']} status={record['record_status']}", flush=True)
    result = summarize(manifest, records)
    validate_result(result)
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--target-manifest", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    if not args.live:
        raise SystemExit("Phase 723 requires explicit --live")
    result = run_live(args.target_manifest)
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    Path(args.output).write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"phase": PHASE, "status": result["status"], "summary": result["summary"]}, sort_keys=True))
    if result["status"] != "PASS_DEEMED_EXECUTION_FIELD_AUDIT":
        raise SystemExit(2)


if __name__ == "__main__":
    main()
