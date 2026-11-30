#!/usr/bin/env python3
"""Phase 749: exact SEC Ownership XSD owner-to-transaction link feasibility audit."""
from __future__ import annotations
import argparse, hashlib, io, json, re, time, urllib.error, urllib.request, zipfile
import xml.etree.ElementTree as ET
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from research.phase614_sec_13f_first_seen_capture import configure_sec_user_agent

VERSIONS = {
    "v5.4": {
        "url": "https://www.sec.gov/info/edgar/specifications/ownershipxmltechspec-v5-4.zip",
        "status": "FINAL",
        "date": "2023-07-17",
    },
    "v5.5": {
        "url": "https://www.sec.gov/files/edgar/filer-information/specifications/ownershipxmltechspec-v5-5.zip",
        "status": "FINAL_CURRENT",
        "date": "2026-03-18",
    },
    "v5.6-draft": {
        "url": "https://www.sec.gov/files/edgar/filer-information/specifications/ownershipxmltechspec-v5-6-draft.zip",
        "status": "DRAFT_NOT_EFFECTIVE",
        "date": "2026-11-06",
    },
}
XSD_NS = "{http://www.w3.org/2001/XMLSchema}"
OWNER_LINK_PATTERNS = (
    "ownerref", "ownerreference", "ownerid", "ownercik", "ownerkey",
    "reportingownerref", "reportingownerid", "reportingownercik",
    "rptownerref", "rptownerid", "rptownercik",
    "beneficialownerref", "beneficialownerid", "beneficialownercik",
    "transactionowner",
)
TX_NAMES = {"nonderivativetransaction", "derivativetransaction"}
OWNER_NODE_NAMES = {"reportingowner", "reportingownerid", "rptowner", "rptownerid"}

def local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]

def _candidate_owner_link(name: str | None, ref: str | None, typ: str | None) -> bool:
    values = (name or "", ref or "", (typ or "").rsplit(":", 1)[-1])
    normalized = [re.sub(r"[^a-z0-9]", "", value.lower()) for value in values]
    if any(value in {"owner", "rptowner", "reportingowner", "beneficialowner"} for value in normalized):
        return True
    joined = " ".join(normalized)
    return any(pattern in joined for pattern in OWNER_LINK_PATTERNS)

def analyze_xsd_documents(xsd_documents: list[tuple[str, bytes]]) -> dict:
    owner_declarations = []
    transaction_owner_link_candidates = []
    transaction_idref_candidates = []
    reporting_owner_paths = []
    transaction_paths = []
    key_entries = []
    parse_errors = []
    declaration_counts = Counter()

    def walk(node, chain, file_name):
        tag = local_name(node.tag)
        name = node.attrib.get("name")
        ref = node.attrib.get("ref")
        typ = node.attrib.get("type")
        label = tag + (":" + name if name else (":" + ref if ref else ""))
        next_chain = chain + [label]
        low_name = (name or ref or "").lower()
        in_transaction = any(
            any(tx in re.sub(r"[^a-z0-9]", "", part.lower()) for tx in TX_NAMES)
            for part in next_chain
        )
        declaration_counts[tag] += 1

        if tag in ("element", "attribute"):
            if "owner" in low_name or "owner" in (typ or "").lower():
                owner_declarations.append({
                    "file": file_name, "kind": tag, "name": name, "ref": ref,
                    "type": typ, "path": "/".join(next_chain),
                    "in_transaction": in_transaction,
                })
            if tag == "element" and low_name in OWNER_NODE_NAMES:
                reporting_owner_paths.append({"file": file_name, "path": "/".join(next_chain)})
            if tag == "element" and any(tx in low_name for tx in TX_NAMES):
                transaction_paths.append({"file": file_name, "path": "/".join(next_chain)})
            if in_transaction and _candidate_owner_link(name, ref, typ):
                transaction_owner_link_candidates.append({
                    "file": file_name, "kind": tag, "name": name, "ref": ref,
                    "type": typ, "path": "/".join(next_chain),
                })
            type_local = (typ or "").rsplit(":", 1)[-1]
            if in_transaction and type_local in ("IDREF", "IDREFS"):
                transaction_idref_candidates.append({
                    "file": file_name, "kind": tag, "name": name, "ref": ref,
                    "type": typ, "path": "/".join(next_chain),
                })

        if tag in ("key", "keyref", "unique"):
            selector = None
            fields = []
            for child in list(node):
                child_tag = local_name(child.tag)
                if child_tag == "selector":
                    selector = child.attrib.get("xpath")
                elif child_tag == "field":
                    fields.append(child.attrib.get("xpath"))
            key_entries.append({
                "file": file_name, "kind": tag, "name": name,
                "refer": node.attrib.get("refer"), "selector": selector,
                "fields": fields, "path": "/".join(next_chain),
            })

        for child in list(node):
            walk(child, next_chain, file_name)

    for file_name, raw in xsd_documents:
        try:
            root = ET.fromstring(raw)
            walk(root, [], file_name)
        except Exception as exc:
            parse_errors.append({"file": file_name, "error": type(exc).__name__})

    key_defs = {x["name"]: x for x in key_entries if x["kind"] in ("key", "unique") and x["name"]}
    transaction_keyref_candidates = []
    for item in key_entries:
        if item["kind"] != "keyref":
            continue
        selector = (item.get("selector") or "").lower()
        fields = " ".join(x or "" for x in item.get("fields", [])).lower()
        refer = (item.get("refer") or "").rsplit(":", 1)[-1]
        target = key_defs.get(refer)
        target_path = (target or {}).get("path", "").lower()
        target_name = (target or {}).get("name", "").lower()
        selector_is_transaction = any(tx in selector for tx in TX_NAMES)
        references_owner = (
            "owner" in fields or "owner" in refer.lower()
            or "owner" in target_path or "owner" in target_name
        )
        if selector_is_transaction and references_owner:
            transaction_keyref_candidates.append(item)

    return {
        "xsd_file_count": len(xsd_documents),
        "declaration_counts": dict(sorted(declaration_counts.items())),
        "owner_declarations": owner_declarations,
        "reporting_owner_paths": reporting_owner_paths,
        "transaction_paths": transaction_paths,
        "transaction_owner_link_candidates": transaction_owner_link_candidates,
        "transaction_idref_candidates": transaction_idref_candidates,
        "key_constraints": key_entries,
        "transaction_keyref_candidates": transaction_keyref_candidates,
        "parse_errors": parse_errors,
        "schema_owner_link_found": bool(
            transaction_owner_link_candidates
            or transaction_idref_candidates
            or transaction_keyref_candidates
        ),
        "owner_link_disposition": (
            "CANDIDATE_FOUND_REQUIRES_MANUAL_REVIEW"
            if transaction_owner_link_candidates or transaction_idref_candidates or transaction_keyref_candidates
            else "NO_SCHEMA_DEFINED_TRANSACTION_OWNER_LINK_FOUND"
        ),
    }

