#!/usr/bin/env python3
"""Phase 717: full-history SEC Form 4 P/A footnote-context census.

This is a descriptive source-semantics audit, not a trade classifier or signal.
It re-downloads the 83 official SEC quarterly archives once, verifies core
integrity with Phase 713, and inspects only footnotes referenced by original
Form 4 non-derivative P/A rows. It stores aggregates and hashes only.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import re
import time
import zipfile
from collections import Counter, defaultdict
from datetime import date, datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

from research import phase713_sec_form4_bulk_six_quarter_audit as p713
from research import phase714_sec_form4_full_quarter_census as p714

PHASE = 717
PASS_CORE = {
    "PASS_CORE_COHORT_INTEGRITY",
    "PASS_CORE_COHORT_INTEGRITY_AUXILIARY_WARNINGS",
}
FOOTNOTE_PATTERNS = {
    "open_market_mention": r"\bopen[\s-]?market\b",
    "private_purchase_or_placement_mention": r"\bprivate\s+(?:purchase|placement|transaction)\b",
    "rule_10b5_1_mention": r"10b5[\s-]?1",
    "trust_mention": r"\btrust(?:ee|s)?\b",
    "gift_or_donation_mention": r"\b(?:gift|donat(?:ion|ed))\b",
    "tax_or_withholding_mention": r"\b(?:tax|withhold(?:ing)?)\b",
    "compensation_or_vesting_mention": r"\b(?:compensation|award|vesting|restricted stock|stock unit)\b",
    "option_exercise_or_cashless_mention": r"\b(?:option|exercise|cashless)\b",
    "employee_plan_mention": r"\b(?:employee stock|employee benefit|purchase plan|employee share)\b",
}
EXPECTED_BASELINE_PA_ROWS = 809273


def now_utc() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def parse_sec_date(value: Any) -> date | None:
    """Parse SEC bulk dates and XSD date values with optional timezone offsets.

    For an XSD date such as 2022-05-31-05:00, preserve the stated calendar
    date. The offset qualifies that date; it is not a time-of-day to convert
    across UTC and must not shift the transaction to an adjacent date.
    """
    token = norm(value)
    if not token:
        return None
    xsd_match = re.fullmatch(
        r"(\d{4}-\d{2}-\d{2})(Z|[+-]\d{2}:\d{2})?",
        token,
        flags=re.I,
    )
    if xsd_match:
        offset = xsd_match.group(2)
        if offset and offset.upper() != "Z":
            hours = int(offset[1:3])
            minutes = int(offset[4:6])
            if hours > 14 or minutes > 59 or (hours == 14 and minutes != 0):
                return None
        try:
            return datetime.strptime(xsd_match.group(1), "%Y-%m-%d").date()
        except ValueError:
            return None
    for candidate, fmt in (
        (token.title(), "%d-%b-%Y"),
        (token.title(), "%d-%B-%Y"),
    ):
        try:
            return datetime.strptime(candidate, fmt).date()
        except ValueError:
            continue
    return None


def configure_phase713_archive_urls(links: list[tuple[str, str]]) -> None:
    """Keep Phase 713's archive URL lookup aligned with the full live SEC listing."""
    p713.SAMPLE_URLS = dict(links)


def validate_phase714_hash_catalog(catalog: dict[str, Any]) -> dict[str, str]:
    if catalog.get("phase") != 714 or catalog.get("expected_quarters") != p714.EXPECTED_ARCHIVES:
        raise ValueError("invalid_phase714_hash_catalog_metadata")
    entries = catalog.get("quarters")
    if not isinstance(entries, list) or len(entries) != p714.EXPECTED_ARCHIVES:
        raise ValueError("incomplete_phase714_hash_catalog")
    hashes: dict[str, str] = {}
    for entry in entries:
        quarter = norm(entry.get("quarter"))
        digest = norm(entry.get("zip_sha256")).lower()
        if quarter in hashes:
            raise ValueError(f"duplicate_phase714_hash_quarter:{quarter}")
        if not re.fullmatch(r"[0-9a-f]{64}", digest):
            raise ValueError(f"invalid_phase714_hash:{quarter}")
        hashes[quarter] = digest
    if list(hashes) != p714.expected_quarters():
        raise ValueError("phase714_hash_catalog_quarter_order_mismatch")
    return hashes


