#!/usr/bin/env python3
"""Descriptive Form 4 purchase-universe overlap correction and cluster triage.

This is a data-quality and candidate-screening audit only. Transaction code P
covers an open-market OR private purchase; it does not establish venue. No
price/return data are read, and no candidate is promoted to a signal.
"""
from __future__ import annotations

import argparse
import csv
import json
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "research" / "data"
TRANSACTIONS = DATA / "sec_form4_first_seen" / "transaction_details.csv"
OWNERS = DATA / "sec_form4_first_seen" / "reporting_owners.csv"
STATIC_UNIVERSE = DATA / "finra_regsho_daily_first_seen" / "frozen_universe_335_tickers.csv"

EXCLUSION_FLAGS = {
    "automatic_sell_to_cover_mention",
    "compensation_or_vesting_mention",
    "employee_plan_mention",
    "exercise_price_payment_mention",
    "gift_or_donation_mention",
    "option_exercise_mention",
    "option_or_cashless_mention",
    "private_purchase_or_placement_mention",
    "rule_10b5_1_mention",
    "tax_or_withholding_mention",
    "tax_planning_mention",
    "trust_mention",
}
OUTPUT_DIR_DEFAULT = Path("phase689_form4_buy_cluster_triage")


def read_csv(path: Path) -> list[dict[str, str]]:
    if not path.exists() or path.stat().st_size == 0:
        return []
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def parse_bool(value: Any) -> bool:
    return str(value or "").strip().lower() in {"true", "1", "yes", "y"}


def parse_flags(value: Any) -> dict[str, bool]:
    if not value:
        return {}
    try:
        parsed = json.loads(str(value))
    except (json.JSONDecodeError, TypeError):
        return {}
    if not isinstance(parsed, dict):
        return {}
    return {
        str(key): parse_bool(flag)
        for key, flag in parsed.items()
        if parse_bool(flag)
    }


def decimal_value(value: Any) -> Decimal | None:
    if value is None or not str(value).strip():
        return None
    try:
        number = Decimal(str(value).strip())
    except (InvalidOperation, ValueError):
        return None
    return number if number.is_finite() else None


def parse_timestamp(value: Any) -> datetime | None:
    text = str(value or "").strip()
    if not text:
        return None
    try:
        return datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        return None


def first_seen_lag_days(row: dict[str, str]) -> float | None:
    seen = parse_timestamp(
        row.get("first_seen_interval_upper_bound_utc")
        or row.get("first_seen_at_utc")
    )
    trade_date = str(row.get("transaction_date") or "").strip()
    if seen is None or not trade_date:
        return None
    try:
        trade = datetime.fromisoformat(trade_date + "T00:00:00+00:00")
    except ValueError:
        return None
    return (seen - trade).total_seconds() / 86400.0


def load_owner_groups(owner_rows: list[dict[str, str]]) -> dict[str, list[dict[str, str]]]:
    grouped: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in owner_rows:
        if row.get("parse_status") == "parsed":
            grouped[str(row.get("accession") or "")].append(row)
    return dict(grouped)


def owner_status(rows: list[dict[str, str]]) -> str:
    if not rows:
        return "MISSING_OWNER_SIDECAR"
    declared = max((int(row.get("reporting_owner_count") or 0) for row in rows), default=0)
    if declared > 1 or len(rows) > 1 or any(
        row.get("line_owner_link_status") == "MULTI_OWNER_FILING_GRAIN_ONLY_NO_LINE_LINK"
        for row in rows
    ):
        return "MULTI_OWNER_FILING_GRAIN_ONLY"
    if (
        declared == 1
        and len(rows) == 1
        and rows[0].get("line_owner_link_status") == "SINGLE_REPORTING_OWNER_FILING_GRAIN_ONLY"
        and rows[0].get("owner_cik")
        and rows[0].get("owner_name")
    ):
        return "SINGLE_OWNER_FILING_GRAIN_ONLY"
    return "OWNER_IDENTITY_UNRESOLVED"


def owner_hash_pair_matches(transaction: dict[str, str], rows: list[dict[str, str]]) -> bool:
    xml_hash = str(transaction.get("xml_sha256") or "")
    submission_hash = str(transaction.get("submission_sha256") or "")
    return bool(xml_hash and submission_hash) and any(
        row.get("source_xml_sha256") == xml_hash
        and row.get("submission_sha256") == submission_hash
        for row in rows
    )


