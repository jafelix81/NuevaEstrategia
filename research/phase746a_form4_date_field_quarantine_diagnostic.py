#!/usr/bin/env python3
"""Phase 746A: targeted, metadata-only diagnostics for Phase 746 date quarantines.

Fetches only the five accessions that were quarantined or unavailable in the
first probability-sample live run. It records transaction-date XML node shape
and parsed date tokens, never raw XML, footnote text, owner names or trade size.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import xml.etree.ElementTree as ET
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from research import phase614_sec_13f_first_seen_capture as p614
from research import phase733_form4_historical_primary_source_stratified_cohort as p733

ACCESSIONS = (
    {
        "accession": "0001591763-16-000130",
        "issuer_cik": "0001591763",
        "bulk_transaction_dates": ["2016-02-22", "2016-02-23"],
        "prior_status": "PRIMARY_FETCH_OR_PARSE_FAILED_HTTP_504",
    },
    {
        "accession": "0001477932-22-004087",
        "issuer_cik": "0001408057",
        "bulk_transaction_dates": ["2022-05-31", "2022-06-01"],
        "prior_status": "QUARANTINE_TRANSACTION_DATE_MISMATCH",
    },
    {
        "accession": "0001209191-12-042866",
        "issuer_cik": "0000909494",
        "bulk_transaction_dates": ["2012-08-20"],
        "prior_status": "PRIMARY_FETCH_OR_PARSE_FAILED_HTTP_504",
    },
    {
        "accession": "0001477932-23-002361",
        "issuer_cik": "0001474167",
        "bulk_transaction_dates": ["2023-04-07"],
        "prior_status": "QUARANTINE_TRANSACTION_DATE_MISMATCH",
    },
    {
        "accession": "0000769993-13-000313",
        "issuer_cik": "0001439095",
        "bulk_transaction_dates": ["2013-03-28"],
        "prior_status": "QUARANTINE_TRANSACTION_DATE_MISMATCH",
    },
)


def now_utc() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def find_ownership_xml(raw: bytes) -> tuple[ET.Element, str]:
    decoded = raw.decode("utf-8", errors="replace")
    blocks = re.findall(r"<XML>\s*(.*?)\s*</XML>", decoded, flags=re.I | re.S)
    xml_block = next((x for x in blocks if "<ownershipDocument" in x), None)
    if xml_block is None:
        match = re.search(r"(<ownershipDocument\b.*?</ownershipDocument>)", decoded, flags=re.I | re.S)
        xml_block = match.group(1) if match else None
    if xml_block is None:
        raise ValueError("ownership_document_xml_not_found")
    return ET.fromstring(xml_block.encode("utf-8")), xml_block


def date_node_diagnostic(node: ET.Element | None) -> dict[str, Any]:
    if node is None:
        return {
            "node_present": False,
            "child_names": [],
            "value_child_present": False,
            "raw_value": "",
            "normalized_value": "",
            "footnote_id_count": 0,
            "classification": "NODE_MISSING",
        }
    children = [p733.local_name(x.tag) for x in list(node)]
    value_node = p733.child(node, "value")
    raw_value = p733.normalize_text("".join(value_node.itertext())) if value_node is not None else ""
    normalized = p733.normalize_sec_date(raw_value)
    footnote_count = sum(1 for x in node.iter() if p733.local_name(x.tag) == "footnoteId")
    if normalized:
        classification = "VALUE_PARSED"
    elif raw_value:
        classification = "VALUE_PRESENT_UNPARSED"
    elif footnote_count:
        classification = "FOOTNOTE_ONLY"
    elif children:
        classification = "CHILDREN_WITHOUT_VALUE"
    else:
        classification = "EMPTY_NODE"
    return {
        "node_present": True,
        "child_names": children,
        "value_child_present": value_node is not None,
        "raw_value": raw_value,
        "normalized_value": normalized,
        "footnote_id_count": footnote_count,
        "classification": classification,
    }


def inspect_one(spec: dict[str, Any], user_agent: str) -> dict[str, Any]:
    result = {
        **spec,
        "retrieval_status": "NOT_STARTED",
    }
    raw, url, started, received = p733.download_primary_submission(
        spec["accession"], spec["issuer_cik"], user_agent
    )
    root, xml_block = find_ownership_xml(raw)
    document_type = p733.value_text(p733.child(root, "documentType"))
    issuer = p733.child(root, "issuer")
    issuer_cik = p733.value_text(p733.child(issuer, "issuerCik"))
    if document_type != "4":
        raise ValueError("unexpected_primary_document_type")
    if issuer_cik and issuer_cik.lstrip("0") != spec["issuer_cik"].lstrip("0"):
        raise ValueError("primary_issuer_cik_mismatch")

    p_a_rows = []
    for tx in root.iter():
        if p733.local_name(tx.tag) != "nonDerivativeTransaction":
            continue
        coding = p733.child(tx, "transactionCoding")
        amounts = p733.child(tx, "transactionAmounts")
        code = p733.value_text(p733.child(coding, "transactionCode"))
        acquired = p733.value_text(p733.child(amounts, "transactionAcquiredDisposedCode"))
        if code == "P" and acquired == "A":
            p_a_rows.append({
                "transaction_date": date_node_diagnostic(p733.child(tx, "transactionDate")),
                "deemed_execution_date": date_node_diagnostic(p733.child(tx, "deemedExecutionDate")),
                "transaction_timeliness": date_node_diagnostic(p733.child(tx, "transactionTimeliness")),
            })

    parsed_dates = sorted({
        row["transaction_date"]["normalized_value"]
        for row in p_a_rows
        if row["transaction_date"]["normalized_value"]
    })
    date_classifications = Counter(
        row["transaction_date"]["classification"] for row in p_a_rows
    )
    result.update({
        "retrieval_status": "RETRIEVED_AND_PARSED",
        "source_url": url,
        "retrieval_started_utc": started,
        "retrieval_received_utc": received,
        "submission_sha256": hashlib.sha256(raw).hexdigest(),
        "ownership_xml_sha256": hashlib.sha256(xml_block.encode("utf-8")).hexdigest(),
        "document_type": document_type,
        "issuer_cik_match": issuer_cik.lstrip("0") == spec["issuer_cik"].lstrip("0"),
        "p_a_row_count": len(p_a_rows),
        "p_a_transaction_date_values": parsed_dates,
        "p_a_transaction_date_node_classifications": dict(sorted(date_classifications.items())),
        "p_a_rows": p_a_rows,
        "matches_bulk_transaction_date_set": parsed_dates == sorted(spec["bulk_transaction_dates"]),
    })
    return result


def run_live() -> dict[str, Any]:
    user_agent = p614.configure_sec_user_agent()
    results = []
    for spec in ACCESSIONS:
        try:
            results.append(inspect_one(spec, user_agent))
        except Exception as exc:
            results.append({
                **spec,
                "retrieval_status": "FETCH_OR_PARSE_FAILED",
                "error_type": type(exc).__name__,
                "error_code": str(exc)[:100],
            })
    retrieved = sum(x["retrieval_status"] == "RETRIEVED_AND_PARSED" for x in results)
    mismatches = sum(
        x["retrieval_status"] == "RETRIEVED_AND_PARSED"
        and not x["matches_bulk_transaction_date_set"]
        for x in results
    )
    return {
        "phase": "746A",
        "title": "Targeted SEC Form 4 transaction-date XML diagnostics",
        "generated_utc": now_utc(),
        "status": "DIAGNOSTIC_COMPLETE" if retrieved == len(ACCESSIONS) and mismatches == 0 else "DIAGNOSTIC_INCOMPLETE_OR_MISMATCHED",
        "scope": {
            "accessions_requested": len(ACCESSIONS),
            "documents_retrieved_and_parsed": retrieved,
            "documents_unavailable": len(ACCESSIONS) - retrieved,
            "date_set_mismatches": mismatches,
            "sample_redrawn": False,
            "seed_or_probability_design_changed": False,
            "raw_xml_persisted": False,
            "footnote_text_persisted": False,
            "owner_names_persisted": False,
            "prices_or_share_quantities_persisted": False,
        },
        "results": results,
        "interpretation": (
            "Diagnostic only. No mismatches are waived. A transaction-date mismatch "
            "remains quarantined until the original XML representation and bulk date "
            "source are reconciled. This run does not estimate population precision."
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not args.live:
        raise SystemExit("SEC requests require explicit --live")
    result = run_live()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result["scope"], sort_keys=True))
    return 0 if result["scope"]["documents_retrieved_and_parsed"] == 5 else 1


if __name__ == "__main__":
    raise SystemExit(main())
