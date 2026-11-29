#!/usr/bin/env python3
"""Phase 709 — SEC Official List of Section 13(f) Securities membership audit.

The script screens the Phase 708 Pacer NSIN/ISIN crosswalk against the SEC
quarterly official lists. It never rewrites a 13F identifier or infers a ticker.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sys
import urllib.request
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from research.phase708_nport_isin_nsin_crosswalk import isin_is_valid_luhn

OFFICIAL_LISTS = {
    "2026Q1": "https://www.sec.gov/files/investment/13flist2026q1.txt",
    "2026Q2": "https://www.sec.gov/files/investment/13flist2026q2-txt.txt",
    "2026Q3": "https://www.sec.gov/files/investment/13flist2026q3.txt",
}
MIN_LIVE_LINES = 20_000


def parse_official_list(text: str, min_lines: int = 0) -> set[str]:
    lines = text.splitlines()
    if len(lines) < min_lines:
        raise ValueError(f"official list appears incomplete: {len(lines)} lines")
    cusips = set()
    for line in lines:
        if len(line) < 9:
            continue
        candidate = line[:9].strip().upper()
        if re.fullmatch(r"[A-Z0-9]{9}", candidate):
            cusips.add(candidate)
    if not cusips:
        raise ValueError("no nine-character identifiers parsed from official list")
    return cusips


def read_crosswalk(path: str | Path, manifest_path: str | Path | None = None) -> list[dict]:
    path = Path(path)
    raw = path.read_bytes()
    if manifest_path:
        manifest = json.loads(Path(manifest_path).read_text(encoding="utf-8"))
        expected = manifest.get("crosswalk_csv_sha256")
        actual = hashlib.sha256(raw).hexdigest()
        if not expected or actual.lower() != str(expected).lower():
            raise ValueError(f"Phase 708 crosswalk CSV hash mismatch: {actual}")
    with path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    required = {
        "cusip_column_as_filed", "isin_observed", "isin_country_prefix",
        "isin_nsin", "isin_luhn_valid",
    }
    if not rows or not required.issubset(rows[0]):
        raise ValueError("Phase 708 crosswalk CSV missing required columns")
    for row in rows:
        original = row["cusip_column_as_filed"].strip().upper()
        isin = row["isin_observed"].strip().upper()
        if original != row["isin_nsin"].strip().upper():
            raise ValueError(f"NSIN mismatch for {original}")
        if isin[:2] == "US" or not isin_is_valid_luhn(isin):
            raise ValueError(f"invalid/non-US ISIN required for {original}")
    return rows


def audit_membership(rows: list[dict], official_lists: dict[str, set[str]],
                     source_meta: dict | None = None,
                     expected_unique_ids: int | None = 62) -> dict:
    ids_to_isins = {}
    for row in rows:
        original = row["cusip_column_as_filed"].strip().upper()
        isin = row["isin_observed"].strip().upper()
        ids_to_isins.setdefault(original, set()).add(isin)
    conflicts = {key: sorted(values) for key, values in ids_to_isins.items() if len(values) != 1}
    if conflicts:
        raise ValueError(f"one as-filed identifier maps to multiple ISINs: {conflicts}")
    unique_ids = sorted(ids_to_isins)
    unique_isins = {key: next(iter(values)) for key, values in ids_to_isins.items()}
    if len(set(unique_isins.values())) != len(unique_ids):
        raise ValueError("Phase 708 cohort must have one-to-one identifier/ISIN pairs")
    if expected_unique_ids is not None and len(unique_ids) != expected_unique_ids:
        raise ValueError(
            f"Phase 708 cohort expected {expected_unique_ids} unique identifiers, got {len(unique_ids)}"
        )

    results = {}
    for label in ("2026Q1", "2026Q2", "2026Q3"):
        if label not in official_lists:
            raise ValueError(f"missing official list {label}")
        listed = official_lists[label]
        present = sorted(set(unique_ids).intersection(listed))
        absent = sorted(set(unique_ids).difference(listed))
        results[label] = {
            "url": OFFICIAL_LISTS[label],
            "official_list_unique_cusips": len(listed),
            "phase708_identifiers_tested": len(unique_ids),
            "present_count": len(present),
            "absent_count": len(absent),
            "present_identifiers": present,
            "absent_identifiers": absent,
        }
        if source_meta and label in source_meta:
            results[label].update(source_meta[label])

    report_quarters_absent = (
        results["2026Q1"]["present_count"] == 0
        and results["2026Q2"]["present_count"] == 0
    )
    return {
        "phase": 709,
        "status": "PASS_OFFICIAL_LIST_MEMBERSHIP_AUDIT",
        "cohort": {
            "crosswalk_csv_rows": len(rows),
            "unique_as_filed_identifiers": len(unique_ids),
            "unique_isins": len(set(unique_isins.values())),
            "issuer_class_clusters": 64,
            "pacer_13f_rows_2026q3_nport_snapshot": 114,
        },
        "official_list_membership": results,
        "disposition": (
            "NOT_ON_2026Q1_Q2_OFFICIAL_LIST_QUARANTINE"
            if report_quarters_absent
            else "MIXED_OFFICIAL_LIST_MEMBERSHIP_REQUIRES_REVIEW"
        ),
        "controls": {
            "source_values_modified": False,
            "cusip_repairs_applied": False,
            "ticker_mapping_used": False,
            "historical_f80_membership_verified": False,
            "pit_availability_certified": False,
            "signal_eligible": False,
            "returns_or_alpha_tested": False,
            "bootstrap_or_loo": False,
            "holdout_used": False,
            "f80_baseline_frozen": True,
            "data_spend_usd": 0,
        },
        "interpretation": (
            "Official-list membership is an eligibility gate, not an alpha signal. "
            "An as-filed identifier absent from the relevant quarterly list is not "
            "eligible as a Section 13(f) security under the SEC FAQ. Preserve the "
            "original 13F row for audit, but quarantine it from any Section 13(f) "
            "institutional-position feature unless a separate, documented rule "
            "establishes eligibility."
        ),
    }


def download_official_list(label: str, url: str, user_agent: str) -> tuple[str, dict]:
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": user_agent,
            "Accept": "text/plain,*/*;q=0.8",
        },
    )
    with urllib.request.urlopen(request, timeout=45) as response:
        if getattr(response, "status", 200) != 200:
            raise RuntimeError(f"{label} official list HTTP status {response.status}")
        raw = response.read()
    text = raw.decode("utf-8-sig", errors="replace")
    cusips = parse_official_list(text, min_lines=MIN_LIVE_LINES)
    meta = {
        "sha256": hashlib.sha256(raw).hexdigest(),
        "bytes": len(raw),
        "lines": len(text.splitlines()),
        "unique_cusips": len(cusips),
    }
    return text, meta


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--crosswalk-csv", required=True)
    parser.add_argument("--phase708-manifest", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    rows = read_crosswalk(args.crosswalk_csv, args.phase708_manifest)
    from research.phase614_sec_13f_first_seen_capture import configure_sec_user_agent

    user_agent = configure_sec_user_agent()
    official_lists = {}
    source_meta = {}
    for label, url in OFFICIAL_LISTS.items():
        text, meta = download_official_list(label, url, user_agent)
        official_lists[label] = parse_official_list(text, min_lines=MIN_LIVE_LINES)
        source_meta[label] = meta

    result = audit_membership(rows, official_lists, source_meta)
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    Path(args.output).write_text(
        json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(json.dumps({
        "phase": result["phase"],
        "status": result["status"],
        "cohort": result["cohort"],
        "disposition": result["disposition"],
        "official_list_membership": {
            label: {
                "present_count": item["present_count"],
                "absent_count": item["absent_count"],
                "sha256": item.get("sha256"),
                "lines": item.get("lines"),
                "unique_cusips": item.get("unique_cusips"),
            }
            for label, item in result["official_list_membership"].items()
        },
        "data_spend_usd": 0,
    }, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