def load_phase714_hash_catalog(path: str) -> tuple[dict[str, Any], dict[str, str], str]:
    raw = Path(path).read_bytes()
    catalog = json.loads(raw.decode("utf-8"))
    hashes = validate_phase714_hash_catalog(catalog)
    return catalog, hashes, hashlib.sha256(raw).hexdigest()


def norm(value: Any) -> str:
    return str(value or "").strip()


def normalize_aff10b5one(value: Any, field_present: bool) -> str:
    if not field_present:
        return "ABSENT_SCHEMA"
    token = norm(value).upper()
    if token in {"1", "TRUE", "Y", "YES"}:
        return "TRUE"
    if token in {"0", "FALSE", "N", "NO"}:
        return "FALSE"
    if not token:
        return "BLANK_UNKNOWN"
    return "OTHER"


def split_footnote_refs(value: Any) -> list[str]:
    return [x for x in re.split(r"[,;\s]+", norm(value)) if x]


def extract_row_footnote_refs(row: dict[str, str]) -> list[tuple[str, str]]:
    refs: list[tuple[str, str]] = []
    for field, value in row.items():
        field_name = norm(field).upper()
        if field_name.endswith("_FN"):
            refs.extend((field_name, ref) for ref in split_footnote_refs(value))
    return refs


def classify_footnote_texts(texts: list[str]) -> dict[str, bool]:
    combined = " ".join(" ".join(norm(x).split()) for x in texts)
    return {
        key: bool(re.search(pattern, combined, flags=re.IGNORECASE))
        for key, pattern in FOOTNOTE_PATTERNS.items()
    }


def classify_footnote_mention_bucket(
    has_references: bool,
    flags: dict[str, bool],
) -> str:
    open_market = flags["open_market_mention"]
    private = flags["private_purchase_or_placement_mention"]
    if open_market and private:
        return "BOTH_OPEN_MARKET_AND_PRIVATE_MENTIONS"
    if open_market:
        return "OPEN_MARKET_MENTION_ONLY"
    if private:
        return "PRIVATE_MENTION_ONLY"
    if any(flags.values()):
        return "OTHER_CONTEXT_MENTION"
    if has_references:
        return "REFERENCED_NO_TARGET_KEYWORD"
    return "NO_FOOTNOTE_REFERENCE"


def positive_decimal(value: Any) -> bool:
    token = norm(value).replace(",", "").replace("$", "")
    if not token:
        return False
    try:
        number = Decimal(token)
    except (InvalidOperation, ValueError):
        return False
    return number.is_finite() and number > 0


def date_relation(transaction_date: Any, filing_date: Any) -> str:
    tx = parse_sec_date(transaction_date)
    filing = parse_sec_date(filing_date)
    if tx is None or filing is None:
        return "UNKNOWN_OR_INVALID"
    if tx < filing:
        return "BEFORE_FILING_DATE"
    if tx == filing:
        return "SAME_FILING_DATE"
    return "AFTER_FILING_DATE"


