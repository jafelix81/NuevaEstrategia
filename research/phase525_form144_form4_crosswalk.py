from __future__ import annotations

import argparse
import csv
import json
import re
from decimal import Decimal, InvalidOperation
from pathlib import Path

PHASE = 525
DATA_DIR = Path("research/data")
FORM144_PATH = DATA_DIR / "sec_form144_first_seen" / "sale_details.csv"
FORM4_PATH = DATA_DIR / "sec_form4_first_seen" / "transaction_details.csv"
OWNERS_PATH = DATA_DIR / "sec_form4_first_seen" / "reporting_owners.csv"
ACCEPTANCE_RECONCILIATION_PATH = DATA_DIR / "sec_form144_first_seen" / "acceptance_reconciliation.csv"

OUTPUT_FIELDS = [
    "form144_event_role", "form144_accession", "form4_accession",
    "issuer_cik", "issuer_name", "owner_cik", "owner_name",
    "transaction_date", "shares", "transaction_code", "acquired_disposed_code",
    "security_class", "security_title", "form4_table_type", "form144_reported_value",
    "form4_calculated_gross_value", "value_difference",
    "form144_acceptance_utc", "form144_acceptance_source",
    "form144_acceptance_reconciliation_run_id", "form144_acceptance_recovered_from_reconciliation",
    "form144_public_availability_certified", "form144_first_seen_upper_utc",
    "form144_plan_adoption_dates_json", "form144_10b5_plan_date_present",
    "form4_acceptance_utc", "form4_first_seen_upper_utc",
    "availability_relation", "form4_remarks_flags_json",
    "form4_transaction_footnote_flags_json", "form4_combined_context_flags_json",
    "form4_transaction_row_count", "form4_transaction_row_indices",
    "economic_context_class", "signal_eligible", "historical_f80_membership_verified",
]


def read_csv(path: Path) -> list[dict]:
    if not path.exists() or path.stat().st_size == 0:
        return []
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            return []
        return list(reader)


def decimal_value(value: str | None) -> Decimal | None:
    if value is None or not str(value).strip():
        return None
    try:
        number = Decimal(str(value).strip())
    except (InvalidOperation, ValueError):
        return None
    return number if number.is_finite() else None


def normalize_name(value: str | None) -> tuple[str, ...]:
    tokens = re.findall(r"[A-Z0-9]+", str(value or "").upper())
    return tuple(sorted(tokens))


def security_matches(left: str | None, right: str | None) -> bool:
    def canonical(value: str | None) -> tuple[str, ...]:
        tokens = re.findall(r"[A-Z0-9]+", str(value or "").upper())
        while tokens and tokens[-1] in {"STOCK", "SHARES"}:
            tokens.pop()
        return tuple(tokens)
    a, b = canonical(left), canonical(right)
    return bool(a and b and a == b)


def load_single_owner_index(owner_rows: list[dict]) -> tuple[dict, set[str]]:
    grouped: dict[str, list[dict]] = {}
    for row in owner_rows:
        grouped.setdefault(row.get("accession", ""), []).append(row)
    index = {}
    multi_owner = set()
    for accession, rows in grouped.items():
        first = rows[0]
        count = int(first.get("reporting_owner_count") or 0)
        status = first.get("line_owner_link_status")
        if count > 1 or status == "MULTI_OWNER_FILING_GRAIN_ONLY_NO_LINE_LINK":
            multi_owner.add(accession)
            continue
        if (
            count == 1
            and status == "SINGLE_REPORTING_OWNER_FILING_GRAIN_ONLY"
            and first.get("owner_cik")
            and first.get("owner_name")
            and first.get("parse_status") == "parsed"
        ):
            index[accession] = first
    return index, multi_owner


def availability_relation(event_role: str, form144_acceptance: str, form4_acceptance: str) -> str:
    if event_role == "PRIOR_SALE_HISTORY":
        return "HISTORICAL_SALE_LISTED_IN_FORM144"
    if not form144_acceptance or not form4_acceptance:
        return "ACCEPTANCE_CLOCK_UNRESOLVED"
    if form144_acceptance < form4_acceptance:
        return "FORM144_ACCEPTED_BEFORE_FORM4_ACCEPTANCE_EXECUTION_TIME_UNKNOWN"
    if form144_acceptance > form4_acceptance:
        return "FORM144_ACCEPTED_AFTER_FORM4_ACCEPTANCE"
    return "SAME_ACCEPTANCE_TIMESTAMP_EXECUTION_TIME_UNKNOWN"


