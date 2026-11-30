#!/usr/bin/env python3
"""Phase 733: stratified historical SEC Form 4 primary-source footnote adjudication.

The audit samples original Form 4 P/A filings across 12 frozen quarterly archives.
It compares the bulk dataset's transaction-field footnote references and text with
the original SEC submission. It stores hashes and classifications only: no raw
footnote text, XML, owner names, prices/returns, or trading signals.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import time
import zipfile
import io
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from typing import Any

from research import phase713_sec_form4_bulk_six_quarter_audit as p713
from research import phase714_sec_form4_full_quarter_census as p714
from research import phase717_form4_purchase_footnote_semantics_census as p717

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent
SOURCE_COMMIT = "954fc41acab845d08ce7b899efa9485c971509db"
CATALOG_PATH = ROOT / "phase714_sec_form4_archive_hash_catalog_2026-11-29.json"
CENSUS_PATH = ROOT / "phase714_sec_form4_full_quarter_archive_census_2026-11-29.json"
UNIVERSE_PATH = ROOT / "data" / "finra_regsho_daily_first_seen" / "frozen_universe_335_tickers.csv"
EXPECTED_BLOBS = {
    "research/phase714_sec_form4_archive_hash_catalog_2026-11-29.json": "fe6e0412e13b63c14dcfba0b91e6eee447baee12",
    "research/phase714_sec_form4_full_quarter_archive_census_2026-11-29.json": "2a798287c1b2f9da2d1e867af3a66b5fdbbb7f7d",
    "research/data/finra_regsho_daily_first_seen/frozen_universe_335_tickers.csv": "7edbd62b4fb34a6123276e4ce45cb3c1c62479c7",
}
SAMPLE_QUARTERS = (
    "2006Q1", "2007Q4", "2009Q3", "2011Q2", "2013Q1", "2014Q4",
    "2016Q3", "2018Q2", "2020Q1", "2021Q4", "2023Q3", "2026Q3",
)
SAMPLE_BUCKETS = (
    "BUY_OPEN_MARKET_EXPLICIT",
    "PRIVATE_PURCHASE_CONTEXT",
    "MIXED_OR_AMBIGUOUS",
    "MARKET_MENTION_AMBIGUOUS",
    "BUY_WITHOUT_VENUE",
    "SELL_OR_DISPOSAL_CONTEXT",
    "OTHER_TRANSACTION_FOOTNOTE",
    "NO_TRANSACTION_FOOTNOTE_REFERENCE",
    "UNRESOLVED_OR_AMBIGUOUS",
)
PASS_CORE = {
    "PASS_CORE_COHORT_INTEGRITY",
    "PASS_CORE_COHORT_INTEGRITY_AUXILIARY_WARNINGS",
}
BUY_RE = re.compile(r"\b(purchas(?:e|ed|es|ing)|acquir(?:e|ed|es|ing)|acquisition|bought|buy)\b", re.I)
SELL_RE = re.compile(r"\b(sell|sold|sale|dispos(?:e|ed|al)|disposed)\b", re.I)
MARKET_RE = re.compile(r"\b(open|public)[\s-]+market\b", re.I)
PRIVATE_RE = re.compile(
    r"\b(private\s+(?:purchase|placement|transaction|offering)|purchased?\s+privately|"
    r"directly\s+from\s+the\s+issuer)\b", re.I,
)
NEGATED_MARKET_BUY_RE = re.compile(
    r"\b(?:not|never|no)\b.{0,45}\b(?:purchased?|bought|acquired)\b.{0,80}"
    r"\b(?:open|public)[\s-]+market\b", re.I,
)
PLAN_RE = re.compile(r"\b(?:10b5(?:-1)?|trading\s+plan)\b", re.I)
TRANSACTION_FOOTNOTE_FIELDS = {
    "TRANS_DATE_FN", "TRANS_CODE_FN", "TRANS_SHARES_FN",
    "TRANS_PRICEPERSHARE_FN", "TRANS_ACQUIRED_DISP_CD_FN",
    "TRANS_TIMELINESS_FN", "DEEMED_EXECUTION_DATE_FN", "EQUITY_SWAP_INVOLVED_FN",
}


def now_utc() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def norm(value: Any) -> str:
    return str(value or "").strip()


def normalize_text(value: str) -> str:
    return " ".join(norm(value).split())


def normalize_sec_date(value: str) -> str:
    parsed = p717.parse_sec_date(value)
    return parsed.isoformat() if parsed is not None else ""


def sha256_text(value: str) -> str:
    return hashlib.sha256(normalize_text(value).encode("utf-8")).hexdigest()


def git_blob_sha(data: bytes) -> str:
    header = f"blob {len(data)}\0".encode("ascii")
    return hashlib.sha1(header + data).hexdigest()


def frozen_git_bytes(path: str) -> bytes:
    return subprocess.check_output(
        ["git", "show", f"{SOURCE_COMMIT}:{path}"],
        cwd=REPO_ROOT, stderr=subprocess.PIPE,
    )


def verify_frozen_inputs() -> dict[str, Any]:
    blobs: dict[str, str] = {}
    for path, expected in EXPECTED_BLOBS.items():
        raw = frozen_git_bytes(path)
        actual = git_blob_sha(raw)
        if actual != expected:
            raise ValueError(f"frozen_input_blob_mismatch:{path}")
        blobs[path] = actual
    working_universe_sha = git_blob_sha(UNIVERSE_PATH.read_bytes())
    if working_universe_sha != EXPECTED_BLOBS["research/data/finra_regsho_daily_first_seen/frozen_universe_335_tickers.csv"]:
        raise ValueError("working_tree_universe_blob_mismatch")
    catalog = json.loads(frozen_git_bytes(
        "research/phase714_sec_form4_archive_hash_catalog_2026-11-29.json"
    ).decode("utf-8"))
    census = json.loads(frozen_git_bytes(
        "research/phase714_sec_form4_full_quarter_archive_census_2026-11-29.json"
    ).decode("utf-8"))
    if catalog.get("expected_quarters") != 83 or len(catalog.get("quarters", [])) != 83:
        raise ValueError("phase714_hash_catalog_not_83_quarters")
    if (
        census.get("phase") != 714
        or census.get("source", {}).get("expected_quarters") != 83
        or census.get("core_integrity", {}).get("pass_quarters") != 83
        or census.get("core_integrity", {}).get("quarantined_quarters") != 0
        or census.get("summary", {}).get("original_form4_table1_p_a_rows") != 809273
    ):
        raise ValueError("phase714_census_not_83_quarters_or_integrity_drift")
    by_quarter = {
        row["quarter"]: row["zip_sha256"]
        for row in catalog["quarters"]
    }
    if set(SAMPLE_QUARTERS) - set(by_quarter):
        raise ValueError("sample_quarter_missing_from_frozen_catalog")
    return {
        "source_commit": SOURCE_COMMIT,
        "input_git_blob_sha1": blobs,
        "phase714_catalog_sha256": hashlib.sha256(
            frozen_git_bytes("research/phase714_sec_form4_archive_hash_catalog_2026-11-29.json")
        ).hexdigest(),
        "phase714_census_sha256": hashlib.sha256(
            frozen_git_bytes("research/phase714_sec_form4_full_quarter_archive_census_2026-11-29.json")
        ).hexdigest(),
        "phase714_original_form4_p_a_rows": census["summary"]["original_form4_table1_p_a_rows"],
        "expected_quarters": 83,
        "sample_quarters": list(SAMPLE_QUARTERS),
        "sample_archive_hashes": {q: by_quarter[q] for q in SAMPLE_QUARTERS},
        "full_history_archive_hashes_available": True,
    }


def is_transaction_field(field: str) -> bool:
    return field.upper() in TRANSACTION_FOOTNOTE_FIELDS


def classify_footnote_texts(
    texts: list[str],
    has_references: bool,
    unresolved: bool = False,
) -> tuple[str, bool]:
    if unresolved:
        return "UNRESOLVED_OR_AMBIGUOUS", False
    if not has_references:
        return "NO_TRANSACTION_FOOTNOTE_REFERENCE", False
    combined = " ".join(normalize_text(x) for x in texts if normalize_text(x))
    if not combined:
        return "UNRESOLVED_OR_AMBIGUOUS", False

    has_buy = bool(BUY_RE.search(combined))
    has_sell = bool(SELL_RE.search(combined))
    has_market = bool(MARKET_RE.search(combined))
    has_private = bool(PRIVATE_RE.search(combined))
    has_plan = bool(PLAN_RE.search(combined))

    if NEGATED_MARKET_BUY_RE.search(combined):
        return "MIXED_OR_AMBIGUOUS", has_plan
    if has_market and has_buy and not has_sell and not has_private:
        return "BUY_OPEN_MARKET_EXPLICIT", has_plan
    if has_private and has_buy and not has_market and not has_sell:
        return "PRIVATE_PURCHASE_CONTEXT", has_plan
    if has_market and has_sell and not has_buy and not has_private:
        return "SELL_OR_DISPOSAL_CONTEXT", has_plan
    if (has_market and (has_private or has_sell)) or (has_buy and has_sell):
        return "MIXED_OR_AMBIGUOUS", has_plan
    if has_market:
        return "MARKET_MENTION_AMBIGUOUS", has_plan
    if has_buy:
        return "BUY_WITHOUT_VENUE", has_plan
    return "OTHER_TRANSACTION_FOOTNOTE", has_plan


def aggregate_filing_bucket(row_buckets: list[str]) -> str:
    if not row_buckets:
        return "NO_TRANSACTION_FOOTNOTE_REFERENCE"
    substantive = [x for x in row_buckets if x != "NO_TRANSACTION_FOOTNOTE_REFERENCE"]
    if not substantive:
        return "NO_TRANSACTION_FOOTNOTE_REFERENCE"
    if "UNRESOLVED_OR_AMBIGUOUS" in substantive:
        return "UNRESOLVED_OR_AMBIGUOUS"
    distinct = set(substantive)
    if len(distinct) > 1:
        return "MIXED_OR_AMBIGUOUS"
    return substantive[0]


def extract_quarter_filings(
    quarter: str,
    payload: bytes,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    with zipfile.ZipFile(io.BytesIO(payload)) as archive:
        bad = archive.testzip()
        if bad:
            raise ValueError(f"corrupt_zip_member:{quarter}:{bad}")
        names = archive.namelist()
        members = {
            table: p713._table_member(names, table)
            for table in ("SUBMISSION", "REPORTINGOWNER", "NONDERIV_TRANS", "FOOTNOTES")
        }
        missing = [key for key, value in members.items() if value is None]
        if missing:
            raise ValueError(f"missing_tables:{quarter}:{missing}")

        submissions: dict[str, dict[str, str]] = {}
        for _columns, row in p717._iter_tsv_rows(archive, members["SUBMISSION"]):
            accession = norm(row.get("ACCESSION_NUMBER"))
            if accession:
                submissions[accession] = {
                    "document_type": norm(row.get("DOCUMENT_TYPE")).upper(),
                    "filing_date": norm(row.get("FILING_DATE")),
                    "issuer_cik": norm(row.get("ISSUERCIK")),
                    "issuer_symbol": norm(row.get("ISSUERTRADINGSYMBOL")).upper(),
                    "issuer_name": norm(row.get("ISSUERNAME")),
                }

        owner_counts: Counter[str] = Counter()
        for _columns, row in p717._iter_tsv_rows(archive, members["REPORTINGOWNER"]):
            accession = norm(row.get("ACCESSION_NUMBER"))
            if accession:
                owner_counts[accession] += 1

        rows_by_accession: dict[str, list[dict[str, Any]]] = defaultdict(list)
        refs_needed: set[tuple[str, str]] = set()
        for _columns, row in p717._iter_tsv_rows(archive, members["NONDERIV_TRANS"]):
            accession = norm(row.get("ACCESSION_NUMBER"))
            submission = submissions.get(accession, {})
            if (
                submission.get("document_type") != "4"
                or norm(row.get("TRANS_FORM_TYPE")).upper() != "4"
                or norm(row.get("TRANS_CODE")).upper() != "P"
                or norm(row.get("TRANS_ACQUIRED_DISP_CD")).upper() != "A"
            ):
                continue
            refs = [
                (field, ref_id)
                for field, ref_id in p717.extract_row_footnote_refs(row)
                if is_transaction_field(field)
            ]
            for _field, ref_id in refs:
                refs_needed.add((accession, ref_id))
            rows_by_accession[accession].append({
                "transaction_date": normalize_sec_date(row.get("TRANS_DATE", "")),
                "direct_indirect": norm(row.get("DIRECT_INDIRECT_OWNERSHIP")).upper(),
                "refs": refs,
            })

        footnotes: dict[tuple[str, str], str] = {}
        ambiguous: set[tuple[str, str]] = set()
        for _columns, row in p717._iter_tsv_rows(archive, members["FOOTNOTES"]):
            key = (norm(row.get("ACCESSION_NUMBER")), norm(row.get("FOOTNOTE_ID")))
            if key not in refs_needed:
                continue
            if key in footnotes or key in ambiguous:
                ambiguous.add(key)
                footnotes.pop(key, None)
            else:
                footnotes[key] = norm(row.get("FOOTNOTE_TXT"))

        filings: list[dict[str, Any]] = []
        for accession, tx_rows in sorted(rows_by_accession.items()):
            submission = submissions[accession]
            row_buckets: list[str] = []
            all_ids: set[str] = set()
            field_pairs: set[tuple[str, str]] = set()
            text_hashes: dict[str, str] = {}
            unresolved_ids: set[str] = set()
            plan_context = False
            direct_count = indirect_count = 0
            for tx in tx_rows:
                if tx["direct_indirect"] == "D":
                    direct_count += 1
                elif tx["direct_indirect"] == "I":
                    indirect_count += 1
                ids = {ref for _field, ref in tx["refs"]}
                all_ids.update(ids)
                field_pairs.update(tx["refs"])
                texts: list[str] = []
                unresolved = False
                for ref_id in ids:
                    key = (accession, ref_id)
                    if key in ambiguous or key not in footnotes or not footnotes.get(key, "").strip():
                        unresolved = True
                        unresolved_ids.add(ref_id)
                    else:
                        text_value = footnotes[key]
                        texts.append(text_value)
                        text_hashes[ref_id] = sha256_text(text_value)
                bucket, has_plan = classify_footnote_texts(texts, bool(ids), unresolved)
                row_buckets.append(bucket)
                plan_context = plan_context or has_plan

            filings.append({
                "quarter": quarter,
                "accession": accession,
                "issuer_cik": submission["issuer_cik"],
                "issuer_symbol": submission["issuer_symbol"],
                "filing_date": submission["filing_date"],
                "p_a_row_count": len(tx_rows),
                "transaction_dates": sorted({x["transaction_date"] for x in tx_rows if x["transaction_date"]}),
                "reporting_owner_rows": owner_counts.get(accession, 0),
                "direct_row_count": direct_count,
                "indirect_row_count": indirect_count,
                "bucket": aggregate_filing_bucket(row_buckets),
                "row_bucket_counts": dict(sorted(Counter(row_buckets).items())),
                "transaction_footnote_ids": sorted(all_ids),
                "transaction_field_reference_pairs": [
                    {"field": field, "footnote_id": ref_id}
                    for field, ref_id in sorted(field_pairs)
                ],
                "bulk_footnote_text_sha256_by_id": dict(sorted(text_hashes.items())),
                "unresolved_footnote_ids": sorted(unresolved_ids),
                "plan_context_mention": plan_context,
            })

        diagnostics = {
            "original_form4_p_a_accessions": len(filings),
            "original_form4_p_a_rows": sum(x["p_a_row_count"] for x in filings),
            "filings_by_bucket": dict(sorted(Counter(x["bucket"] for x in filings).items())),
            "footnote_references_used": len(refs_needed),
            "unresolved_or_ambiguous_footnote_pairs": len(ambiguous) + sum(
                1 for key in refs_needed if key not in footnotes and key not in ambiguous
            ),
        }
        return filings, diagnostics


def deterministic_rank(quarter: str, bucket: str, accession: str) -> str:
    return hashlib.sha256(f"{quarter}|{bucket}|{accession}".encode("utf-8")).hexdigest()


def select_stratified_sample(filings: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    by_key: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for filing in filings:
        by_key[(filing["quarter"], filing["bucket"])].append(filing)

    selected: list[dict[str, Any]] = []
    availability: dict[str, dict[str, int]] = {}
    for quarter in SAMPLE_QUARTERS:
        used_issuers: set[str] = set()
        availability[quarter] = {}
        for bucket in SAMPLE_BUCKETS:
            candidates = sorted(
                [x for x in by_key.get((quarter, bucket), []) if x.get("issuer_cik") and x.get("accession")],
                key=lambda item: deterministic_rank(quarter, bucket, item["accession"]),
            )
            availability[quarter][bucket] = len(candidates)
            chosen = next(
                (item for item in candidates if item["issuer_cik"] not in used_issuers),
                None,
            )
            if chosen is not None:
                selected.append(chosen)
                used_issuers.add(chosen["issuer_cik"])

    selected.sort(key=lambda item: (item["quarter"], item["bucket"], item["accession"]))
    accessions = [item["accession"] for item in selected]
    if len(accessions) != len(set(accessions)):
        raise ValueError("stratified_sample_contains_duplicate_accessions")
    return selected, {
        "max_filings_per_quarter": len(SAMPLE_BUCKETS),
        "max_total_filings": len(SAMPLE_QUARTERS) * len(SAMPLE_BUCKETS),
        "candidate_counts_by_quarter_bucket": availability,
        "selected_count_by_quarter": dict(sorted(Counter(x["quarter"] for x in selected).items())),
        "selected_count_by_bucket": dict(sorted(Counter(x["bucket"] for x in selected).items())),
        "distinct_issuer_ciks_selected": len({x["issuer_cik"] for x in selected}),
    }


def local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def child(node: ET.Element, name: str) -> ET.Element | None:
    for item in list(node):
        if local_name(item.tag) == name:
            return item
    return None


def value_text(node: ET.Element | None) -> str:
    if node is None:
        return ""
    value = child(node, "value")
    if value is not None:
        return normalize_text("".join(value.itertext()))
    return normalize_text("".join(node.itertext()))


def footnote_ids(node: ET.Element | None) -> set[str]:
    found: set[str] = set()
    if node is None:
        return found
    for item in node.iter():
        if local_name(item.tag) == "footnoteId":
            ref_id = norm(item.attrib.get("id")) or normalize_text("".join(item.itertext()))
            if ref_id:
                found.add(ref_id)
    return found


def transaction_field_reference_pairs(tx: ET.Element) -> set[tuple[str, str]]:
    pairs: set[tuple[str, str]] = set()
    direct_fields = (
        ("transactionDate", "TRANS_DATE_FN"),
        ("transactionTimeliness", "TRANS_TIMELINESS_FN"),
        ("deemedExecutionDate", "DEEMED_EXECUTION_DATE_FN"),
    )
    for tag, field in direct_fields:
        pairs.update((field, ref_id) for ref_id in footnote_ids(child(tx, tag)))
    coding = child(tx, "transactionCoding")
    if coding is not None:
        pairs.update(("TRANS_CODE_FN", ref_id) for ref_id in footnote_ids(child(coding, "transactionCode")))
        pairs.update(("EQUITY_SWAP_INVOLVED_FN", ref_id) for ref_id in footnote_ids(child(coding, "equitySwapInvolved")))
    amounts = child(tx, "transactionAmounts")
    if amounts is not None:
        mapping = (
            ("transactionShares", "TRANS_SHARES_FN"),
            ("transactionPricePerShare", "TRANS_PRICEPERSHARE_FN"),
            ("transactionAcquiredDisposedCode", "TRANS_ACQUIRED_DISP_CD_FN"),
        )
        for tag, field in mapping:
            pairs.update((field, ref_id) for ref_id in footnote_ids(child(amounts, tag)))
    return pairs


def extract_primary_xml(raw: bytes, expected_accession: str, expected_issuer_cik: str) -> dict[str, Any]:
    text_value = raw.decode("utf-8", errors="replace")
    header_match = re.search(r"ACCESSION NUMBER:\s*([0-9-]+)", text_value, re.I)
    header_accession = header_match.group(1) if header_match else ""
    blocks = re.findall(r"<XML>\s*(.*?)\s*</XML>", text_value, flags=re.I | re.S)
    xml_block = next((block for block in blocks if "<ownershipDocument" in block), None)
    if xml_block is None:
        match = re.search(r"(<ownershipDocument\b.*?</ownershipDocument>)", text_value, flags=re.I | re.S)
        xml_block = match.group(1) if match else None
    if xml_block is None:
        raise ValueError("ownership_document_xml_not_found")

    root = ET.fromstring(xml_block.encode("utf-8"))
    document_type = value_text(child(root, "documentType"))
    issuer = child(root, "issuer")
    issuer_cik = value_text(child(issuer, "issuerCik"))
    if document_type != "4":
        raise ValueError(f"unexpected_primary_document_type:{document_type}")
    if issuer_cik and issuer_cik.lstrip("0") != expected_issuer_cik.lstrip("0"):
        raise ValueError("primary_issuer_cik_mismatch")
    if header_accession and header_accession != expected_accession:
        raise ValueError("primary_accession_header_mismatch")

    footnote_map: dict[str, str] = {}
    ambiguous_footnotes: set[str] = set()
    for item in root.iter():
        if local_name(item.tag) != "footnote":
            continue
        ref_id = norm(item.attrib.get("id"))
        if not ref_id:
            continue
        text_body = normalize_text("".join(item.itertext()))
        if ref_id in footnote_map or ref_id in ambiguous_footnotes:
            ambiguous_footnotes.add(ref_id)
            footnote_map.pop(ref_id, None)
        else:
            footnote_map[ref_id] = text_body

    p_a_rows = 0
    referenced_ids: set[str] = set()
    field_pairs: set[tuple[str, str]] = set()
    transaction_dates: set[str] = set()
    row_buckets: list[str] = []
    plan_context = False
    for tx in root.iter():
        if local_name(tx.tag) != "nonDerivativeTransaction":
            continue
        coding = child(tx, "transactionCoding")
        code = value_text(child(coding, "transactionCode"))
        amounts = child(tx, "transactionAmounts")
        acquired = value_text(child(amounts, "transactionAcquiredDisposedCode"))
        if code == "P" and acquired == "A":
            p_a_rows += 1
            date_node = child(tx, "transactionDate")
            date_value = normalize_sec_date(value_text(date_node))
            if date_value:
                transaction_dates.add(date_value)
            pairs = transaction_field_reference_pairs(tx)
            field_pairs.update(pairs)
            row_ids = {ref_id for _field, ref_id in pairs}
            referenced_ids.update(row_ids)
            row_texts = [
                footnote_map[ref_id]
                for ref_id in sorted(row_ids)
                if ref_id in footnote_map and footnote_map[ref_id]
            ]
            row_unresolved = any(
                ref_id in ambiguous_footnotes
                or ref_id not in footnote_map
                or not footnote_map.get(ref_id)
                for ref_id in row_ids
            )
            row_bucket, has_plan = classify_footnote_texts(
                row_texts, bool(row_ids), row_unresolved,
            )
            row_buckets.append(row_bucket)
            plan_context = plan_context or has_plan

    text_hashes = {
        ref_id: sha256_text(footnote_map[ref_id])
        for ref_id in sorted(referenced_ids)
        if ref_id in footnote_map and footnote_map[ref_id]
    }
    unresolved = sorted(
        ref_id for ref_id in referenced_ids
        if ref_id in ambiguous_footnotes or ref_id not in footnote_map or not footnote_map.get(ref_id)
    )
    bucket = aggregate_filing_bucket(row_buckets)
    row_bucket_counts = dict(sorted(Counter(row_buckets).items()))
    return {
        "header_accession": header_accession,
        "document_type": document_type,
        "issuer_cik": issuer_cik,
        "xml_sha256": hashlib.sha256(xml_block.encode("utf-8")).hexdigest(),
        "p_a_row_count": p_a_rows,
        "transaction_dates": sorted(transaction_dates),
        "transaction_footnote_ids": sorted(referenced_ids),
        "transaction_field_reference_pairs": [
            {"field": field, "footnote_id": ref_id}
            for field, ref_id in sorted(field_pairs)
        ],
        "footnote_text_sha256_by_id": dict(sorted(text_hashes.items())),
        "unresolved_footnote_ids": unresolved,
        "bucket": bucket,
        "row_bucket_counts": row_bucket_counts,
        "plan_context_mention": plan_context,
    }


def download_primary_submission(
    accession: str,
    issuer_cik: str,
    user_agent: str,
) -> tuple[bytes, str, str, str]:
    cik_path = str(int(issuer_cik))
    accession_compact = accession.replace("-", "")
    url = (
        f"https://www.sec.gov/Archives/edgar/data/{cik_path}/"
        f"{accession_compact}/{accession}.txt"
    )
    last_error = ""
    for attempt in range(4):
        started = now_utc()
        try:
            request = Request(url, headers={
                "User-Agent": user_agent,
                "Accept": "text/plain,application/octet-stream,*/*;q=0.8",
                "Accept-Encoding": "identity",
            })
            with urlopen(request, timeout=75) as response:
                status = getattr(response, "status", 200)
                if status != 200:
                    raise RuntimeError(f"sec_http_{status}")
                payload = response.read()
            return payload, url, started, now_utc()
        except HTTPError as exc:
            last_error = f"HTTPError:{exc.code}"
            if exc.code not in {429, 500, 502, 503, 504} or attempt == 3:
                break
        except (URLError, TimeoutError, RuntimeError) as exc:
            last_error = f"{type(exc).__name__}:{str(exc)[:120]}"
            if attempt == 3:
                break
        time.sleep(2.0 * (attempt + 1))
    raise RuntimeError(last_error or "primary_submission_download_failed")


def adjudicate_primary_document(
    filing: dict[str, Any],
    user_agent: str,
) -> dict[str, Any]:
    result: dict[str, Any] = {
        "quarter": filing["quarter"],
        "accession": filing["accession"],
        "issuer_cik": filing["issuer_cik"],
        "issuer_symbol_as_reported": filing["issuer_symbol"],
        "filing_date": filing["filing_date"],
        "bulk_bucket": filing["bucket"],
        "bulk_row_bucket_counts": filing["row_bucket_counts"],
        "bulk_p_a_row_count": filing["p_a_row_count"],
        "bulk_transaction_dates": filing["transaction_dates"],
        "bulk_transaction_footnote_ids": filing["transaction_footnote_ids"],
        "bulk_transaction_field_reference_pairs": filing["transaction_field_reference_pairs"],
        "bulk_footnote_text_sha256_by_id": filing["bulk_footnote_text_sha256_by_id"],
        "bulk_unresolved_footnote_ids": filing["unresolved_footnote_ids"],
        "bulk_reporting_owner_rows": filing["reporting_owner_rows"],
    }
    try:
        raw, url, started, received = download_primary_submission(
            filing["accession"], filing["issuer_cik"], user_agent,
        )
        primary = extract_primary_xml(raw, filing["accession"], filing["issuer_cik"])
        bulk_ids = set(filing["transaction_footnote_ids"])
        primary_ids = set(primary["transaction_footnote_ids"])
        bulk_hashes = filing["bulk_footnote_text_sha256_by_id"]
        primary_hashes = primary["footnote_text_sha256_by_id"]
        ids_match = bulk_ids == primary_ids
        bulk_pairs = {
            (x["field"], x["footnote_id"])
            for x in filing["transaction_field_reference_pairs"]
        }
        primary_pairs = {
            (x["field"], x["footnote_id"])
            for x in primary["transaction_field_reference_pairs"]
        }
        field_pairs_match = bulk_pairs == primary_pairs
        hashes_match = bulk_hashes == primary_hashes
        rows_match = filing["p_a_row_count"] == primary["p_a_row_count"]
        dates_match = filing["transaction_dates"] == primary["transaction_dates"]
        issuer_match = (
            not primary["issuer_cik"]
            or primary["issuer_cik"].lstrip("0") == filing["issuer_cik"].lstrip("0")
        )
        header_match = (
            not primary["header_accession"]
            or primary["header_accession"] == filing["accession"]
        )
        bucket_match = filing["bucket"] == primary["bucket"]
        row_bucket_counts_match = filing["row_bucket_counts"] == primary["row_bucket_counts"]
        if not issuer_match:
            status = "QUARANTINE_ISSUER_CIK_MISMATCH"
        elif not header_match:
            status = "QUARANTINE_ACCESSION_HEADER_MISMATCH"
        elif not rows_match:
            status = "QUARANTINE_P_A_ROW_COUNT_MISMATCH"
        elif not dates_match:
            status = "QUARANTINE_TRANSACTION_DATE_SET_MISMATCH"
        elif not field_pairs_match:
            status = "QUARANTINE_TRANSACTION_FIELD_REFERENCE_PAIR_MISMATCH"
        elif not ids_match:
            status = "QUARANTINE_TRANSACTION_FOOTNOTE_ID_SET_MISMATCH"
        elif not hashes_match:
            status = "QUARANTINE_FOOTNOTE_TEXT_HASH_MISMATCH"
        elif not row_bucket_counts_match:
            status = "QUARANTINE_ROW_BUCKET_COUNTS_MISMATCH"
        elif not bucket_match:
            status = "QUARANTINE_SEMANTIC_BUCKET_MISMATCH"
        else:
            status = "MATCH_BULK_AND_PRIMARY_XML"
        result.update({
            "primary_status": status,
            "primary_submission_url": url,
            "primary_submission_sha256": hashlib.sha256(raw).hexdigest(),
            "primary_xml_sha256": primary["xml_sha256"],
            "primary_retrieval_started_utc": started,
            "primary_retrieval_received_utc": received,
            "primary_p_a_row_count": primary["p_a_row_count"],
            "primary_transaction_dates": primary["transaction_dates"],
            "primary_transaction_footnote_ids": primary["transaction_footnote_ids"],
            "primary_transaction_field_reference_pairs": primary["transaction_field_reference_pairs"],
            "primary_footnote_text_sha256_by_id": primary_hashes,
            "primary_unresolved_footnote_ids": primary["unresolved_footnote_ids"],
            "primary_bucket": primary["bucket"],
            "primary_row_bucket_counts": primary["row_bucket_counts"],
            "primary_plan_context_mention": primary["plan_context_mention"],
            "issuer_cik_match": issuer_match,
            "accession_header_match_or_absent": header_match,
            "p_a_row_count_match": rows_match,
            "transaction_date_set_match": dates_match,
            "transaction_field_reference_pair_set_match": field_pairs_match,
            "transaction_footnote_id_set_match": ids_match,
            "footnote_text_hashes_match": hashes_match,
            "row_bucket_counts_match": row_bucket_counts_match,
            "semantic_bucket_match": bucket_match,
        })
    except Exception as exc:
        result.update({
            "primary_status": "PRIMARY_FETCH_OR_PARSE_FAILED",
            "primary_error": f"{type(exc).__name__}:{str(exc)[:180]}",
        })
    return result


def run_live() -> dict[str, Any]:
    from research.phase614_sec_13f_first_seen_capture import configure_sec_user_agent

    frozen = verify_frozen_inputs()
    user_agent = configure_sec_user_agent()
    universe = p713.load_universe(str(UNIVERSE_PATH))
    catalog, expected_by_quarter, catalog_sha256 = p717.load_phase714_hash_catalog(str(CATALOG_PATH))
    if catalog_sha256 != frozen["phase714_catalog_sha256"]:
        raise ValueError("phase714_catalog_sha256_changed")

    html, listing_meta = p714.fetch_listing(user_agent)
    links = p714.parse_archive_links(html, require_full=True)
    if len(links) != 83:
        raise ValueError(f"live_SEC_listing_quarter_count_changed:{len(links)}")
    p717.configure_phase713_archive_urls(links)
    urls = dict(links)

    all_filings: list[dict[str, Any]] = []
    archive_results: list[dict[str, Any]] = []
    for index, quarter in enumerate(SAMPLE_QUARTERS):
        if index:
            time.sleep(1.1)
        url = urls.get(quarter)
        if not url:
            raise ValueError(f"sample_quarter_missing_from_live_listing:{quarter}")
        print(f"PHASE733_ARCHIVE_START {quarter}", flush=True)
        payload, download_meta = p713.download_archive(quarter, url, user_agent)
        archive_sha = hashlib.sha256(payload).hexdigest()
        expected_sha = expected_by_quarter[quarter]
        if archive_sha != expected_sha:
            raise ValueError(f"phase714_archive_hash_mismatch:{quarter}")
        core = p713.audit_archive_bytes(quarter, payload, universe, download_meta)
        core_status = core.get("integrity", {}).get("status", "")
        if core_status not in PASS_CORE:
            raise ValueError(f"core_archive_integrity_failed:{quarter}:{core_status}")
        filings, diagnostics = extract_quarter_filings(quarter, payload)
        all_filings.extend(filings)
        archive_results.append({
            "quarter": quarter,
            "url": url,
            "archive_bytes": len(payload),
            "archive_sha256": archive_sha,
            "phase714_archive_sha256": expected_sha,
            "archive_hash_match": True,
            "core_integrity_status": core_status,
            "core_integrity_issue_count": len(core.get("integrity", {}).get("issues", [])),
            "core_integrity_warning_count": len(core.get("integrity", {}).get("warnings", [])),
            "candidate_diagnostics": diagnostics,
        })
        print(
            f"PHASE733_ARCHIVE_PASS {quarter} bytes={len(payload)} "
            f"filings={len(filings)} sha256={archive_sha}",
            flush=True,
        )
        del payload

    selected, sample_plan = select_stratified_sample(all_filings)
    if not selected:
        raise ValueError("empty_primary_source_sample")
    primary_results: list[dict[str, Any]] = []
    for index, filing in enumerate(selected):
        if index:
            time.sleep(1.1)
        print(
            f"PHASE733_PRIMARY_START {filing['quarter']} {filing['accession']} "
            f"bucket={filing['bucket']}",
            flush=True,
        )
        item = adjudicate_primary_document(filing, user_agent)
        primary_results.append(item)
        print(
            f"PHASE733_PRIMARY_RESULT {filing['accession']} "
            f"{item.get('primary_status')}",
            flush=True,
        )

    status_counts = Counter(x.get("primary_status", "MISSING") for x in primary_results)
    bulk_bucket_counts = Counter(x["bucket"] for x in all_filings)
    primary_bucket_counts = Counter(
        x.get("primary_bucket", "PRIMARY_UNAVAILABLE") for x in primary_results
    )
    matched = status_counts.get("MATCH_BULK_AND_PRIMARY_XML", 0)
    failed = status_counts.get("PRIMARY_FETCH_OR_PARSE_FAILED", 0)
    quarantined = sum(v for k, v in status_counts.items() if k.startswith("QUARANTINE"))
    failure_rate = failed / len(primary_results) if primary_results else 1.0
    status = (
        "PASS_STRATIFIED_PRIMARY_SOURCE_ADJUDICATION"
        if matched == len(primary_results)
        else "INCOMPLETE_PRIMARY_SOURCE_SAMPLE"
        if failure_rate > 0.20
        else "COMPLETE_WITH_PRIMARY_SOURCE_QUARANTINE"
    )
    explicit = [
        x for x in primary_results
        if x.get("primary_status") == "MATCH_BULK_AND_PRIMARY_XML"
        and x.get("primary_bucket") == "BUY_OPEN_MARKET_EXPLICIT"
    ]
    issuer_date_events = {
        (x["issuer_cik"], trade_date)
        for x in explicit
        for trade_date in x["bulk_transaction_dates"]
    }

    return {
        "phase": 733,
        "title": "SEC Form 4 historical stratified primary-source footnote adjudication",
        "generated_utc": now_utc(),
        "status": status,
        "source": {
            "name": "SEC Insider Transactions Data Sets and original EDGAR Form 4 submissions",
            "listing_url": p714.SOURCE_PAGE,
            "listing_snapshot": listing_meta,
            "selected_quarter_count": len(archive_results),
            "selected_quarters": [x["quarter"] for x in archive_results],
            "archive_bytes": sum(x["archive_bytes"] for x in archive_results),
            "all_selected_archive_hashes_match_phase714": all(x["archive_hash_match"] for x in archive_results),
            "raw_archives_persisted": False,
            "raw_filing_xml_persisted": False,
            "raw_footnote_text_persisted": False,
            "reporting_owner_names_persisted": False,
        },
        "frozen_inputs": frozen,
        "coverage": {
            "original_form4_p_a_accessions_across_12_sample_quarters": len(all_filings),
            "original_form4_p_a_rows_across_12_sample_quarters": sum(x["p_a_row_count"] for x in all_filings),
            "candidate_filing_buckets": dict(sorted(bulk_bucket_counts.items())),
            "sample_plan": sample_plan,
            "primary_documents_requested": len(selected),
            "primary_documents_retrieved_and_parsed": len(primary_results) - failed,
            "primary_document_fetch_or_parse_failures": failed,
            "primary_documents_with_bulk_primary_exact_match": matched,
            "primary_documents_quarantined_for_discrepancy": quarantined,
            "primary_status_counts": dict(sorted(status_counts.items())),
            "primary_bucket_counts": dict(sorted(primary_bucket_counts.items())),
            "explicit_open_market_phrase_filings_exactly_reconciled": len(explicit),
            "explicit_open_market_phrase_issuer_date_events": len(issuer_date_events),
        },
        "archives": archive_results,
        "primary_results": primary_results,
        "controls": {
            "transaction_code_p_treated_as_open_market_proof": False,
            "footnote_keyword_treated_as_truth_or_intent": False,
            "primary_xml_used_to_infer_discretionary_intent": False,
            "reporting_owner_to_transaction_attribution_invented": False,
            "historical_public_availability_certified": False,
            "acceptance_or_filing_date_used_as_exact_first_public_receipt": False,
            "security_class_identity_verified": False,
            "historical_f80_membership_verified": False,
            "historical_f80_static_335_file_used_as_membership": False,
            "prices_or_forward_returns_accessed": False,
            "event_study_or_alpha_tested": False,
            "chronological_oos_tested": False,
            "bootstrap_loo_tested": False,
            "holdout_used": False,
            "signal_promoted": False,
            "production_changed": False,
            "f80_baseline_frozen": True,
            "data_spend_usd": 0,
        },
        "next_gate": (
            "Use the primary-source adjudication results to refine only the semantic data-quality rules. "
            "Do not run returns until effective-dated security identity, conservative historical availability, "
            "historical universe membership and a sufficiently broad independent issuer cohort are established."
        ),
    }


def validate_result(result: dict[str, Any]) -> None:
    if result.get("phase") != 733:
        raise ValueError("wrong_phase")
    if len(result.get("archives", [])) != len(SAMPLE_QUARTERS):
        raise ValueError("incomplete_12_quarter_archive_sample")
    if not result.get("source", {}).get("all_selected_archive_hashes_match_phase714"):
        raise ValueError("selected_archive_source_hash_drift")
    requested = result.get("coverage", {}).get("primary_documents_requested", 0)
    retrieved = result.get("coverage", {}).get("primary_documents_retrieved_and_parsed", 0)
    if requested <= 0:
        raise ValueError("empty_primary_document_sample")
    if retrieved < (requested * 0.80):
        raise ValueError("primary_source_sample_retrieval_below_80_percent")
    controls = result.get("controls", {})
    forbidden = [
        "transaction_code_p_treated_as_open_market_proof",
        "footnote_keyword_treated_as_truth_or_intent",
        "primary_xml_used_to_infer_discretionary_intent",
        "reporting_owner_to_transaction_attribution_invented",
        "historical_public_availability_certified",
        "acceptance_or_filing_date_used_as_exact_first_public_receipt",
        "security_class_identity_verified",
        "historical_f80_membership_verified",
        "historical_f80_static_335_file_used_as_membership",
        "prices_or_forward_returns_accessed",
        "event_study_or_alpha_tested",
        "chronological_oos_tested",
        "bootstrap_loo_tested",
        "holdout_used",
        "signal_promoted",
        "production_changed",
    ]
    if any(controls.get(key) for key in forbidden):
        raise ValueError("research_guardrail_violation")
    if controls.get("f80_baseline_frozen") is not True or controls.get("data_spend_usd") != 0:
        raise ValueError("baseline_or_budget_guardrail_violation")
    rendered = json.dumps(result, sort_keys=True)
    for forbidden_text in ("footnote_text\":", "owner_name\":", "raw_xml\":"):
        if forbidden_text in rendered:
            raise ValueError("raw_text_or_owner_name_persisted")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not args.live:
        raise SystemExit("SEC archive and primary-document requests require explicit --live")
    result = run_live()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "phase": result["phase"],
        "status": result["status"],
        "coverage": result["coverage"],
        "controls": result["controls"],
    }, sort_keys=True))
    validate_result(result)
    if result["status"] == "INCOMPLETE_PRIMARY_SOURCE_SAMPLE":
        raise SystemExit(3)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
