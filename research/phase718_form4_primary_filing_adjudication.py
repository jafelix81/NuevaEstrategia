#!/usr/bin/env python3
"""Phase 718: deterministic stratified primary-source adjudication of Form 4 P/A filings.

This bounded audit samples accession-level cohorts from 12 historical SEC bulk
quarters, retrieves the original complete-submission text, and compares the
primary ownership XML with the bulk rows and field-specific footnote references.
It stores hashes and diagnostics only; no raw filing/footnote/remarks text or
reporting-owner names are persisted. It is not a transaction classifier or
return-signal test.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import io
import json
import re
import time
import zlib
import zipfile
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET
from typing import Any

from research import phase713_sec_form4_bulk_six_quarter_audit as p713
from research import phase714_sec_form4_full_quarter_census as p714
from research import phase715_sec_form4_edgar_acceptance_header_pit_audit as p715
from research import phase717_form4_purchase_footnote_semantics_census as p717

PHASE = 718
SAMPLE_QUARTERS = (
    "2006Q1", "2008Q1", "2010Q1", "2012Q1",
    "2014Q1", "2016Q1", "2018Q1", "2020Q1",
    "2022Q1", "2024Q1", "2025Q3", "2026Q3",
)
MAX_PER_QUARTER_STRATUM = 2
STRATA = (
    "OPEN_MARKET_ONLY",
    "PRIVATE_ONLY",
    "BOTH_OPEN_MARKET_AND_PRIVATE",
    "OTHER_CONTEXT_MENTION",
    "REFERENCED_NO_TARGET_KEYWORD",
    "NO_FOOTNOTE_REFERENCE",
    "MULTI_OWNER",
    "AFF10B5ONE_TRUE",
)
MAX_AFTER_FILING_ANOMALIES_PER_QUARTER = 2
FIELD_NAMES = (
    "transaction_date", "transaction_code", "acquired_disposed",
    "shares", "price", "security_title", "direct_indirect",
)
TX_FIELDS = {
    "TRANS_DATE_FN", "DEEMED_EXECUTION_DATE_FN",
    "EQUITY_SWAP_TRANS_CD_FN", "TRANS_TIMELINESS_FN",
    "TRANS_SHARES_FN", "TRANS_PRICEPERSHARE_FN",
    "TRANS_ACQUIRED_DISP_CD_FN",
}
# Mappings are grounded in the SEC NONDERIV_TRANS table definition.
# XML-only means the source XML has a footnote-bearing field with no corresponding
# *_FN column in the published NONDERIV_TRANS table.
XML_TO_BULK_FIELD = {
    "securitytitle": "SECURITY_TITLE_FN",
    "transactiondate": "TRANS_DATE_FN",
    "deemedexecutiondate": "DEEMED_EXECUTION_DATE_FN",
    # SEC Ownership XML Technical Specification maps the transactionCoding
    # container and its children to Table I's Transaction Code column.
    "transactioncoding": "EQUITY_SWAP_TRANS_CD_FN",
    "transactioncoding.transactionformtype": "EQUITY_SWAP_TRANS_CD_FN",
    "transactioncoding.transactioncode": "EQUITY_SWAP_TRANS_CD_FN",
    "transactioncoding.equityswapinvolved": "EQUITY_SWAP_TRANS_CD_FN",
    "transactiontimeliness": "TRANS_TIMELINESS_FN",
    "transactionamounts.transactionshares": "TRANS_SHARES_FN",
    "transactionamounts.transactionpricepershare": "TRANS_PRICEPERSHARE_FN",
    "transactionamounts.transactionacquireddisposedcode": "TRANS_ACQUIRED_DISP_CD_FN",
    "posttransactionamounts.sharesownedfollowingtransaction": "SHRS_OWND_FOLWNG_TRANS_FN",
    "posttransactionamounts.valueownedfollowingtransaction": "VALU_OWND_FOLWNG_TRANS_FN",
    "ownershipnature.directorindirectownership": "DIRECT_INDIRECT_OWNERSHIP_FN",
    "ownershipnature.natureofownership": "NATURE_OF_OWNERSHIP_FN",
}
RETRYABLE_HTTP = {429, 500, 502, 503, 504}


def now_utc() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def norm(value: Any) -> str:
    return str(value or "").strip()


def local_name(tag: str) -> str:
    return str(tag).rsplit("}", 1)[-1].lower()


def clean_text(value: Any) -> str:
    return " ".join(str(value or "").split())


def normalize_cik(value: Any) -> str:
    digits = re.sub(r"\D", "", norm(value))
    return digits.zfill(10) if digits else ""


def normalize_decimal(value: Any) -> str:
    token = norm(value).replace(",", "").replace("$", "")
    if not token:
        return ""
    negative = token.startswith("(") and token.endswith(")")
    if negative:
        token = token[1:-1]
    token = re.sub(r"[^0-9.+-]", "", token)
    if not token:
        return ""
    from decimal import Decimal, InvalidOperation
    try:
        number = Decimal(token)
    except (InvalidOperation, ValueError):
        return ""
    if not number.is_finite():
        return ""
    if negative:
        number = -abs(number)
    return format(number.normalize(), "f")


def normalize_date(value: Any) -> str:
    parsed = p717.parse_sec_date(value)
    return parsed.isoformat() if parsed else ""


def normalize_token(value: Any) -> str:
    return clean_text(value).upper()


def normalized_row_fields(row: dict[str, Any], source: str) -> dict[str, str]:
    if source == "bulk":
        values = {
            "transaction_date": row.get("TRANS_DATE"),
            "transaction_code": row.get("TRANS_CODE"),
            "acquired_disposed": row.get("TRANS_ACQUIRED_DISP_CD"),
            "shares": row.get("TRANS_SHARES"),
            "price": row.get("TRANS_PRICEPERSHARE"),
            "security_title": row.get("SECURITY_TITLE"),
            "direct_indirect": row.get("DIRECT_INDIRECT_OWNERSHIP"),
        }
    else:
        values = {
            "transaction_date": row.get("transaction_date"),
            "transaction_code": row.get("transaction_code"),
            "acquired_disposed": row.get("acquired_disposed"),
            "shares": row.get("shares"),
            "price": row.get("price"),
            "security_title": row.get("security_title"),
            "direct_indirect": row.get("direct_indirect"),
        }
    return {
        "transaction_date": normalize_date(values["transaction_date"]),
        "transaction_code": normalize_token(values["transaction_code"]),
        "acquired_disposed": normalize_token(values["acquired_disposed"]),
        "shares": normalize_decimal(values["shares"]),
        "price": normalize_decimal(values["price"]),
        "security_title": normalize_token(values["security_title"]),
        "direct_indirect": normalize_token(values["direct_indirect"]),
    }


def row_fingerprint(row: dict[str, Any], source: str) -> tuple[str, ...]:
    fields = normalized_row_fields(row, source)
    return tuple(fields[name] for name in FIELD_NAMES)


def bucket_from_flags(has_refs: bool, flags: dict[str, bool]) -> str:
    opened = bool(flags.get("open_market_mention"))
    private = bool(flags.get("private_purchase_or_placement_mention"))
    if opened and private:
        return "BOTH_OPEN_MARKET_AND_PRIVATE"
    if opened:
        return "OPEN_MARKET_ONLY"
    if private:
        return "PRIVATE_ONLY"
    if any(flags.values()):
        return "OTHER_CONTEXT_MENTION"
    return "REFERENCED_NO_TARGET_KEYWORD" if has_refs else "NO_FOOTNOTE_REFERENCE"


def read_table(archive: zipfile.ZipFile, table: str) -> tuple[list[dict[str, str]], set[str]]:
    member = p713._table_member(archive.namelist(), table)
    if not member:
        raise ValueError(f"missing_table:{table}")
    import csv
    import io as io_module
    with archive.open(member, "r") as raw:
        with io_module.TextIOWrapper(raw, encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle, delimiter="\t")
            columns = {norm(x).upper() for x in (reader.fieldnames or [])}
            rows = [
                {norm(k).upper(): str(v or "") for k, v in row.items() if k is not None}
                for row in reader
            ]
    return rows, columns


def build_accession_candidates(quarter: str, payload: bytes) -> dict[str, dict[str, Any]]:
    with zipfile.ZipFile(io.BytesIO(payload)) as archive:
        bad = archive.testzip()
        if bad:
            raise ValueError(f"corrupt_zip_member:{quarter}:{bad}")
        submissions, submission_columns = read_table(archive, "SUBMISSION")
        owners, _ = read_table(archive, "REPORTINGOWNER")
        transactions, _ = read_table(archive, "NONDERIV_TRANS")
        footnotes, _ = read_table(archive, "FOOTNOTES")

    submission_map: dict[str, dict[str, str]] = {}
    for row in submissions:
        accession = norm(row.get("ACCESSION_NUMBER"))
        if accession and norm(row.get("DOCUMENT_TYPE")).upper() == "4":
            if accession in submission_map:
                raise ValueError(f"duplicate_submission_accession:{quarter}:{accession}")
            submission_map[accession] = row

    owner_counts = Counter(norm(row.get("ACCESSION_NUMBER")) for row in owners)
    bulk_rows: dict[str, list[dict[str, Any]]] = defaultdict(list)
    refs_needed: set[tuple[str, str]] = set()
    for row in transactions:
        accession = norm(row.get("ACCESSION_NUMBER"))
        sub = submission_map.get(accession)
        if not sub:
            continue
        if (
            norm(row.get("TRANS_FORM_TYPE")).upper() == "4"
            and norm(row.get("TRANS_CODE")).upper() == "P"
            and norm(row.get("TRANS_ACQUIRED_DISP_CD")).upper() == "A"
        ):
            refs = p717.extract_row_footnote_refs(row)
            for field, footnote_id in refs:
                refs_needed.add((accession, footnote_id))
            bulk_rows[accession].append({"row": row, "refs": refs})

    footnote_texts: dict[tuple[str, str], str] = {}
    ambiguous: set[tuple[str, str]] = set()
    for row in footnotes:
        key = (norm(row.get("ACCESSION_NUMBER")), norm(row.get("FOOTNOTE_ID")))
        if key not in refs_needed:
            continue
        if key in footnote_texts or key in ambiguous:
            ambiguous.add(key)
            footnote_texts.pop(key, None)
        else:
            footnote_texts[key] = clean_text(row.get("FOOTNOTE_TXT"))

    candidates: dict[str, dict[str, Any]] = {}
    for accession, wrapped_rows in bulk_rows.items():
        sub = submission_map[accession]
        all_flags: dict[str, bool] = {}
        any_refs = False
        after_filing = 0
        row_summaries = []
        bulk_ref_counter: Counter[tuple[tuple[str, ...], str, str]] = Counter()
        bulk_ref_field_id_counter: Counter[tuple[str, str]] = Counter()
        unresolved_refs = 0
        for wrapped in wrapped_rows:
            row = wrapped["row"]
            refs = wrapped["refs"]
            texts = []
            for field, footnote_id in refs:
                any_refs = True
                key = (accession, footnote_id)
                text_value = footnote_texts.get(key)
                if key in ambiguous or text_value is None or not text_value:
                    unresolved_refs += 1
                    continue
                texts.append(text_value)
            flags = p717.classify_footnote_texts(texts)
            for key, value in flags.items():
                all_flags[key] = all_flags.get(key, False) or value
            if p717.date_relation(row.get("TRANS_DATE"), sub.get("FILING_DATE")) == "AFTER_FILING_DATE":
                after_filing += 1
            fingerprint = row_fingerprint(row, "bulk")
            for field, footnote_id in refs:
                bulk_ref_counter[(fingerprint, field, footnote_id)] += 1
                bulk_ref_field_id_counter[(field, footnote_id)] += 1
            row_summaries.append({
                "fingerprint": fingerprint,
                "normalized_fields": normalized_row_fields(row, "bulk"),
                "transaction_date": normalize_date(row.get("TRANS_DATE")),
                "refs": refs,
            })
        bucket = bucket_from_flags(any_refs, all_flags)
        filing_date = normalize_date(sub.get("FILING_DATE"))
        candidates[accession] = {
            "accession": accession,
            "quarter": quarter,
            "issuer_cik": normalize_cik(sub.get("ISSUERCIK")),
            "issuer_symbol": normalize_token(sub.get("ISSUERTRADINGSYMBOL")),
            "filing_date": filing_date,
            "document_type": norm(sub.get("DOCUMENT_TYPE")).upper(),
            "owner_count": int(owner_counts.get(accession, 0)),
            "aff10b5one": p717.normalize_aff10b5one(
                sub.get("AFF10B5ONE"), "AFF10B5ONE" in submission_columns
            ),
            "bulk_bucket": bucket,
            "bulk_flags": all_flags,
            "bulk_pa_rows": len(wrapped_rows),
            "bulk_after_filing_rows": after_filing,
            "bulk_unresolved_or_ambiguous_footnote_refs": unresolved_refs,
            "bulk_rows": row_summaries,
            "bulk_ref_counter": bulk_ref_counter,
            "bulk_ref_field_id_counter": bulk_ref_field_id_counter,
        }
    return candidates


def deterministic_key(quarter: str, stratum: str, accession: str) -> str:
    raw = f"phase718|{quarter}|{stratum}|{accession}".encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def select_sample(candidates_by_quarter: dict[str, dict[str, dict[str, Any]]]) -> list[dict[str, Any]]:
    selected: dict[str, dict[str, Any]] = {}
    for quarter in SAMPLE_QUARTERS:
        candidates = list(candidates_by_quarter.get(quarter, {}).values())
        for stratum in STRATA:
            if stratum == "MULTI_OWNER":
                eligible = [x for x in candidates if x["owner_count"] > 1]
            elif stratum == "AFF10B5ONE_TRUE":
                eligible = [x for x in candidates if x["aff10b5one"] == "TRUE"]
            else:
                eligible = [x for x in candidates if x["bulk_bucket"] == stratum]
            eligible.sort(key=lambda x: deterministic_key(quarter, stratum, x["accession"]))
            for item in eligible[:MAX_PER_QUARTER_STRATUM]:
                current = selected.setdefault(item["accession"], {**item, "sample_reasons": []})
                current["sample_reasons"].append(stratum)
        anomalies = [x for x in candidates if x["bulk_after_filing_rows"] > 0]
        anomalies.sort(key=lambda x: deterministic_key(quarter, "AFTER_FILING_DATE", x["accession"]))
        for item in anomalies[:MAX_AFTER_FILING_ANOMALIES_PER_QUARTER]:
            current = selected.setdefault(item["accession"], {**item, "sample_reasons": []})
            current["sample_reasons"].append("AFTER_FILING_DATE")
    return sorted(selected.values(), key=lambda x: (x["quarter"], x["accession"]))


def accession_submission_url(accession: str, issuer_cik: str | None = None) -> str:
    digits = re.sub(r"\D", "", accession)
    if len(digits) != 18:
        raise ValueError("invalid_accession")
    cik_digits = re.sub(r"\D", "", norm(issuer_cik)) if issuer_cik else digits[:10]
    if not cik_digits:
        raise ValueError("invalid_issuer_cik")
    cik = str(int(cik_digits))
    canonical_accession = f"{digits[:10]}-{digits[10:12]}-{digits[12:]}"
    return f"https://www.sec.gov/Archives/edgar/data/{cik}/{digits}/{canonical_accession}.txt"


def decode_http_body(raw: bytes, content_encoding: str | None) -> bytes:
    """Decode HTTP content encodings explicitly; urllib does not decompress bodies."""
    encodings = [x.strip().lower() for x in (content_encoding or "").split(",") if x.strip()]
    decoded = raw
    for encoding in reversed(encodings):
        if encoding in {"gzip", "x-gzip"}:
            decoded = gzip.decompress(decoded)
        elif encoding == "deflate":
            try:
                decoded = zlib.decompress(decoded)
            except zlib.error:
                decoded = zlib.decompress(decoded, -zlib.MAX_WBITS)
        elif encoding != "identity":
            raise ValueError(f"unsupported_http_content_encoding:{encoding}")
    return decoded


def fetch_complete_submission(accession: str, user_agent: str, issuer_cik: str) -> tuple[bytes, dict[str, Any]]:
    url = accession_submission_url(accession, issuer_cik)
    last_error = None
    for attempt in range(4):
        request = Request(url, headers={
            "User-Agent": user_agent,
            "Accept": "text/plain,*/*;q=0.8",
            "Accept-Encoding": "gzip, deflate",
        })
        started = now_utc()
        try:
            with urlopen(request, timeout=45) as response:
                status = getattr(response, "status", 200)
                wire = response.read()
                headers = response.headers
            if status != 200:
                raise RuntimeError(f"sec_submission_http_{status}")
            encoding = headers.get("Content-Encoding")
            decoded = decode_http_body(wire, encoding)
            return decoded, {
                "url": url, "http_status": status, "request_started_utc": started,
                "response_received_utc": now_utc(), "bytes": len(decoded),
                "wire_bytes": len(wire), "content_encoding": encoding,
                "content_type": headers.get("Content-Type"),
                "sha256": hashlib.sha256(wire).hexdigest(),
                "decoded_sha256": hashlib.sha256(decoded).hexdigest(),
                "date_header": headers.get("Date"),
                "last_modified_header": headers.get("Last-Modified"),
                "etag_header": headers.get("ETag"),
            }
        except HTTPError as exc:
            last_error = f"HTTPError:{exc.code}"
            if exc.code not in RETRYABLE_HTTP:
                break
        except (URLError, TimeoutError, OSError, zlib.error, gzip.BadGzipFile) as exc:
            last_error = f"{type(exc).__name__}:{str(exc)[:120]}"
        if attempt < 3:
            time.sleep(float(2 ** attempt))
    raise RuntimeError(last_error or "submission_fetch_failed")


def direct_child(node: ET.Element | None, name: str) -> ET.Element | None:
    if node is None:
        return None
    wanted = name.lower()
    return next((child for child in list(node) if local_name(child.tag) == wanted), None)


def direct_children(node: ET.Element | None, name: str) -> list[ET.Element]:
    if node is None:
        return []
    wanted = name.lower()
    return [child for child in list(node) if local_name(child.tag) == wanted]


def child_text(node: ET.Element | None, name: str) -> str:
    child = direct_child(node, name)
    if child is None:
        return ""
    value = direct_child(child, "value")
    target = value if value is not None else child
    return clean_text("".join(target.itertext()))


def nested_text(node: ET.Element | None, parent: str, name: str) -> str:
    return child_text(direct_child(node, parent), name)


def extract_xml_refs(row: ET.Element) -> list[dict[str, str]]:
    refs: list[dict[str, str]] = []

    def walk(node: ET.Element, path: list[str]) -> None:
        for child in list(node):
            tag = local_name(child.tag)
            if tag == "footnoteid":
                footnote_id = norm(child.attrib.get("id")) or clean_text("".join(child.itertext()))
                if footnote_id:
                    field_path = ".".join(path)
                    refs.append({
                        "footnote_id": footnote_id,
                        "xml_field_path": field_path,
                        "bulk_field": XML_TO_BULK_FIELD.get(field_path, "UNMAPPED_XML_FIELD"),
                    })
            else:
                walk(child, path + [tag])
    walk(row, [])
    return refs


def footnote_map(root: ET.Element) -> tuple[dict[str, str], set[str]]:
    values: dict[str, str] = {}
    ambiguous: set[str] = set()
    for node in root.iter():
        if local_name(node.tag) != "footnote":
            continue
        footnote_id = norm(node.attrib.get("id"))
        if not footnote_id:
            continue
        text_value = clean_text("".join(node.itertext()))
        if footnote_id in values or footnote_id in ambiguous:
            ambiguous.add(footnote_id)
            values.pop(footnote_id, None)
        else:
            values[footnote_id] = text_value
    return values, ambiguous


def parse_ownership_xml(raw: bytes) -> dict[str, Any]:
    root = ET.fromstring(raw)
    if local_name(root.tag) != "ownershipdocument":
        raise ValueError("unexpected_ownership_xml_root")
    issuer = direct_child(root, "issuer")
    issuer_cik = normalize_cik(child_text(issuer, "issuerCik"))
    issuer_symbol = normalize_token(child_text(issuer, "issuerTradingSymbol"))
    owners = direct_children(root, "reportingOwner")
    notes, ambiguous_notes = footnote_map(root)
    table = direct_child(root, "nonDerivativeTable")
    rows = []
    all_flags: dict[str, bool] = {}
    tx_flags: dict[str, bool] = {}
    context_flags: dict[str, bool] = {}
    all_hashes: set[str] = set()
    ref_counter: Counter[tuple[tuple[str, ...], str, str]] = Counter()
    ref_field_id_counter: Counter[tuple[str, str]] = Counter()
    xml_only_field_counter: Counter[str] = Counter()
    unmapped_field_counter: Counter[str] = Counter()
    after_filing_unchecked = 0
    for row in direct_children(table, "nonDerivativeTransaction"):
        code = nested_text(row, "transactionCoding", "transactionCode").upper()
        acquired = nested_text(row, "transactionAmounts", "transactionAcquiredDisposedCode").upper()
        if code != "P" or acquired != "A":
            continue
        transaction_date = child_text(row, "transactionDate")
        shares = nested_text(row, "transactionAmounts", "transactionShares")
        price = nested_text(row, "transactionAmounts", "transactionPricePerShare")
        security_title = child_text(row, "securityTitle")
        direct_indirect = nested_text(row, "ownershipNature", "directOrIndirectOwnership")
        refs = extract_xml_refs(row)
        all_texts, tx_texts, context_texts = [], [], []
        for ref in refs:
            footnote_id = ref["footnote_id"]
            if footnote_id in ambiguous_notes or footnote_id not in notes or not notes[footnote_id]:
                continue
            note_text = notes[footnote_id]
            all_texts.append(note_text)
            all_hashes.add(hashlib.sha256(note_text.encode("utf-8")).hexdigest())
            if ref["bulk_field"] in TX_FIELDS:
                tx_texts.append(note_text)
            else:
                context_texts.append(note_text)
        flags_all = p717.classify_footnote_texts(all_texts)
        flags_tx = p717.classify_footnote_texts(tx_texts)
        flags_context = p717.classify_footnote_texts(context_texts)
        for key, value in flags_all.items():
            all_flags[key] = all_flags.get(key, False) or value
        for key, value in flags_tx.items():
            tx_flags[key] = tx_flags.get(key, False) or value
        for key, value in flags_context.items():
            context_flags[key] = context_flags.get(key, False) or value
        fingerprint = row_fingerprint({
            "transaction_date": transaction_date,
            "transaction_code": code,
            "acquired_disposed": acquired,
            "shares": shares,
            "price": price,
            "security_title": security_title,
            "direct_indirect": direct_indirect,
        }, "xml")
        for ref in refs:
            field = ref["bulk_field"]
            if field.startswith("XML_ONLY_FIELD:"):
                xml_only_field_counter[field] += 1
            elif field == "UNMAPPED_XML_FIELD":
                unmapped_field_counter[ref["xml_field_path"]] += 1
            else:
                ref_counter[(fingerprint, field, ref["footnote_id"])] += 1
                ref_field_id_counter[(field, ref["footnote_id"])] += 1
        rows.append({
            "fingerprint": fingerprint,
            "normalized_fields": normalized_row_fields({
                "transaction_date": transaction_date,
                "transaction_code": code,
                "acquired_disposed": acquired,
                "shares": shares,
                "price": price,
                "security_title": security_title,
                "direct_indirect": direct_indirect,
            }, "xml"),
            "transaction_date": normalize_date(transaction_date),
            "refs": refs,
            "footnote_bucket": bucket_from_flags(bool(refs), flags_all),
            "transaction_field_flags": flags_tx,
            "context_field_flags": flags_context,
            "footnote_text_hashes": sorted({
                hashlib.sha256(notes[r["footnote_id"]].encode("utf-8")).hexdigest()
                for r in refs
                if r["footnote_id"] in notes and r["footnote_id"] not in ambiguous_notes and notes[r["footnote_id"]]
            }),
        })

    remarks = [
        clean_text("".join(node.itertext()))
        for node in root.iter() if local_name(node.tag) == "remarks"
    ]
    remarks_flags = p717.classify_footnote_texts(remarks)
    aff_nodes = [node for node in root.iter() if local_name(node.tag) == "aff10b5one"]
    aff_value = clean_text("".join(aff_nodes[0].itertext())) if aff_nodes else None
    return {
        "issuer_cik": issuer_cik,
        "issuer_symbol": issuer_symbol,
        "owner_count": len(owners),
        "aff10b5one": p717.normalize_aff10b5one(aff_value, bool(aff_nodes)),
        "p_a_rows": rows,
        "p_a_row_count": len(rows),
        "all_flags": all_flags,
        "transaction_field_flags": tx_flags,
        "context_field_flags": context_flags,
        "remarks_flags": remarks_flags,
        "unique_footnote_text_hashes": sorted(all_hashes),
        "bulk_field_reference_counter": ref_counter,
        "bulk_field_reference_field_id_counter": ref_field_id_counter,
        "xml_only_field_reference_counter": xml_only_field_counter,
        "unmapped_xml_field_reference_counter": unmapped_field_counter,
        "remarks_text_persisted": False,
        "footnote_text_persisted": False,
    }


def numeric_precision_diagnostics(
    bulk_rows: list[dict[str, Any]],
    xml_rows: list[dict[str, Any]],
) -> dict[str, Any]:
    """Compare numeric value distributions inside matching non-numeric row-key groups.

    Values are used only in memory. Output is counts and absolute-difference summaries;
    sorted-value pairing is explicitly a distribution diagnostic, not transaction-level
    identity when multiple rows share the same non-numeric key.
    """
    from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

    key_fields = (
        "transaction_date", "transaction_code", "acquired_disposed",
        "security_title", "direct_indirect",
    )
    numeric_fields = {
        "price": (0, 2, 3, 4, 6),
        "shares": (0, 2, 4, 6),
    }

    def grouped(rows: list[dict[str, Any]]) -> dict[tuple[str, ...], list[dict[str, str]]]:
        result: dict[tuple[str, ...], list[dict[str, str]]] = defaultdict(list)
        for row in rows:
            fields = row.get("normalized_fields", {})
            key = tuple(fields.get(name, "") for name in key_fields)
            result[key].append(fields)
        return result

    bulk_groups = grouped(bulk_rows)
    xml_groups = grouped(xml_rows)
    bulk_group_counts = Counter({key: len(rows) for key, rows in bulk_groups.items()})
    xml_group_counts = Counter({key: len(rows) for key, rows in xml_groups.items()})
    key_match = bulk_group_counts == xml_group_counts
    result: dict[str, Any] = {
        "non_numeric_key_multiset_match": key_match,
        "groups_compared": 0,
        "price_exact_group_matches": 0,
        "price_group_mismatches": 0,
        "price_rounding_group_matches_by_dp": {str(dp): 0 for dp in numeric_fields["price"]},
        "price_sorted_abs_diff_summary": {"count": 0, "median": None, "p90": None, "max": None},
        "shares_exact_group_matches": 0,
        "shares_group_mismatches": 0,
        "shares_rounding_group_matches_by_dp": {str(dp): 0 for dp in numeric_fields["shares"]},
        "shares_sorted_abs_diff_summary": {"count": 0, "median": None, "p90": None, "max": None},
    }
    if not key_match:
        return result

    def numeric_values(fields: list[dict[str, str]], field: str) -> list[Decimal | None]:
        values: list[Decimal | None] = []
        for row in fields:
            token = row.get(field, "")
            if token == "":
                values.append(None)
                continue
            try:
                values.append(Decimal(token))
            except InvalidOperation:
                values.append(None)
        return values

    def rounded_counter(values: list[Decimal | None], places: int) -> Counter[Any]:
        quantum = Decimal("1").scaleb(-places)
        counter: Counter[Any] = Counter()
        for value in values:
            if value is None:
                counter["<BLANK>"] += 1
            else:
                counter[value.quantize(quantum, rounding=ROUND_HALF_UP)] += 1
        return counter

    def diff_summary(values: list[float]) -> dict[str, Any]:
        ordered = sorted(values)
        if not ordered:
            return {"count": 0, "median": None, "p90": None, "max": None}
        def quantile(q: float) -> float:
            position = (len(ordered) - 1) * q
            lower = int(position)
            upper = min(lower + 1, len(ordered) - 1)
            fraction = position - lower
            return round(ordered[lower] + (ordered[upper] - ordered[lower]) * fraction, 12)
        return {
            "count": len(ordered),
            "median": quantile(0.50),
            "p90": quantile(0.90),
            "max": round(ordered[-1], 12),
        }

    abs_diffs: dict[str, list[float]] = {"price": [], "shares": []}
    for key in sorted(bulk_groups):
        bulk_group = bulk_groups[key]
        xml_group = xml_groups[key]
        result["groups_compared"] += 1
        for field, places_grid in numeric_fields.items():
            bulk_values = numeric_values(bulk_group, field)
            xml_values = numeric_values(xml_group, field)
            bulk_exact = Counter(bulk_values)
            xml_exact = Counter(xml_values)
            if bulk_exact == xml_exact:
                result[f"{field}_exact_group_matches"] += 1
            else:
                result[f"{field}_group_mismatches"] += 1
            for places in places_grid:
                if rounded_counter(bulk_values, places) == rounded_counter(xml_values, places):
                    result[f"{field}_rounding_group_matches_by_dp"][str(places)] += 1
            bulk_numeric = sorted(value for value in bulk_values if value is not None)
            xml_numeric = sorted(value for value in xml_values if value is not None)
            if len(bulk_numeric) == len(xml_numeric):
                abs_diffs[field].extend(float(abs(left - right)) for left, right in zip(bulk_numeric, xml_numeric))
    for field in numeric_fields:
        result[f"{field}_sorted_abs_diff_summary"] = diff_summary(abs_diffs[field])
    return result


def compare_primary_to_bulk(candidate: dict[str, Any], primary: dict[str, Any]) -> dict[str, Any]:
    bulk_rows = candidate["bulk_rows"]
    xml_rows = primary["p_a_rows"]
    bulk_fingerprints = Counter(tuple(row["fingerprint"]) for row in bulk_rows)
    xml_fingerprints = Counter(tuple(row["fingerprint"]) for row in xml_rows)
    bulk_refs: Counter[tuple[tuple[str, ...], str, str]] = candidate["bulk_ref_counter"]
    xml_refs: Counter[tuple[tuple[str, ...], str, str]] = primary["bulk_field_reference_counter"]
    bulk_field_id_refs: Counter[tuple[str, str]] = candidate.get("bulk_ref_field_id_counter") or Counter(
        {(field, footnote_id): count for (_fingerprint, field, footnote_id), count in bulk_refs.items()}
    )
    xml_field_id_refs: Counter[tuple[str, str]] = primary.get("bulk_field_reference_field_id_counter") or Counter(
        {(field, footnote_id): count for (_fingerprint, field, footnote_id), count in xml_refs.items()}
    )
    xml_bucket = bucket_from_flags(
        bool(xml_refs)
        or bool(primary.get("xml_only_field_reference_counter"))
        or bool(primary.get("unmapped_xml_field_reference_counter")),
        primary["all_flags"],
    )
    bulk_after = candidate["bulk_after_filing_rows"]
    xml_after = sum(
        1 for row in xml_rows
        if row["transaction_date"] and candidate["filing_date"]
        and row["transaction_date"] > candidate["filing_date"]
    )
    exact_rows = bulk_fingerprints == xml_fingerprints
    field_multiset_match = {}
    for field_name in FIELD_NAMES:
        bulk_values = Counter(row.get("normalized_fields", {}).get(field_name, "") for row in bulk_rows)
        xml_values = Counter(row.get("normalized_fields", {}).get(field_name, "") for row in xml_rows)
        field_multiset_match[field_name] = bulk_values == xml_values
    field_mismatch_names = [name for name, matched in field_multiset_match.items() if not matched]
    date_count_match = bulk_after == xml_after
    numeric_diagnostics = numeric_precision_diagnostics(bulk_rows, xml_rows)
    bulk_refs_by_field: dict[str, Counter[str]] = defaultdict(Counter)
    xml_refs_by_field: dict[str, Counter[str]] = defaultdict(Counter)
    for (field, footnote_id), count in bulk_field_id_refs.items():
        bulk_refs_by_field[field][footnote_id] += count
    for (field, footnote_id), count in xml_field_id_refs.items():
        xml_refs_by_field[field][footnote_id] += count
    reference_mismatch_fields = sorted(
        field for field in set(bulk_refs_by_field) | set(xml_refs_by_field)
        if bulk_refs_by_field[field] != xml_refs_by_field[field]
    )
    reference_mismatch_counts = {
        field: {
            "bulk_reference_instances": sum(bulk_refs_by_field[field].values()),
            "xml_reference_instances": sum(xml_refs_by_field[field].values()),
            "bulk_extra_reference_instances": sum((bulk_refs_by_field[field] - xml_refs_by_field[field]).values()),
            "xml_extra_reference_instances": sum((xml_refs_by_field[field] - bulk_refs_by_field[field]).values()),
        }
        for field in reference_mismatch_fields
    }
    return {
        "primary_xml_p_a_rows": len(xml_rows),
        "bulk_xml_row_count_match": len(bulk_rows) == len(xml_rows),
        "bulk_xml_row_fingerprint_multiset_match": exact_rows,
        "bulk_xml_field_multiset_match": field_multiset_match,
        "bulk_xml_field_mismatch_names": field_mismatch_names,
        "all_individual_field_multisets_match": not field_mismatch_names,
        "numeric_precision_diagnostics": numeric_diagnostics,
        "bulk_xml_footnote_reference_multiset_match": bulk_refs == xml_refs,
        "bulk_xml_footnote_reference_field_id_multiset_match": bulk_field_id_refs == xml_field_id_refs,
        "bulk_xml_footnote_reference_field_id_mismatch_fields": reference_mismatch_fields,
        "bulk_xml_footnote_reference_field_id_mismatch_counts": reference_mismatch_counts,
        "xml_only_footnote_reference_counts": dict(sorted(primary.get("xml_only_field_reference_counter", {}).items())),
        "unmapped_xml_footnote_reference_counts": dict(sorted(primary.get("unmapped_xml_field_reference_counter", {}).items())),
        "primary_xml_bucket": xml_bucket,
        "bulk_bucket": candidate["bulk_bucket"],
        "bucket_changed_on_primary_xml": xml_bucket != candidate["bulk_bucket"],
        "primary_xml_open_market_transaction_field_mention": bool(primary["transaction_field_flags"].get("open_market_mention")),
        "primary_xml_open_market_context_field_mention": bool(primary["context_field_flags"].get("open_market_mention")),
        "primary_xml_private_transaction_field_mention": bool(primary["transaction_field_flags"].get("private_purchase_or_placement_mention")),
        "primary_xml_private_context_field_mention": bool(primary["context_field_flags"].get("private_purchase_or_placement_mention")),
        "primary_xml_remarks_open_market_mention": bool(primary["remarks_flags"].get("open_market_mention")),
        "primary_xml_remarks_private_mention": bool(primary["remarks_flags"].get("private_purchase_or_placement_mention")),
        "bulk_after_filing_rows": bulk_after,
        "primary_xml_after_filing_rows": xml_after,
        "after_filing_date_count_match": date_count_match,
        "after_filing_anomaly_confirmed_in_primary_xml": (
            bulk_after > 0 and date_count_match
        ),
        "after_filing_row_identity_reconciled": (
            bulk_after > 0 and date_count_match and exact_rows
        ),
        "issuer_cik_match": primary["issuer_cik"] == candidate["issuer_cik"],
        "issuer_symbol_match": (
            primary["issuer_symbol"] == candidate["issuer_symbol"]
            if primary["issuer_symbol"] and candidate["issuer_symbol"] else None
        ),
        "reporting_owner_count_match": primary["owner_count"] == candidate["owner_count"],
        "aff10b5one_primary": primary["aff10b5one"],
        "aff10b5one_bulk": candidate["aff10b5one"],
        "unique_footnote_text_hashes": len(primary["unique_footnote_text_hashes"]),
        "unmapped_xml_footnote_reference_count": sum(primary.get("unmapped_xml_field_reference_counter", {}).values()),
        "xml_only_footnote_reference_count": sum(primary.get("xml_only_field_reference_counter", {}).values()),
    }


def adjudicate_sample(candidate: dict[str, Any], user_agent: str) -> dict[str, Any]:
    accession = candidate["accession"]
    retrieved_at = now_utc()
    submission = None
    fetch_meta = None
    try:
        submission, fetch_meta = fetch_complete_submission(accession, user_agent, candidate["issuer_cik"])
        text = submission.decode("latin-1", "replace")
        header = p715.parse_acceptance_header(text, accession, candidate["filing_date"])
        xml = p496_extract_ownership_xml(submission)
        if xml is None:
            raise ValueError("ownership_xml_not_found_in_decoded_complete_submission")
        primary = parse_ownership_xml(xml)
        comparison = compare_primary_to_bulk(candidate, primary)
        return {
            "accession": accession,
            "quarter": candidate["quarter"],
            "sample_reasons": candidate["sample_reasons"],
            "bulk_bucket": candidate["bulk_bucket"],
            "bulk_pa_rows": candidate["bulk_pa_rows"],
            "bulk_owner_count": candidate["owner_count"],
            "bulk_after_filing_rows": candidate["bulk_after_filing_rows"],
            "bulk_unresolved_or_ambiguous_footnote_refs": candidate["bulk_unresolved_or_ambiguous_footnote_refs"],
            "filing_date": candidate["filing_date"],
            "issuer_cik": candidate["issuer_cik"],
            "issuer_symbol": candidate["issuer_symbol"],
            "primary_submission_url": fetch_meta["url"],
            "retrieved_at_utc": retrieved_at,
            "primary_submission_sha256": fetch_meta["sha256"],
            "primary_submission_decoded_sha256": fetch_meta["decoded_sha256"],
            "primary_xml_sha256": hashlib.sha256(xml).hexdigest(),
            "primary_submission_bytes": fetch_meta["bytes"],
            "primary_submission_wire_bytes": fetch_meta["wire_bytes"],
            "response_content_encoding": fetch_meta["content_encoding"],
            "response_content_type": fetch_meta["content_type"],
            "http_status": fetch_meta["http_status"],
            "response_date_header": fetch_meta["date_header"],
            "header_status": header.get("header_status"),
            "acceptance_datetime_utc": header.get("acceptance_datetime_utc"),
            "acceptance_is_exact_first_public_receipt": False,
            "comparison": comparison,
            "xml_parse_status": "PASS",
            "raw_submission_persisted": False,
            "raw_xml_persisted": False,
            "raw_footnote_or_remarks_text_persisted": False,
            "reporting_owner_names_persisted": False,
        }
    except Exception as exc:
        return {
            "accession": accession,
            "quarter": candidate["quarter"],
            "sample_reasons": candidate["sample_reasons"],
            "bulk_bucket": candidate["bulk_bucket"],
            "bulk_pa_rows": candidate["bulk_pa_rows"],
            "bulk_owner_count": candidate["owner_count"],
            "bulk_after_filing_rows": candidate["bulk_after_filing_rows"],
            "filing_date": candidate["filing_date"],
            "issuer_cik": candidate["issuer_cik"],
            "issuer_symbol": candidate["issuer_symbol"],
            "retrieved_at_utc": retrieved_at,
            "retrieval_status": "PASS" if fetch_meta else "FAILED",
            "xml_parse_status": "FAILED" if fetch_meta else "NOT_REACHED",
            "http_status": fetch_meta.get("http_status") if fetch_meta else None,
            "response_content_encoding": fetch_meta.get("content_encoding") if fetch_meta else None,
            "response_content_type": fetch_meta.get("content_type") if fetch_meta else None,
            "primary_submission_bytes": fetch_meta.get("bytes") if fetch_meta else None,
            "primary_submission_wire_bytes": fetch_meta.get("wire_bytes") if fetch_meta else None,
            "primary_submission_sha256": fetch_meta.get("sha256") if fetch_meta else None,
            "primary_submission_decoded_sha256": fetch_meta.get("decoded_sha256") if fetch_meta else None,
            "ownership_document_marker_present": bool(
                submission and re.search(rb"<\s*ownershipDocument\b", submission, flags=re.I)
            ),
            "sec_document_marker_present": bool(
                submission and re.search(rb"<\s*DOCUMENT\s*>", submission, flags=re.I)
            ),
            "retrieval_or_parse_status": "FAILED",
            "error": f"{type(exc).__name__}:{str(exc)[:180]}",
            "raw_submission_persisted": False,
            "raw_xml_persisted": False,
            "raw_footnote_or_remarks_text_persisted": False,
            "reporting_owner_names_persisted": False,
        }


def p496_extract_ownership_xml(submission: bytes) -> bytes | None:
    from research.phase496_form4_accession_payload_semantics_audit import extract_ownership_xml
    return extract_ownership_xml(submission)


def summarize_result(
    listing_meta: dict[str, Any],
    quarter_results: list[dict[str, Any]],
    sample: list[dict[str, Any]],
    primary_results: list[dict[str, Any]],
) -> dict[str, Any]:
    retrieved = [x for x in primary_results if x.get("xml_parse_status") == "PASS"]
    comparisons = [x["comparison"] for x in retrieved]
    summary = {
        "selected_accessions": len(sample),
        "primary_retrieval_and_xml_parse_pass": len(retrieved),
        "primary_retrieval_or_parse_failures": len(primary_results) - len(retrieved),
        "header_pass": sum(x.get("header_status") == "PASS" for x in retrieved),
        "bulk_xml_exact_row_multiset_match": sum(x.get("comparison", {}).get("bulk_xml_row_fingerprint_multiset_match") is True for x in retrieved),
        "bulk_xml_exact_footnote_reference_match": sum(x.get("comparison", {}).get("bulk_xml_footnote_reference_multiset_match") is True for x in retrieved),
        "issuer_cik_match": sum(x.get("comparison", {}).get("issuer_cik_match") is True for x in retrieved),
        "owner_count_match": sum(x.get("comparison", {}).get("reporting_owner_count_match") is True for x in retrieved),
        "bucket_changed_on_primary_xml": sum(x.get("comparison", {}).get("bucket_changed_on_primary_xml") is True for x in retrieved),
        "after_filing_anomaly_sampled": sum("AFTER_FILING_DATE" in x.get("sample_reasons", []) for x in sample),
        "after_filing_anomaly_confirmed": sum(x.get("comparison", {}).get("after_filing_anomaly_confirmed_in_primary_xml") is True for x in retrieved),
        "open_market_transaction_field_mentions": sum(x.get("comparison", {}).get("primary_xml_open_market_transaction_field_mention") is True for x in retrieved),
        "open_market_context_field_mentions": sum(x.get("comparison", {}).get("primary_xml_open_market_context_field_mention") is True for x in retrieved),
        "private_transaction_field_mentions": sum(x.get("comparison", {}).get("primary_xml_private_transaction_field_mention") is True for x in retrieved),
        "private_context_field_mentions": sum(x.get("comparison", {}).get("primary_xml_private_context_field_mention") is True for x in retrieved),
        "remarks_open_market_mentions": sum(x.get("comparison", {}).get("primary_xml_remarks_open_market_mention") is True for x in retrieved),
        "remarks_private_mentions": sum(x.get("comparison", {}).get("primary_xml_remarks_private_mention") is True for x in retrieved),
        "selected_by_reason": dict(sorted(Counter(
            reason for item in sample for reason in item["sample_reasons"]
        ).items())),
        "retrieved_by_quarter": dict(sorted(Counter(x["quarter"] for x in retrieved).items())),
    }
    all_hashes_match = all(x["archive_sha256_matches_phase714"] for x in quarter_results)
    no_archive_failures = all(x["download_status"] == "PASS" for x in quarter_results)
    full_primary = len(retrieved) == len(sample) and summary["header_pass"] == len(sample)
    exact_primary = (
        summary["bulk_xml_exact_row_multiset_match"] == len(sample)
        and summary["bulk_xml_exact_footnote_reference_match"] == len(sample)
        and summary["issuer_cik_match"] == len(sample)
        and summary["owner_count_match"] == len(sample)
    )
    status = (
        "PASS_STRATIFIED_PRIMARY_SOURCE_ADJUDICATION"
        if all_hashes_match and no_archive_failures and full_primary and exact_primary
        else "REVIEW_REQUIRED_PRIMARY_SOURCE_OR_RECONCILIATION_GAPS"
    )
    return {
        "phase": PHASE,
        "title": "SEC Form 4 P/A stratified primary-filing adjudication pilot",
        "generated_utc": now_utc(),
        "status": status,
        "sampling_design": {
            "quarters": list(SAMPLE_QUARTERS),
            "max_per_quarter_per_stratum": MAX_PER_QUARTER_STRATUM,
            "strata": list(STRATA),
            "max_after_filing_anomalies_per_quarter": MAX_AFTER_FILING_ANOMALIES_PER_QUARTER,
            "sampling_unit": "unique accession; no transaction-row pseudo-replication",
            "selection": "deterministic SHA-256 rank within quarter and stratum",
            "purpose": "primary-source adjudication and parser reconciliation; not a representative rate estimator",
        },
        "source": {
            "listing_snapshot": listing_meta,
            "quarter_count": len(quarter_results),
            "archive_bytes": sum(x.get("archive_bytes", 0) for x in quarter_results),
            "raw_archives_persisted": False,
            "complete_submission_text_persisted": False,
            "ownership_xml_persisted": False,
            "footnote_or_remarks_text_persisted": False,
        },
        "summary": summary,
        "quarters": quarter_results,
        "sample": primary_results,
        "controls": {
            "p_code_treated_as_open_market_proof": False,
            "footnote_mentions_treated_as_truth_or_polarity": False,
            "remarks_mentions_treated_as_truth_or_polarity": False,
            "transaction_date_used_as_public_availability": False,
            "acceptance_datetime_treated_as_exact_first_public_receipt": False,
            "multi_owner_transactions_attributed_to_individual_owner": False,
            "historical_f80_membership_inferred_from_current_symbol": False,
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


def run_live(hash_catalog_path: str) -> dict[str, Any]:
    from research.phase614_sec_13f_first_seen_capture import configure_sec_user_agent
    user_agent = configure_sec_user_agent()
    catalog = json.loads(Path(hash_catalog_path).read_text(encoding="utf-8"))
    expected_hashes = p717.validate_phase714_hash_catalog(catalog)
    html, listing_meta = p714.fetch_listing(user_agent)
    links = p714.parse_archive_links(html, require_full=True)
    url_map = dict(links)
    missing = [q for q in SAMPLE_QUARTERS if q not in url_map or q not in expected_hashes]
    if missing:
        raise ValueError(f"sample_quarter_missing_from_listing_or_catalog:{missing}")
    p713.SAMPLE_URLS = url_map

    quarter_results = []
    candidates_by_quarter: dict[str, dict[str, dict[str, Any]]] = {}
    for index, quarter in enumerate(SAMPLE_QUARTERS):
        if index:
            time.sleep(1.1)
        url = url_map[quarter]
        try:
            payload, meta = p713.download_archive(quarter, url, user_agent)
            digest = hashlib.sha256(payload).hexdigest()
            matches = digest == expected_hashes[quarter]
            candidates = build_accession_candidates(quarter, payload)
            candidates_by_quarter[quarter] = candidates
            quarter_results.append({
                "quarter": quarter, "url": url, "download_status": "PASS",
                "http_status": meta.get("http_status"), "archive_bytes": len(payload),
                "archive_sha256": digest, "phase714_sha256": expected_hashes[quarter],
                "archive_sha256_matches_phase714": matches,
                "candidate_accessions": len(candidates),
                "candidate_pa_rows": sum(x["bulk_pa_rows"] for x in candidates.values()),
                "after_filing_date_accessions": sum(x["bulk_after_filing_rows"] > 0 for x in candidates.values()),
            })
            print(f"PHASE718_ARCHIVE_PASS {quarter} candidates={len(candidates)} hash_match={matches}", flush=True)
        except Exception as exc:
            quarter_results.append({
                "quarter": quarter, "url": url, "download_status": "FAILED",
                "error": f"{type(exc).__name__}:{str(exc)[:180]}",
                "archive_sha256_matches_phase714": False,
            })
            candidates_by_quarter[quarter] = {}
            print(f"PHASE718_ARCHIVE_FAIL {quarter} {type(exc).__name__}", flush=True)

    sample = select_sample(candidates_by_quarter)
    primary_results = []
    for index, candidate in enumerate(sample):
        if index:
            time.sleep(0.20)
        result = adjudicate_sample(candidate, user_agent)
        primary_results.append(result)
        print(
            f"PHASE718_PRIMARY {candidate['quarter']} {candidate['accession']} "
            f"status={result.get('xml_parse_status', result.get('retrieval_or_parse_status'))}",
            flush=True,
        )
    result = summarize_result(listing_meta, quarter_results, sample, primary_results)
    validate_result(result)
    return result


def validate_result(result: dict[str, Any]) -> None:
    if result.get("phase") != PHASE:
        raise ValueError("wrong_phase")
    if result.get("source", {}).get("quarter_count") != len(SAMPLE_QUARTERS):
        raise ValueError("sample_archive_coverage_incomplete")
    sample = result.get("sample", [])
    accessions = [x.get("accession") for x in sample]
    if len(accessions) != len(set(accessions)):
        raise ValueError("duplicate_sample_accession")
    forbidden = (
        "p_code_treated_as_open_market_proof",
        "footnote_mentions_treated_as_truth_or_polarity",
        "remarks_mentions_treated_as_truth_or_polarity",
        "transaction_date_used_as_public_availability",
        "acceptance_datetime_treated_as_exact_first_public_receipt",
        "multi_owner_transactions_attributed_to_individual_owner",
        "historical_f80_membership_inferred_from_current_symbol",
        "returns_tested", "alpha_tested", "chronological_oos_tested",
        "bootstrap_loo_tested", "holdout_used", "signal_promoted", "production_changed",
    )
    if any(result.get("controls", {}).get(key) for key in forbidden):
        raise ValueError("research_guardrail_violation")
    if not result.get("controls", {}).get("f80_baseline_frozen"):
        raise ValueError("baseline_not_frozen")
    if result.get("controls", {}).get("data_spend_usd") != 0:
        raise ValueError("data_spend_guardrail_violation")
    serialized = json.dumps(result, sort_keys=True).lower()
    for forbidden_text in ('"footnote_text":', '"remarks_text":', '"reporting_owner_name":'):
        if forbidden_text in serialized:
            raise ValueError("raw_or_personal_text_persisted")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--hash-catalog", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    if not args.live:
        raise SystemExit("primary filing adjudication requires explicit --live")
    result = run_live(args.hash_catalog)
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    Path(args.output).write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "phase": result["phase"], "status": result["status"],
        "summary": result["summary"],
    }, sort_keys=True))
    if result["source"]["quarter_count"] != len(SAMPLE_QUARTERS):
        raise SystemExit(2)


if __name__ == "__main__":
    main()
