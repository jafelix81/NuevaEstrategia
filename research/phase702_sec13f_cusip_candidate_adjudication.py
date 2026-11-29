#!/usr/bin/env python3
"""Phase 702 — primary-source adjudication of selected 13F CUSIP check-digit mismatches.

This is a candidate-mapping audit only. It never replaces an as-filed CUSIP,
deduplicates positions, or admits a signal.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import sys
import time
import urllib.request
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
)
from research.phase700_sec13f_cusip_checkdigit_audit import classify_cusip

CANDIDATE_PAIRS = {
    "28176E109": {
        "candidate_cusip": "28176E108",
        "issuer_tokens": ["EDWARDS LIFESCIENCES"],
        "issuer_label": "Edwards Lifesciences Corporation",
        "class_label": "Common Stock",
        "primary_evidence": [
            "https://www.sec.gov/Archives/edgar/data/1099800/000110465923015841/tv0793-edwardslifesciencesco.htm",
            "https://www.sec.gov/Archives/edgar/data/1729094/000176538023000140/gryphon13f2023q2.xml",
        ],
    },
    "87612E109": {
        "candidate_cusip": "87612E106",
        "issuer_tokens": ["TARGET"],
        "issuer_label": "Target Corporation",
        "class_label": "Common Stock",
        "primary_evidence": [
            "https://www.sec.gov/Archives/edgar/data/1551950/000119312525214208/primary_doc.xml",
            "https://www.sec.gov/Archives/edgar/data/1701714/000109544918000026/2017-12-table.xml",
        ],
    },
    "74251V109": {
        "candidate_cusip": "74251V102",
        "issuer_tokens": ["PRINCIPAL FINANCIAL GROUP"],
        "issuer_label": "Principal Financial Group Inc.",
        "class_label": "Common Stock",
        "primary_evidence": [
            "https://www.sec.gov/Archives/edgar/data/102909/000110465923016765/tv01709-principalfinancialgr.htm",
            "https://www.sec.gov/Archives/edgar/data/1297376/000199937126018771/infotable.xml",
        ],
    },
}
VALID_TO_WRONG = {v["candidate_cusip"]: k for k, v in CANDIDATE_PAIRS.items()}
MAX_EXAMPLES = 20
COMMON_TITLES = {"COM", "COMMON", "COMMON STOCK", "COMMON SHARES", "COM SHS"}


def verify_primary_source_text(body: str, required_tokens: list[str]) -> dict:
    upper = body.upper()
    found = [token for token in required_tokens if token.upper() in upper]
    missing = [token for token in required_tokens if token.upper() not in upper]
    return {"found_tokens": found, "missing_tokens": missing, "all_required_tokens_found": not missing}


def _read_submission(archive: zipfile.ZipFile) -> dict:
    member = find_member(archive.namelist(), "SUBMISSION")
    with archive.open(member) as raw:
        reader = csv.reader(io.TextIOWrapper(raw, encoding="utf-8-sig", errors="replace", newline=""), delimiter="\t")
        header = [str(x).strip() for x in next(reader, [])]
        rows = list(reader)
    accession_ix = find_index(header, "ACCESSION_NUMBER")
    filing_ix = find_index(header, "FILING_DATE")
    period_ix = find_index(header, "PERIODOFREPORT", "PERIOD_OF_REPORT")
    if None in (accession_ix, filing_ix, period_ix):
        raise ValueError("submission_required_columns_missing")
    out = {}
    for row in rows:
        accession = cell(row, accession_ix)
        if accession and accession not in out:
            out[accession] = {
                "filing_date": parse_date(cell(row, filing_ix)).isoformat(),
                "report_period": parse_date(cell(row, period_ix)).isoformat(),
            }
    return out


def audit_dataset_zip(zip_path: Path, *, label: str, source_url: str, zip_bytes: int, zip_sha256: str) -> dict:
    with zipfile.ZipFile(zip_path) as archive:
        filings = _read_submission(archive)
        infotable_member = find_member(archive.namelist(), "INFOTABLE")
        counts = Counter()
        pair_stats = {
            wrong: {
                "as_filed_variant_rows": 0,
                "candidate_checkdigit_valid_rows": 0,
                "as_filed_rows_expected_issuer": 0,
                "as_filed_rows_common_title_no_putcall": 0,
                "as_filed_rows_other_issuer_or_class": 0,
                "candidate_rows_expected_issuer": 0,
                "candidate_rows_common_title_no_putcall": 0,
                "accessions_with_as_filed_variant": set(),
                "accessions_with_candidate_variant": set(),
                "as_filed_keys": set(),
                "candidate_keys": set(),
                "as_filed_examples": [],
                "candidate_examples": [],
            }
            for wrong in CANDIDATE_PAIRS
        }
        unjoined = 0
        with archive.open(infotable_member) as raw:
            reader = csv.reader(io.TextIOWrapper(raw, encoding="utf-8-sig", errors="replace", newline=""), delimiter="\t")
            header = [str(x).strip() for x in next(reader, [])]
            ix = {
                "accession": find_index(header, "ACCESSION_NUMBER"),
                "cusip": find_index(header, "CUSIP"),
                "issuer": find_index(header, "NAMEOFISSUER", "NAME_OF_ISSUER"),
                "title": find_index(header, "TITLEOFCLASS", "TITLE_OF_CLASS"),
                "putcall": find_index(header, "PUTCALL", "PUT_CALL"),
                "value": find_index(header, "VALUE"),
                "shares": find_index(header, "SSHPRNAMT", "SSHPRN_AMT"),
                "share_type": find_index(header, "SSHPRNAMTTYPE", "SSHPRNAMT_TYPE"),
                "discretion": find_index(header, "INVESTMENTDISCRETION", "INVESTMENT_DISCRETION"),
            }
            if any(ix[k] is None for k in ("accession", "cusip", "issuer", "title")):
                raise ValueError("infotable_required_columns_missing")

            for line_no, row in enumerate(reader, start=2):
                if not row:
                    continue
                counts["rows_seen"] += 1
                accession = cell(row, ix["accession"])
                filing = filings.get(accession)
                if filing is None:
                    unjoined += 1
                cusip = cell(row, ix["cusip"]).strip().upper()
                wrong = cusip if cusip in CANDIDATE_PAIRS else VALID_TO_WRONG.get(cusip)
                if wrong is None:
                    continue
                pair = pair_stats[wrong]
                candidate = CANDIDATE_PAIRS[wrong]["candidate_cusip"]
                issuer = cell(row, ix["issuer"])
                issuer_upper = " ".join(issuer.upper().split())
                title = cell(row, ix["title"])
                title_upper = " ".join(title.upper().split())
                put_call = cell(row, ix["putcall"])
                put_call_upper = " ".join(put_call.upper().split())
                issuer_match = any(token in issuer_upper for token in CANDIDATE_PAIRS[wrong]["issuer_tokens"])
                common_title = title_upper in COMMON_TITLES or title_upper.startswith("COMMON ")
                if cusip == wrong:
                    variant = "AS_FILED_VARIANT"
                    pair["as_filed_variant_rows"] += 1
                    pair["accessions_with_as_filed_variant"].add(accession)
                    if issuer_match:
                        pair["as_filed_rows_expected_issuer"] += 1
                    if issuer_match and common_title and not put_call_upper:
                        pair["as_filed_rows_common_title_no_putcall"] += 1
                    else:
                        pair["as_filed_rows_other_issuer_or_class"] += 1
                    if issuer_match and common_title and not put_call_upper:
                        pair["as_filed_keys"].add((accession, issuer_upper, title_upper, put_call_upper))
                    examples = pair["as_filed_examples"]
                else:
                    variant = "CANDIDATE_CHECKDIGIT_VALID"
                    pair["candidate_checkdigit_valid_rows"] += 1
                    pair["accessions_with_candidate_variant"].add(accession)
                    if issuer_match:
                        pair["candidate_rows_expected_issuer"] += 1
                    if issuer_match and common_title and not put_call_upper:
                        pair["candidate_rows_common_title_no_putcall"] += 1
                        pair["candidate_keys"].add((accession, issuer_upper, title_upper, put_call_upper))
                    examples = pair["candidate_examples"]
                if len(examples) < MAX_EXAMPLES:
                    examples.append({
                        "accession": accession,
                        "filing_date": filing["filing_date"] if filing else None,
                        "report_period": filing["report_period"] if filing else None,
                        "infotable_line_number": line_no,
                        "cusip_as_filed": cusip,
                        "variant": variant,
                        "issuer": issuer,
                        "title_of_class": title,
                        "put_call": put_call,
                        "value_raw": cell(row, ix["value"]),
                        "shares_raw": cell(row, ix["shares"]),
                        "share_amount_type": cell(row, ix["share_type"]),
                        "investment_discretion": cell(row, ix["discretion"]),
                    })

        output = {}
        for wrong, pair in pair_stats.items():
            wrong_classified = classify_cusip(wrong)
            candidate = CANDIDATE_PAIRS[wrong]["candidate_cusip"]
            candidate_classified = classify_cusip(candidate)
            both_keys = pair["as_filed_keys"] & pair["candidate_keys"]
            both_accessions = pair["accessions_with_as_filed_variant"] & pair["accessions_with_candidate_variant"]
            output[wrong] = {
                "candidate_cusip_not_applied": candidate,
                "as_filed_checkdigit_status": wrong_classified["status"],
                "as_filed_expected_check_digit": wrong_classified["expected_check_digit"],
                "candidate_checkdigit_status": candidate_classified["status"],
                "candidate_expected_check_digit": candidate_classified["expected_check_digit"],
                "as_filed_variant_rows": pair["as_filed_variant_rows"],
                "candidate_checkdigit_valid_rows": pair["candidate_checkdigit_valid_rows"],
                "as_filed_rows_expected_issuer": pair["as_filed_rows_expected_issuer"],
                "as_filed_rows_common_title_no_putcall": pair["as_filed_rows_common_title_no_putcall"],
                "as_filed_rows_other_issuer_or_class": pair["as_filed_rows_other_issuer_or_class"],
                "candidate_rows_expected_issuer": pair["candidate_rows_expected_issuer"],
                "candidate_rows_common_title_no_putcall": pair["candidate_rows_common_title_no_putcall"],
                "as_filed_accessions": len(pair["accessions_with_as_filed_variant"]),
                "candidate_accessions": len(pair["accessions_with_candidate_variant"]),
                "same_accession_both_variants": len(both_accessions),
                "same_accession_issuer_class_putcall_both_variants": len(both_keys),
                "same_accession_issuer_class_putcall_examples": [
                    {"accession": key[0], "issuer": key[1], "title_of_class": key[2], "put_call": key[3]}
                    for key in sorted(both_keys)[:MAX_EXAMPLES]
                ],
                "primary_evidence_urls": CANDIDATE_PAIRS[wrong]["primary_evidence"],
                "as_filed_examples": pair["as_filed_examples"],
                "candidate_examples": pair["candidate_examples"],
                "disposition": "CANDIDATE_MAPPING_ONLY_QUARANTINE_AS_FILED_VARIANT",
            }
        return {
            "dataset": label,
            "source_url": source_url,
            "zip_bytes": zip_bytes,
            "zip_sha256": zip_sha256,
            "rows_seen": counts["rows_seen"],
            "unjoined_accession_rows": unjoined,
            "candidate_pairs": output,
            "controls": {
                "source_cusips_modified": False,
                "rows_dropped": False,
                "positions_deduplicated": False,
                "candidate_cusip_applied": False,
                "historical_f80_membership_verified": False,
                "public_availability_certified": False,
                "trading_signal_eligible": False,
            },
            "status": "REVIEW_CANDIDATE_MAPPINGS" if unjoined else "PASS_CANDIDATE_ADJUDICATION_SCAN",
        }


def fetch_primary_source_checks(user_agent: str) -> dict:
    docs = {
        "edwards_13g_valid_common_cusip": {
            "url": CANDIDATE_PAIRS["28176E109"]["primary_evidence"][0],
            "required_tokens": ["Edwards Lifesciences Corp", "Common Stock", "28176E108"],
        },
        "edwards_13f_contains_both_variants": {
            "url": CANDIDATE_PAIRS["28176E109"]["primary_evidence"][1],
            "required_tokens": ["EDWARDS LIFESCIENCES CORP", "28176E108", "28176E109"],
        },
        "target_nport_valid_common_cusip": {
            "url": CANDIDATE_PAIRS["87612E109"]["primary_evidence"][0],
            "required_tokens": ["Target Corp", "87612E106", "TGT"],
        },
        "target_13f_as_filed_variant": {
            "url": CANDIDATE_PAIRS["87612E109"]["primary_evidence"][1],
            "required_tokens": ["TARGET CORP", "87612E109"],
        },
        "principal_13g_valid_common_cusip": {
            "url": CANDIDATE_PAIRS["74251V109"]["primary_evidence"][0],
            "required_tokens": ["Principal Financial Group Inc", "Common Stock", "74251V102"],
        },
        "principal_13f_as_filed_variant": {
            "url": CANDIDATE_PAIRS["74251V109"]["primary_evidence"][1],
            "required_tokens": ["PRINCIPAL FINANCIAL GROUP IN", "74251V109"],
        },
    }
    result = {}
    for key, spec in docs.items():
        try:
            request = urllib.request.Request(
                spec["url"],
                headers={"User-Agent": user_agent, "Accept": "text/html,application/xml,text/xml,*/*"},
            )
            with urllib.request.urlopen(request, timeout=30) as response:
                body = response.read(10_000_000)
                status = response.status
            decoded = body.decode("utf-8", errors="replace")
            checks = verify_primary_source_text(decoded, spec["required_tokens"])
            result[key] = {
                "url": spec["url"],
                "http_status": status,
                "bytes_read": len(body),
                "sha256": hashlib.sha256(body).hexdigest(),
                **checks,
            }
        except Exception as exc:
            result[key] = {
                "url": spec["url"],
                "http_status": None,
                "error_type": type(exc).__name__,
                "error": str(exc)[:400],
                "all_required_tokens_found": False,
            }
        time.sleep(0.5)
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="phase702_output/summary.json")
    args = parser.parse_args()
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    user_agent = configure_sec_user_agent()
    result = {
        "phase": 702,
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "status": "UNKNOWN",
        "data_spend_usd": 0,
        "candidate_pairs": CANDIDATE_PAIRS,
        "primary_source_checks": fetch_primary_source_checks(user_agent),
        "datasets": {},
        "controls": {
            "candidate_mappings_are_not_corrections": True,
            "source_cusips_modified": False,
            "rows_dropped": False,
            "positions_deduplicated": False,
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
    primary_ok = all(v.get("all_required_tokens_found", False) for v in result["primary_source_checks"].values())
    dataset_ok = all(v.get("status") == "PASS_CANDIDATE_ADJUDICATION_SCAN" for v in result["datasets"].values())
    if not dataset_ok:
        result["status"] = "BLOCKED_OR_REVIEW"
    elif not primary_ok:
        result["status"] = "COMPLETED_WITH_PRIMARY_SOURCE_GAPS"
    else:
        result["status"] = "COMPLETED_PRIMARY_SOURCE_CORROBORATION"
    output.write_text(json.dumps(result, indent=2, sort_keys=True), encoding="utf-8")
    print(json.dumps(result, indent=2, sort_keys=True))
    return 1 if result["status"] == "BLOCKED_OR_REVIEW" else 0


if __name__ == "__main__":
    raise SystemExit(main())

# Explicit bounded SEC primary-document and archive scan trigger.