def economic_context(flags: dict) -> str:
    if any(flags.get(key) for key in (
        "exercise_price_payment_mention", "tax_planning_mention",
        "tax_or_withholding_mention", "automatic_sell_to_cover_mention",
    )):
        return "EXERCISE_OR_TAX_CONTEXT_MENTIONED"
    if flags.get("rule_10b5_1_mention"):
        return "RULE_10B5_1_MENTIONED"
    if any(flags.get(key) for key in (
        "compensation_or_vesting_mention", "employee_plan_mention",
    )):
        return "COMPENSATION_OR_VESTING_CONTEXT_MENTIONED"
    if any(flags.get(key) for key in (
        "option_or_cashless_mention", "option_exercise_mention",
    )):
        return "OPTION_OR_CASHLESS_CONTEXT_MENTIONED"
    if any(flags.get(key) for key in (
        "gift_or_donation_mention", "trust_mention",
    )):
        return "GIFT_OR_TRUST_TRANSFER_CONTEXT_MENTIONED"
    if flags.get("private_purchase_or_placement_mention"):
        return "PRIVATE_PURCHASE_OR_PLACEMENT_CONTEXT_MENTIONED"
    if flags.get("open_market_mention"):
        return "OPEN_MARKET_MENTIONED"
    return "NO_SPECIFIC_REMARKS_FLAG"


def form144_events(
    rows: list[dict],
    acceptance_index: dict[str, dict] | None = None,
) -> list[dict]:
    acceptance_index = acceptance_index or {}
    result = []
    for row in rows:
        if row.get("parse_status") != "parsed" or row.get("form") == "144/A":
            continue
        section = row.get("detail_section")
        if section == "securities_information":
            quantity = decimal_value(row.get("proposed_units_numeric"))
            event_date = row.get("approx_sale_date_iso")
            reported_value = decimal_value(row.get("aggregate_market_value_numeric"))
            seller = row.get("seller_name")
            role = "PROPOSED_SALE"
        elif section == "securities_sold_in_past_3_months":
            quantity = decimal_value(row.get("prior_sale_amount_numeric"))
            event_date = row.get("prior_sale_date_iso")
            reported_value = decimal_value(row.get("prior_sale_gross_proceeds_numeric"))
            seller = row.get("prior_sale_seller") or row.get("seller_name")
            role = "PRIOR_SALE_HISTORY"
        else:
            continue
        if quantity is None or not event_date or not row.get("issuer_cik") or not row.get("filer_cik"):
            continue

        accession = str(row.get("accession") or "").strip()
        reconciliation = acceptance_index.get(accession, {})
        detail_acceptance = str(row.get("submission_acceptance_utc") or "").strip()
        reconciled_acceptance = str(reconciliation.get("acceptance_utc") or "").strip()
        if detail_acceptance and reconciled_acceptance and detail_acceptance != reconciled_acceptance:
            raise ValueError(f"acceptance_reconciliation_conflict:{accession}")
        detail_first_seen = str(
            row.get("first_seen_interval_upper_bound_utc") or row.get("first_seen_at_utc") or ""
        ).strip()
        reconciled_first_seen = str(reconciliation.get("first_seen_at_utc") or "").strip()
        if detail_first_seen and reconciled_first_seen and detail_first_seen != reconciled_first_seen:
            raise ValueError(f"first_seen_reconciliation_conflict:{accession}")

        acceptance = detail_acceptance or reconciled_acceptance
        acceptance_source = (
            str(reconciliation.get("acceptance_source") or "acceptance_reconciliation")
            if reconciled_acceptance
            else ("sale_details" if detail_acceptance else "MISSING")
        )
        first_seen_upper = detail_first_seen or reconciled_first_seen
        public_availability_certified = str(
            reconciliation.get("public_availability_certified")
            or row.get("public_availability_certified")
            or "False"
        )
        reconciliation_run_id = str(reconciliation.get("reconciliation_run_id") or "")

        try:
            plan_dates = json.loads(row.get("plan_adoption_dates_json") or "[]")
        except (json.JSONDecodeError, TypeError):
            plan_dates = []
        if not isinstance(plan_dates, list):
            plan_dates = []
        plan_dates = [str(value) for value in plan_dates if str(value).strip()]
        if role != "PROPOSED_SALE":
            plan_dates = []
        result.append({
            "role": role,
            "accession": accession,
            "issuer_cik": row.get("issuer_cik"),
            "issuer_name": row.get("issuer_name"),
            "owner_cik": row.get("filer_cik"),
            "owner_name": seller,
            "owner_name_key": normalize_name(seller),
            "date": event_date,
            "quantity": quantity,
            "security_class": row.get("security_class"),
            "reported_value": reported_value,
            "acceptance": acceptance,
            "acceptance_source": acceptance_source,
            "acceptance_reconciliation_run_id": reconciliation_run_id,
            "acceptance_recovered_from_reconciliation": bool(not detail_acceptance and reconciled_acceptance),
            "public_availability_certified": public_availability_certified,
            "first_seen_upper": first_seen_upper,
            "plan_adoption_dates": plan_dates,
        })
    return result


