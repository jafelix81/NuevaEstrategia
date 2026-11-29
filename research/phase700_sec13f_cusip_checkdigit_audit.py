#!/usr/bin/env python3
"""Phase 700 — SEC 13F CUSIP check-digit integrity audit.

A structural identifier audit only. A 9-character CUSIP is not assumed valid
until its standard check digit is verified. The audit never repairs, drops,
or normalizes source values and never creates a trading feature.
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
    required_value_unit,
)

CUSIP_ALPHABET = {str(i): i for i in range(10)}
CUSIP_ALPHABET.update({chr(ord("A") + i): 10 + i for i in range(26)})
CUSIP_ALPHABET.update({"*": 36, "@": 37, "#": 38})
MAX_EXAMPLES = 25


def expected_cusip_check_digit(raw_cusip: object) -> int | None:
    """Return the standard CUSIP check digit for the first eight characters.

    CUSIP character values are 0–9, A–Z => 10–35, * => 36, @ => 37, # => 38.
    Alternating multipliers 1 and 2 are applied from the left; decimal digits
    of each product are summed. None means the first eight characters cannot
    be evaluated under the standard CUSIP alphabet.
    """
    value = str(raw_cusip or "").strip().upper()
    if len(value) != 9:
        return None
    total = 0
    for index, character in enumerate(value[:8]):
        numeric = CUSIP_ALPHABET.get(character)
        if numeric is None:
            return None
        product = numeric * (1 if index % 2 == 0 else 2)
        total += product // 10 + product % 10
    return (10 - (total % 10)) % 10


def classify_cusip(raw_cusip: object) -> dict:
    """Classify as-filed CUSIP without changing its source representation."""
    raw = "" if raw_cusip is None else str(raw_cusip)
    stripped = raw.strip()
    normalized = stripped.upper()
    result = {
        "raw_as_filed": raw,
        "normalized_candidate": normalized,
        "noncanonical_case_or_whitespace": raw != normalized,
        "expected_check_digit": None,
        "observed_check_digit": normalized[-1:] or None,
        "status": None,
    }
    if not stripped:
        result["status"] = "MISSING"
        return result
    if len(normalized) != 9:
        result["status"] = "INVALID_LENGTH"
        return result
    expected = expected_cusip_check_digit(normalized)
    if expected is None:
        result["status"] = "INVALID_CUSIP_ALPHABET"
        return result
    result["expected_check_digit"] = str(expected)
    if not normalized[-1].isdigit():
        result["status"] = "NON_DIGIT_CHECK_DIGIT"
    elif int(normalized[-1]) == expected:
        result["status"] = "CHECK_DIGIT_MATCH"
    else:
        result["status"] = "CHECK_DIGIT_MISMATCH"
    return result


def read_small_table(archive: zipfile.ZipFile, member: str) -> tuple[list[str], list[list[str]]]:
    with archive.open(member) as raw:
        reader = csv.reader(
            io.TextIOWrapper(raw, encoding="utf-8-sig", errors="replace", newline=""),
            delimiter="\t",
        )
        header = [str(value).strip() for value in next(reader, [])]
        rows = [row for row in reader if row]
    return header, rows


def audit_dataset_zip(
    zip_path: Path,
    *,
    label: str,
    source_url: str,
    zip_bytes: int | None = None,
    zip_sha256: str | None = None,
) -> dict:
    with zipfile.ZipFile(zip_path) as archive:
        names = archive.namelist()
        submission_member = find_member(names, "SUBMISSION")
        infotable_member = find_member(names, "INFOTABLE")
        submission_header, submission_rows = read_small_table(archive, submission_member)
        accession_ix = find_index(submission_header, "ACCESSION_NUMBER")
        form_ix = find_index(submission_header, "SUBMISSIONTYPE", "SUBMISSION_TYPE")
        filing_date_ix = find_index(submission_header, "FILING_DATE")
        report_period_ix = find_index(submission_header, "PERIODOFREPORT", "PERIOD_OF_REPORT")
        if any(index is None for index in (accession_ix, form_ix, filing_date_ix, report_period_ix)):
            raise ValueError("submission_required_columns_missing")

        filings = {}
        duplicate_submission_rows = 0
        for row in submission_rows:
            accession = cell(row, accession_ix)
            if not accession:
                continue
            if accession in filings:
                duplicate_submission_rows += 1
                continue
            filing_date = parse_date(cell(row, filing_date_ix))
            filings[accession] = {
                "form": cell(row, form_ix).upper(),
                "filing_date": filing_date.isoformat(),
                "report_period": parse_date(cell(row, report_period_ix)).isoformat(),
                "value_unit_regime": required_value_unit(filing_date),
            }

        counts = Counter()
        by_regime = defaultdict(Counter)
        by_form = defaultdict(Counter)
        by_instrument_bucket = defaultdict(Counter)
        by_put_call = defaultdict(Counter)
        by_title_class = defaultdict(Counter)
        mismatch_accessions = set()
        option_marked_explicit_mismatch_rows = 0
        private_or_special_issue_code_mismatch_rows = 0
        non_option_like_mismatch_rows = 0
        unjoined_rows = 0
        examples = []
        line_number = 1
        with archive.open(infotable_member) as raw:
            reader = csv.reader(
                io.TextIOWrapper(raw, encoding="utf-8-sig", errors="replace", newline=""),
                delimiter="\t",
            )
            header = [str(value).strip() for value in next(reader, [])]
            cusip_ix = find_index(header, "CUSIP")
            info_accession_ix = find_index(header, "ACCESSION_NUMBER")
            title_ix = find_index(header, "TITLEOFCLASS", "TITLE_OF_CLASS")
            put_call_ix = find_index(header, "PUTCALL", "PUT_CALL")
            amount_type_ix = find_index(header, "SSHPRNAMTTYPE", "SSHPRNAMT_TYPE")
            if cusip_ix is None or info_accession_ix is None:
                raise ValueError("infotable_cusip_or_accession_column_missing")

            for line_number, row in enumerate(reader, start=2):
                if not row:
                    continue
                counts["rows_seen"] += 1
                accession = cell(row, info_accession_ix)
                filing = filings.get(accession)
                if filing is None:
                    unjoined_rows += 1
                    counts["unjoined_accession_rows"] += 1
                    regime = "UNRESOLVED_FILING_JOIN"
                    form = "UNRESOLVED_FILING_JOIN"
                else:
                    regime = filing["value_unit_regime"]
                    form = filing["form"]

                title = cell(row, title_ix)
                put_call = cell(row, put_call_ix)
                title_key = " ".join(title.upper().split()) or "<BLANK>"
                put_call_key = " ".join(put_call.upper().split()) or "<BLANK>"
                classified = classify_cusip(cell(row, cusip_ix))
                normalized_cusip = classified["normalized_candidate"]
                issue_code = normalized_cusip[6:8] if len(normalized_cusip) == 9 else ""
                option_marked_explicitly = bool(put_call_key != "<BLANK>") or (
                    "OPTION" in title_key or title_key in {"CALL", "PUT"}
                )
                private_or_special_issue_code = (
                    issue_code in {str(value) for value in range(90, 100)}
                    or (len(issue_code) == 2 and issue_code[0] == "9" and issue_code[1] in "ABCDEFGHIJKLMNOPQRSTUVWXY")
                )
                if option_marked_explicitly:
                    instrument_bucket = "OPTION_MARKED_EXPLICIT"
                elif private_or_special_issue_code:
                    instrument_bucket = "PRIVATE_OR_SPECIAL_ISSUE_CODE"
                else:
                    instrument_bucket = "NON_OPTION_LIKE"
                status = classified["status"]
                counts[status] += 1
                by_regime[regime][status] += 1
                by_form[form][status] += 1
                by_instrument_bucket[instrument_bucket][status] += 1
                by_put_call[put_call_key][status] += 1
                by_title_class[title_key][status] += 1
                if status == "CHECK_DIGIT_MISMATCH":
                    if instrument_bucket == "OPTION_MARKED_EXPLICIT":
                        option_marked_explicit_mismatch_rows += 1
                    elif instrument_bucket == "PRIVATE_OR_SPECIAL_ISSUE_CODE":
                        private_or_special_issue_code_mismatch_rows += 1
                    else:
                        non_option_like_mismatch_rows += 1
                if classified["noncanonical_case_or_whitespace"]:
                    counts["NONCANONICAL_CASE_OR_WHITESPACE"] += 1
                    by_regime[regime]["NONCANONICAL_CASE_OR_WHITESPACE"] += 1
                    by_form[form]["NONCANONICAL_CASE_OR_WHITESPACE"] += 1
                if status == "CHECK_DIGIT_MISMATCH":
                    mismatch_accessions.add(accession or "<missing-accession>")
                if status != "CHECK_DIGIT_MATCH" and len(examples) < MAX_EXAMPLES:
                    examples.append({
                        "accession": accession or None,
                        "infotable_line_number": line_number,
                        "filing_date": filing["filing_date"] if filing else None,
                        "report_period": filing["report_period"] if filing else None,
                        "submission_type": form,
                        "title_of_class": title,
                        "put_call": put_call,
                        "instrument_bucket": instrument_bucket,
                        "share_amount_type": cell(row, amount_type_ix),
                        **classified,
                    })

        valid = counts["CHECK_DIGIT_MATCH"]
        mismatch = counts["CHECK_DIGIT_MISMATCH"]
        checkable = valid + mismatch
        status_keys = (
            "CHECK_DIGIT_MATCH", "CHECK_DIGIT_MISMATCH", "MISSING",
            "INVALID_LENGTH", "INVALID_CUSIP_ALPHABET", "NON_DIGIT_CHECK_DIGIT",
        )
        status_counts = {key: counts[key] for key in status_keys}
        rows_seen = counts["rows_seen"]
        return {
            "dataset": label,
            "source_url": source_url,
            "zip_bytes": zip_bytes if zip_bytes is not None else zip_path.stat().st_size,
            "zip_sha256": zip_sha256,
            "submission_unique_accessions": len(filings),
            "duplicate_submission_rows": duplicate_submission_rows,
            "infotable": {
                "rows_seen": rows_seen,
                "unjoined_accession_rows": unjoined_rows,
                "status_counts": status_counts,
                "noncanonical_case_or_whitespace_rows": counts["NONCANONICAL_CASE_OR_WHITESPACE"],
                "checkable_rows": checkable,
                "check_digit_match_rows": valid,
                "check_digit_mismatch_rows": mismatch,
                "check_digit_match_fraction_among_checkable": (valid / checkable) if checkable else None,
                "check_digit_match_fraction_all_rows": (valid / rows_seen) if rows_seen else None,
                "filings_with_one_or_more_check_digit_mismatches": len(mismatch_accessions),
                "option_marked_explicit_check_digit_mismatch_rows": option_marked_explicit_mismatch_rows,
                "private_or_special_issue_code_check_digit_mismatch_rows": private_or_special_issue_code_mismatch_rows,
                "non_option_like_check_digit_mismatch_rows": non_option_like_mismatch_rows,
            },
            "by_instrument_bucket": {
                key: dict(sorted(value.items())) for key, value in sorted(by_instrument_bucket.items())
            },
            "by_put_call": {
                key: dict(sorted(value.items())) for key, value in sorted(by_put_call.items())
            },
            "by_title_class_top_30": {
                key: dict(sorted(value.items()))
                for key, value in sorted(
                    by_title_class.items(),
                    key=lambda item: (-sum(item[1].values()), item[0])
                )[:30]
            },
            "by_filing_value_regime": {
                key: dict(sorted(value.items())) for key, value in sorted(by_regime.items())
            },
            "by_submission_type": {
                key: dict(sorted(value.items())) for key, value in sorted(by_form.items())
            },
            "mismatch_examples": examples,
            "controls": {
                "raw_cusip_preserved": True,
                "normalization_used_only_for_validation": True,
                "invalid_or_mismatched_rows_dropped": False,
                "cusip_repaired": False,
                "security_identity_proven": False,
                "historical_f80_membership_verified": False,
                "public_availability_certified": False,
                "trading_signal_eligible": False,
            },
            "status": (
                "REVIEW_CHECK_DIGIT_EXCEPTIONS"
                if mismatch or counts["INVALID_CUSIP_ALPHABET"] or counts["INVALID_LENGTH"]
                   or counts["NON_DIGIT_CHECK_DIGIT"] or counts["MISSING"]
                   or unjoined_rows or duplicate_submission_rows
                else "PASS_CHECK_DIGIT_AUDIT"
            ),
        }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="phase700_output/summary.json")
    args = parser.parse_args()
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    user_agent = configure_sec_user_agent()
    result = {
        "phase": 700,
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "status": "UNKNOWN",
        "data_spend_usd": 0,
        "datasets": {},
        "controls": {
            "check_digit_validation_only": True,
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
                path, label=label, source_url=url, zip_bytes=size, zip_sha256=digest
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

    statuses = [value.get("status") for value in result["datasets"].values()]
    if any(value == "BLOCKED_OR_REVIEW" for value in statuses):
        result["status"] = "BLOCKED_OR_REVIEW"
    elif any(value == "REVIEW_CHECK_DIGIT_EXCEPTIONS" for value in statuses):
        result["status"] = "COMPLETED_WITH_CHECK_DIGIT_EXCEPTIONS"
    else:
        result["status"] = "PASS_CHECK_DIGIT_AUDIT"
    output.write_text(json.dumps(result, indent=2, sort_keys=True), encoding="utf-8")
    print(json.dumps(result, indent=2, sort_keys=True))
    return 1 if result["status"] == "BLOCKED_OR_REVIEW" else 0


if __name__ == "__main__":
    raise SystemExit(main())

# Explicit bounded public-SEC audit trigger; no strategy or production side effects.

# Re-run bounded public-SEC archive audit with option-aware checksum stratification.

# Explicit live run after option/private-issue stratification tests passed.
