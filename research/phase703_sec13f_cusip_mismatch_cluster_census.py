#!/usr/bin/env python3
"""Phase 703 — census of non-option-like SEC 13F CUSIP check-digit mismatch clusters.

The corrected ninth character is a diagnostic candidate only. Source identifiers
are never rewritten, rows are never dropped, and no security identity or signal
is inferred from a check digit.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import sys
import time
import zipfile
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable, Iterable

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from research.phase614_sec_13f_first_seen_capture import configure_sec_user_agent
from research.phase699_sec13f_value_regime_and_holdings_integrity import (
    DATASETS,
    cell,
    download_to_temp,
    find_index,
    find_member,
    parse_date,
)
from research.phase700_sec13f_cusip_checkdigit_audit import (
    classify_cusip,
    expected_cusip_check_digit,
)

MAX_EXAMPLES_PER_CLUSTER = 3
MAX_TOP_CLUSTERS = 100
COMMON_OPTION_TITLES = {"CALL", "PUT"}


def normalize_text(value: object) -> str:
    return " ".join(str(value or "").strip().upper().split()) or "<BLANK>"


def corrected_check_digit_candidate(raw_cusip: object) -> str | None:
    """Return a check-digit-only candidate; never treat it as a correction."""
    raw = str(raw_cusip or "")
    normalized = raw.strip().upper()
    if len(normalized) != 9:
        return None
    expected = expected_cusip_check_digit(normalized)
    if expected is None:
        return None
    return normalized[:8] + str(expected)


def instrument_bucket(cusip: object, title: object, put_call: object) -> str:
    normalized_cusip = str(cusip or "").strip().upper()
    title_key = normalize_text(title)
    put_call_key = normalize_text(put_call)
    explicit_option = (
        put_call_key != "<BLANK>"
        or "OPTION" in title_key
        or title_key in COMMON_OPTION_TITLES
    )
    issue_code = normalized_cusip[6:8] if len(normalized_cusip) == 9 else ""
    issue_code_9x = (
        issue_code in {str(value) for value in range(90, 100)}
        or (
            len(issue_code) == 2
            and issue_code[0] == "9"
            and issue_code[1] in "ABCDEFGHIJKLMNOPQRSTUVWXY"
        )
    )
    if explicit_option:
        return "OPTION_MARKED_EXPLICIT"
    if issue_code_9x:
        return "ISSUE_CODE_9X_UNCLASSIFIED"
    return "NON_OPTION_LIKE"


def _filing_clock(filings: dict, accession: str) -> tuple[str | None, str | None]:
    filing = filings.get(accession)
    if not filing:
        return None, None
    return filing.get("filing_date"), filing.get("report_period")


def _new_cluster(candidate: str) -> dict:
    return {
        "rows": 0,
        "accessions": set(),
        "filing_dates": set(),
        "report_periods": set(),
        "raw_cusip_examples": set(),
        "examples": [],
        "candidate_cusip_not_applied": candidate,
    }


def audit_records(records_factory: Callable[[], Iterable[dict]], filings: dict) -> dict:
    """Two-pass bounded aggregation over a re-iterable record source."""
    counts = Counter()
    bucket_counts = Counter()
    clusters: dict[tuple[str, str, str, str], dict] = {}
    candidate_keys: set[tuple[str, str, str, str]] = set()
    candidate_cusips: set[str] = set()
    candidate_identity_keys: dict[str, set[tuple[str, str, str]]] = defaultdict(set)
    unjoined_examples = []

    # Pass 1: retain only non-option-like mismatch clusters and candidate keys.
    for row in records_factory():
        counts["rows_seen"] += 1
        accession = str(row.get("accession") or "").strip()
        if not accession or accession not in filings:
            counts["unjoined_accession_rows"] += 1
            if len(unjoined_examples) < 10:
                unjoined_examples.append(accession)

        raw_cusip = str(row.get("cusip") or "")
        normalized_cusip = raw_cusip.strip().upper()
        classification = classify_cusip(raw_cusip)
        status = classification["status"]
        if status == "CHECK_DIGIT_MISMATCH":
            counts["check_digit_mismatch_rows"] += 1
        elif status == "CHECK_DIGIT_MATCH":
            counts["check_digit_match_rows"] += 1
        elif status == "NON_DIGIT_CHECK_DIGIT":
            counts["non_digit_check_character_rows"] += 1
        elif status == "MISSING":
            counts["missing_cusip_rows"] += 1
        elif status == "INVALID_LENGTH":
            counts["invalid_length_rows"] += 1
        elif status == "INVALID_CUSIP_ALPHABET":
            counts["invalid_alphabet_rows"] += 1

        bucket = instrument_bucket(raw_cusip, row.get("title"), row.get("put_call"))
        bucket_counts[bucket + ":" + status] += 1
        if status != "CHECK_DIGIT_MISMATCH" or bucket != "NON_OPTION_LIKE":
            continue

        candidate = corrected_check_digit_candidate(raw_cusip)
        if not candidate:
            counts["uncomputable_non_option_mismatch_rows"] += 1
            continue

        issuer = normalize_text(row.get("issuer"))
        title = normalize_text(row.get("title"))
        put_call = normalize_text(row.get("put_call"))
        cluster_key = (normalized_cusip, issuer, title, put_call)
        cluster = clusters.setdefault(cluster_key, _new_cluster(candidate))
        cluster["rows"] += 1
        if accession:
            cluster["accessions"].add(accession)
        filing_date, report_period = _filing_clock(filings, accession)
        if filing_date:
            cluster["filing_dates"].add(filing_date)
        if report_period:
            cluster["report_periods"].add(report_period)
        cluster["raw_cusip_examples"].add(raw_cusip)
        if len(cluster["examples"]) < MAX_EXAMPLES_PER_CLUSTER:
            cluster["examples"].append({
                "accession": accession or None,
                "filing_date": filing_date,
                "report_period": report_period,
                "cusip_as_filed": raw_cusip,
                "issuer_as_filed": str(row.get("issuer") or ""),
                "title_of_class_as_filed": str(row.get("title") or ""),
                "put_call_as_filed": str(row.get("put_call") or ""),
            })
        candidate_keys.add((candidate, issuer, title, put_call))
        candidate_cusips.add(candidate)
        candidate_identity_keys[candidate].add((issuer, title, put_call))

    # Pass 2: inspect only check-digit-valid rows using a candidate CUSIP.
    # This is internal corroboration, not proof of identity or a correction.
    valid_candidate_rows = Counter()
    valid_candidate_accessions: dict[tuple[str, str, str, str], set[str]] = defaultdict(set)
    candidate_issuer_rows: dict[str, Counter] = defaultdict(Counter)
    candidate_identity_labels: dict[str, set[tuple[str, str, str]]] = defaultdict(set)
    for row in records_factory():
        cusip = str(row.get("cusip") or "").strip().upper()
        if cusip not in candidate_cusips:
            continue
        if classify_cusip(cusip)["status"] != "CHECK_DIGIT_MATCH":
            continue
        if instrument_bucket(cusip, row.get("title"), row.get("put_call")) != "NON_OPTION_LIKE":
            continue
        issuer = normalize_text(row.get("issuer"))
        title = normalize_text(row.get("title"))
        put_call = normalize_text(row.get("put_call"))
        identity = (issuer, title, put_call)
        candidate_identity_labels[cusip].add(identity)
        candidate_issuer_rows[cusip][issuer] += 1
        exact_key = (cusip, issuer, title, put_call)
        if exact_key in candidate_keys:
            valid_candidate_rows[exact_key] += 1
            accession = str(row.get("accession") or "").strip()
            if accession:
                valid_candidate_accessions[exact_key].add(accession)

    output_clusters = []
    candidate_status_counts = Counter()
    for key, cluster in clusters.items():
        as_filed, issuer, title, put_call = key
        candidate = cluster["candidate_cusip_not_applied"]
        exact_key = (candidate, issuer, title, put_call)
        exact_rows = valid_candidate_rows[exact_key]
        exact_accessions = valid_candidate_accessions[exact_key]
        other_issuers = sorted(
            label[0] for label in candidate_identity_labels.get(candidate, set())
            if label[0] != issuer
        )
        other_classes = sorted({
            label[1] + "|" + label[2]
            for label in candidate_identity_labels.get(candidate, set())
            if label[0] == issuer and (label[1], label[2]) != (title, put_call)
        })
        if exact_rows and other_issuers:
            candidate_status = "EXACT_SUPPORT_WITH_OTHER_ISSUER_COLLISION"
        elif exact_rows:
            candidate_status = "EXACT_ISSUER_CLASS_SUPPORT_WITHIN_ARCHIVE"
        elif other_issuers:
            candidate_status = "CANDIDATE_USED_ONLY_UNDER_OTHER_ISSUER"
        elif candidate_identity_labels.get(candidate):
            candidate_status = "SAME_ISSUER_OTHER_CLASS_ONLY"
        else:
            candidate_status = "NO_INTERNAL_CANDIDATE_SUPPORT"
        candidate_status_counts[candidate_status] += 1

        filing_dates = sorted(cluster["filing_dates"])
        report_periods = sorted(cluster["report_periods"])
        output_clusters.append({
            "cusip_as_filed_normalized_key": as_filed,
            "cusip_as_filed_examples": sorted(cluster["raw_cusip_examples"]),
            "candidate_cusip_check_digit_only_not_applied": candidate,
            "issuer_normalized": issuer,
            "title_of_class_normalized": title,
            "put_call_normalized": put_call,
            "mismatch_rows": cluster["rows"],
            "distinct_accessions": len(cluster["accessions"]),
            "filing_date_min": filing_dates[0] if filing_dates else None,
            "filing_date_max": filing_dates[-1] if filing_dates else None,
            "report_period_min": report_periods[0] if report_periods else None,
            "report_period_max": report_periods[-1] if report_periods else None,
            "valid_candidate_exact_issuer_class_rows_in_archive": exact_rows,
            "valid_candidate_exact_issuer_class_accessions_in_archive": len(exact_accessions),
            "candidate_other_issuer_labels": other_issuers,
            "candidate_other_class_labels_same_issuer": other_classes,
            "candidate_status": candidate_status,
            "examples": cluster["examples"],
            "disposition": "CHECK_DIGIT_CANDIDATE_ONLY_QUARANTINE_AS_FILED_SOURCE",
        })

    output_clusters.sort(
        key=lambda item: (
            -item["distinct_accessions"],
            -item["mismatch_rows"],
            item["cusip_as_filed_normalized_key"],
            item["issuer_normalized"],
            item["title_of_class_normalized"],
        )
    )
    repeated = [item for item in output_clusters if item["mismatch_rows"] > 1]
    multi_filing = [item for item in output_clusters if item["distinct_accessions"] > 1]
    exact_support = [
        item for item in output_clusters
        if item["candidate_status"] in {
            "EXACT_ISSUER_CLASS_SUPPORT_WITHIN_ARCHIVE",
            "EXACT_SUPPORT_WITH_OTHER_ISSUER_COLLISION",
        }
    ]
    return {
        "rows_seen": counts["rows_seen"],
        "check_digit_match_rows": counts["check_digit_match_rows"],
        "check_digit_mismatch_rows": counts["check_digit_mismatch_rows"],
        "non_digit_check_character_rows": counts["non_digit_check_character_rows"],
        "missing_cusip_rows": counts["missing_cusip_rows"],
        "invalid_length_rows": counts["invalid_length_rows"],
        "invalid_alphabet_rows": counts["invalid_alphabet_rows"],
        "unjoined_accession_rows": counts["unjoined_accession_rows"],
        "uncomputable_non_option_mismatch_rows": counts["uncomputable_non_option_mismatch_rows"],
        "mismatch_rows_by_instrument_bucket": dict(sorted(bucket_counts.items())),
        "non_option_like_mismatch_rows_clustered": sum(item["mismatch_rows"] for item in output_clusters),
        "unique_non_option_like_as_filed_cusips": len({item["cusip_as_filed_normalized_key"] for item in output_clusters}),
        "unique_non_option_like_issuer_class_clusters": len(output_clusters),
        "clusters_repeated_in_multiple_rows": len(repeated),
        "rows_in_repeated_clusters": sum(item["mismatch_rows"] for item in repeated),
        "clusters_spanning_multiple_accessions": len(multi_filing),
        "clusters_with_exact_candidate_issuer_class_support": len(exact_support),
        "clusters_with_no_internal_candidate_support": candidate_status_counts["NO_INTERNAL_CANDIDATE_SUPPORT"],
        "candidate_status_counts": dict(sorted(candidate_status_counts.items())),
        "top_clusters": output_clusters[:MAX_TOP_CLUSTERS],
        "all_clusters": output_clusters,
        "unjoined_accession_examples": unjoined_examples,
        "controls": {
            "raw_cusips_preserved": True,
            "check_digit_candidate_is_diagnostic_only": True,
            "candidate_cusip_applied": False,
            "rows_dropped": False,
            "positions_deduplicated": False,
            "issuer_or_class_identity_proven": False,
            "effective_dated_security_master_created": False,
            "historical_f80_membership_verified": False,
            "public_availability_certified": False,
            "trading_signal_eligible": False,
        },
        "status": (
            "REVIEW_UNJOINED_ACCESSIONS"
            if counts["unjoined_accession_rows"] or counts["uncomputable_non_option_mismatch_rows"]
            else "PASS_CLUSTER_CENSUS_WITH_QUARANTINED_CANDIDATES"
        ),
    }


def read_submission(archive: zipfile.ZipFile) -> tuple[dict, int]:
    member = find_member(archive.namelist(), "SUBMISSION")
    filings = {}
    duplicate_rows = 0
    with archive.open(member) as raw:
        reader = csv.reader(
            io.TextIOWrapper(raw, encoding="utf-8-sig", errors="replace", newline=""),
            delimiter="\t",
        )
        header = [str(value).strip() for value in next(reader, [])]
        accession_ix = find_index(header, "ACCESSION_NUMBER")
        filing_date_ix = find_index(header, "FILING_DATE")
        report_period_ix = find_index(header, "PERIODOFREPORT", "PERIOD_OF_REPORT")
        if any(value is None for value in (accession_ix, filing_date_ix, report_period_ix)):
            raise ValueError("submission_required_columns_missing")
        for row in reader:
            accession = cell(row, accession_ix)
            if not accession:
                continue
            if accession in filings:
                duplicate_rows += 1
                continue
            filings[accession] = {
                "filing_date": parse_date(cell(row, filing_date_ix)).isoformat(),
                "report_period": parse_date(cell(row, report_period_ix)).isoformat(),
            }
    return filings, duplicate_rows


def iter_infotable_rows(zip_path: Path, member: str):
    with zipfile.ZipFile(zip_path) as archive:
        with archive.open(member) as raw:
            reader = csv.reader(
                io.TextIOWrapper(raw, encoding="utf-8-sig", errors="replace", newline=""),
                delimiter="\t",
            )
            header = [str(value).strip() for value in next(reader, [])]
            indexes = {
                "accession": find_index(header, "ACCESSION_NUMBER"),
                "cusip": find_index(header, "CUSIP"),
                "issuer": find_index(header, "NAMEOFISSUER", "NAME_OF_ISSUER"),
                "title": find_index(header, "TITLEOFCLASS", "TITLE_OF_CLASS"),
                "put_call": find_index(header, "PUTCALL", "PUT_CALL"),
            }
            if any(indexes[key] is None for key in ("accession", "cusip", "issuer", "title")):
                raise ValueError("infotable_required_columns_missing")
            for line_number, row in enumerate(reader, start=2):
                if not row:
                    continue
                yield {
                    "line_number": line_number,
                    "accession": cell(row, indexes["accession"]),
                    "cusip": cell(row, indexes["cusip"]),
                    "issuer": cell(row, indexes["issuer"]),
                    "title": cell(row, indexes["title"]),
                    "put_call": cell(row, indexes["put_call"]),
                }


def audit_dataset_zip(zip_path: Path, *, label: str, source_url: str, zip_bytes: int, zip_sha256: str) -> dict:
    with zipfile.ZipFile(zip_path) as archive:
        infotable_member = find_member(archive.namelist(), "INFOTABLE")
        filings, duplicate_submission_rows = read_submission(archive)
    factory = lambda: iter_infotable_rows(zip_path, infotable_member)
    result = audit_records(factory, filings)
    result.update({
        "dataset": label,
        "source_url": source_url,
        "zip_bytes": zip_bytes,
        "zip_sha256": zip_sha256,
        "submission_unique_accessions": len(filings),
        "duplicate_submission_rows": duplicate_submission_rows,
        "status": (
            "REVIEW_UNJOINED_OR_DUPLICATE_SUBMISSION"
            if result["unjoined_accession_rows"] or duplicate_submission_rows
            else result["status"]
        ),
    })
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="phase703_output/summary.json")
    args = parser.parse_args()
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    user_agent = configure_sec_user_agent()
    result = {
        "phase": 703,
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "status": "UNKNOWN",
        "data_spend_usd": 0,
        "datasets": {},
        "controls": {
            "check_digit_only_candidate_census": True,
            "source_values_modified": False,
            "rows_dropped": False,
            "cusips_repaired": False,
            "trading_signal_eligible": False,
            "f80_baseline_frozen": True,
        },
    }
    for index, (label, url) in enumerate(DATASETS.items()):
        path = None
        try:
            path, size, digest = download_to_temp(url, user_agent)
            result["datasets"][label] = audit_dataset_zip(
                path,
                label=label,
                source_url=url,
                zip_bytes=size,
                zip_sha256=digest,
            )
        except Exception as exc:
            result["datasets"][label] = {
                "dataset": label,
                "source_url": url,
                "status": "BLOCKED_OR_REVIEW",
                "error_type": type(exc).__name__,
                "error": str(exc)[:500],
            }
        finally:
            if path and path.exists():
                path.unlink()
        if index + 1 < len(DATASETS):
            time.sleep(1.0)

    statuses = [item.get("status") for item in result["datasets"].values()]
    if any(status == "BLOCKED_OR_REVIEW" for status in statuses):
        result["status"] = "BLOCKED_OR_REVIEW"
    elif any(status != "PASS_CLUSTER_CENSUS_WITH_QUARANTINED_CANDIDATES" for status in statuses):
        result["status"] = "REVIEW_DATASET_EXCEPTIONS"
    else:
        result["status"] = "COMPLETED_CLUSTER_CENSUS"
    output.write_text(json.dumps(result, indent=2, sort_keys=True), encoding="utf-8")
    print(json.dumps(result, indent=2, sort_keys=True))
    return 1 if result["status"] == "BLOCKED_OR_REVIEW" else 0


if __name__ == "__main__":
    raise SystemExit(main())
