"""Validate the de-identified Phase 753 primary-source adjudication summary."""
from __future__ import annotations
import json
import sys
from pathlib import Path

FORBIDDEN_KEY_FRAGMENTS = (
    "accession", "cik", "owner_name", "issuer_name", "source_hash", "sha256",
    "raw_text", "footnote_text", "filing_date", "transaction_date", "price",
    "shares", "quantity",
)

def walk(value):
    if isinstance(value, dict):
        for key, item in value.items():
            yield str(key).casefold()
            yield from walk(item)
    elif isinstance(value, list):
        for item in value:
            yield from walk(item)

def validate(data: dict) -> None:
    if data.get("phase") != 753:
        raise ValueError("wrong_phase")
    adj = data.get("adjudication", {})
    if adj.get("filings_reviewed") != 2:
        raise ValueError("filing_count_mismatch")
    if adj.get("transaction_rows_reviewed") != 4:
        raise ValueError("transaction_row_count_mismatch")
    if adj.get("transaction_code_p_rows") != 4 or adj.get("acquired_code_a_rows") != 4:
        raise ValueError("transaction_code_gate_failed")
    if adj.get("issuer_clusters") != 1 or adj.get("distinct_issuer_events") != 1:
        raise ValueError("issuer_independence_gate_failed")
    if adj.get("actor_owner_label") != "OWNER_1":
        raise ValueError("actor_label_mismatch")
    if adj.get("individual_reporting_owner_label") != "OWNER_2":
        raise ValueError("beneficial_owner_label_mismatch")
    if adj.get("individual_owner_is_transaction_actor") is not False:
        raise ValueError("individual_must_not_be_actor")
    if adj.get("actor_reporting_owner_type") != "CORPORATE_REPORTING_OWNER":
        raise ValueError("corporate_actor_type_missing")
    if adj.get("individual_owner_relationship") != "DEEMED_BENEFICIAL_OWNER_OF_ENTITY_HELD_SHARES":
        raise ValueError("beneficial_owner_relationship_missing")
    cases = adj.get("case_results", [])
    if [x.get("case_id") for x in cases] != ["CASE_006", "CASE_007"]:
        raise ValueError("case_ids_mismatch")
    if any(x.get("transaction_line_indices") != [1, 2] for x in cases):
        raise ValueError("case_line_indices_mismatch")
    if any(x.get("actor_owner_label") != "OWNER_1" or x.get("other_owner_label") != "OWNER_2" for x in cases):
        raise ValueError("case_owner_roles_mismatch")
    universe = data.get("universe_and_availability", {})
    if universe.get("historical_f80_membership") != "UNRESOLVED":
        raise ValueError("historical_f80_must_remain_unresolved")
    if universe.get("first_public_availability_certified") is not False:
        raise ValueError("availability_must_remain_uncertified")
    decision = data.get("decision", {})
    if decision.get("signal_eligible") is not False:
        raise ValueError("signal_must_remain_ineligible")
    if decision.get("independent_event_count") != 1:
        raise ValueError("independent_event_count_mismatch")
    if data.get("guardrails", {}).get("f80_baseline_frozen") != "F80_TOP20_PARTIAL50_BASELINE_C20":
        raise ValueError("baseline_freeze_missing")
    keys = set(walk(data))
    forbidden = sorted(
        key for key in keys
        if any(fragment in key for fragment in FORBIDDEN_KEY_FRAGMENTS)
    )
    if forbidden:
        raise ValueError("forbidden_fields:" + ",".join(forbidden))

def main() -> int:
    if len(sys.argv) != 2:
        raise SystemExit("usage: python -m research.phase753_form4_primary_source_owner_adjudication <summary.json>")
    data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    validate(data)
    print(json.dumps({
        "phase": 753,
        "status": "PASS_DEIDENTIFIED_PRIMARY_SOURCE_ADJUDICATION",
        "filings_reviewed": 2,
        "transaction_rows_reviewed": 4,
        "issuer_clusters": 1,
        "signal_eligible": False
    }, sort_keys=True))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