def summarize_candidates(
    rows: list[dict[str, Any]],
    owner_counts: dict[str, int],
    footnote_texts: dict[tuple[str, str], str],
    ambiguous_footnote_keys: set[tuple[str, str]],
    aff10b5one_field_present: bool,
) -> dict[str, Any]:
    row_count = Counter()
    accession_sets: dict[str, set[str]] = defaultdict(set)
    flag_accessions: dict[str, set[str]] = defaultdict(set)
    class_accessions: dict[str, set[str]] = defaultdict(set)
    accessions_per_transaction = Counter()
    refs_needed: set[tuple[str, str]] = set()
    refs_resolved: set[tuple[str, str]] = set()
    refs_blank_text: set[tuple[str, str]] = set()
    refs_ambiguous: set[tuple[str, str]] = set()
    refs_unresolved: set[tuple[str, str]] = set()
    unique_text_hashes: set[str] = set()

    for row in rows:
        accession = norm(row.get("accession"))
        if not accession:
            raise ValueError("candidate_row_missing_accession")
        accession_sets["all"].add(accession)
        accessions_per_transaction[accession] += 1
        owner_count = owner_counts.get(accession, 0)
        owner_bucket = "ZERO_OWNER_ROWS" if owner_count == 0 else "SINGLE_OWNER_ROW" if owner_count == 1 else "MULTIPLE_OWNER_ROWS"
        row_count["owner:" + owner_bucket] += 1
        row_count["aff10b5one:" + normalize_aff10b5one(row.get("aff10b5one"), aff10b5one_field_present)] += 1

        directness = norm(row.get("direct_indirect")).upper()
        row_count["directness:" + (directness if directness in {"D", "I"} else "BLANK_OR_OTHER")] += 1
        row_count["shares_present:" + ("YES" if norm(row.get("shares")) else "NO")] += 1
        row_count["shares_positive_numeric:" + ("YES" if positive_decimal(row.get("shares")) else "NO")] += 1
        row_count["price_present:" + ("YES" if norm(row.get("price")) else "NO")] += 1
        row_count["price_positive_numeric:" + ("YES" if positive_decimal(row.get("price")) else "NO")] += 1
        row_count["transaction_date_relation:" + date_relation(row.get("transaction_date"), row.get("filing_date"))] += 1

        refs = row.get("refs") or []
        distinct_ids = {ref for _field, ref in refs}
        texts: list[str] = []
        for ref_id in distinct_ids:
            key = (accession, ref_id)
            refs_needed.add(key)
            if key in ambiguous_footnote_keys:
                refs_ambiguous.add(key)
            elif key in footnote_texts:
                refs_resolved.add(key)
                text_value = footnote_texts[key]
                if text_value:
                    texts.append(text_value)
                else:
                    refs_blank_text.add(key)
                unique_text_hashes.add(hashlib.sha256(text_value.encode("utf-8")).hexdigest())
            else:
                refs_unresolved.add(key)
        row_count["footnote_field_reference_occurrences"] += len(refs)
        row_count["footnote_distinct_ids_per_row"] += len(distinct_ids)
        row_count["rows_with_any_footnote_reference:" + ("YES" if distinct_ids else "NO")] += 1
        coverage = (
            "NO_REFERENCE" if not distinct_ids else
            "ALL_RESOLVED" if all((accession, x) in refs_resolved for x in distinct_ids) else
            "HAS_AMBIGUOUS_REFERENCE" if any((accession, x) in refs_ambiguous for x in distinct_ids) else
            "PARTIAL_OR_UNRESOLVED"
        )
        row_count["footnote_coverage:" + coverage] += 1

        flags = classify_footnote_texts(texts)
        bucket = classify_footnote_mention_bucket(bool(distinct_ids), flags)
        row_count["footnote_mention_bucket:" + bucket] += 1
        class_accessions[bucket].add(accession)
        for flag, present in flags.items():
            if present:
                row_count["footnote_flag_rows:" + flag] += 1
                flag_accessions[flag].add(accession)
        for field, _ref_id in refs:
            row_count["footnote_reference_field:" + field] += 1

    row_count_by_accession = Counter(accessions_per_transaction.values())
    owner_accessions = Counter()
    for accession in accession_sets["all"]:
        count = owner_counts.get(accession, 0)
        owner_accessions["ZERO_OWNER_ROWS" if count == 0 else "SINGLE_OWNER_ROW" if count == 1 else "MULTIPLE_OWNER_ROWS"] += 1

    return {
        "candidate_rows": len(rows),
        "candidate_accessions": len(accession_sets["all"]),
        "unique_issuer_ciks": len({norm(x.get("issuer_cik")) for x in rows if norm(x.get("issuer_cik"))}),
        "unique_symbol_values": len({norm(x.get("issuer_symbol")).upper() for x in rows if norm(x.get("issuer_symbol"))}),
        "form4_accessions_by_reporting_owner_row_count": dict(sorted(owner_accessions.items())),
        "rows_by_context": dict(sorted(row_count.items())),
        "accessions_by_footnote_mention_bucket": {
            key: len(value) for key, value in sorted(class_accessions.items())
        },
        "accessions_by_footnote_flag": {
            key: len(value) for key, value in sorted(flag_accessions.items())
        },
        "accession_transaction_row_count_distribution": {
            str(key): int(value) for key, value in sorted(row_count_by_accession.items())
        },
        "footnote_reference_integrity": {
            "distinct_accession_footnote_pairs": len(refs_needed),
            "resolved_pairs": len(refs_resolved),
            "nonblank_text_pairs": len(refs_resolved) - len(refs_blank_text),
            "blank_text_pairs": len(refs_blank_text),
            "unresolved_pairs": len(refs_unresolved),
            "ambiguous_duplicate_pairs": len(refs_ambiguous),
            "unique_referenced_text_hashes": len(unique_text_hashes),
            "footnote_text_persisted": False,
        },
        "interpretation": {
            "keyword_flags_are_mentions_only": True,
            "open_market_mention_is_not_proof_of_exchange_execution": True,
            "private_mention_is_not_proof_of_private_placement": True,
            "10b5_1_footnote_mention_is_not_a_plan_status": True,
            "aff10b5one_is_filing_level_not_transaction_level": True,
            "multi_owner_rows_are_not_attributed_to_individual_owners": True,
            "no_footnote_mention_is_not_proof_of_discretionary_intent": True,
        },
    }


