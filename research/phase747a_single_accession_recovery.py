#!/usr/bin/env python3
"""Phase 747A: recover only the single transient SEC 502 from the frozen Phase 747 run."""
from __future__ import annotations
import argparse, hashlib, json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
import exchange_calendars as xcals
from research import phase747_form4_acceptance_clock_extension as p747

PRIOR_RUN_ID = 46501266931
PRIOR_ARTIFACT_ID = 15419292850
PRIOR_JSON_SHA256 = "117a6149be601bf5d40db52f6cd9e048578349a3c293b0e671c7c07a92eac49a"
PHASE746_MANIFEST_SHA256 = "722b7241aca21eb53f7ec4987318c31372955e40b6701a3d91e6e5134e92cb52"
TARGET_ACCESSION = "0001019687-14-004774"
EXPECTED_TARGET_SUBMISSION_SHA256 = "ff8c59468dd495509eed8546b67507fbeba35c2f7e39a2e163835c246d106caf"
EXPECTED_ROLE_COUNTS = p747.EXPECTED

def validate_prior(prior, prior_digest, manifest, manifest_digest):
    if prior_digest != PRIOR_JSON_SHA256:
        raise ValueError("phase747_prior_artifact_json_sha256_mismatch")
    if manifest_digest != PHASE746_MANIFEST_SHA256:
        raise ValueError("phase746_manifest_sha256_mismatch")
    p747.validate_input(manifest, manifest_digest)
    if prior.get("phase") != 747 or prior.get("source", {}).get("phase746_manifest_sha256") != manifest_digest:
        raise ValueError("phase747_prior_source_mismatch")
    if prior.get("calendar_audit", {}).get("status") != "PASS":
        raise ValueError("phase747_prior_calendar_not_pass")
    rows = prior.get("filings", [])
    if len(rows) != 620 or len({r.get("accession") for r in rows}) != 620:
        raise ValueError("phase747_prior_sample_count_or_duplicate")
    roles = Counter(r.get("sample_role") for r in rows)
    if dict(roles) != EXPECTED_ROLE_COUNTS:
        raise ValueError("phase747_prior_role_counts_mismatch")
    unresolved = [r for r in rows if r.get("header_status") != "PASS_SAME_DATE"]
    if len(unresolved) != 1 or unresolved[0].get("accession") != TARGET_ACCESSION:
        raise ValueError("phase747_prior_unresolved_set_not_exactly_target")
    target = unresolved[0]
    if target.get("header_status") != "HTTP_ERROR" or target.get("http_status") != 502 or target.get("attempts") != 3:
        raise ValueError("phase747_prior_target_not_expected_transient_502")
    if target.get("expected_submission_sha256") != EXPECTED_TARGET_SUBMISSION_SHA256:
        raise ValueError("phase747_prior_target_hash_expectation_mismatch")
    for row in rows:
        if row["accession"] == TARGET_ACCESSION:
            continue
        if row.get("header_status") != "PASS_SAME_DATE":
            raise ValueError("unexpected_prior_nonpass")
        if row.get("response_sha256") != row.get("expected_submission_sha256"):
            raise ValueError("prior_success_hash_mismatch")
        if not row.get("conservative_daily_bar_entry_open_at_utc"):
            raise ValueError("prior_success_missing_clock")
    source_rows = {r["accession"]: r for r in manifest["primary_results"]}
    mrow = source_rows.get(TARGET_ACCESSION)
    if not mrow or mrow.get("primary_submission_sha256") != EXPECTED_TARGET_SUBMISSION_SHA256:
        raise ValueError("phase746_target_not_found_or_hash_mismatch")
    if mrow.get("sample_role") != target.get("sample_role"):
        raise ValueError("phase746_target_role_mismatch")
    return target, mrow

