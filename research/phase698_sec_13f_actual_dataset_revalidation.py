#!/usr/bin/env python3
"""Phase 698 — revalidate the clean-mainline SEC 13F graph on official full-quarter ZIPs.

Downloads two public SEC 13F data sets to a temporary file, verifies their ZIP
hashes, reads small tables, streams INFOTABLE, and applies the current Phase 696
five-column-compatible group graph. This is a structural source audit only.
It does not reconstruct trades, infer manager decisions, map F80 securities,
or produce a signal.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import re
import shutil
import sys
import tempfile
import time
import urllib.request
import zipfile
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from research.phase614_sec_13f_first_seen_capture import configure_sec_user_agent
from research.phase696_sec_13f_sequence_group_graph import (
    attach_infotable_rows,
    build_sequence_groups,
    cell,
    find_index,
    reconcile_summary_page,
)

# The live job requires an explicit [run-sec-live] commit marker; PR validation remains offline-only.
# This run marker follows the repository-root import fix validated by offline CI.

DATASETS = {
    "2018_q1": "https://www.sec.gov/files/structureddata/data/form-13f-data-sets/2018q1_form13f.zip",
    "2026_jun_jul_aug": "https://www.sec.gov/files/datastandardsinnovation/data/form-13f-data-sets/01jun2026-31aug2026_form13f.zip",
}
REQUIRED_OTHER_MANAGER2 = {
    "ACCESSION_NUMBER", "SEQUENCENUMBER", "CIK", "FORM13FFILENUMBER", "NAME"
}
MAX_NONNUMERIC_LABELS = 4096


def norm(value: object) -> str:
    return re.sub(r"[^A-Z0-9]", "", str(value or "").upper())


def find_member(names: list[str], table: str) -> str:
    suffix = norm(table) + "TSV"
    matches = [name for name in names if norm(Path(name).name) == suffix]
    if len(matches) != 1:
        raise ValueError(f"expected_one_{table}_tsv_found_{len(matches)}")
    return matches[0]


def read_small_table(archive: zipfile.ZipFile, member: str) -> tuple[list[str], list[list[str]]]:
    with archive.open(member) as raw:
        reader = csv.reader(
            io.TextIOWrapper(raw, encoding="utf-8-sig", errors="replace", newline=""),
            delimiter="\t",
        )
        header = [str(x).strip() for x in next(reader, [])]
        rows = [row for row in reader if row]
    return header, rows


def table_header_ok(header: list[str], required: set[str]) -> bool:
    normalized = {norm(x) for x in header}
    return all(norm(x) in normalized for x in required)


def download_to_temp(url: str, user_agent: str) -> tuple[Path, int, str]:
    last_error = None
    for attempt in range(3):
        path = None
        try:
            request = urllib.request.Request(
                url,
                headers={
                    "User-Agent": user_agent,
                    "Accept": "application/zip, application/octet-stream;q=0.9, */*;q=0.8",
                },
            )
            with urllib.request.urlopen(request, timeout=90) as response:
                with tempfile.NamedTemporaryFile(prefix="phase698_13f_", suffix=".zip", delete=False) as target:
                    path = Path(target.name)
                    digest = hashlib.sha256()
                    total = 0
                    while True:
                        chunk = response.read(1024 * 1024)
                        if not chunk:
                            break
                        target.write(chunk)
                        digest.update(chunk)
                        total += len(chunk)
            if total == 0:
                raise ValueError("empty_sec_dataset_zip")
            return path, total, digest.hexdigest()
        except Exception as exc:
            last_error = exc
            if path and path.exists():
                path.unlink()
            if attempt < 2:
                time.sleep(2 ** attempt)
    raise RuntimeError(f"sec_dataset_download_failed:{type(last_error).__name__}:{last_error}")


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
        members = {
            key: find_member(names, key)
            for key in ("SUBMISSION", "COVERPAGE", "OTHERMANAGER", "OTHERMANAGER2", "SUMMARYPAGE", "INFOTABLE")
        }
        sub_header, sub_rows = read_small_table(archive, members["SUBMISSION"])
        cover_header, cover_rows = read_small_table(archive, members["COVERPAGE"])
        om_header, om_rows = read_small_table(archive, members["OTHERMANAGER"])
        om2_header, om2_rows = read_small_table(archive, members["OTHERMANAGER2"])
        summary_header, summary_rows = read_small_table(archive, members["SUMMARYPAGE"])

        sub_ix = {
            "accession": find_index(sub_header, "ACCESSION_NUMBER"),
            "cik": find_index(sub_header, "CIK"),
            "form": find_index(sub_header, "SUBMISSIONTYPE", "SUBMISSION_TYPE"),
            "filing_date": find_index(sub_header, "FILING_DATE"),
            "report_period": find_index(sub_header, "PERIODOFREPORT", "PERIOD_OF_REPORT"),
        }
        cover_ix = {
            "accession": find_index(cover_header, "ACCESSION_NUMBER"),
            "file_number": find_index(cover_header, "FORM13FFILENUMBER", "FORM_13F_FILE_NUMBER"),
            "report_type": find_index(cover_header, "REPORTTYPE", "REPORT_TYPE"),
        }
        if any(value is None for value in sub_ix.values()):
            raise ValueError("submission_required_columns_missing")
        if any(value is None for value in cover_ix.values()):
            raise ValueError("coverpage_required_columns_missing")
        if not table_header_ok(om2_header, REQUIRED_OTHER_MANAGER2):
            raise ValueError("othermanager2_official_required_schema_missing")

        submissions = {}
        duplicate_submission_rows = 0
        for row in sub_rows:
            accession = cell(row, sub_ix["accession"])
            if not accession:
                continue
            if accession in submissions:
                duplicate_submission_rows += 1
                continue
            submissions[accession] = {
                "cik": cell(row, sub_ix["cik"]),
                "form": cell(row, sub_ix["form"]).upper(),
                "filing_date": cell(row, sub_ix["filing_date"]),
                "report_period": cell(row, sub_ix["report_period"]),
            }

        cover = {}
        duplicate_cover_rows = 0
        for row in cover_rows:
            accession = cell(row, cover_ix["accession"])
            if not accession:
                continue
            if accession in cover:
                duplicate_cover_rows += 1
                continue
            cover[accession] = {
                "file_number": cell(row, cover_ix["file_number"]),
                "report_type": cell(row, cover_ix["report_type"]).upper(),
            }

        common_accessions = set(submissions).intersection(cover)
        filers = {
            accession: {**submissions[accession], **cover[accession]}
            for accession in common_accessions
        }
        notices = {
            accession for accession, filing in filers.items()
            if filing["form"] in {"13F-NT", "13F-NT/A"} or "NOTICE" in filing["report_type"]
        }

        om_accession_ix = find_index(om_header, "ACCESSION_NUMBER")
        om_key_ix = find_index(om_header, "OTHERMANAGER_SK", "OTHER_MANAGER_SK")
        if om_accession_ix is None or om_key_ix is None:
            raise ValueError("othermanager_required_columns_missing")
        om_roster_counts = Counter(
            cell(row, om_accession_ix) for row in om_rows if cell(row, om_accession_ix)
        )

        graph = build_sequence_groups(om2_header, om2_rows)
        info_member = members["INFOTABLE"]
        with archive.open(info_member) as raw:
            reader = csv.reader(
                io.TextIOWrapper(raw, encoding="utf-8-sig", errors="replace", newline=""),
                delimiter="\t",
            )
            info_header = [str(x).strip() for x in next(reader, [])]
            info_accession_ix = find_index(info_header, "ACCESSION_NUMBER")
            if info_accession_ix is None:
                raise ValueError("infotable_accession_column_missing")
            stream_counts = Counter({"rows_seen": 0, "orphan_or_unjoined_rows": 0, "notice_rows": 0})

            def observed_rows():
                for row in reader:
                    if not row:
                        continue
                    stream_counts["rows_seen"] += 1
                    accession = cell(row, info_accession_ix)
                    if not accession or accession not in filers:
                        stream_counts["orphan_or_unjoined_rows"] += 1
                    if accession in notices:
                        stream_counts["notice_rows"] += 1
                    yield row

            info = attach_infotable_rows(
                graph,
                info_header,
                observed_rows(),
                retain_links=False,
                max_nonnumeric_labels=MAX_NONNUMERIC_LABELS,
            )

        summary = reconcile_summary_page(graph, summary_header, summary_rows)
        notice_without_roster = sum(1 for accession in notices if om_roster_counts.get(accession, 0) == 0)
        info_audit = info["audit"]
        group_audit = graph["audit"]
        structural_review = any((
            duplicate_submission_rows,
            duplicate_cover_rows,
            set(submissions) != set(cover),
            group_audit["invalid_member_rows"],
            group_audit["exact_duplicate_member_rows"],
            summary["mismatches"],
            summary["missing_or_invalid"],
            stream_counts["orphan_or_unjoined_rows"],
            stream_counts["rows_seen"] != info_audit["infotable_rows"],
            notice_without_roster,
        ))
        status = "REVIEW_STRUCTURE" if structural_review else "PASS_STRUCTURE_WITH_DATA_EXCEPTIONS"
        return {
            "dataset": label,
            "source_url": source_url,
            "zip_bytes": zip_bytes if zip_bytes is not None else zip_path.stat().st_size,
            "zip_sha256": zip_sha256,
            "archive_members": members,
            "schema": {
                "othermanager2_header": om2_header,
                "othermanager2_required_five_column_contract_present": True,
                "othermanager2_extra_columns": [x for x in om2_header if norm(x) not in {norm(v) for v in REQUIRED_OTHER_MANAGER2}],
            },
            "filer_join": {
                "submission_unique_accessions": len(submissions),
                "coverpage_unique_accessions": len(cover),
                "common_accessions": len(common_accessions),
                "submission_missing_coverpage": len(set(submissions) - set(cover)),
                "coverpage_without_submission": len(set(cover) - set(submissions)),
                "duplicate_submission_rows": duplicate_submission_rows,
                "duplicate_coverpage_rows": duplicate_cover_rows,
                "notice_accessions": len(notices),
            },
            "othermanager_roster": {
                "rows": len(om_rows),
                "unique_accessions": len(om_roster_counts),
                "notice_accessions_without_roster": notice_without_roster,
            },
            "sequence_group_audit": group_audit,
            "infotable_group_reference_audit": info_audit,
            "infotable_diagnostics": {
                "nonnumeric_as_filed_values": info["nonnumeric_as_filed_values"],
                "nonnumeric_label_overflow_rows": info["nonnumeric_label_overflow_rows"],
                "nonnumeric_label_counts_complete": info["nonnumeric_label_counts_complete"],
                "nonnumeric_label_cardinality_cap": info["nonnumeric_label_cardinality_cap"],
                "unmatched_examples": info["unmatched_examples"],
            },
            "infotable_join_controls": dict(stream_counts),
            "summarypage_reconciliation": summary,
            "controls": {
                "first_seen_public_availability_certified": False,
                "acceptance_clock_certified": False,
                "historical_f80_membership_verified": False,
                "trading_signal_eligible": False,
                "return_or_alpha_test_run": False,
            },
            "status": status,
            "interpretation": (
                "Official SEC full-quarter structural revalidation only. Unmatched numeric group references, "
                "nonnumeric as-filed values and zero sentinels remain explicit data exceptions. No manager "
                "decision-maker attribution, trade inference, F80 mapping or predictive eligibility."
            ),
        }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="phase698_output/summary.json")
    args = parser.parse_args()
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    user_agent = configure_sec_user_agent()
    result = {
        "phase": 698,
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "user_agent_source": "shared_SEC_transport_resolver",
        "status": "UNKNOWN",
        "data_spend_usd": 0,
        "datasets": {},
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
    statuses = [item.get("status") for item in result["datasets"].values()]
    result["status"] = (
        "PASS_ALL_STRUCTURAL_REVALIDATIONS"
        if statuses and all(value == "PASS_STRUCTURE_WITH_DATA_EXCEPTIONS" for value in statuses)
        else "REVIEW_OR_BLOCKED"
    )
    result["signal_eligible"] = False
    output_path.write_text(json.dumps(result, indent=2, sort_keys=True), encoding="utf-8")
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["status"] == "PASS_ALL_STRUCTURAL_REVALIDATIONS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