def parse_flag_object(value: str | None) -> dict:
    if not value:
        return {}
    try:
        parsed = json.loads(value)
    except (json.JSONDecodeError, TypeError):
        return {}
    if not isinstance(parsed, dict):
        return {}
    return {str(key): bool(flag) for key, flag in parsed.items()}


def merge_flag_objects(*objects: dict) -> dict:
    keys = sorted({key for item in objects for key in item})
    return {key: any(bool(item.get(key)) for item in objects) for key in keys}


def security_key(value: str | None) -> tuple[str, ...]:
    tokens = re.findall(r"[A-Z0-9]+", str(value or "").upper())
    while tokens and tokens[-1] in {"STOCK", "SHARES"}:
        tokens.pop()
    return tuple(tokens)


def build_form4_sale_groups(transactions: list[dict], owner_index: dict) -> list[dict]:
    grouped: dict[tuple, dict] = {}
    for row in transactions:
        accession = row.get("accession", "")
        owner = owner_index.get(accession)
        if owner is None:
            continue
        owner_cik = owner.get("owner_cik", "")
        owner_name = owner.get("owner_name", "")
        key = (
            accession,
            row.get("issuer_cik", ""),
            owner_cik,
            normalize_name(owner_name),
            row.get("table_type", ""),
            row.get("transaction_date", ""),
            security_key(row.get("security_title")),
        )
        group = grouped.setdefault(key, {
            "group_key": json.dumps(key, separators=(",", ":"), default=str),
            "accession": accession,
            "issuer_cik": row.get("issuer_cik", ""),
            "issuer_name": row.get("issuer_name", ""),
            "owner": owner,
            "owner_cik": owner_cik,
            "owner_name": owner_name,
            "owner_name_key": normalize_name(owner_name),
            "table_type": row.get("table_type", ""),
            "date": row.get("transaction_date", ""),
            "security_title": row.get("security_title", ""),
            "rows": [],
        })
        group["rows"].append(row)

    result = []
    for group in grouped.values():
        rows = group["rows"]
        row_signatures = [
            (
                row.get("detail_row_key", ""),
                row.get("table_type", ""),
                row.get("row_index", ""),
                row.get("transaction_date", ""),
                row.get("transaction_code", ""),
                row.get("shares_numeric", ""),
                row.get("price_per_share_numeric", ""),
                row.get("acquired_disposed_code", ""),
                row.get("security_title", ""),
            )
            for row in rows
        ]
        duplicate_rows = len(row_signatures) != len(set(row_signatures))
        quantities = [decimal_value(row.get("shares_numeric")) for row in rows]
        quantity_complete = all(value is not None for value in quantities)
        group["quantity"] = sum(quantities, Decimal("0")) if quantity_complete else None

        gross_values = []
        gross_complete = True
        for row, quantity in zip(rows, quantities):
            price = decimal_value(row.get("price_per_share_numeric"))
            if quantity is None or price is None:
                gross_complete = False
                break
            gross_values.append(quantity * price)
        group["gross"] = sum(gross_values, Decimal("0")) if gross_complete else None

        acceptances = sorted({
            str(row.get("acceptance_datetime_utc") or "").strip()
            for row in rows
            if str(row.get("acceptance_datetime_utc") or "").strip()
        })
        first_seen_values = sorted({
            str(row.get("first_seen_interval_upper_bound_utc") or row.get("first_seen_at_utc") or "").strip()
            for row in rows
            if str(row.get("first_seen_interval_upper_bound_utc") or row.get("first_seen_at_utc") or "").strip()
        })
        clocks_consistent = len(acceptances) <= 1 and len(first_seen_values) <= 1
        group["acceptance"] = acceptances[0] if len(acceptances) == 1 else ""
        group["first_seen_upper"] = first_seen_values[0] if len(first_seen_values) == 1 else ""
        group["clock_consistent"] = clocks_consistent
        group["duplicate_rows"] = duplicate_rows
        group["valid"] = quantity_complete and clocks_consistent and not duplicate_rows
        group["transaction_row_count"] = len(rows)
        group["transaction_row_indices"] = sorted(
            {str(row.get("row_index") or "") for row in rows if str(row.get("row_index") or "")}
        )
        group["owner_flags"] = parse_flag_object(group["owner"].get("remarks_flags_json"))
        group["transaction_footnote_flags"] = merge_flag_objects(*[
            parse_flag_object(row.get("footnote_flags_json")) for row in rows
        ])
        group["combined_flags"] = merge_flag_objects(
            group["owner_flags"], group["transaction_footnote_flags"]
        )
        result.append(group)
    return result


