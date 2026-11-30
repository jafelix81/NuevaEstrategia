#!/usr/bin/env python3
"""Phase 740: apply the Phase 739 primary-source IEFA/IXUS correction to Phase 735 evidence.

Offline-only. No SEC download, effective-date inference, F80-membership inference,
or signal/return test is performed.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from research import phase735_sec_series_class_snapshot_history_audit as p735

PHASE = 740
OVERLAY_PATH = Path("research/phase739_sec_series_class_crosswalk_correction_overlay_2026-11-30.json")
EVIDENCE_PATH = Path("research/phase740_phase735_aggregate_evidence_input_2026-11-30.json")
MANIFEST_SHA256 = "b7b015710227c9cb9970ed7a468dd1451f816197dc49e178ee35de49207709b2"
ARTIFACT_SHA256 = "579d83c9ca85926b0118e39ce8101cf6618695e2bb5959fd6a09abf28f91355f"


def read_json(path: Path) -> dict[str, Any]:
    obj = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(obj, dict):
        raise ValueError(f"{path}: expected JSON object")
    return obj


def apply_iefa_overlay(
    fund_classes: list[dict[str, str]],
    overlay: dict[str, Any],
    universe_tickers: list[str],
) -> tuple[list[dict[str, str]], dict[str, Any]]:
    if overlay.get("status") != "PRIMARY_SOURCE_CROSSWALK_CORRECTION_SUPPORTED":
        raise ValueError("IEFA overlay is not in an admitted correction state")
    if overlay.get("correction_id") != "IEFA_SERIES_ID_2026-11-30":
        raise ValueError("Unexpected IEFA correction ID")

    prior = overlay.get("prior_internal_expected_mapping") or {}
    ticker = str(prior.get("ticker") or "").strip().upper()
    rows = [x for x in fund_classes if x["ticker"] == ticker]
    expected_prior = (
        str(prior.get("cik") or "").zfill(10),
        str(prior.get("series_id") or "").strip().upper(),
        str(prior.get("class_id") or "").strip().upper(),
        ticker,
    )
    if len(rows) != 1 or (
        rows[0]["cik"], rows[0]["series_id"], rows[0]["class_id"], rows[0]["ticker"]
    ) != expected_prior:
        raise ValueError("IEFA overlay prior tuple does not match Phase 685/686 input; fail closed")

    corrected = [x for x in overlay.get("corrected_mapping", []) if str(x.get("ticker") or "").upper() == "IEFA"]
    companion = [x for x in overlay.get("corrected_mapping", []) if str(x.get("ticker") or "").upper() == "IXUS"]
    if len(corrected) != 1 or len(companion) != 1:
        raise ValueError("Expected one corrected IEFA row and one IXUS companion row")
    new = corrected[0]
    new_tuple = (
        str(new.get("cik") or "").zfill(10),
        str(new.get("series_id") or "").upper(),
        str(new.get("class_id") or "").upper(),
        str(new.get("ticker") or "").upper(),
    )
    if new_tuple != ("0001100663", "S000038930", "C000119715", "IEFA"):
        raise ValueError("Unexpected corrected IEFA identity tuple")
    ixus_tuple = (
        str(companion[0].get("cik") or "").zfill(10),
        str(companion[0].get("series_id") or "").upper(),
        str(companion[0].get("class_id") or "").upper(),
        str(companion[0].get("ticker") or "").upper(),
    )
    if ixus_tuple != ("0001100663", "S000038931", "C000119716", "IXUS"):
        raise ValueError("Unexpected IXUS companion identity tuple")
    if "IEFA" not in set(universe_tickers) or "IXUS" in set(universe_tickers):
        raise ValueError("Unexpected frozen-universe treatment of IEFA/IXUS")

    row = rows[0]
    row["prior_series_id"] = row["series_id"]
    row["series_id"] = new_tuple[1]
    row["correction_id"] = overlay["correction_id"]
    row["correction_source_accessions"] = [
        x["accession"] for x in overlay.get("primary_source_provenance", [])
    ]
    row["independent_sec_index_confirmation"] = (
        overlay.get("independent_sec_index_confirmation") or {}
    ).get("accession")
    row["effective_from"] = None
    row["first_public_receipt_certified"] = False
    row["historical_f80_membership_certified"] = False
    row["signal_eligible"] = False

    return fund_classes, {
        "ticker": "IEFA",
        "corrected_tuple": {
            "cik": new_tuple[0], "series_id": new_tuple[1],
            "class_id": new_tuple[2], "ticker": new_tuple[3],
        },
        "prior_series_id": expected_prior[1],
        "companion_reference_only": {
            "cik": ixus_tuple[0], "series_id": ixus_tuple[1],
            "class_id": ixus_tuple[2], "ticker": ixus_tuple[3],
            "added_to_frozen_universe_crosswalk": False,
        },
        "correction_id": overlay["correction_id"],
    }


def reconcile_snapshots(evidence: dict[str, Any], correction: dict[str, Any]) -> dict[str, Any]:
    if evidence.get("source_phase") != 735:
        raise ValueError("Expected Phase 735 aggregate evidence")
    if evidence.get("source_manifest_sha256") != MANIFEST_SHA256:
        raise ValueError("Phase 735 source manifest hash mismatch")
    if evidence.get("source_artifact_zip_sha256") != ARTIFACT_SHA256:
        raise ValueError("Phase 735 artifact ZIP hash mismatch")
    if evidence.get("frozen_universe_git_blob_sha1") != p735.EXPECTED_UNIVERSE_GIT_BLOB:
        raise ValueError("Phase 735 frozen-universe blob mismatch")
    if evidence.get("frozen_universe_ticker_count") != 335:
        raise ValueError("Phase 735 universe size mismatch")
    if evidence.get("phase736_page_date_correction") != {"year": 2022, "published_date": "2022-06-27"}:
        raise ValueError("Phase 736 2022 snapshot date correction missing")

    snapshots = evidence.get("snapshots")
    if not isinstance(snapshots, list) or len(snapshots) != 17:
        raise ValueError("Expected all 17 annual snapshots")
    years = [int(x["year"]) for x in snapshots]
    if years != list(range(2010, 2027)):
        raise ValueError("Annual snapshot years must be exactly 2010–2026")

    expected = correction["corrected_tuple"]
    rows = []
    observed_years = []
    for src in snapshots:
        year = int(src["year"])
        present = bool(src["iefa_class_present"])
        observed = src.get("iefa_observed") or []
        increment = 0
        if present:
            if len(observed) != 1:
                raise ValueError(f"{year}: expected exactly one IEFA tuple")
            item = observed[0]
            actual = {
                "cik": str(item.get("cik") or "").zfill(10),
                "series_id": str(item.get("series_id") or "").upper(),
                "class_id": str(item.get("class_id") or "").upper(),
                "ticker": str(item.get("ticker") or "").upper(),
            }
            if actual != expected:
                raise ValueError(f"{year}: IEFA snapshot tuple does not match primary-source correction")
            observed_years.append(year)
            increment = 0 if src["iefa_exact_before"] else 1
        elif observed or src["iefa_exact_before"]:
            raise ValueError(f"{year}: inconsistent absent IEFA observation")

        before = int(src["exact_matches_before"])
        after = before + increment
        present_classes = int(src["class_ids_present"])
        if after > present_classes or present_classes > 28:
            raise ValueError(f"{year}: exact-match count exceeds present class IDs")
        if int(src["valid_identity_rows"]) + int(src["invalid_identity_rows"]) != int(src["source_rows"]):
            raise ValueError(f"{year}: SEC source-row counts do not reconcile")
        if year == 2022 and src.get("published_date") != "2022-06-27":
            raise ValueError("2022 snapshot date must use the Phase 736 correction")

        rows.append({
            "year": year,
            "published_date": src.get("published_date"),
            "source_rows": int(src["source_rows"]),
            "valid_identity_rows": int(src["valid_identity_rows"]),
            "invalid_identity_rows": int(src["invalid_identity_rows"]),
            "class_ids_present_of_28": present_classes,
            "exact_tuple_matches_before_overlay": before,
            "exact_tuple_matches_after_overlay": after,
            "present_class_mismatches_after_overlay": present_classes - after,
            "iefa_class_present": present,
            "iefa_exact_after_overlay": present,
        })

    if observed_years != list(range(2013, 2027)):
        raise ValueError("Expected IEFA in exactly 14 snapshots, 2013–2026")
    latest = rows[-1]
    if latest["class_ids_present_of_28"] != 28 or latest["exact_tuple_matches_after_overlay"] != 28:
        raise ValueError("2026 snapshot must reconcile all 28 target classes exactly")

    return {
        "annual_snapshot_count": 17,
        "snapshot_years": years,
        "iefa_observed_snapshot_count": len(observed_years),
        "iefa_observed_years": observed_years,
        "iefa_exact_tuple_matches_after_overlay": len(observed_years),
        "exact_tuple_matches_before_overlay_total": sum(x["exact_tuple_matches_before_overlay"] for x in rows),
        "exact_tuple_matches_after_overlay_total": sum(x["exact_tuple_matches_after_overlay"] for x in rows),
        "latest_snapshot": {
            "year": latest["year"],
            "class_ids_present_of_28": latest["class_ids_present_of_28"],
            "exact_tuple_matches_before_overlay": latest["exact_tuple_matches_before_overlay"],
            "exact_tuple_matches_after_overlay": latest["exact_tuple_matches_after_overlay"],
        },
        "snapshot_rows": rows,
    }


def build_summary(root: Path) -> dict[str, Any]:
    tickers, fund, corporate = p735.load_target_inputs(root)
    overlay = read_json(root / OVERLAY_PATH)
    fund, correction = apply_iefa_overlay(fund, overlay, tickers)
    evidence = read_json(root / EVIDENCE_PATH)
    snapshot = reconcile_snapshots(evidence, correction)
    return {
        "phase": PHASE,
        "status": "COMPLETE_OFFLINE_OVERLAY_APPLICATION",
        "audit_date": "2026-11-30",
        "source_inputs": {
            "phase735_source_run_id": evidence["source_run_id"],
            "phase735_source_artifact_id": evidence["source_artifact_id"],
            "phase735_source_manifest_sha256": evidence["source_manifest_sha256"],
            "phase735_artifact_zip_sha256": evidence["source_artifact_zip_sha256"],
            "phase685_fund_classes": 19,
            "phase686_additional_fund_classes": 9,
            "phase686_corporate_issuers": 7,
            "phase739_correction_id": correction["correction_id"],
        },
        "frozen_universe": {
            "ticker_count": len(tickers),
            "git_blob_sha1": p735.EXPECTED_UNIVERSE_GIT_BLOB,
            "ixus_in_universe": "IXUS" in set(tickers),
        },
        "current_identity_role_crosswalk": {
            "fund_class_targets": len(fund),
            "corporate_issuer_targets": len(corporate),
            "total_role_classified_targets": len(fund) + len(corporate),
            "corrected_iefa": correction["corrected_tuple"],
            "effective_dated_intervals_certified": False,
            "first_public_availability_certified": False,
            "historical_f80_membership_certified": False,
            "signal_eligible": False,
        },
        "iefa_ixus_correction": correction,
        "snapshot_reconciliation": snapshot,
        "guardrails": {
            "phase735_original_artifact_preserved": True,
            "phase735_source_csvs_redownloaded": False,
            "raw_sec_rows_committed": False,
            "ixus_added_to_frozen_target_crosswalk": False,
            "snapshot_absence_means_inactive": False,
            "ticker_effective_dates_inferred": 0,
            "historical_f80_membership_inferred": False,
            "return_tests": 0,
            "oos_tests": 0,
            "bootstrap": 0,
            "loo": 0,
            "holdout_used": False,
            "signals_promoted": 0,
            "production_changes": 0,
            "paid_data_spend_usd": 0,
            "baseline": "F80_TOP20_PARTIAL50_BASELINE_C20",
            "baseline_status": "FROZEN",
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--output", type=Path, default=None)
    args = parser.parse_args()
    result = build_summary(args.root)
    rendered = json.dumps(result, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    print(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
