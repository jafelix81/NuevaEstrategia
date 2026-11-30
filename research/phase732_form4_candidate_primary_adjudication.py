#!/usr/bin/env python3
"""Phase 732: immutable Form 4 candidate-cluster adjudication.

Reads only the exact main-branch CSV vintage recorded below. No network access,
price/return data, or mutable current-ledger lookup is used.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import subprocess
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

SOURCE_COMMIT = "7a1bd51ce4690f75c22c26917e9124a6d36804b9"
INPUTS = {
    "transaction_details": {
        "path": "research/data/sec_form4_first_seen/transaction_details.csv",
        "git_blob_sha": "e453ac3aee49471c853874616b0184eb8cf59e84",
        "bytes": 677276,
    },
    "reporting_owners": {
        "path": "research/data/sec_form4_first_seen/reporting_owners.csv",
        "git_blob_sha": "6b81e24f7fb57356d4bde83b1cc73fabbaa12a6e",
        "bytes": 199477,
    },
    "footnote_references": {
        "path": "research/data/sec_form4_first_seen/footnote_references.csv",
        "git_blob_sha": "760a925353a1f12f6cc1be48aa35618c2749a3e7",
        "bytes": 576876,
    },
    "static_335": {
        "path": "research/data/finra_regsho_daily_first_seen/frozen_universe_335_tickers.csv",
        "git_blob_sha": "7edbd62b4fb34a6123276e4ce45cb3c1c62479c7",
        "bytes": 1453,
    },
}

PRIMARY_SOURCES = {
    "ACON": [
        "https://www.sec.gov/Archives/edgar/data/1635077/000168316826009023/0001683168-26-009023-index.htm",
        "https://www.sec.gov/Archives/edgar/data/1252905/000168316826009023/0001683168-26-009023.txt",
        "https://www.sec.gov/Archives/edgar/data/1635077/000168316826009022/0001683168-26-009022-index.htm",
        "https://www.sec.gov/Archives/edgar/data/1310687/000168316826009022/0001683168-26-009022.txt",
    ],
    "HOS": [
        "https://www.sec.gov/Archives/edgar/data/866829/000128459126000004/0001284591-26-000004-index.htm",
        "https://www.sec.gov/Archives/edgar/data/866829/000128459126000004/0001284591-26-000004.txt",
        "https://www.sec.gov/Archives/edgar/data/866829/000131248226000001/0001312482-26-000001-index.htm",
        "https://www.sec.gov/Archives/edgar/data/866829/000131248226000001/0001312482-26-000001.txt",
    ],
    "PRE": [],
}


def _git_show(repo_root: Path, path: str) -> bytes:
    proc = subprocess.run(
        ["git", "show", f"{SOURCE_COMMIT}:{path}"],
        cwd=repo_root,
        check=True,
        capture_output=True,
    )
    return proc.stdout


def _git_blob_sha(data: bytes) -> str:
    header = f"blob {len(data)}\0".encode("ascii")
    return hashlib.sha1(header + data).hexdigest()


def _read_csv(data: bytes) -> list[dict[str, str]]:
    text = data.decode("utf-8-sig")
    return list(csv.DictReader(io.StringIO(text, newline="")))


def _true(value: object) -> bool:
    return str(value or "").strip().lower() in {"true", "1", "yes"}


def _false(value: object) -> bool:
    return str(value or "").strip().lower() in {"false", "0", "no"}


def _money(value: Decimal) -> str:
    return str(value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def _resolved_footnotes(rows: list[dict[str, str]]) -> list[dict[str, str]]:
    return [
        row for row in rows
        if row.get("footnote_id", "").strip()
        and row.get("footnote_text", "").strip()
        and row.get("reference_resolution_status", "").strip() == "RESOLVED"
    ]


def build_manifest(repo_root: Path) -> dict:
    source_bytes: dict[str, bytes] = {}
    source_meta = {}
    for key, spec in INPUTS.items():
        data = _git_show(repo_root, spec["path"])
        actual_sha = _git_blob_sha(data)
        if len(data) != spec["bytes"] or actual_sha != spec["git_blob_sha"]:
            raise ValueError(f"immutable_input_mismatch:{key}:{len(data)}:{actual_sha}")
        source_bytes[key] = data
        source_meta[key] = {
            "path": spec["path"],
            "bytes": len(data),
            "git_blob_sha": actual_sha,
        }

    tx_all = _read_csv(source_bytes["transaction_details"])
    owner_all = _read_csv(source_bytes["reporting_owners"])
    footnote_all = _read_csv(source_bytes["footnote_references"])
    universe_rows = _read_csv(source_bytes["static_335"])
    universe = {
        row.get("Ticker", "").strip().upper()
        for row in universe_rows
        if row.get("Ticker", "").strip()
    }

    tx = [
        row for row in tx_all
        if row.get("detail_type") == "transaction_row"
        and row.get("issuer_trading_symbol_normalized", "").strip().upper()
        in {"ACON", "HOS", "PRE"}
    ]
    accessions = sorted({row["accession"] for row in tx})
    owners_by_accession: dict[str, list[dict[str, str]]] = defaultdict(list)
    footnotes_by_accession: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in owner_all:
        if row.get("accession") in accessions:
            owners_by_accession[row["accession"]].append(row)
    for row in footnote_all:
        if row.get("accession") in accessions:
            footnotes_by_accession[row["accession"]].append(row)

    candidates = []
    for ticker in ("ACON", "HOS", "PRE"):
        rows = [r for r in tx if r["issuer_trading_symbol_normalized"].upper() == ticker]
        ticker_accessions = sorted({r["accession"] for r in rows})
        ticker_owners = [
            owner for accession in ticker_accessions
            for owner in owners_by_accession.get(accession, [])
        ]
        resolved = [
            note for accession in ticker_accessions
            for note in _resolved_footnotes(footnotes_by_accession.get(accession, []))
        ]
        dates = sorted({r["transaction_date"] for r in rows if r["transaction_date"]})
        shares = sum((Decimal(r["shares_numeric"]) for r in rows), Decimal("0"))
        notional = sum(
            (Decimal(r["shares_numeric"]) * Decimal(r["price_per_share_numeric"]) for r in rows),
            Decimal("0"),
        )
        public_market = [
            note for note in resolved
            if "public market" in note["footnote_text"].lower()
        ]
        weighted_average = [
            note for note in resolved
            if "weighted average price" in note["footnote_text"].lower()
        ]
        venue_terms = ("public market", "open market", "private purchase", "private placement")
        any_venue_term = any(
            term in note["footnote_text"].lower()
            for note in resolved for term in venue_terms
        )
        if ticker == "ACON":
            classification = "ISSUER_REPORTED_PUBLIC_MARKET_PURCHASE_TEXT"
            if len(public_market) != 2 or len(rows) != 2:
                raise ValueError("acon_primary_footnote_cohort_changed")
        elif ticker == "HOS":
            classification = "WEIGHTED_AVERAGE_PRICE_ONLY_VENUE_UNRESOLVED"
            if len(weighted_average) != 2 or any_venue_term or len(rows) != 2:
                raise ValueError("hos_primary_footnote_cohort_changed")
        else:
            classification = "NO_FOOTNOTE_REFERENCE_VENUE_UNRESOLVED"
            if resolved or len(rows) != 8:
                raise ValueError("pre_primary_footnote_cohort_changed")

        owner_counts = {
            accession: len(owners_by_accession.get(accession, []))
            for accession in ticker_accessions
        }
        if any(count != 1 for count in owner_counts.values()):
            raise ValueError(f"owner_sidecar_not_single_owner:{ticker}")
        if any(r.get("transaction_code") != "P" or r.get("acquired_disposed_code") != "A" for r in rows):
            raise ValueError(f"transaction_code_cohort_changed:{ticker}")
        if any(r.get("direct_indirect") != "D" for r in rows):
            raise ValueError(f"ownership_directness_changed:{ticker}")
        if any(not _false(r.get("aff10b5one_filing_flag")) for r in rows):
            raise ValueError(f"10b5_flag_changed:{ticker}")
        if any(_true(r.get("signal_eligible")) or _true(r.get("research_observation_eligible")) for r in rows):
            raise ValueError(f"eligibility_flag_changed:{ticker}")
        if any(_true(r.get("public_availability_certified")) for r in rows):
            raise ValueError(f"public_availability_flag_changed:{ticker}")

        role_profiles = []
        for owner in ticker_owners:
            roles = []
            if _true(owner.get("is_officer")):
                roles.append("OFFICER")
            if _true(owner.get("is_director")):
                roles.append("DIRECTOR")
            if _true(owner.get("is_ten_percent_owner")):
                roles.append("TEN_PERCENT_OWNER")
            role_profiles.append("+".join(sorted(roles)) if roles else "OTHER_OR_UNCLASSIFIED")

        intervals = []
        for accession in ticker_accessions:
            subset = [r for r in rows if r["accession"] == accession]
            def unique(field: str) -> str:
                values = sorted({r.get(field, "").strip() for r in subset if r.get(field, "").strip()})
                if len(values) != 1:
                    raise ValueError(f"non_unique_clock:{ticker}:{accession}:{field}")
                return values[0]
            intervals.append({
                "accession": accession,
                "acceptance_datetime_utc": unique("acceptance_datetime_utc"),
                "first_seen_lower_bound_utc": unique("first_seen_interval_lower_bound_utc"),
                "first_seen_upper_bound_utc": unique("first_seen_interval_upper_bound_utc"),
                "first_seen_interval_status": unique("first_seen_interval_status"),
                "first_seen_poll_run_id": unique("first_seen_poll_run_id"),
                "xml_sha256": unique("xml_sha256"),
            })

        candidates.append({
            "ticker": ticker,
            "issuer_cik": sorted({r["issuer_cik"] for r in rows}),
            "transaction_rows": len(rows),
            "accessions": ticker_accessions,
            "reporting_owner_rows": len(ticker_owners),
            "owner_role_profiles": sorted(role_profiles),
            "transaction_dates": dates,
            "issuer_date_clusters": len(dates),
            "reported_shares": str(shares.quantize(Decimal("1"))),
            "shares_times_reported_price_usd": _money(notional),
            "all_direct": True,
            "all_code_p_acquired": True,
            "all_filing_level_10b5_flags_false": True,
            "resolved_footnote_references": len(resolved),
            "public_market_text_references": len(public_market),
            "weighted_average_price_references": len(weighted_average),
            "venue_classification": classification,
            "primary_documents_reviewed": ticker in {"ACON", "HOS"},
            "primary_source_urls": PRIMARY_SOURCES[ticker],
            "outside_static_335": ticker not in universe,
            "availability_intervals": intervals,
            "all_rows_public_availability_uncertified": all(
                not _true(r.get("public_availability_certified")) for r in rows
            ),
            "all_rows_research_and_signal_ineligible": all(
                not _true(r.get("research_observation_eligible"))
                and not _true(r.get("signal_eligible"))
                for r in rows
            ),
        })

    issuer_date_clusters = sum(item["issuer_date_clusters"] for item in candidates)
    return {
        "phase": 732,
        "audit_date": "2026-11-29",
        "status": "PASS_BOUNDED_FORM4_PRIMARY_CANDIDATE_ADJUDICATION",
        "source_commit": SOURCE_COMMIT,
        "inputs": source_meta,
        "cohort": {
            "tickers": ["ACON", "HOS", "PRE"],
            "transaction_rows": len(tx),
            "unique_accessions": len(accessions),
            "issuer_clusters": len(candidates),
            "issuer_date_clusters": issuer_date_clusters,
            "all_rows_code_p_acquired_direct": True,
            "all_accessions_single_owner_sidecar": True,
            "all_rows_filing_level_10b5_false": True,
            "all_rows_public_availability_certified": False,
            "all_rows_signal_eligible": False,
            "static_335_tickers": len(universe),
            "tickers_outside_static_335": ["ACON", "HOS", "PRE"],
        },
        "candidates": candidates,
        "interpretation": {
            "ACON": "Two direct same-date purchases by an officer and a director; both SEC footnotes say the common stock was purchased on the public market. This is one issuer-date observation, not two independent issuer events. The issuer-reported wording does not certify exchange venue or discretionary intent.",
            "HOS": "Two direct same-date purchases by an officer/director and a director. Both footnotes explain weighted-average prices only; execution venue remains unresolved.",
            "PRE": "Eight direct purchase rows across three reporting persons, three accessions and three trade dates. The committed footnote ledger has no transaction footnote references; execution venue remains unresolved and the primary filings were not independently reviewed in this phase.",
        },
        "controls": {
            "return_data_read": False,
            "alpha_test_authorized": False,
            "oos_tested": False,
            "bootstrap_loo": False,
            "holdout_used": False,
            "signal_promoted": False,
            "production_changed": False,
            "historical_f80_membership_verified": False,
            "security_master_pit_verified": False,
            "public_availability_certified": False,
            "data_spend_usd": 0,
            "f80_baseline_frozen": True,
        },
        "decision": "RETAIN_ACON_AS_ONE_BROAD_UNIVERSE_ISSUER_DATE_CANDIDATE_ONLY; HOS_AND_PRE_VENUE_UNRESOLVED; NO_SIGNAL",
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="phase732_output/manifest.json")
    args = parser.parse_args()
    result = build_manifest(Path(__file__).resolve().parents[1])
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "phase": result["phase"],
        "status": result["status"],
        "transaction_rows": result["cohort"]["transaction_rows"],
        "unique_accessions": result["cohort"]["unique_accessions"],
        "issuer_date_clusters": result["cohort"]["issuer_date_clusters"],
        "decision": result["decision"],
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
