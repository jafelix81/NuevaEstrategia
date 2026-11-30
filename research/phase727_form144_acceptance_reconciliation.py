#!/usr/bin/env python3
"""Audit the Form 144 acceptance-clock sidecar against the append-only event ledger.

Acceptance is filing metadata, not proof of exact public dissemination. First-seen
poll receipt remains an upper bound, not an exact public-release timestamp.
This audit does not alter either source ledger or authorize a trading signal.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

DEFAULT_EVENTS = Path("research/data/sec_form144_first_seen/events.csv")
DEFAULT_RECONCILIATION = Path("research/data/sec_form144_first_seen/acceptance_reconciliation.csv")


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames or "accession" not in reader.fieldnames:
            raise ValueError(f"missing_accession_column:{path}")
        rows = list(reader)
    if any(not str(row.get("accession") or "").strip() for row in rows):
        raise ValueError(f"blank_accession:{path}")
    return rows


def unique_index(rows: list[dict[str, str]], label: str) -> dict[str, dict[str, str]]:
    index: dict[str, dict[str, str]] = {}
    for row in rows:
        accession = str(row.get("accession") or "").strip()
        if accession in index:
            raise ValueError(f"duplicate_{label}_accession:{accession}")
        index[accession] = row
    return index


def parse_utc(value: str, *, field: str, accession: str) -> datetime:
    raw = str(value or "").strip()
    if not raw:
        raise ValueError(f"missing_{field}:{accession}")
    try:
        parsed = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"invalid_{field}:{accession}:{raw}") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"timezone_naive_{field}:{accession}:{raw}")
    return parsed.astimezone(timezone.utc)


def parse_bool(value: str, *, field: str, accession: str) -> bool:
    normalized = str(value or "").strip().lower()
    if normalized == "true":
        return True
    if normalized == "false":
        return False
    raise ValueError(f"invalid_{field}:{accession}:{value!r}")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def distribution(values: list[float]) -> dict[str, float | int | None]:
    clean = sorted(float(value) for value in values)
    if not clean:
        return {"n": 0, "min": None, "p25": None, "median": None, "p75": None, "max": None}

    def pick(p: float) -> float:
        return round(clean[int((len(clean) - 1) * p)], 10)

    return {
        "n": len(clean),
        "min": round(clean[0], 10),
        "p25": pick(0.25),
        "median": pick(0.50),
        "p75": pick(0.75),
        "max": round(clean[-1], 10),
    }


def build_summary(events_path: Path, reconciliation_path: Path) -> dict[str, Any]:
    event_rows = read_csv(events_path)
    reconciliation_rows = read_csv(reconciliation_path)
    events = unique_index(event_rows, "event")
    reconciliations = unique_index(reconciliation_rows, "acceptance_reconciliation")

    missing_before = sum(1 for event in events.values() if not str(event.get("submission_acceptance_utc") or "").strip())
    recovered = 0
    prepopulated_matching = 0
    unresolved_after = 0
    event_without_reconciliation = 0
    reconciliation_without_event = 0
    acceptance_after_first_seen = 0
    feed_updated_mismatches = 0
    first_seen_mismatches = 0
    acceptance_conflicts = 0
    stored_lag_mismatches = 0
    source_counts: Counter[str] = Counter()
    status_lags: dict[str, list[float]] = defaultdict(list)
    status_counts: Counter[str] = Counter()
    all_lags: list[float] = []
    public_certified = 0
    signal_eligible = 0

    for accession, reconciliation in reconciliations.items():
        event = events.get(accession)
        if event is None:
            reconciliation_without_event += 1
            continue

        acceptance_source = str(reconciliation.get("acceptance_source") or "").strip()
        if not acceptance_source:
            raise ValueError(f"missing_acceptance_source:{accession}")
        source_counts[acceptance_source] += 1

        acceptance = parse_utc(
            reconciliation.get("acceptance_utc", ""),
            field="acceptance_utc",
            accession=accession,
        )
        first_seen = parse_utc(
            reconciliation.get("first_seen_at_utc", ""),
            field="first_seen_at_utc",
            accession=accession,
        )
        if acceptance > first_seen:
            acceptance_after_first_seen += 1

        event_acceptance = str(event.get("submission_acceptance_utc") or "").strip()
        if event_acceptance:
            event_acceptance_dt = parse_utc(
                event_acceptance, field="event_submission_acceptance_utc", accession=accession
            )
            if event_acceptance_dt != acceptance:
                acceptance_conflicts += 1
            else:
                prepopulated_matching += 1
        else:
            recovered += 1

        event_feed_updated = str(event.get("feed_updated_utc") or "").strip()
        recon_feed_updated = str(reconciliation.get("feed_updated_utc") or "").strip()
        if event_feed_updated and recon_feed_updated and event_feed_updated != recon_feed_updated:
            feed_updated_mismatches += 1

        event_first_seen = str(event.get("first_seen_interval_upper_bound_utc") or "").strip()
        if event_first_seen and event_first_seen != str(reconciliation.get("first_seen_at_utc") or "").strip():
            first_seen_mismatches += 1

        stored_lag = str(reconciliation.get("first_seen_upper_minus_acceptance_seconds") or "").strip()
        if stored_lag:
            try:
                stored_seconds = float(stored_lag)
            except ValueError as exc:
                raise ValueError(f"invalid_stored_first_seen_lag:{accession}") from exc
            actual_seconds = (first_seen - acceptance).total_seconds()
            if abs(stored_seconds - actual_seconds) > 1e-6:
                stored_lag_mismatches += 1

        public_flag = parse_bool(
            reconciliation.get("public_availability_certified", ""),
            field="public_availability_certified",
            accession=accession,
        )
        signal_flag = parse_bool(
            reconciliation.get("signal_eligible", ""),
            field="signal_eligible",
            accession=accession,
        )
        public_certified += int(public_flag)
        signal_eligible += int(signal_flag)

        lag_hours = (first_seen - acceptance).total_seconds() / 3600.0
        all_lags.append(lag_hours)
        status = str(event.get("first_seen_interval_status") or "MISSING")
        status_counts[status] += 1
        status_lags[status].append(lag_hours)

    for accession, event in events.items():
        if accession not in reconciliations:
            event_without_reconciliation += 1
            if not str(event.get("submission_acceptance_utc") or "").strip():
                unresolved_after += 1

    integrity = {
        "duplicate_event_accessions": 0,
        "duplicate_reconciliation_accessions": 0,
        "event_acceptance_conflicts": acceptance_conflicts,
        "feed_updated_timestamp_mismatches": feed_updated_mismatches,
        "first_seen_upper_bound_mismatches": first_seen_mismatches,
        "stored_first_seen_lag_mismatches": stored_lag_mismatches,
        "acceptance_after_first_seen_upper_bound": acceptance_after_first_seen,
        "reconciliation_accessions_without_event": reconciliation_without_event,
    }
    if any(integrity.values()):
        raise ValueError(f"acceptance_reconciliation_integrity_failure:{integrity!r}")

    counts = {
        "event_rows": len(event_rows),
        "event_accessions": len(events),
        "reconciliation_rows": len(reconciliation_rows),
        "reconciliation_accessions": len(reconciliations),
        "event_acceptance_missing_before_join": missing_before,
        "event_acceptance_recovered_from_reconciliation": recovered,
        "event_acceptance_prepopulated_and_matching": prepopulated_matching,
        "event_acceptance_unresolved_after_join": unresolved_after,
        "event_accessions_without_reconciliation": event_without_reconciliation,
        "reconciliation_accessions_without_event": reconciliation_without_event,
        "public_availability_certified_accessions": public_certified,
        "signal_eligible_accessions": signal_eligible,
    }
    return {
        "phase": 727,
        "audit": "FORM144_ACCEPTANCE_RECONCILIATION_SIDECAR_JOIN",
        "source_files": {
            "events": {
                "path": str(events_path),
                "rows": len(event_rows),
                "sha256": sha256_file(events_path),
            },
            "acceptance_reconciliation": {
                "path": str(reconciliation_path),
                "rows": len(reconciliation_rows),
                "sha256": sha256_file(reconciliation_path),
            },
        },
        "counts": counts,
        "acceptance_source_counts": dict(sorted(source_counts.items())),
        "first_seen_interval_status_counts": dict(sorted(status_counts.items())),
        "acceptance_to_first_seen_upper_bound_hours": distribution(all_lags),
        "acceptance_to_first_seen_upper_bound_hours_by_interval_status": {
            status: distribution(values) for status, values in sorted(status_lags.items())
        },
        "integrity": integrity,
        "limitations": {
            "acceptance_timestamp_is_filing_acceptance_not_exact_public_dissemination": True,
            "first_seen_timestamp_is_poll_receipt_upper_bound_not_exact_receipt": True,
            "unreconciled_new_events_remain_unresolved_not_imputed": True,
            "source_ledgers_are_not_mutated": True,
            "form144_notice_is_not_execution_confirmation": True,
        },
        "controls": {
            "no_public_availability_certified_accessions": public_certified == 0,
            "no_signal_eligible_accessions": signal_eligible == 0,
            "return_data_inspected": False,
            "event_study_run": False,
            "alpha_test_run": False,
            "chronological_oos_run": False,
            "bootstrap_run": False,
            "loo_run": False,
            "holdout_used": False,
            "f80_top20_partial50_baseline_c20_frozen": True,
            "vendor_contact": False,
            "data_purchase": False,
            "data_budget_usd": 0,
        },
        "disposition": (
            "PASS_DERIVED_ACCEPTANCE_CLOCK_RECONCILIATION_ONLY_NO_PUBLIC_AVAILABILITY_OR_SIGNAL"
            if public_certified == 0 and signal_eligible == 0 and unresolved_after == 0 and event_without_reconciliation == 0
            else "PASS_WITH_UNRESOLVED_NEW_EVENTS_OR_NON_SIGNAL_FLAGS"
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--events", type=Path, default=DEFAULT_EVENTS)
    parser.add_argument("--reconciliation", type=Path, default=DEFAULT_RECONCILIATION)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    summary = build_summary(args.events, args.reconciliation)
    rendered = json.dumps(summary, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    print(rendered, end="")


if __name__ == "__main__":
    main()
