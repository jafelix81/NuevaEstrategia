#!/usr/bin/env python3
"""Phase 762 — deterministic SEC 13F effective-dated corporate-action crosswalk.

This is a metadata-only crosswalk builder. It preserves as-filed CUSIPs,
separates reportability from economic identity, and never rewrites holdings.
Share-basis arithmetic is exposed only as a synthetic preview for unit tests;
no production or signal pipeline imports this module.
"""
from __future__ import annotations

import argparse
import json
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESEARCH = ROOT / "research"
PHASE760 = RESEARCH / "phase760_sec13f_residual_identity_and_eligibility_clock_reconciliation_2026-12-01.json"
PHASE761 = RESEARCH / "phase761_sec13f_effective_dated_cusip_corporate_action_adjudication_2026-12-01.json"
OUTPUT = RESEARCH / "phase762_sec13f_effective_dated_corporate_action_crosswalk_2026-12-01.json"
REPORT_PERIOD = "2026-09-30"
FILING_DATE = "2026-11-30"

CUSIP_VALUES = {str(i): i for i in range(10)}
CUSIP_VALUES.update({chr(ord("A") + i): 10 + i for i in range(26)})
CUSIP_VALUES.update({"*": 36, "@": 37, "#": 38})


def expected_cusip_check_digit(raw: str) -> int | None:
    value = str(raw or "").strip().upper()
    if len(value) != 9:
        return None
    total = 0
    for index, character in enumerate(value[:8]):
        numeric = CUSIP_VALUES.get(character)
        if numeric is None:
            return None
        product = numeric * (1 if index % 2 == 0 else 2)
        total += product // 10 + product % 10
    return (10 - total % 10) % 10


def cusip_audit(raw: str) -> dict:
    expected = expected_cusip_check_digit(raw)
    observed = str(raw or "").strip().upper()[-1:]
    return {
        "expected_check_digit": None if expected is None else str(expected),
        "observed_check_digit": observed or None,
        "status": (
            "INVALID"
            if expected is None
            else "MATCH" if observed.isdigit() and int(observed) == expected
            else "MISMATCH"
        ),
    }


def exact_factor(action: dict) -> Fraction:
    """Return new shares per old share as an exact rational."""
    ratio = action.get("ratio_old_to_new")
    if ratio:
        old_count, new_count = (int(part.strip()) for part in ratio.split(":"))
        if old_count <= 0 or new_count <= 0:
            raise ValueError(f"invalid_old_to_new_ratio:{ratio}")
        return Fraction(new_count, old_count)
    raw = action.get("new_shares_per_old_share", 1)
    candidate = Fraction(str(raw)).limit_denominator(1_000_000)
    if abs(float(candidate) - float(raw)) > 1e-12:
        raise ValueError(f"share_factor_not_rationally_reconciled:{raw}")
    return candidate


def factor_payload(value: Fraction) -> dict:
    return {"numerator": value.numerator, "denominator": value.denominator}


def _effective_fields(action: dict, effective_date: str | None = None) -> tuple[str, str, str | None]:
    value = action.get("effective_at_et") or action.get("effective_date") or effective_date
    if not value:
        raise ValueError("corporate_action_effective_date_missing")
    precision = "ET_LOCAL_TIMESTAMP" if "T" in value else "DATE_ONLY"
    timezone = "America/New_York" if precision == "ET_LOCAL_TIMESTAMP" else None
    return value, precision, timezone


def _source_evidence(case: dict, qqq: bool = False) -> list[dict]:
    if qqq:
        return [{"type": "PRIMARY_SOURCE_REFERENCE", "url": url} for url in case.get("primary_sources", [])]
    return [
        {"type": item.get("type"), "url": item.get("url"), "finding": item.get("finding")}
        for item in case.get("evidence", [])
    ]