def read_static_tickers(path: Path) -> set[str]:
    return {
        str(row.get("Ticker") or "").strip().upper()
        for row in read_csv(path)
        if str(row.get("Ticker") or "").strip()
    }


def candidate_tier(group: dict[str, Any]) -> str:
    if group["multi_owner_accessions"] or group["missing_owner_accessions"]:
        return "QUARANTINE_OWNER_IDENTITY"
    if group["date_or_symbol_anomaly"]:
        return "QUARANTINE_DATE_OR_SYMBOL_ANOMALY"
    if group["distinct_single_owner_ciks"] >= 2:
        if (
            group["all_rows_direct"]
            and not group["exclusion_flags"]
            and not group["nature_of_ownership_values"]
            and group["all_owner_hash_pairs_match"]
            and group["all_original_filings"]
            and group["all_first_seen_bounds_present"]
            and group["all_acceptance_present"]
        ):
            return "MULTI_REPORTING_PERSON_DIRECT_UNFLAGGED_CANDIDATE"
        return "MULTI_REPORTING_PERSON_MIXED_OR_CONTEXT"
    if group["accession_count"] >= 2:
        return "REPEAT_SINGLE_REPORTING_PERSON"
    return "SINGLE_REPORTING_PERSON_OBSERVATION"


def build_audit(
    transaction_rows: list[dict[str, str]],
    owner_rows: list[dict[str, str]],
    static_tickers: set[str],
) -> tuple[dict[str, Any], list[dict[str, Any]], list[dict[str, Any]]]:
    owners_by_accession = load_owner_groups(owner_rows)
    purchases = [
        row for row in transaction_rows
        if row.get("detail_type") == "transaction_row"
        and row.get("parse_status") == "parsed"
        and row.get("table_type") == "non_derivative"
        and row.get("transaction_code") == "P"
        and row.get("acquired_disposed_code") == "A"
    ]

    enriched: list[dict[str, Any]] = []
    for row in purchases:
        accession = str(row.get("accession") or "")
        sidecar = owners_by_accession.get(accession, [])
        status = owner_status(sidecar)
        single_owner = sidecar[0] if status == "SINGLE_OWNER_FILING_GRAIN_ONLY" else None
        flag_keys = set(parse_flags(row.get("footnote_flags_json")))
        for owner in sidecar:
            flag_keys.update(parse_flags(owner.get("remarks_flags_json")))
        ticker = str(row.get("issuer_trading_symbol_normalized") or "").strip().upper()
        lag = first_seen_lag_days(row)
        enriched.append({
            "source": row,
            "accession": accession,
            "ticker": ticker,
            "owner_status": status,
            "single_owner": single_owner,
            "sidecar_rows": sidecar,
            "context_flags": sorted(flag_keys),
            "exclusion_flags": sorted(flag_keys.intersection(EXCLUSION_FLAGS)),
            "nature_of_ownership": str(row.get("nature_of_ownership") or "").strip(),
            "first_seen_upper": str(
                row.get("first_seen_interval_upper_bound_utc")
                or row.get("first_seen_at_utc")
                or ""
            ),
            "acceptance": str(row.get("acceptance_datetime_utc") or ""),
            "first_seen_lag_days": lag,
            "owner_hash_pair_match": owner_hash_pair_matches(row, sidecar),
            "static_335_overlap": ticker in static_tickers,
        })

    grouped: dict[tuple[str, str, str], list[dict[str, Any]]] = defaultdict(list)
    for item in enriched:
        row = item["source"]
        key = (
            str(row.get("issuer_cik") or ""),
            item["ticker"],
            str(row.get("issuer_name") or ""),
        )
        grouped[key].append(item)

    clusters: list[dict[str, Any]] = []
    for (issuer_cik, ticker, issuer_name), items in sorted(grouped.items()):
        accessions = sorted({item["accession"] for item in items})
        multi_accessions = sorted({
            item["accession"] for item in items
            if item["owner_status"] == "MULTI_OWNER_FILING_GRAIN_ONLY"
        })
        missing_accessions = sorted({
            item["accession"] for item in items
            if item["owner_status"] in {
                "MISSING_OWNER_SIDECAR", "OWNER_IDENTITY_UNRESOLVED"
            }
        })
        single_owner_rows: dict[str, dict[str, str]] = {}
        for item in items:
            if item["single_owner"]:
                owner = item["single_owner"]
                single_owner_rows[owner["owner_cik"]] = owner

        context_flags = sorted({
            flag for item in items for flag in item["context_flags"]
        })
        exclusion_flags = sorted({
            flag for item in items for flag in item["exclusion_flags"]
        })
        nature_values = sorted({
            item["nature_of_ownership"] for item in items
            if item["nature_of_ownership"]
        })
        trade_dates = sorted({
            str(item["source"].get("transaction_date") or "")
            for item in items if item["source"].get("transaction_date")
        })
        seen_bounds = sorted({item["first_seen_upper"] for item in items if item["first_seen_upper"]})
        direct_rows = sum(
            1 for item in items if item["source"].get("direct_indirect") == "D"
        )
        indirect_rows = sum(
            1 for item in items if item["source"].get("direct_indirect") == "I"
        )
        quantities = [decimal_value(item["source"].get("shares_numeric")) for item in items]
        gross_values: list[Decimal] = []
        gross_complete = True
        for item in items:
            shares = decimal_value(item["source"].get("shares_numeric"))
            price = decimal_value(item["source"].get("price_per_share_numeric"))
            if shares is None or price is None:
                gross_complete = False
                break
            gross_values.append(shares * price)
        gross_notional = sum(gross_values, Decimal("0")) if gross_complete else None
        shares_complete = all(value is not None for value in quantities)
        share_total = sum((value for value in quantities if value is not None), Decimal("0"))
        lag_values = [item["first_seen_lag_days"] for item in items]
        date_or_symbol_anomaly = (
            ticker in {"", "N/A"}
            or any(not date or date < "2026-01-01" for date in trade_dates)
            or any(value is None or value < 0 or value > 30 for value in lag_values)
        )
        group: dict[str, Any] = {
            "issuer_cik": issuer_cik,
            "ticker": ticker,
            "issuer_name": issuer_name,
            "row_count": len(items),
            "accession_count": len(accessions),
            "accessions": accessions,
            "distinct_single_owner_ciks": len(single_owner_rows),
            "single_owner_details": [
                {
                    "accession": owner.get("accession"),
                    "owner_cik": owner.get("owner_cik"),
                    "owner_name": owner.get("owner_name"),
                    "is_director": parse_bool(owner.get("is_director")),
                    "is_officer": parse_bool(owner.get("is_officer")),
                    "is_ten_percent_owner": parse_bool(owner.get("is_ten_percent_owner")),
                    "officer_title": owner.get("officer_title") or "",
                }
                for owner in sorted(
                    single_owner_rows.values(),
                    key=lambda value: (value.get("owner_cik") or "")
                )
            ],
            "multi_owner_accessions": multi_accessions,
            "missing_owner_accessions": missing_accessions,
            "trade_dates": trade_dates,
            "first_seen_upper_max": seen_bounds[-1] if seen_bounds else "",
            "all_first_seen_bounds_present": len(seen_bounds) > 0 and all(
                item["first_seen_upper"] for item in items
            ),
            "all_acceptance_present": all(item["acceptance"] for item in items),
            "all_rows_direct": direct_rows == len(items),
            "direct_rows": direct_rows,
            "indirect_rows": indirect_rows,
            "total_shares": str(share_total) if shares_complete else "",
            "gross_notional_usd": format(gross_notional, ".2f") if gross_notional is not None else "",
            "gross_notional_complete": gross_complete,
            "context_flags": context_flags,
            "exclusion_flags": exclusion_flags,
            "nature_of_ownership_values": nature_values,
            "static_335_overlap_rows": sum(1 for item in items if item["static_335_overlap"]),
            "owner_hash_pair_match_rows": sum(1 for item in items if item["owner_hash_pair_match"]),
            "all_owner_hash_pairs_match": all(item["owner_hash_pair_match"] for item in items),
            "all_original_filings": all(
                not parse_bool(item["source"].get("is_amendment"))
                for item in items
            ),
            "date_or_symbol_anomaly": date_or_symbol_anomaly,
            "all_public_availability_certified": all(
                parse_bool(item["source"].get("public_availability_certified"))
                for item in items
            ),
            "all_research_observation_eligible": all(
                parse_bool(item["source"].get("research_observation_eligible"))
                for item in items
            ),
            "all_signal_eligible": all(
                parse_bool(item["source"].get("signal_eligible"))
                for item in items
            ),
        }
        group["candidate_tier"] = candidate_tier(group)
        clusters.append(group)

    tier_counts = Counter(group["candidate_tier"] for group in clusters)
    overlap_items = [item for item in enriched if item["static_335_overlap"]]
    overlap_tickers = sorted({item["ticker"] for item in overlap_items})
    overlap_accessions = sorted({item["accession"] for item in overlap_items})
    overlap_by_ticker = []
    for ticker in overlap_tickers:
        ticker_items = [item for item in overlap_items if item["ticker"] == ticker]
        overlap_by_ticker.append({
            "ticker": ticker,
            "rows": len(ticker_items),
            "accessions": sorted({item["accession"] for item in ticker_items}),
            "owners": sorted({
                item["single_owner"].get("owner_name", "")
                for item in ticker_items if item["single_owner"]
            }),
            "direct_rows": sum(
                1 for item in ticker_items
                if item["source"].get("direct_indirect") == "D"
            ),
            "indirect_rows": sum(
                1 for item in ticker_items
                if item["source"].get("direct_indirect") == "I"
            ),
            "context_flags": sorted({
                flag for item in ticker_items for flag in item["context_flags"]
            }),
            "nature_of_ownership_values": sorted({
                item["nature_of_ownership"] for item in ticker_items
                if item["nature_of_ownership"]
            }),
        })

    unmatched_rows = [item for item in enriched if not item["owner_hash_pair_match"]]
    unmatched_accessions = sorted({item["accession"] for item in unmatched_rows})
    summary: dict[str, Any] = {
        "phase": 689,
        "input_transaction_detail_rows": len(transaction_rows),
        "non_derivative_code_p_acquired_rows": len(purchases),
        "unique_accessions": len({item["accession"] for item in enriched}),
        "unique_issuers": len(grouped),
        "unique_tickers_including_na": len({item["ticker"] for item in enriched}),
        "static_335_overlap": {
            "universe_ticker_count": len(static_tickers),
            "rows": len(overlap_items),
            "tickers": overlap_tickers,
            "accessions": overlap_accessions,
            "rows_by_ticker": overlap_by_ticker,
        },
        "owner_sidecar_hash_pair": {
            "matched_rows": len(enriched) - len(unmatched_rows),
            "unmatched_rows": len(unmatched_rows),
            "unmatched_accessions": unmatched_accessions,
        },
        "availability_and_eligibility": {
            "rows_with_acceptance_datetime": sum(1 for item in enriched if item["acceptance"]),
            "rows_with_first_seen_upper_bound": sum(1 for item in enriched if item["first_seen_upper"]),
            "public_availability_certified_rows": sum(
                1 for item in enriched
                if parse_bool(item["source"].get("public_availability_certified"))
            ),
            "research_observation_eligible_rows": sum(
                1 for item in enriched
                if parse_bool(item["source"].get("research_observation_eligible"))
            ),
            "signal_eligible_rows": sum(
                1 for item in enriched
                if parse_bool(item["source"].get("signal_eligible"))
            ),
        },
        "candidate_tier_counts": dict(sorted(tier_counts.items())),
        "candidate_issuers": [
            {
                "ticker": group["ticker"],
                "issuer_name": group["issuer_name"],
                "row_count": group["row_count"],
                "accession_count": group["accession_count"],
                "distinct_single_owner_ciks": group["distinct_single_owner_ciks"],
                "total_shares": group["total_shares"],
                "gross_notional_usd": group["gross_notional_usd"],
                "trade_dates": group["trade_dates"],
                "first_seen_upper_max": group["first_seen_upper_max"],
                "candidate_tier": group["candidate_tier"],
            }
            for group in sorted(
                clusters,
                key=lambda value: Decimal(value["gross_notional_usd"] or "0"),
                reverse=True,
            )
            if group["candidate_tier"] == "MULTI_REPORTING_PERSON_DIRECT_UNFLAGGED_CANDIDATE"
        ],
        "decision": {
            "signal_promoted": False,
            "alpha_test_authorized": False,
            "return_data_read": False,
            "oos_test_run": False,
            "bootstrap_or_loo_run": False,
            "holdout_opened": False,
            "baseline_changed": False,
            "baseline": "F80_TOP20_PARTIAL50_BASELINE_C20",
            "data_spend_usd": 0,
            "reason": (
                "Descriptive screen only: Form 4 code P does not distinguish open-market "
                "from private purchases; public availability is not certified; historical "
                "F80 membership and return coverage are absent."
            ),
        },
    }
    return summary, clusters, enriched