def is_xsd_path(path: str) -> bool:
    lower = path.lower()
    return lower.endswith((".xsd", ".xsd.xml", ".xsd.txt"))


def extract_schema_inventory(raw_zip: bytes):
    files = []
    xsd_docs = []

    def walk_zip(payload: bytes, prefix: str = "", depth: int = 0):
        if depth > 3:
            raise RuntimeError("nested_zip_depth_exceeded")
        with zipfile.ZipFile(io.BytesIO(payload)) as archive:
            bad = archive.testzip()
            if bad:
                raise RuntimeError(f"nested_zip_crc_failure_{bad}")
            for info in archive.infolist():
                if info.is_dir():
                    continue
                data = archive.read(info.filename)
                path = f"{prefix}!/{info.filename}" if prefix else info.filename
                is_xsd = is_xsd_path(info.filename)
                files.append({
                    "path": path,
                    "size_bytes": info.file_size,
                    "sha256": hashlib.sha256(data).hexdigest(),
                    "extension": Path(info.filename).suffix.lower(),
                    "xsd_candidate": is_xsd,
                    "nested_archive_depth": depth,
                })
                if is_xsd:
                    xsd_docs.append((path, data))
                elif info.filename.lower().endswith(".zip") and zipfile.is_zipfile(io.BytesIO(data)):
                    walk_zip(data, path, depth + 1)

    walk_zip(raw_zip)
    return files, xsd_docs


def download_zip(url: str, user_agent: str, max_attempts: int = 3) -> dict:
    last_error = None
    for attempt in range(1, max_attempts + 1):
        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": user_agent,
                "Accept": "application/zip, application/octet-stream;q=0.9, */*;q=0.5",
                "Accept-Encoding": "identity",
            },
            method="GET",
        )
        try:
            with urllib.request.urlopen(req, timeout=45) as response:
                raw = response.read()
                status = response.status
                content_type = response.headers.get("Content-Type", "")
            if status != 200:
                raise RuntimeError(f"http_status_{status}")
            if not zipfile.is_zipfile(io.BytesIO(raw)):
                raise RuntimeError(f"not_zip_content_type_{content_type}")
            files, xsd_docs = extract_schema_inventory(raw)
            analysis = analyze_xsd_documents(xsd_docs)
            if not xsd_docs:
                return {
                    "status": "DOWNLOADED_NO_XSD_FILES",
                    "http_status": status,
                    "content_type": content_type,
                    "attempts": attempt,
                    "response_bytes": len(raw),
                    "zip_sha256": hashlib.sha256(raw).hexdigest(),
                    "file_count": len(files),
                    "file_inventory": files,
                    "xsd_files": [],
                    "non_xsd_file_count": len(files),
                    "analysis": analysis,
                    "error": "archive_has_no_recognized_xsd_or_xsd_xml_files",
                }
            return {
                "status": "DOWNLOADED_AND_CRC_VALID",
                "http_status": status,
                "content_type": content_type,
                "attempts": attempt,
                "response_bytes": len(raw),
                "zip_sha256": hashlib.sha256(raw).hexdigest(),
                "file_count": len(files),
                "file_inventory": files,
                "xsd_files": [x for x in files if x["xsd_candidate"]],
                "non_xsd_file_count": sum(not x["xsd_candidate"] for x in files),
                "analysis": analysis,
            }
        except Exception as exc:
            last_error = f"{type(exc).__name__}:{exc}"
            if attempt < max_attempts:
                time.sleep(attempt)
    return {
        "status": "DOWNLOAD_OR_PARSE_FAILED",
        "attempts": max_attempts,
        "error": last_error,
    }