def _make_row(
    *,
    issuer: str,
    old_cusip: str,
    new_cusip: str,
    action: dict,
    effective_date: str | None,
    evidence_level: str,
    source_phase: int,
    source_accession: str | None,
    source_urls: list[str],
    source_evidence: list[dict],
    raw_status: str,
    successor_status: str,
    pair_explicit: bool,
    legal_entity_change: bool = False,
    notes: str = "",
) -> dict:
    factor = exact_factor(action)
    action_type = action.get("type", "CUSIP_REPLACEMENT")
    is_split = action_type in {"FORWARD_STOCK_SPLIT", "REVERSE_STOCK_SPLIT"}
    if action_type == "CUSIP_REPLACEMENT":
        relationship = "IDENTIFIER_REPLACEMENT_SAME_TRUST"
        factor_status = "NO_SHARE_BASIS_CHANGE"
    elif legal_entity_change:
        relationship = "LEGAL_ENTITY_SUCCESSOR_SHARE_EXCHANGE"
        factor_status = "ISSUER_CONFIRMED_EXCHANGE_BUT_ENTITY_BOUNDARY"
    else:
        relationship = "SAME_ISSUER_CORPORATE_ACTION"
        factor_status = "ISSUER_CONFIRMED_SPLIT_FACTOR"

    effective, precision, timezone = _effective_fields(action, effective_date)
    effective_day = effective[:10]
    return {
        "issuer": issuer,
        "raw_as_filed_cusip": old_cusip,
        "successor_cusip": new_cusip,
        "source_phase": source_phase,
        "source_accession": source_accession,
        "report_period": REPORT_PERIOD,
        "filing_date": FILING_DATE,
        "relationship_type": relationship,
        "corporate_action_type": action_type,
        "same_security_continuity": not legal_entity_change,
        "legal_entity_change": legal_entity_change,
        "effective_at": effective,
        "effective_precision": precision,
        "effective_timezone": timezone,
        "split_adjusted_trading_date": action.get("split_adjusted_trading_date"),
        "new_shares_per_old_share": factor_payload(factor),
        "share_basis_factor_status": factor_status,
        "issuer_explicitly_published_old_new_cusip_pair": bool(pair_explicit),
        "identity_link_status": (
            "CORROBORATED_NOT_ISSUER_EXPLICIT_PAIR"
            if not pair_explicit
            else "PRIMARY_SOURCE_EXPLICIT"
        ),
        "raw_as_filed_2026q3_official_list_status": raw_status,
        "successor_2026q3_official_list_status": successor_status,
        "raw_cusip_check_digit": cusip_audit(old_cusip),
        "successor_cusip_check_digit": cusip_audit(new_cusip),
        "share_basis_preview_only": is_split,
        "source_public_availability_certified": False,
        "source_public_clock_limitation": (
            "The corporate-action event effective time is recorded, but exact first-public "
            "dissemination/acceptance availability was not reconstructed in Phase 762."
        ),
        "raw_as_filed_preserved": True,
        "mapping_applied": False,
        "automatic_mapping_allowed": False,
        "signal_eligible": False,
        "row_dropped": False,
        "source_evidence_level": evidence_level,
        "source_urls": source_urls,
        "source_evidence": source_evidence,
        "notes": notes,
    }