def build_crosswalk(
    form144_rows: list[dict],
    form4_rows: list[dict],
    owner_rows: list[dict],
    acceptance_reconciliation_rows: list[dict] | None = None,
) -> tuple[list[dict], dict]:
    owner_index, multi_owner = load_single_owner_index(owner_rows)
    reconciliation_rows = acceptance_reconciliation_rows or []
    acceptance_index: dict[str, dict] = {}
    for reconciliation in reconciliation_rows:
        accession = str(reconciliation.get("accession") or "").strip()
        if not accession:
            raise ValueError("blank_acceptance_reconciliation_accession")
        if accession in acceptance_index:
            raise ValueError(f"duplicate_acceptance_reconciliation_accession:{accession}")
        acceptance_index[accession] = reconciliation
    sales = form144_events(form144_rows, acceptance_index)
    transactions = [
        row for row in form4_rows
        if row.get("detail_type") == "transaction_row"
        and row.get("parse_status") == "parsed"
        and row.get("transaction_code") == "S"
        and row.get("acquired_disposed_code") == "D"
    ]
    all_sale_groups = build_form4_sale_groups(transactions, owner_index)
    sale_groups = [group for group in all_sale_groups if group["valid"]]
    invalid_sale_groups = [group for group in all_sale_groups if not group["valid"]]

    output = []
    ambiguous_events = 0
    candidate_pairs = []
    for sale in sales:
        candidates = []
        for group in sale_groups:
            if (
                sale["issuer_cik"] != group["issuer_cik"]
                or sale["owner_cik"] != group["owner_cik"]
                or sale["owner_name_key"] != group["owner_name_key"]
                or sale["date"] != group["date"]
                or sale["quantity"] != group["quantity"]
                or not security_matches(sale["security_class"], group["security_title"])
            ):
                continue
            candidates.append(group)
        if len(candidates) > 1:
            ambiguous_events += 1
        elif len(candidates) == 1:
            candidate_pairs.append((sale, candidates[0]))

    reuse_counts = {}
    for _, group in candidate_pairs:
        key = group["group_key"]
        reuse_counts[key] = reuse_counts.get(key, 0) + 1
    ambiguous_reuse_keys = {key for key, count in reuse_counts.items() if count > 1}

    for sale, group in candidate_pairs:
        if group["group_key"] in ambiguous_reuse_keys:
            continue
        gross = group["gross"]
        difference = (
            sale["reported_value"] - gross
            if sale["reported_value"] is not None and gross is not None
            else None
        )
        owner_flags = group["owner_flags"]
        transaction_flags = group["transaction_footnote_flags"]
        combined_flags = merge_flag_objects(
            group["combined_flags"],
            {"rule_10b5_1_mention": bool(sale["plan_adoption_dates"])},
        )
        output.append({
            "form144_event_role": sale["role"],
            "form144_accession": sale["accession"],
            "form4_accession": group["accession"],
            "issuer_cik": sale["issuer_cik"],
            "issuer_name": sale["issuer_name"] or group["issuer_name"],
            "owner_cik": sale["owner_cik"],
            "owner_name": sale["owner_name"],
            "transaction_date": sale["date"],
            "shares": str(sale["quantity"]),
            "transaction_code": "S",
            "acquired_disposed_code": "D",
            "security_class": sale["security_class"],
            "security_title": group["security_title"],
            "form4_table_type": group["table_type"],
            "form144_reported_value": str(sale["reported_value"]) if sale["reported_value"] is not None else "",
            "form4_calculated_gross_value": str(gross) if gross is not None else "",
            "value_difference": str(difference) if difference is not None else "",
            "form144_acceptance_utc": sale["acceptance"],
            "form144_acceptance_source": sale["acceptance_source"],
            "form144_acceptance_reconciliation_run_id": sale["acceptance_reconciliation_run_id"],
            "form144_acceptance_recovered_from_reconciliation": sale["acceptance_recovered_from_reconciliation"],
            "form144_public_availability_certified": sale["public_availability_certified"],
            "form144_first_seen_upper_utc": sale["first_seen_upper"],
            "form144_plan_adoption_dates_json": json.dumps(sale["plan_adoption_dates"], separators=(",", ":")),
            "form144_10b5_plan_date_present": bool(sale["plan_adoption_dates"]),
            "form4_acceptance_utc": group["acceptance"],
            "form4_first_seen_upper_utc": group["first_seen_upper"],
            "availability_relation": availability_relation(sale["role"], sale["acceptance"], group["acceptance"]),
            "form4_remarks_flags_json": json.dumps(owner_flags, sort_keys=True, separators=(",", ":")),
            "form4_transaction_footnote_flags_json": json.dumps(transaction_flags, sort_keys=True, separators=(",", ":")),
            "form4_combined_context_flags_json": json.dumps(combined_flags, sort_keys=True, separators=(",", ":")),
            "form4_transaction_row_count": group["transaction_row_count"],
            "form4_transaction_row_indices": json.dumps(group["transaction_row_indices"], separators=(",", ":")),
            "economic_context_class": economic_context(combined_flags),
            "signal_eligible": False,
            "historical_f80_membership_verified": False,
        })

    proposed_output = [row for row in output if row["form144_event_role"] == "PROPOSED_SALE"]
    missing_form144_acceptance = [
        row for row in proposed_output if not row["form144_acceptance_utc"]
    ]
    missing_form4_acceptance = [
        row for row in proposed_output if not row["form4_acceptance_utc"]
    ]
    unresolved_acceptance = [
        row for row in proposed_output
        if row["availability_relation"] == "ACCEPTANCE_CLOCK_UNRESOLVED"
    ]
    acceptance_clock_audit = {
        "proposed_sale_rows": len(proposed_output),
        "missing_form144_acceptance_rows": len(missing_form144_acceptance),
        "missing_form144_acceptance_accessions": sorted({
            row["form144_accession"] for row in missing_form144_acceptance
        }),
        "missing_form4_acceptance_rows": len(missing_form4_acceptance),
        "missing_form4_acceptance_accessions": sorted({
            row["form4_accession"] for row in missing_form4_acceptance
        }),
        "unresolved_acceptance_clock_rows": len(unresolved_acceptance),
    }

    sales_without_owner_identity = sorted({
        row.get("accession", "")
        for row in transactions
        if row.get("accession", "") not in owner_index
    })
    reconciliation_sale_events = [sale for sale in sales if sale["accession"] in acceptance_index]
    summary = {
        "phase": PHASE,
        "acceptance_reconciliation": {
            "reconciliation_rows": len(reconciliation_rows),
            "unique_reconciliation_accessions": len(acceptance_index),
            "form144_sale_events": len(sales),
            "form144_sale_events_with_reconciliation": len(reconciliation_sale_events),
            "form144_sale_events_acceptance_recovered": sum(
                1 for sale in sales if sale["acceptance_recovered_from_reconciliation"]
            ),
            "form144_sale_events_unresolved_after_reconciliation": sum(
                1 for sale in sales if not sale["acceptance"]
            ),
            "public_availability_certified_sale_events": sum(
                1 for sale in sales if str(sale["public_availability_certified"]).strip().lower() == "true"
            ),
            "signal_eligible_reconciliation_accessions": sum(
                1 for row in reconciliation_rows
                if str(row.get("signal_eligible") or "").strip().lower() == "true"
            ),
        },
        "acceptance_clock_audit": acceptance_clock_audit,
        "form144_proposed_sale_rows": sum(1 for x in form144_rows if x.get("detail_section") == "securities_information" and x.get("parse_status") == "parsed"),
        "form144_prior_sale_rows": sum(1 for x in form144_rows if x.get("detail_section") == "securities_sold_in_past_3_months" and x.get("parse_status") == "parsed"),
        "form144_amendment_detail_rows_excluded": sum(1 for x in form144_rows if x.get("form") == "144/A"),
        "form144_proposed_sale_rows_considered": sum(1 for x in sales if x["role"] == "PROPOSED_SALE"),
        "form144_prior_sale_rows_considered": sum(1 for x in sales if x["role"] == "PRIOR_SALE_HISTORY"),
        "form4_sale_disposition_rows": len(transactions),
        "form4_sale_groups_built": len(all_sale_groups),
        "form4_split_sale_groups": sum(1 for group in all_sale_groups if group["transaction_row_count"] > 1),
        "form4_split_sale_rows": sum(group["transaction_row_count"] for group in all_sale_groups if group["transaction_row_count"] > 1),
        "form4_invalid_sale_groups_quarantined": len(invalid_sale_groups),
        "form4_duplicate_sale_groups_quarantined": sum(1 for group in invalid_sale_groups if group["duplicate_rows"]),
        "form4_inconsistent_clock_groups_quarantined": sum(1 for group in invalid_sale_groups if not group["clock_consistent"]),
        "owner_sidecar_accessions": len(owner_index) + len(multi_owner),
        "single_owner_accessions_with_identity": len(owner_index),
        "multi_owner_accessions_quarantined": len(multi_owner),
        "matched_proposed_sales": sum(1 for x in output if x["form144_event_role"] == "PROPOSED_SALE"),
        "matched_prior_sales": sum(1 for x in output if x["form144_event_role"] == "PRIOR_SALE_HISTORY"),
        "matched_form4_accessions": len({row["form4_accession"] for row in output}),
        "ambiguous_form144_events_quarantined": ambiguous_events,
        "ambiguous_transaction_reuse_quarantined": len(ambiguous_reuse_keys),
        "form4_accessions_without_single_owner_identity": sum(
            1 for row in transactions if row.get("accession") not in owner_index
        ),
        "form4_sale_accessions_missing_owner_identity": sales_without_owner_identity,
        "signal_eligible_matches": 0,
        "historical_f80_membership_verified": False,
        "execution_intraday_time_known": False,
        "alpha_test_authorized": False,
    }
    return output, summary


def run_crosswalk(
    output_dir: Path,
    form144_path: Path = FORM144_PATH,
    form4_path: Path = FORM4_PATH,
    owners_path: Path = OWNERS_PATH,
    acceptance_reconciliation_path: Path = ACCEPTANCE_RECONCILIATION_PATH,
) -> dict:
    output_dir.mkdir(parents=True, exist_ok=True)
    rows, summary = build_crosswalk(
        read_csv(form144_path),
        read_csv(form4_path),
        read_csv(owners_path),
        read_csv(acceptance_reconciliation_path),
    )
    with (output_dir / "form144_form4_crosswalk.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=OUTPUT_FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    summary["crosswalk_rows"] = len(rows)
    summary["disposition"] = "DESCRIPTIVE_CROSSWALK_ONLY_NO_SIGNAL"
    (output_dir / "crosswalk_summary.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return summary


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--acceptance-reconciliation", type=Path, default=ACCEPTANCE_RECONCILIATION_PATH)
    args = parser.parse_args()
    print(json.dumps(run_crosswalk(args.output, acceptance_reconciliation_path=args.acceptance_reconciliation), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
