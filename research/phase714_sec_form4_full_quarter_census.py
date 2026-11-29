#!/usr/bin/env python3
"""Phase 714: full SEC Form 3/4/5 quarterly archive coverage census.

Reuses the Phase 713 parser, downloads every quarterly ZIP listed on the SEC
Insider Transactions Data Sets page (expected 2006Q1-2026Q3, 83 archives),
and retains aggregate metadata only. No raw filings or transaction rows.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import time
from datetime import datetime, timezone
from html.parser import HTMLParser
from urllib.parse import urljoin
from urllib.request import Request, urlopen

from research import phase713_sec_form4_bulk_six_quarter_audit as p713

SOURCE_PAGE = "https://www.sec.gov/data-research/sec-markets-data/insider-transactions-data-sets"
EXPECTED_ARCHIVES = 83
PASS_STATUSES = {
    "PASS_CORE_COHORT_INTEGRITY",
    "PASS_CORE_COHORT_INTEGRITY_AUXILIARY_WARNINGS",
}


def now_utc() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def expected_quarters() -> list[str]:
    out = []
    for year in range(2006, 2027):
        for quarter in range(1, 5):
            if year == 2026 and quarter > 3:
                continue
            out.append(f"{year}Q{quarter}")
    return out


class ArchiveLinkParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hrefs: list[str] = []

    def handle_starttag(self, tag, attrs):
        if tag.lower() != "a":
            return
        href = dict(attrs).get("href")
        if href and re.search(r"\d{4}q[1-4]_form345\.zip", href, re.I):
            self.hrefs.append(href)


def parse_archive_links(html: str, base_url: str = SOURCE_PAGE, require_full: bool = True) -> list[tuple[str, str]]:
    parser = ArchiveLinkParser()
    parser.feed(html)
    links: dict[str, str] = {}
    for href in parser.hrefs:
        match = re.search(r"(?P<year>\d{4})q(?P<quarter>[1-4])_form345\.zip", href, re.I)
        if not match:
            continue
        quarter = f'{match.group("year")}Q{match.group("quarter")}'
        absolute = urljoin(base_url, href)
        previous = links.get(quarter)
        if previous and previous != absolute:
            raise ValueError(f"conflicting_archive_urls:{quarter}")
        links[quarter] = absolute

    ordered = sorted(links.items(), key=lambda x: (int(x[0][:4]), int(x[0][-1])))
    if require_full:
        expected = expected_quarters()
        observed = [q for q, _ in ordered]
        if observed != expected or len(ordered) != EXPECTED_ARCHIVES:
            raise ValueError(
                f"archive_listing_mismatch:expected={len(expected)}:observed={len(observed)}:"
                f"first={observed[:2]}:last={observed[-2:]}"
            )
    return ordered


def fetch_listing(user_agent: str) -> tuple[str, dict]:
    request = Request(SOURCE_PAGE, headers={
        "User-Agent": user_agent,
        "Accept": "text/html,application/xhtml+xml",
    })
    started = now_utc()
    with urlopen(request, timeout=60) as response:
        status = getattr(response, "status", 200)
        if status != 200:
            raise RuntimeError(f"sec_listing_http_{status}")
        raw = response.read()
        headers = response.headers
    html = raw.decode("utf-8", "replace")
    return html, {
        "http_status": status,
        "request_started_utc": started,
        "response_received_utc": now_utc(),
        "bytes": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
        "last_modified_header": headers.get("Last-Modified"),
        "etag_header": headers.get("ETag"),
        "date_header": headers.get("Date"),
    }


def _quarter_summary(result: dict) -> dict:
    tx = result["transactions"]
    sub = result["submission"]
    owner_sig = result["tables"]["OWNER_SIGNATURE"]
    return {
        "quarter": result["quarter"],
        "url": result["url"],
        "zip_bytes": result["archive"]["bytes"],
        "zip_sha256": result["archive"]["sha256"],
        "zip_member_count": result["archive"]["member_count"],
        "table_summaries": {
            table: {
                "present": summary["present"],
                "rows": summary["row_count"],
                "duplicate_primary_keys": summary["duplicate_primary_keys"],
                "missing_key_rows": summary["missing_key_rows"],
                "orphan_accession_rows": summary["orphan_accession_rows"],
                "missing_required_columns": summary["missing_required_columns"],
            }
            for table, summary in result["tables"].items()
        },
        "core_integrity": {
            "status": result["integrity"]["status"],
            "issues": result["integrity"]["issues"],
            "warnings": result["integrity"]["warnings"],
            "core_child_accessions_joined": result["integrity"]["core_child_accessions_joined"],
            "core_table_keys_unique": result["integrity"]["core_table_keys_unique"],
        },
        "candidate": {
            "original_form4_table1_p_a_rows": tx["original_form4_table1_p_a_rows"],
            "original_form4_table1_p_a_accessions": tx["original_form4_table1_p_a_accessions"],
            "issuer_ciks": tx["original_form4_table1_p_a_issuer_ciks"],
            "symbols": tx["original_form4_table1_p_a_symbols"],
            "static_f80_exact_symbol_rows": tx["original_form4_table1_p_a_rows_with_static_f80_exact_symbol"],
            "static_f80_symbols": len(tx["original_form4_table1_p_a_static_f80_symbols"]),
            "multi_owner_accessions": tx["candidate_accessions_with_multiple_owners"],
            "no_owner_accessions": tx["candidate_accessions_without_owner_row"],
            "footnote_references": tx["candidate_distinct_footnote_references"],
            "footnote_references_resolved": tx["candidate_footnote_references_resolved"],
            "footnote_references_unresolved": tx["candidate_footnote_references_unresolved"],
            "form4a_p_a_rows_excluded": tx["form4a_p_a_rows_excluded_from_primary_cohort"],
        },
        "aff10b5one": {
            "schema": sub["aff10b5one_schema"],
            "candidate_accessions": sub["aff10b5one_candidate_accessions"],
        },
        "owner_signature_auxiliary": {
            "duplicate_key_rows": owner_sig["duplicate_primary_keys"],
            "affected_accessions": owner_sig["duplicate_accessions"],
            "duplicate_key_groups_multiple_dates": owner_sig["duplicate_keys_with_multiple_signature_dates"],
            "duplicate_key_groups_same_date_only": owner_sig["duplicate_keys_with_same_signature_date_only"],
        },
        "phase271_baseline": {
            "reference_count": tx["phase271_base_count"],
            "status": tx["phase271_base_count_status"],
        },
    }


def summarize(quarters: list[dict], failures: list[dict], listing_meta: dict, universe: set[str]) -> dict:
    core_pass_count = sum(q["core_integrity"]["status"] in PASS_STATUSES for q in quarters)
    quarantine_count = len(quarters) - core_pass_count
    warning_quarters = sum(bool(q["core_integrity"]["warnings"]) for q in quarters)
    complete = len(quarters) == EXPECTED_ARCHIVES and not failures
    if not complete:
        status = "INCOMPLETE_FULL_ARCHIVE_CENSUS"
    elif quarantine_count:
        status = "QUARANTINE_CORE_SOURCE_INTEGRITY"
    elif warning_quarters:
        status = "PASS_83_QUARTER_CENSUS_AUXILIARY_WARNINGS"
    else:
        status = "PASS_83_QUARTER_CENSUS"

    candidate_rows = sum(q["candidate"]["original_form4_table1_p_a_rows"] for q in quarters)
    candidate_accessions = sum(q["candidate"]["original_form4_table1_p_a_accessions"] for q in quarters)
    static_f80_rows = sum(q["candidate"]["static_f80_exact_symbol_rows"] for q in quarters)
    multi_owner = sum(q["candidate"]["multi_owner_accessions"] for q in quarters)
    footnotes = sum(q["candidate"]["footnote_references"] for q in quarters)
    footnote_resolved = sum(q["candidate"]["footnote_references_resolved"] for q in quarters)
    footnote_unresolved = sum(q["candidate"]["footnote_references_unresolved"] for q in quarters)
    owner_sig_dup_rows = sum(q["owner_signature_auxiliary"]["duplicate_key_rows"] for q in quarters)
    owner_sig_dup_accessions = sum(q["owner_signature_auxiliary"]["affected_accessions"] for q in quarters)
    total_bytes = sum(q["zip_bytes"] for q in quarters)

    return {
        "phase": 714,
        "status": status,
        "generated_utc": now_utc(),
        "source": {
            "name": "SEC Insider Transactions Data Sets",
            "page": SOURCE_PAGE,
            "listing_snapshot": listing_meta,
            "expected_quarter_count": EXPECTED_ARCHIVES,
            "downloaded_quarter_count": len(quarters),
            "total_archive_bytes": total_bytes,
            "raw_archives_committed": False,
        },
        "frozen_universe": {
            "commit": p713.UNIVERSE_COMMIT,
            "blob_sha1": p713.UNIVERSE_BLOB_SHA1,
            "sha256": p713.UNIVERSE_SHA256,
            "unique_tickers": len(universe),
            "comparison_type": "STATIC_EXACT_SYMBOL_ONLY_NOT_HISTORICAL_MEMBERSHIP",
        },
        "coverage": {
            "first_quarter": quarters[0]["quarter"] if quarters else None,
            "last_quarter": quarters[-1]["quarter"] if quarters else None,
            "core_integrity_pass_quarters": core_pass_count,
            "core_quarantine_quarters": quarantine_count,
            "auxiliary_warning_quarters": warning_quarters,
            "download_failures": failures,
        },
        "summary": {
            "quarterly_sum_original_form4_table1_p_a_rows": candidate_rows,
            "quarterly_sum_original_form4_table1_p_a_accessions": candidate_accessions,
            "static_f80_exact_symbol_candidate_rows": static_f80_rows,
            "static_f80_exact_symbol_candidate_row_share_pct": round(100 * static_f80_rows / candidate_rows, 4) if candidate_rows else None,
            "multi_owner_candidate_accessions": multi_owner,
            "multi_owner_candidate_accession_share_pct": round(100 * multi_owner / candidate_accessions, 4) if candidate_accessions else None,
            "candidate_footnote_references": footnotes,
            "candidate_footnote_references_resolved": footnote_resolved,
            "candidate_footnote_references_unresolved": footnote_unresolved,
            "owner_signature_duplicate_key_rows": owner_sig_dup_rows,
            "owner_signature_duplicate_accessions_quarterly_sum": owner_sig_dup_accessions,
            "phase271_anchor_reproductions": [
                q["quarter"] for q in quarters
                if q["phase271_baseline"]["status"] == "EXACT_REPRODUCTION"
            ],
        },
        "quarters": quarters,
        "controls": {
            "archive_publication_date_used_as_knowledge_time": False,
            "acceptance_datetime_certified": False,
            "first_public_receipt_certified": False,
            "historical_f80_membership_verified": False,
            "security_class_identity_verified": False,
            "owner_transaction_attribution_certified": False,
            "p_code_treated_as_open_market_proof": False,
            "aff10b5one_missing_treated_as_false": False,
            "amendments_treated_as_new_trades": False,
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
    html, listing_meta = fetch_listing(user_agent)
    links = parse_archive_links(html, require_full=True)
    p713.SAMPLE_URLS = dict(links)

    quarter_results = []
    failures = []
    for index, (quarter, url) in enumerate(links):
        if index:
            time.sleep(1.1)
        try:
            payload, download_meta = p713.download_archive(quarter, url, user_agent)
            raw = p713.audit_archive_bytes(quarter, payload, universe, download_meta)
            quarter_results.append(_quarter_summary(raw))
        except Exception as exc:
            failures.append({"quarter": quarter, "url": url, "error": f"{type(exc).__name__}:{exc}"})
    return summarize(quarter_results, failures, listing_meta, universe)


def validate_result(result: dict) -> None:
    if result.get("phase") != 714:
        raise ValueError("wrong_phase")
    controls = result.get("controls", {})
    forbidden = (
        "archive_publication_date_used_as_knowledge_time",
        "acceptance_datetime_certified", "first_public_receipt_certified",
        "historical_f80_membership_verified", "security_class_identity_verified",
        "owner_transaction_attribution_certified", "p_code_treated_as_open_market_proof",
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
        raise SystemExit("full SEC archive census requires explicit --live")
    result = run_live(args.universe)
    validate_result(result)
    with open(args.output, "w", encoding="utf-8") as handle:
        json.dump(result, handle, indent=2, sort_keys=True)
        handle.write("\n")
    print(json.dumps({
        "phase": result["phase"],
        "status": result["status"],
        "coverage": result["coverage"],
        "summary": result["summary"],
        "total_archive_bytes": result["source"]["total_archive_bytes"],
    }, sort_keys=True))
    if not result["status"].startswith("PASS_83_QUARTER_CENSUS"):
        raise SystemExit(2)


if __name__ == "__main__":
    main()