def summarize(rows):
    status_counts = Counter(r.get("header_status", "MISSING") for r in rows)
    buckets = Counter(r.get("acceptance_clock_bucket") for r in rows if r.get("acceptance_clock_bucket"))
    waits = sorted(float(r["daily_bar_signal_open_wait_minutes"]) for r in rows if r.get("daily_bar_signal_open_wait_minutes") is not None)
    role_coverage = {}
    for role in EXPECTED_ROLE_COUNTS:
        group = [r for r in rows if r.get("sample_role") == role]
        role_coverage[role] = {
            "sampled": len(group),
            "hash_matches": sum(r.get("response_sha256") == r.get("expected_submission_sha256") for r in group),
            "headers_passed": sum(r.get("header_status") == "PASS_SAME_DATE" for r in group),
            "status_counts": dict(Counter(r.get("header_status", "MISSING") for r in group)),
        }
    hashes = sum(r.get("response_sha256") == r.get("expected_submission_sha256") for r in rows)
    good = sum(r.get("header_status") == "PASS_SAME_DATE" for r in rows)
    mapped = sum(bool(r.get("conservative_daily_bar_entry_open_at_utc")) for r in rows)
    return {
        "selected_accessions": len(rows),
        "retrieved_submissions": sum(r.get("http_status") == 200 for r in rows),
        "submission_hash_matches": hashes,
        "acceptance_headers_passed": good,
        "mapped_daily_bar_entry_clocks": mapped,
        "status_counts": dict(status_counts),
        "acceptance_clock_buckets": dict(buckets),
        "role_coverage": role_coverage,
        "daily_bar_signal_open_wait_minutes": {
            "count": len(waits),
            "median": waits[len(waits)//2] if waits else None,
            "p90": waits[int(.9*(len(waits)-1))] if waits else None,
            "max": waits[-1] if waits else None,
        },
    }

def merge_recovery(prior, recovered):
    if recovered.get("accession") != TARGET_ACCESSION:
        raise ValueError("recovery_accession_mismatch")
    rows = [dict(r) for r in prior["filings"]]
    matches = [i for i, r in enumerate(rows) if r.get("accession") == TARGET_ACCESSION]
    if len(matches) != 1:
        raise ValueError("recovery_target_count_mismatch")
    i = matches[0]
    old = rows[i]
    if old.get("header_status") != "HTTP_ERROR" or old.get("http_status") != 502:
        raise ValueError("recovery_target_not_original_502")
    if recovered.get("expected_submission_sha256") != EXPECTED_TARGET_SUBMISSION_SHA256:
        raise ValueError("recovery_expected_hash_mismatch")
    if recovered.get("sample_role") != old.get("sample_role"):
        raise ValueError("recovery_role_mismatch")
    rows[i] = dict(recovered)
    rows[i]["prior_attempt"] = {
        "run_id": PRIOR_RUN_ID,
        "artifact_id": PRIOR_ARTIFACT_ID,
        "http_status": old.get("http_status"),
        "attempts": old.get("attempts"),
        "retrieval_started_utc": old.get("retrieval_started_utc"),
        "retrieval_received_utc": old.get("retrieval_received_utc"),
        "header_status": old.get("header_status"),
    }
    out = dict(prior)
    out["filings"] = rows
    out["coverage"] = summarize(rows)
    out["recovery"] = {
        "phase": "747A",
        "scope": "one accession only; no full-sample re-fetch",
        "prior_run_id": PRIOR_RUN_ID,
        "prior_artifact_id": PRIOR_ARTIFACT_ID,
        "prior_output_json_sha256": PRIOR_JSON_SHA256,
        "target_accession": TARGET_ACCESSION,
        "recovery_http_status": recovered.get("http_status"),
        "recovery_attempts": recovered.get("attempts"),
        "recovery_header_status": recovered.get("header_status"),
    }
    out["generated_utc"] = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    c = dict(out.get("controls", {}))
    c["single_accession_recovery_only"] = True
    c["prior_partial_result_preserved"] = True
    out["controls"] = c
    coverage = out["coverage"]
    passed = (
        len(rows) == 620
        and coverage["retrieved_submissions"] == 620
        and coverage["submission_hash_matches"] == 620
        and coverage["acceptance_headers_passed"] == 620
        and coverage["mapped_daily_bar_entry_clocks"] == 620
        and out["calendar_audit"].get("status") == "PASS"
    )
    out["status"] = "PASS_PHASE747_ACCEPTANCE_AND_XNYS_MAPPING" if passed else "QUARANTINE_OR_PARTIAL_PHASE747"
    p747.validate_result(out)
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--live", action="store_true")
    ap.add_argument("--input", required=True, type=Path, help="immutable Phase 746 manifest")
    ap.add_argument("--prior", required=True, type=Path, help="metadata-only Phase 747 partial output")
    ap.add_argument("--output", required=True, type=Path)
    args = ap.parse_args()
    if not args.live:
        raise SystemExit("explicit --live required")
    manifest_raw = args.input.read_bytes()
    prior_raw = args.prior.read_bytes()
    manifest_digest = hashlib.sha256(manifest_raw).hexdigest()
    prior_digest = hashlib.sha256(prior_raw).hexdigest()
    manifest = json.loads(manifest_raw)
    prior = json.loads(prior_raw)
    target, source_row = validate_prior(prior, prior_digest, manifest, manifest_digest)
    from research.phase614_sec_13f_first_seen_capture import configure_sec_user_agent
    cal = xcals.get_calendar("XNYS", start="2001-01-01", end="2027-12-31")
    # Exactly one accession is passed to fetch_one; it performs at most three polite retries.
    recovered = p747.fetch_one(source_row, configure_sec_user_agent(), cal)
    out = merge_recovery(prior, recovered)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"phase": "747A", "status": out["status"], "recovery": out["recovery"], "coverage": out["coverage"]}, sort_keys=True), flush=True)
    if out["status"] != "PASS_PHASE747_ACCEPTANCE_AND_XNYS_MAPPING":
        raise SystemExit("Phase747A recovery remains partial; inspect metadata-only artifact")

if __name__ == "__main__":
    main()