def write_csv(path: Path, rows: list[dict[str, Any]], fields: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            normalized = {}
            for key, value in row.items():
                normalized[key] = (
                    json.dumps(value, sort_keys=True, separators=(",", ":"))
                    if isinstance(value, (dict, list))
                    else value
                )
            writer.writerow(normalized)


def run(output_dir: Path) -> dict[str, Any]:
    transactions = read_csv(TRANSACTIONS)
    owners = read_csv(OWNERS)
    static_tickers = read_static_tickers(STATIC_UNIVERSE)
    summary, clusters, enriched = build_audit(transactions, owners, static_tickers)
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "summary.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    cluster_fields = [
        "issuer_cik", "ticker", "issuer_name", "row_count", "accession_count",
        "accessions", "distinct_single_owner_ciks", "single_owner_details",
        "multi_owner_accessions", "missing_owner_accessions", "trade_dates",
        "first_seen_upper_max", "all_first_seen_bounds_present", "all_acceptance_present",
        "all_rows_direct", "direct_rows", "indirect_rows", "total_shares",
        "gross_notional_usd", "gross_notional_complete", "context_flags",
        "exclusion_flags", "nature_of_ownership_values", "static_335_overlap_rows",
        "owner_hash_pair_match_rows", "all_owner_hash_pairs_match", "all_original_filings",
        "date_or_symbol_anomaly", "all_public_availability_certified",
        "all_research_observation_eligible", "all_signal_eligible", "candidate_tier",
    ]
    write_csv(output_dir / "issuer_clusters.csv", clusters, cluster_fields)
    purchase_rows = []
    for item in enriched:
        row = item["source"]
        owner = item["single_owner"] or {}
        purchase_rows.append({
            "accession": item["accession"],
            "issuer_cik": row.get("issuer_cik"),
            "issuer_name": row.get("issuer_name"),
            "ticker": item["ticker"],
            "transaction_date": row.get("transaction_date"),
            "owner_status": item["owner_status"],
            "owner_cik": owner.get("owner_cik", ""),
            "owner_name": owner.get("owner_name", ""),
            "is_director": owner.get("is_director", ""),
            "is_officer": owner.get("is_officer", ""),
            "officer_title": owner.get("officer_title", ""),
            "direct_indirect": row.get("direct_indirect"),
            "nature_of_ownership": item["nature_of_ownership"],
            "shares": row.get("shares_numeric"),
            "price_per_share": row.get("price_per_share_numeric"),
            "first_seen_upper": item["first_seen_upper"],
            "acceptance_datetime_utc": item["acceptance"],
            "first_seen_lag_days": (
                f"{item['first_seen_lag_days']:.4f}"
                if item["first_seen_lag_days"] is not None else ""
            ),
            "context_flags": item["context_flags"],
            "static_335_overlap": item["static_335_overlap"],
            "owner_hash_pair_match": item["owner_hash_pair_match"],
            "public_availability_certified": parse_bool(row.get("public_availability_certified")),
            "research_observation_eligible": parse_bool(row.get("research_observation_eligible")),
            "signal_eligible": parse_bool(row.get("signal_eligible")),
        })
    purchase_fields = [
        "accession", "issuer_cik", "issuer_name", "ticker", "transaction_date",
        "owner_status", "owner_cik", "owner_name", "is_director", "is_officer",
        "officer_title", "direct_indirect", "nature_of_ownership", "shares",
        "price_per_share", "first_seen_upper", "acceptance_datetime_utc",
        "first_seen_lag_days", "context_flags", "static_335_overlap",
        "owner_hash_pair_match", "public_availability_certified",
        "research_observation_eligible", "signal_eligible",
    ]
    write_csv(output_dir / "purchase_rows.csv", purchase_rows, purchase_fields)
    return summary


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", default=str(OUTPUT_DIR_DEFAULT))
    args = parser.parse_args()
    summary = run(Path(args.output_dir))
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