def _iter_tsv_rows(archive: zipfile.ZipFile, member: str):
    with archive.open(member, "r") as raw:
        with io.TextIOWrapper(raw, encoding="utf-8-sig", newline="") as text:
            reader = csv.DictReader(text, delimiter="\t")
            columns = [norm(x).upper() for x in (reader.fieldnames or [])]
            for raw_row in reader:
                yield columns, {norm(k).upper(): str(v or "") for k, v in raw_row.items() if k is not None}


def summarize_pa_document_types(counts: dict[str, int] | Counter[str]) -> dict[str, Any]:
    """Separate Form 4/4-A submissions from other/missing document types."""
    normalized = {norm(key).upper() or "MISSING": int(value) for key, value in counts.items()}
    form4 = normalized.get("4", 0)
    form4a = normalized.get("4/A", 0)
    total = sum(normalized.values())
    return {
        "p_a_rows_by_submission_document_type": dict(sorted(normalized.items())),
        "all_trans_form_type_4_p_a_rows_across_submission_types": total,
        "form4_and_4a_trans_form_type_4_p_a_rows": form4 + form4a,
        "other_or_missing_submission_document_type_p_a_rows": total - form4 - form4a,
    }


def audit_semantics_archive_bytes(quarter: str, payload: bytes) -> dict[str, Any]:
    with zipfile.ZipFile(io.BytesIO(payload)) as archive:
        bad_member = archive.testzip()
        if bad_member:
            raise ValueError(f"corrupt_zip_member:{quarter}:{bad_member}")
        names = archive.namelist()
        members = {table: p713._table_member(names, table) for table in ("SUBMISSION", "REPORTINGOWNER", "NONDERIV_TRANS", "FOOTNOTES")}
        missing = sorted(table for table, member in members.items() if member is None)
        if missing:
            raise ValueError(f"{quarter}:missing_semantics_tables:{missing}")

        submissions: dict[str, dict[str, str]] = {}
        submission_fields: set[str] = set()
        for columns, row in _iter_tsv_rows(archive, members["SUBMISSION"]):
            submission_fields.update(columns)
            accession = norm(row.get("ACCESSION_NUMBER"))
            if accession:
                submissions[accession] = {
                    "document_type": norm(row.get("DOCUMENT_TYPE")).upper(),
                    "filing_date": norm(row.get("FILING_DATE")),
                    "issuer_cik": norm(row.get("ISSUERCIK")),
                    "issuer_name": norm(row.get("ISSUERNAME")),
                    "issuer_symbol": norm(row.get("ISSUERTRADINGSYMBOL")).upper(),
                    "aff10b5one": norm(row.get("AFF10B5ONE")),
                }

        owner_counts: Counter[str] = Counter()
        for _columns, row in _iter_tsv_rows(archive, members["REPORTINGOWNER"]):
            accession = norm(row.get("ACCESSION_NUMBER"))
            if accession:
                owner_counts[accession] += 1

        candidate_rows: list[dict[str, Any]] = []
        submission_doc_type_counts: Counter[str] = Counter()
        refs_needed: set[tuple[str, str]] = set()
        reference_field_occurrences = Counter()
        for _columns, row in _iter_tsv_rows(archive, members["NONDERIV_TRANS"]):
            accession = norm(row.get("ACCESSION_NUMBER"))
            submission = submissions.get(accession, {})
            doc_type = norm(submission.get("document_type")).upper()
            trans_form = norm(row.get("TRANS_FORM_TYPE")).upper()
            code = norm(row.get("TRANS_CODE")).upper()
            acquired = norm(row.get("TRANS_ACQUIRED_DISP_CD")).upper()
            if trans_form == "4" and code == "P" and acquired == "A":
                submission_doc_type_counts[doc_type or "MISSING"] += 1
            if doc_type != "4" or trans_form != "4" or code != "P" or acquired != "A":
                continue
            refs = extract_row_footnote_refs(row)
            for field, ref_id in refs:
                refs_needed.add((accession, ref_id))
                reference_field_occurrences[field] += 1
            candidate_rows.append({
                "accession": accession,
                "issuer_cik": submission.get("issuer_cik"),
                "issuer_symbol": submission.get("issuer_symbol"),
                "filing_date": submission.get("filing_date"),
                "aff10b5one": submission.get("aff10b5one"),
                "transaction_date": row.get("TRANS_DATE"),
                "direct_indirect": row.get("DIRECT_INDIRECT_OWNERSHIP"),
                "shares": row.get("TRANS_SHARES"),
                "price": row.get("TRANS_PRICEPERSHARE"),
                "refs": refs,
            })

        footnote_texts: dict[tuple[str, str], str] = {}
        ambiguous_keys: set[tuple[str, str]] = set()
        for _columns, row in _iter_tsv_rows(archive, members["FOOTNOTES"]):
            key = (norm(row.get("ACCESSION_NUMBER")), norm(row.get("FOOTNOTE_ID")))
            if key not in refs_needed:
                continue
            text_value = norm(row.get("FOOTNOTE_TXT"))
            if key in footnote_texts or key in ambiguous_keys:
                ambiguous_keys.add(key)
                footnote_texts.pop(key, None)
            else:
                # An existing row with blank text is resolved-but-empty, not a missing key.
                footnote_texts[key] = text_value

        summary = summarize_candidates(
            candidate_rows,
            dict(owner_counts),
            footnote_texts,
            ambiguous_keys,
            "AFF10B5ONE" in submission_fields,
        )
        doc_type_summary = summarize_pa_document_types(submission_doc_type_counts)
        summary["form4a_p_a_rows_excluded"] = doc_type_summary["p_a_rows_by_submission_document_type"].get("4/A", 0)
        summary.update(doc_type_summary)
        summary["aff10b5one_schema"] = "PRESENT" if "AFF10B5ONE" in submission_fields else "ABSENT"
        summary["distinct_footnote_reference_field_counts"] = dict(sorted(reference_field_occurrences.items()))
        return summary