def build_crosswalk() -> dict:
    phase760 = json.loads(PHASE760.read_text(encoding="utf-8"))
    phase761 = json.loads(PHASE761.read_text(encoding="utf-8"))
    rows: list[dict] = []

    qqq = next(
        case for case in phase760["residual_cases"]
        if case.get("identity_status") == "LEGACY_CUSIP_SUCCESSOR_CONFIRMED"
    )
    rows.append(
        _make_row(
            issuer=qqq["issuer_as_filed"],
            old_cusip=qqq["cusip_as_filed"],
            new_cusip=qqq["successor_cusip"],
            action={"type": "CUSIP_REPLACEMENT", "effective_date": qqq["effective_date"], "new_shares_per_old_share": 1},
            effective_date=qqq["effective_date"],
            evidence_level="SEC_PROSPECTUS_SUPPLEMENT_EXPLICIT_SUCCESSOR_CUSIP",
            source_phase=760,
            source_accession=None,
            source_urls=qqq.get("primary_sources", []),
            source_evidence=_source_evidence(qqq, qqq=True),
            raw_status="OFF_LIST",
            successor_status="LISTED" if qqq.get("q3_2026_successor_official_list_member") else "NOT_LISTED",
            pair_explicit=True,
            notes="Same trust; CUSIP replacement only. Preserve the 2026 as-filed legacy value and do not use the alias to bypass Official List eligibility.",
        )
    )

    for case in phase761["issuer_label_candidates"]:
        action = case.get("corporate_action")
        if not action:
            continue
        candidate_status = "LISTED" if case.get("candidate_in_2026Q3_official_list") else "NOT_LISTED"
        explicit = case.get("issuer_explicitly_published_old_new_cusip_pair")
        if explicit is None:
            explicit = case.get("evidence_level") == "ISSUER_SEC_8K_EXPLICIT_NEW_CUSIP"
        notes = ""
        if case["issuer"] == "Arista Networks Inc":
            notes = (
                "Issuer confirms the 4-for-1 split and old CUSIP, while the successor CUSIP is "
                "corroborated by post-split SEC filings and the Official List rather than an "
                "issuer-published old/new pair. A 2026 SEC filing still uses the old CUSIP."
            )
        rows.append(
            _make_row(
                issuer=case["issuer"],
                old_cusip=case["cusip_as_filed"],
                new_cusip=case["candidate_cusip"],
                action=action,
                effective_date=None,
                evidence_level=case.get("evidence_level", "UNSPECIFIED"),
                source_phase=761,
                source_accession=case.get("accession"),
                source_urls=[item["url"] for item in case.get("evidence", []) if item.get("url")],
                source_evidence=_source_evidence(case),
                raw_status="OFF_LIST_OR_DELETED",
                successor_status=candidate_status,
                pair_explicit=bool(explicit),
                notes=notes,
            )
        )

    for case in phase761["delete_add_pairs"]:
        action = case["corporate_action"]
        legal_entity_change = bool(action.get("legal_entity_change"))
        rows.append(
            _make_row(
                issuer=case["issuer"],
                old_cusip=case["old_cusip"],
                new_cusip=case["new_cusip"],
                action=action,
                effective_date=action.get("effective_date"),
                evidence_level=case.get("evidence_level", "UNSPECIFIED"),
                source_phase=761,
                source_accession=case.get("accession"),
                source_urls=[item["url"] for item in case.get("evidence", []) if item.get("url")],
                source_evidence=_source_evidence(case),
                raw_status=case.get("old_status_2026Q3", "OFF_LIST_OR_DELETED"),
                successor_status=case.get("new_status_2026Q3", "UNRESOLVED"),
                pair_explicit=True,
                legal_entity_change=legal_entity_change,
                notes=(
                    "One-for-one exchange creates a legal-entity successor, not an unchanged issuer/security. "
                    "Do not merge issuer identity across the boundary."
                    if legal_entity_change
                    else ""
                ),
            )
        )

    rows.sort(key=lambda row: (row["effective_at"][:10], row["raw_as_filed_cusip"]))

    excluded: list[dict] = []
    for case in phase761["issuer_label_candidates"]:
        if case.get("corporate_action"):
            continue
        excluded.append({
            "issuer": case["issuer"],
            "raw_as_filed_cusip": case["cusip_as_filed"],
            "comparison_cusip": case.get("candidate_cusip"),
            "disposition": "CANDIDATE_ONLY_NOT_A_CORPORATE_ACTION_CROSSWALK",
            "reason": "Malformed as-filed check digit; corroborating candidate identifiers are not an authorization to repair the source row.",
            "mapping_applied": False,
            "signal_eligible": False,
            "source_urls": [item["url"] for item in case.get("evidence", []) if item.get("url")],
        })
    for case in phase760["residual_cases"]:
        if case is qqq:
            continue
        excluded.append({
            "issuer": case.get("issuer_as_filed"),
            "raw_as_filed_cusip": case.get("cusip_as_filed"),
            "comparison_cusip": case.get("official_vanguard_vb_cusip"),
            "disposition": case.get("disposition"),
            "reason": case.get("identity_status"),
            "mapping_applied": False,
            "signal_eligible": False,
            "source_urls": case.get("sources", [case.get("primary_source")]) if case.get("sources") or case.get("primary_source") else [],
        })

    split_rows = [row for row in rows if row["share_basis_preview_only"]]
    return {
        "phase": 762,
        "audit_date": "2026-12-01",
        "status": "PASS_DETERMINISTIC_EFFECTIVE_DATED_CROSSWALK_NO_RAW_REPAIR",
        "purpose": "Separate raw 13F reportability from effective-dated economic identity and share-basis relationships.",
        "source_manifests": [
            "research/phase760_sec13f_residual_identity_and_eligibility_clock_reconciliation_2026-12-01.json",
            "research/phase761_sec13f_effective_dated_cusip_corporate_action_adjudication_2026-12-01.json",
        ],
        "sample": {
            "report_period": REPORT_PERIOD,
            "filing_date": FILING_DATE,
            "phase761_form13f_filings": phase761["sample"].get("filing_count", 15),
            "crosswalk_rows": len(rows),
        },
        "summary": {
            "crosswalk_rows": len(rows),
            "same_security_identifier_or_split_relationships": sum(row["same_security_continuity"] for row in rows),
            "legal_entity_successor_relationships": sum(row["legal_entity_change"] for row in rows),
            "share_split_rows": len(split_rows),
            "identifier_replacement_rows": sum(row["corporate_action_type"] == "CUSIP_REPLACEMENT" for row in rows),
            "excluded_candidate_or_unresolved_rows": len(excluded),
            "raw_rows_signal_eligible": sum(row["signal_eligible"] for row in rows),
            "public_clock_certified_rows": sum(row["source_public_availability_certified"] for row in rows),
        },
        "crosswalk_rows": rows,
        "excluded_candidate_rows": excluded,
        "controls": {
            "raw_as_filed_cusips_preserved": True,
            "cusip_repairs_applied": False,
            "alias_mappings_applied": False,
            "share_basis_normalization_applied_to_holdings": False,
            "ticker_inference_applied": False,
            "rows_dropped": 0,
            "positions_deduplicated": False,
            "public_availability_certified": False,
            "holdings_features_created": False,
            "signal_eligible_rows": 0,
            "returns_tested": False,
            "alpha_tested": False,
            "chronological_oos": False,
            "bootstrap_loo": False,
            "strategy_or_production_changed": False,
            "f80_strategy_constraint": False,
            "data_spend_usd": 0,
        },
        "interpretation": [
            "CUSIP identity, legal-entity continuity, share-basis conversion, and 13F reportability are separate fields.",
            "A successor CUSIP being on the Official List does not make the raw as-filed predecessor eligible.",
            "ExxonMobil's one-for-one exchange is a legal-entity successor relation, not same-issuer security continuity.",
            "Arista's split factor is issuer-confirmed, but the old/new CUSIP pair is not explicitly issuer-published; alias use remains manual-review only.",
            "The split arithmetic is a synthetic invariant test, not empirical price or return validation.",
            "Exact public dissemination clocks for the corporate-action sources are not certified; this crosswalk is not an ex-ante trading signal.",
        ],
    }


def preview_pre_action_share_basis(old_shares: str | int, old_price: str | int, factor: dict) -> tuple[Fraction, Fraction]:
    """Synthetic arithmetic only: express pre-action shares/price in successor units."""
    ratio = Fraction(int(factor["numerator"]), int(factor["denominator"]))
    quantity = Fraction(str(old_shares)) * ratio
    price = Fraction(str(old_price)) / ratio
    return quantity, price


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="fail if committed JSON differs from regenerated evidence")
    parser.add_argument("--write", action="store_true", help="write deterministic crosswalk JSON")
    args = parser.parse_args()
    result = build_crosswalk()
    rendered = json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
    if args.write:
        OUTPUT.write_text(rendered, encoding="utf-8")
        print(f"Wrote {OUTPUT.relative_to(ROOT)}")
        return 0
    if args.check:
        if not OUTPUT.exists():
            raise SystemExit("committed_crosswalk_missing")
        committed = json.loads(OUTPUT.read_text(encoding="utf-8"))
        if committed != result:
            raise SystemExit("committed_crosswalk_differs_from_source_manifests")
        print("Phase 762 crosswalk matches Phase 760/761 source manifests.")
        return 0
    print(rendered, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