def compare_xsd_versions(results: dict) -> dict:
    comparisons = {}
    for left, right in (("v5.4", "v5.5"), ("v5.5", "v5.6-draft")):
        a, b = results.get(left, {}), results.get(right, {})
        if (a.get("status") != "DOWNLOADED_AND_CRC_VALID" or b.get("status") != "DOWNLOADED_AND_CRC_VALID"
                or not a.get("xsd_files") or not b.get("xsd_files")):
            comparisons[f"{left}_vs_{right}"] = {"status": "NOT_COMPARABLE"}
            continue
        def normalized_name(item):
            return Path(item["path"].split("!/")[-1]).name.lower()
        ah = {normalized_name(x): x["sha256"] for x in a["xsd_files"]}
        bh = {normalized_name(x): x["sha256"] for x in b["xsd_files"]}
        comparisons[f"{left}_vs_{right}"] = {
            "status": "COMPARED",
            "left_xsd_count": len(ah), "right_xsd_count": len(bh),
            "added_xsd_files": sorted(set(bh)-set(ah)),
            "removed_xsd_files": sorted(set(ah)-set(bh)),
            "changed_xsd_files": sorted(k for k in set(ah)&set(bh) if ah[k] != bh[k]),
            "identical_xsd_file_hashes": ah == bh,
        }
    return comparisons

def run_audit(user_agent: str) -> dict:
    versions = {}
    for name, meta in VERSIONS.items():
        result = download_zip(meta["url"], user_agent)
        versions[name] = {"metadata": meta, **result}
        # Be polite between independent official ZIP requests.
        time.sleep(0.75)
    comparisons = compare_xsd_versions(versions)
    current = versions.get("v5.5", {})
    current_ok = (
        current.get("status") == "DOWNLOADED_AND_CRC_VALID"
        and bool(current.get("xsd_files"))
        and not current.get("analysis", {}).get("parse_errors")
    )
    current_link = current.get("analysis", {}).get("schema_owner_link_found")
    status = (
        "PASS_V55_XSD_AUDITED_NO_LINE_OWNER_LINK"
        if current_ok and current_link is False
        else "PASS_V55_OWNER_LINK_CANDIDATE_REQUIRES_REVIEW"
        if current_ok and current_link is True
        else "INCOMPLETE_V55_SCHEMA_AUDIT"
    )
    return {
        "phase": 749,
        "status": status,
        "generated_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "official_source_index": "https://www.sec.gov/submit-filings/technical-specifications",
        "versions": versions,
        "xsd_version_comparisons": comparisons,
        "guardrails": {
            "no_raw_schema_zip_persisted": True,
            "no_raw_sec_filing_xml_persisted": True,
            "no_reporting_owner_names_persisted": True,
            "no_owner_to_transaction_attribution_performed": True,
            "multi_owner_transaction_lines_remain_quarantined": True,
            "single_owner_filing_grain_is_not_execution_account_identity": True,
            "no_prices_or_returns_accessed": True,
            "no_signal_or_production_change": True,
            "paid_data_spend_usd": 0,
            "f80_baseline_frozen": "F80_TOP20_PARTIAL50_BASELINE_C20",
        },
    }

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    if not args.live:
        raise SystemExit("explicit --live is required; offline tests do not make network requests")
    ua = configure_sec_user_agent()
    result = run_audit(ua)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "phase": result["phase"], "status": result["status"],
        "versions": {k: {"status": v.get("status"), "xsd_count": len(v.get("xsd_files", [])),
                         "zip_sha256": v.get("zip_sha256"), "error": v.get("error")}
                     for k,v in result["versions"].items()},
        "comparisons": result["xsd_version_comparisons"],
    }, sort_keys=True), flush=True)
    if result["status"] == "INCOMPLETE_V55_SCHEMA_AUDIT":
        raise SystemExit("v5.5 final schema was not successfully downloaded and parsed")

if __name__ == "__main__":
    main()