def aggregate_quarters(
    quarters: list[dict[str, Any]],
    failures: list[dict[str, str]],
    listing_meta: dict,
    prior_census: dict,
    prior_hash_catalog: dict[str, Any],
    prior_by_quarter: dict[str, str],
    catalog_sha256: str,
) -> dict[str, Any]:
    totals = Counter()
    context_rows = Counter()
    flag_accessions = Counter()
    class_accessions = Counter()
    owner_accessions = Counter()
    submission_doc_type_counts = Counter()
    source_drift = []
    missing_prior_hashes = []
    for quarter in quarters:
        sem = quarter["semantics"]
        totals["candidate_rows"] += sem["candidate_rows"]
        totals["candidate_accessions_quarterly_sum"] += sem["candidate_accessions"]
        totals["form4a_p_a_rows_excluded"] += sem["form4a_p_a_rows_excluded"]
        totals["all_trans_form_type_4_p_a_rows_across_submission_types"] += sem["all_trans_form_type_4_p_a_rows_across_submission_types"]
        totals["form4_and_4a_trans_form_type_4_p_a_rows"] += sem["form4_and_4a_trans_form_type_4_p_a_rows"]
        totals["other_or_missing_submission_document_type_p_a_rows"] += sem["other_or_missing_submission_document_type_p_a_rows"]
        submission_doc_type_counts.update(sem["p_a_rows_by_submission_document_type"])
        for key, value in sem["rows_by_context"].items():
            context_rows[key] += value
        for key, value in sem["accessions_by_footnote_flag"].items():
            flag_accessions[key] += value
        for key, value in sem["accessions_by_footnote_mention_bucket"].items():
            class_accessions[key] += value
        for key, value in sem["form4_accessions_by_reporting_owner_row_count"].items():
            owner_accessions[key] += value
        totals["distinct_accession_footnote_pairs"] += sem["footnote_reference_integrity"]["distinct_accession_footnote_pairs"]
        totals["resolved_footnote_pairs"] += sem["footnote_reference_integrity"]["resolved_pairs"]
        totals["unresolved_footnote_pairs"] += sem["footnote_reference_integrity"]["unresolved_pairs"]
        totals["ambiguous_footnote_pairs"] += sem["footnote_reference_integrity"]["ambiguous_duplicate_pairs"]
        totals["unique_referenced_text_hashes_quarterly_sum"] += sem["footnote_reference_integrity"]["unique_referenced_text_hashes"]
        expected_hash = prior_by_quarter.get(quarter["quarter"])
        if expected_hash is None:
            missing_prior_hashes.append(quarter["quarter"])
        elif quarter["archive_sha256"] != expected_hash:
            source_drift.append(quarter["quarter"])

    prior_summary = prior_census.get("summary", {})
    expected = prior_summary.get("original_form4_table1_p_a_rows")
    if not expected:
        expected = EXPECTED_BASELINE_PA_ROWS
    all_core_pass = all(q["core_integrity_status"] in PASS_CORE for q in quarters)
    complete = len(quarters) == p714.EXPECTED_ARCHIVES and not failures
    refs_complete = totals["unresolved_footnote_pairs"] == 0 and totals["ambiguous_footnote_pairs"] == 0
    hash_comparison_complete = (
        len(prior_by_quarter) == p714.EXPECTED_ARCHIVES
        and len(quarters) == p714.EXPECTED_ARCHIVES
        and not missing_prior_hashes
    )
    if not complete:
        status = "INCOMPLETE_83_QUARTER_SEMANTICS_CENSUS"
    elif not all_core_pass:
        status = "QUARANTINE_CORE_ARCHIVE_INTEGRITY"
    elif not refs_complete:
        status = "QUARANTINE_FOOTNOTE_REFERENCE_INTEGRITY"
    elif not hash_comparison_complete:
        status = "QUARANTINE_PHASE714_HASH_BASELINE_INCOMPLETE"
    elif source_drift:
        status = "PASS_83_QUARTER_SEMANTICS_CENSUS_WITH_SOURCE_HASH_DRIFT"
    else:
        status = "PASS_83_QUARTER_SEMANTICS_CENSUS_EXACT_SOURCE_VINTAGE"

    return {
        "phase": PHASE,
        "status": status,
        "generated_utc": now_utc(),
        "source": {
            "name": "SEC Insider Transactions Data Sets",
            "page": p714.SOURCE_PAGE,
            "listing_snapshot": listing_meta,
            "expected_quarters": p714.EXPECTED_ARCHIVES,
            "downloaded_quarters": len(quarters),
            "archive_bytes": sum(q["archive_bytes"] for q in quarters),
            "raw_archives_committed": False,
            "transaction_rows_persisted": False,
            "footnote_text_persisted": False,
        },
        "prior_phase714": {
            "generated_utc": prior_census.get("generated_utc"),
            "status": prior_census.get("status"),
            "expected_original_form4_p_a_rows": expected,
            "current_original_form4_p_a_rows": totals["candidate_rows"],
            "candidate_row_delta": totals["candidate_rows"] - expected if expected is not None else None,
            "source_hash_drift_quarters": source_drift,
            "uncompared_quarters": missing_prior_hashes,
            "quarters_compared": len(quarters) - len(missing_prior_hashes),
            "all_83_quarters_compared": hash_comparison_complete,
            "all_archive_hashes_match_phase714": hash_comparison_complete and not source_drift,
            "hash_catalog": {
                "path": "research/phase714_sec_form4_archive_hash_catalog_2026-11-29.json",
                "sha256": catalog_sha256,
                "source_artifact_id": prior_hash_catalog.get("source_artifact_id"),
                "source_artifact_run_id": prior_hash_catalog.get("source_artifact_run_id"),
                "source_artifact_sha256": prior_hash_catalog.get("source_artifact_sha256"),
            },
        },
        "coverage": {
            "first_quarter": quarters[0]["quarter"] if quarters else None,
            "last_quarter": quarters[-1]["quarter"] if quarters else None,
            "core_integrity_pass_quarters": sum(q["core_integrity_status"] in PASS_CORE for q in quarters),
            "core_quarantine_quarters": sum(q["core_integrity_status"] not in PASS_CORE for q in quarters),
            "download_failures": failures,
        },
        "summary": {
            "original_form4_table1_p_a_rows": totals["candidate_rows"],
            "quarterly_sum_candidate_accessions": totals["candidate_accessions_quarterly_sum"],
            "form4a_p_a_rows_excluded": totals["form4a_p_a_rows_excluded"],
            "all_trans_form_type_4_p_a_rows_across_submission_types": totals["all_trans_form_type_4_p_a_rows_across_submission_types"],
            "form4_and_4a_trans_form_type_4_p_a_rows": totals["form4_and_4a_trans_form_type_4_p_a_rows"],
            "other_or_missing_submission_document_type_p_a_rows": totals["other_or_missing_submission_document_type_p_a_rows"],
            "p_a_rows_by_submission_document_type": dict(sorted(submission_doc_type_counts.items())),
            "footnote_reference_pairs": totals["distinct_accession_footnote_pairs"],
            "resolved_footnote_reference_pairs": totals["resolved_footnote_pairs"],
            "unresolved_footnote_reference_pairs": totals["unresolved_footnote_pairs"],
            "ambiguous_duplicate_footnote_pairs": totals["ambiguous_footnote_pairs"],
            "unique_referenced_text_hashes_quarterly_sum": totals["unique_referenced_text_hashes_quarterly_sum"],
            "rows_by_context": dict(sorted(context_rows.items())),
            "accessions_by_footnote_flag_quarterly_sum": dict(sorted(flag_accessions.items())),
            "accessions_by_footnote_mention_bucket_quarterly_sum": dict(sorted(class_accessions.items())),
            "accessions_by_reporting_owner_row_count_quarterly_sum": dict(sorted(owner_accessions.items())),
        },
        "quarters": quarters,
        "controls": {
            "keyword_flags_are_mentions_only": True,
            "footnote_mentions_interpreted_as_polarity_or_truth": False,
            "p_code_treated_as_open_market_proof": False,
            "aff10b5one_treated_as_transaction_level": False,
            "blank_or_absent_aff10b5one_treated_as_false": False,
            "multi_owner_transactions_attributed_to_individual_owner": False,
            "filing_date_or_archive_publication_used_as_exact_public_availability": False,
            "historical_f80_membership_verified": False,
            "security_class_identity_verified": False,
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


def run_live(universe_path: str, prior_census_path: str, prior_hash_catalog_path: str) -> dict[str, Any]:
    from research.phase614_sec_13f_first_seen_capture import configure_sec_user_agent

    user_agent = configure_sec_user_agent()
    universe = p713.load_universe(universe_path)
    prior_census = json.loads(Path(prior_census_path).read_text(encoding="utf-8"))
    prior_hash_catalog, prior_by_quarter, catalog_sha256 = load_phase714_hash_catalog(prior_hash_catalog_path)
    html, listing_meta = p714.fetch_listing(user_agent)
    links = p714.parse_archive_links(html, require_full=True)
    # Phase 713's audit result includes the URL via its module-level map. The
    # six-quarter default is not sufficient for the 83-quarter census.
    configure_phase713_archive_urls(links)
    quarters: list[dict[str, Any]] = []
    failures: list[dict[str, str]] = []

    for index, (quarter, url) in enumerate(links):
        if index:
            time.sleep(1.1)
        print(f"PHASE717_QUARTER_START {quarter}", flush=True)
        try:
            payload, download_meta = p713.download_archive(quarter, url, user_agent)
            core = p713.audit_archive_bytes(quarter, payload, universe, download_meta)
            semantics = audit_semantics_archive_bytes(quarter, payload)
            archive_hash = hashlib.sha256(payload).hexdigest()
            quarters.append({
                "quarter": quarter,
                "url": url,
                "archive_bytes": len(payload),
                "archive_sha256": archive_hash,
                "phase714_sha256": prior_by_quarter.get(quarter),
                "archive_hash_matches_phase714": archive_hash == prior_by_quarter.get(quarter),
                "core_integrity_status": core["integrity"]["status"],
                "core_integrity_issues": core["integrity"]["issues"],
                "core_integrity_warnings": core["integrity"]["warnings"],
                "semantics": semantics,
            })
            print(
                f"PHASE717_QUARTER_PASS {quarter} bytes={len(payload)} "
                f"candidate_rows={semantics['candidate_rows']} sha256={archive_hash}",
                flush=True,
            )
        except Exception as exc:
            failure = {"quarter": quarter, "url": url, "error": f"{type(exc).__name__}:{str(exc)[:240]}"}
            failures.append(failure)
            print(f"PHASE717_QUARTER_FAIL {quarter} error={failure['error']}", flush=True)

    return aggregate_quarters(
        quarters, failures, listing_meta, prior_census,
        prior_hash_catalog, prior_by_quarter, catalog_sha256,
    )


def validate_result(result: dict[str, Any]) -> None:
    if result.get("phase") != PHASE:
        raise ValueError("wrong_phase")
    if len(result.get("quarters", [])) != p714.EXPECTED_ARCHIVES:
        raise ValueError("incomplete_quarter_census")
    if result.get("coverage", {}).get("download_failures"):
        raise ValueError("quarter_download_failures")
    if result.get("coverage", {}).get("core_quarantine_quarters") != 0:
        raise ValueError("core_archive_integrity_quarantine")
    prior = result.get("prior_phase714", {})
    if (
        not prior.get("all_83_quarters_compared")
        or prior.get("quarters_compared") != p714.EXPECTED_ARCHIVES
        or prior.get("uncompared_quarters") != []
    ):
        raise ValueError("phase714_hash_baseline_incomplete")
    drift = prior.get("source_hash_drift_quarters")
    if not isinstance(drift, list):
        raise ValueError("phase714_hash_drift_diagnostics_missing")
    expected_hash_match = not drift
    if prior.get("all_archive_hashes_match_phase714") is not expected_hash_match:
        raise ValueError("phase714_hash_comparison_inconsistent")
    expected_status = (
        "PASS_83_QUARTER_SEMANTICS_CENSUS_WITH_SOURCE_HASH_DRIFT"
        if drift else
        "PASS_83_QUARTER_SEMANTICS_CENSUS_EXACT_SOURCE_VINTAGE"
    )
    if result.get("status") != expected_status:
        raise ValueError("phase717_source_vintage_status_mismatch")
    if prior.get("candidate_row_delta") != 0:
        raise ValueError("phase714_candidate_cohort_drift")
    summary = result.get("summary", {})
    if summary.get("original_form4_table1_p_a_rows", 0) <= 0:
        raise ValueError("empty_candidate_cohort")
    if summary.get("unresolved_footnote_reference_pairs") != 0:
        raise ValueError("unresolved_candidate_footnotes")
    if summary.get("ambiguous_duplicate_footnote_pairs") != 0:
        raise ValueError("ambiguous_candidate_footnotes")
    if summary.get("resolved_footnote_reference_pairs") != summary.get("footnote_reference_pairs"):
        raise ValueError("candidate_footnote_resolution_count_mismatch")
    controls = result.get("controls", {})
    forbidden_true = (
        "footnote_mentions_interpreted_as_polarity_or_truth",
        "p_code_treated_as_open_market_proof",
        "aff10b5one_treated_as_transaction_level",
        "blank_or_absent_aff10b5one_treated_as_false",
        "multi_owner_transactions_attributed_to_individual_owner",
        "filing_date_or_archive_publication_used_as_exact_public_availability",
        "historical_f80_membership_verified",
        "security_class_identity_verified",
        "returns_tested",
        "alpha_tested",
        "chronological_oos_tested",
        "bootstrap_loo_tested",
        "holdout_used",
        "signal_promoted",
        "production_changed",
    )
    if any(controls.get(key) for key in forbidden_true):
        raise ValueError("research_guardrail_violation")
    if not controls.get("f80_baseline_frozen") or controls.get("data_spend_usd") != 0:
        raise ValueError("baseline_or_budget_guardrail_violation")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--universe", required=True)
    parser.add_argument("--prior-census", required=True)
    parser.add_argument("--prior-hash-catalog", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    if not args.live:
        raise SystemExit("full SEC semantics census requires explicit --live")
    result = run_live(args.universe, args.prior_census, args.prior_hash_catalog)
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    # Persist metadata-only partial diagnostics before enforcing the pass gate so
    # failed live runs still leave an auditable artifact.
    output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "phase": PHASE,
        "status": result["status"],
        "coverage": result["coverage"],
        "prior_phase714": result["prior_phase714"],
        "summary": result["summary"],
    }, sort_keys=True))
    validate_result(result)


if __name__ == "__main__":
    main()
