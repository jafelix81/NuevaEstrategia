#!/usr/bin/env python3
"""Phase 715: stratified SEC Form 4 EDGAR acceptance-header PIT feasibility audit.

Selects up to ten original Form 4 P/A accession events per Phase 713 quarter,
restricted to the immutable 335-symbol snapshot, then retrieves the original
EDGAR complete-submission text and parses its SEC-HEADER acceptance timestamp.
The sample is a timestamp-feasibility audit, not a trade-signal test.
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
from collections import defaultdict
from datetime import datetime
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

from research import phase713_sec_form4_bulk_six_quarter_audit as p713

SAMPLE_LIMIT_PER_QUARTER = 10
ET = ZoneInfo("America/New_York")
PASS = "PASS_SAMPLE_ACCEPTANCE_HEADER_AUDIT"


def norm(value: Any) -> str:
    return str(value or "").strip()


def norm_symbol(value: Any) -> str:
    return norm(value).upper()


def normalize_date(value: str) -> str | None:
    value = norm(value)
    if not value:
        return None
    for fmt in ("%d-%b-%Y", "%Y-%m-%d", "%m/%d/%Y", "%Y%m%d", "%d/%m/%Y"):
        try:
            return datetime.strptime(value, fmt).date().isoformat()
        except ValueError:
            pass
    return None


def deterministic_sample(candidates: list[dict], quarter: str, limit: int = SAMPLE_LIMIT_PER_QUARTER) -> list[dict]:
    """Pick at most one accession per symbol using a stable SHA-256 ordering."""
    ordered = sorted(
        candidates,
        key=lambda x: hashlib.sha256(f"{quarter}|{x['accession_number']}".encode()).hexdigest(),
    )
    selected = []
    seen_symbols = set()
    for item in ordered:
        symbol = norm_symbol(item.get("symbol"))
        if not symbol or symbol in seen_symbols:
            continue
        selected.append(item)
        seen_symbols.add(symbol)
        if len(selected) >= limit:
            break
    return selected


def extract_candidates(quarter: str, payload: bytes, universe: set[str]) -> dict:
    try:
        archive = zipfile.ZipFile(io.BytesIO(payload))
    except zipfile.BadZipFile as exc:
        raise ValueError(f"invalid_zip:{quarter}") from exc

    with archive:
        bad = archive.testzip()
        if bad:
            raise ValueError(f"corrupt_zip_member:{quarter}:{bad}")
        names = archive.namelist()
        sub_member = p713._table_member(names, "SUBMISSION")
        tx_member = p713._table_member(names, "NONDERIV_TRANS")
        if not sub_member or not tx_member:
            raise ValueError(f"missing_core_table:{quarter}")

        submissions = {}
        with archive.open(sub_member, "r") as raw:
            with io.TextIOWrapper(raw, encoding="utf-8-sig", newline="") as handle:
                reader = csv.DictReader(handle, delimiter="\t")
                required = {"ACCESSION_NUMBER", "DOCUMENT_TYPE", "ISSUERCIK", "ISSUERTRADINGSYMBOL", "FILING_DATE"}
                columns = {norm(x).upper() for x in (reader.fieldnames or [])}
                if not required.issubset(columns):
                    raise ValueError(f"submission_schema_missing:{quarter}:{sorted(required-columns)}")
                for raw_row in reader:
                    row = {norm(k).upper(): norm(v) for k, v in raw_row.items() if k is not None}
                    accession = row.get("ACCESSION_NUMBER", "")
                    if not accession or row.get("DOCUMENT_TYPE", "").upper() != "4":
                        continue
                    symbol = norm_symbol(row.get("ISSUERTRADINGSYMBOL"))
                    cik = row.get("ISSUERCIK", "").lstrip("0")
                    if symbol not in universe or not cik:
                        continue
                    if accession in submissions:
                        raise ValueError(f"duplicate_submission_accession:{quarter}:{accession}")
                    submissions[accession] = {
                        "accession_number": accession,
                        "issuer_cik": cik,
                        "symbol": symbol,
                        "filing_date": normalize_date(row.get("FILING_DATE", "")),
                    }

        transaction_rows = defaultdict(list)
        with archive.open(tx_member, "r") as raw:
            with io.TextIOWrapper(raw, encoding="utf-8-sig", newline="") as handle:
                reader = csv.DictReader(handle, delimiter="\t")
                required = {"ACCESSION_NUMBER", "TRANS_FORM_TYPE", "TRANS_CODE", "TRANS_ACQUIRED_DISP_CD", "TRANS_DATE"}
                columns = {norm(x).upper() for x in (reader.fieldnames or [])}
                if not required.issubset(columns):
                    raise ValueError(f"transaction_schema_missing:{quarter}:{sorted(required-columns)}")
                for raw_row in reader:
                    row = {norm(k).upper(): norm(v) for k, v in raw_row.items() if k is not None}
                    accession = row.get("ACCESSION_NUMBER", "")
                    if accession not in submissions:
                        continue
                    if (
                        row.get("TRANS_FORM_TYPE", "").upper() == "4"
                        and row.get("TRANS_CODE", "").upper() == "P"
                        and row.get("TRANS_ACQUIRED_DISP_CD", "").upper() == "A"
                    ):
                        transaction_rows[accession].append(row.get("TRANS_DATE", ""))

    candidates = []
    for accession, dates in transaction_rows.items():
        meta = dict(submissions[accession])
        normalized_dates = sorted(x for x in (normalize_date(d) for d in dates) if x)
        meta.update({
            "p_a_rows": len(dates),
            "transaction_date_min": normalized_dates[0] if normalized_dates else None,
            "transaction_date_max": normalized_dates[-1] if normalized_dates else None,
        })
        candidates.append(meta)

    selected = deterministic_sample(candidates, quarter)
    return {
        "quarter": quarter,
        "archive_bytes": len(payload),
        "archive_sha256": hashlib.sha256(payload).hexdigest(),
        "candidate_accessions": len(candidates),
        "candidate_p_a_rows": sum(x["p_a_rows"] for x in candidates),
        "sampled_accessions": selected,
    }


def _field(text: str, label: str) -> str | None:
    # SEC complete-submission text renders ACCEPTANCE-DATETIME as an SGML tag,
    # while several neighboring header fields use colon-delimited labels.
    tag_label = label.replace(" ", "-")
    tag = re.search(rf"(?im)^\s*<{re.escape(tag_label)}>\s*([^<\r\n]+)", text)
    if tag:
        return norm(tag.group(1))
    match = re.search(rf"(?im)^\s*{re.escape(label)}\s*:\s*([^\r\n]+)", text)
    return norm(match.group(1)) if match else None

def parse_acceptance_header(
    text: str,
    expected_accession: str,
    expected_filing_date: str | None,
) -> dict:
    accession = _field(text, "ACCESSION NUMBER")
    form_type = _field(text, "CONFORMED SUBMISSION TYPE")
    filed_as_of = _field(text, "FILED AS OF DATE")
    acceptance = _field(text, "ACCEPTANCE-DATETIME")

    accession_match = bool(accession and re.sub(r"[^0-9]", "", accession) == re.sub(r"[^0-9]", "", expected_accession))
    form_match = bool(form_type and form_type.upper() == "4")
    filed_date = normalize_date(filed_as_of or "")
    filed_date_match = bool(filed_date and expected_filing_date and filed_date == expected_filing_date)

    acceptance_et = None
    acceptance_utc = None
    clock_bucket = None
    if acceptance and re.fullmatch(r"\d{14}", acceptance):
        try:
            dt = datetime.strptime(acceptance, "%Y%m%d%H%M%S").replace(tzinfo=ET)
            acceptance_et = dt.isoformat()
            acceptance_utc = dt.astimezone(ZoneInfo("UTC")).isoformat().replace("+00:00", "Z")
            clock = dt.time()
            if clock.hour < 9 or (clock.hour == 9 and clock.minute < 30):
                clock_bucket = "PREMARKET_CLOCK"
            elif clock.hour < 16:
                clock_bucket = "REGULAR_HOURS_CLOCK"
            else:
                clock_bucket = "AFTER_HOURS_CLOCK"
        except ValueError:
            acceptance_et = None

    acceptance_date_match = bool(
        acceptance and expected_filing_date and acceptance[:8] == expected_filing_date.replace("-", "")
    )
    if not accession_match or not form_match or not filed_date_match:
        status = "HEADER_MISMATCH_OR_INVALID"
    elif not acceptance or not re.fullmatch(r"\d{14}", acceptance) or not acceptance_et:
        status = "MISSING_OR_INVALID_ACCEPTANCE_DATETIME"
    elif not acceptance_date_match:
        status = "HEADER_MISMATCH_OR_INVALID"
    else:
        status = "PASS"

    return {
        "header_accession": accession,
        "header_form_type": form_type,
        "header_filed_as_of_date": filed_as_of,
        "accession_match": accession_match,
        "form_type_match": form_match,
        "filed_date_match": filed_date_match,
        "acceptance_date_match": acceptance_date_match,
        "acceptance_datetime_raw": acceptance,
        "acceptance_datetime_et": acceptance_et,
        "acceptance_datetime_utc": acceptance_utc,
        "acceptance_clock_bucket": clock_bucket,
        "header_status": status,
    }


def fetch_submission_text(candidate: dict, user_agent: str) -> dict:
    accession = candidate["accession_number"]
    accession_dir = re.sub(r"[^0-9]", "", accession)
    cik = candidate["issuer_cik"].lstrip("0")
    url = f"https://www.sec.gov/Archives/edgar/data/{cik}/{accession_dir}/{accession}.txt"
    request = Request(url, headers={"User-Agent": user_agent, "Accept": "text/plain,*/*"})
    try:
        with urlopen(request, timeout=45) as response:
            status = getattr(response, "status", 200)
            payload = response.read()
        if status != 200:
            return {"url": url, "http_status": status, "header_status": "HTTP_ERROR"}
        text = payload.decode("utf-8", "replace")
        parsed = parse_acceptance_header(text, accession, candidate.get("filing_date"))
        return {
            "url": url,
            "http_status": status,
            "response_bytes": len(payload),
            "response_sha256": hashlib.sha256(payload).hexdigest(),
            **parsed,
        }
    except HTTPError as exc:
        return {"url": url, "http_status": exc.code, "header_status": "HTTP_ERROR"}
    except (URLError, TimeoutError, OSError) as exc:
        return {"url": url, "http_status": None, "header_status": f"NETWORK_ERROR:{type(exc).__name__}"}


def summarize(quarters: list[dict], records: list[dict]) -> dict:
    buckets = defaultdict(int)
    statuses = defaultdict(int)
    for row in records:
        statuses[row.get("header_status", "UNKNOWN")] += 1
        if row.get("acceptance_clock_bucket"):
            buckets[row["acceptance_clock_bucket"]] += 1
    good = sum(1 for row in records if row.get("header_status") == "PASS")
    mismatches = sum(1 for row in records if row.get("header_status") == "HEADER_MISMATCH_OR_INVALID")
    return {
        "phase": 715,
        "generated_utc": datetime.now(ZoneInfo("UTC")).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "status": "QUARANTINE_HEADER_MISMATCH" if mismatches else "PASS_SAMPLE_ACCEPTANCE_HEADER_AUDIT" if good == len(records) and records else "PARTIAL_SAMPLE_ACCEPTANCE_HEADER_AUDIT",
        "source": {
            "bulk_source": p713.SOURCE_PAGE,
            "filing_text_pattern": "https://www.sec.gov/Archives/edgar/data/{issuer_cik}/{accession_no_dashes}/{accession}.txt",
            "quarters": [q["quarter"] for q in quarters],
            "raw_filings_committed": False,
        },
        "sampling": {
            "selection": "deterministic SHA-256 accession ordering, one accession per symbol, max ten per quarter",
            "frozen_universe_commit": p713.UNIVERSE_COMMIT,
            "frozen_universe_sha256": p713.UNIVERSE_SHA256,
            "unique_symbols": len({x["symbol"] for x in records}),
            "sampled_accessions": len(records),
            "candidate_accessions_by_quarter": {q["quarter"]: q["candidate_accessions"] for q in quarters},
            "sampled_by_quarter": {q["quarter"]: len(q["sampled_accessions"]) for q in quarters},
        },
        "coverage": {
            "acceptance_headers_passed": good,
            "header_mismatches": mismatches,
            "http_errors": sum(1 for x in records if x.get("header_status") == "HTTP_ERROR"),
            "missing_or_invalid_acceptance_datetime": sum(1 for x in records if x.get("header_status") == "MISSING_OR_INVALID_ACCEPTANCE_DATETIME"),
            "network_errors": sum(1 for x in records if str(x.get("header_status", "")).startswith("NETWORK_ERROR")),
            "header_status_counts": dict(sorted(statuses.items())),
            "acceptance_clock_buckets": dict(sorted(buckets.items())),
        },
        "quarters": quarters,
        "filings": records,
        "controls": {
            "acceptance_datetime_recovered_from_original_sec_header": good == len(records) and bool(records),
            "first_public_receipt_certified": False,
            "acceptance_time_assumed_to_equal_first_public_time": False,
            "next_xnys_session_open_computed": False,
            "historical_f80_membership_verified": False,
            "security_class_identity_verified": False,
            "transaction_owner_attribution_certified": False,
            "p_code_treated_as_open_market_proof": False,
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


def run_live(universe_path: str) -> dict:
    from research.phase614_sec_13f_first_seen_capture import configure_sec_user_agent

    user_agent = configure_sec_user_agent()
    universe = p713.load_universe(universe_path)
    quarters = []
    selected = []
    for index, (quarter, url) in enumerate(p713.SAMPLE_URLS.items()):
        if index:
            time.sleep(1.1)
        payload, download_meta = p713.download_archive(quarter, url, user_agent)
        result = extract_candidates(quarter, payload, universe)
        result["download"] = download_meta
        quarters.append(result)
        selected.extend({"quarter": quarter, **row} for row in result["sampled_accessions"])

    records = []
    for index, candidate in enumerate(selected):
        if index:
            time.sleep(1.1)
        header = fetch_submission_text(candidate, user_agent)
        records.append({
            "quarter": candidate["quarter"],
            "accession_number": candidate["accession_number"],
            "issuer_cik": candidate["issuer_cik"],
            "symbol": candidate["symbol"],
            "filing_date": candidate["filing_date"],
            "transaction_date_min": candidate["transaction_date_min"],
            "transaction_date_max": candidate["transaction_date_max"],
            "p_a_rows_in_accession": candidate["p_a_rows"],
            **header,
        })
    return summarize(quarters, records)


def validate_result(result: dict) -> None:
    if result.get("phase") != 715:
        raise ValueError("wrong_phase")
    if len(result.get("quarters", [])) != len(p713.SAMPLE_URLS):
        raise ValueError("sample_quarter_count_mismatch")
    if result.get("sampling", {}).get("sampled_accessions", 0) != len(result.get("filings", [])):
        raise ValueError("sample_filing_count_mismatch")
    controls = result.get("controls", {})
    forbidden = (
        "first_public_receipt_certified",
        "acceptance_time_assumed_to_equal_first_public_time",
        "next_xnys_session_open_computed",
        "historical_f80_membership_verified",
        "security_class_identity_verified",
        "transaction_owner_attribution_certified",
        "p_code_treated_as_open_market_proof",
        "returns_tested", "alpha_tested", "chronological_oos_tested",
        "bootstrap_loo_tested", "holdout_used", "signal_promoted", "production_changed",
    )
    if any(controls.get(key) for key in forbidden):
        raise ValueError("research_guardrail_violation")
    if not controls.get("f80_baseline_frozen") or controls.get("data_spend_usd") != 0:
        raise ValueError("baseline_or_budget_guardrail_violation")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--universe", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    if not args.live:
        raise SystemExit("EDGAR header sample requires explicit --live")
    result = run_live(args.universe)
    validate_result(result)
    with open(args.output, "w", encoding="utf-8") as handle:
        json.dump(result, handle, indent=2, sort_keys=True)
        handle.write("\n")
    print(json.dumps({
        "phase": result["phase"],
        "status": result["status"],
        "sampling": result["sampling"],
        "coverage": result["coverage"],
    }, sort_keys=True))


if __name__ == "__main__":
    main()
