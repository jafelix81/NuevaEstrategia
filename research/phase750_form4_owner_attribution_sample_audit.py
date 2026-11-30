#!/usr/bin/env python3
"""Phase 750: probability-sample Form 4 owner-breadth and explicit footnote-link audit.

The second-stage sample is selected from the frozen Phase 746 probability sample.
It measures filing-grain single-owner eligibility and screens only transaction-linked
footnotes for exact reporting-owner name/CIK mentions. Candidate mentions are never
auto-promoted to transaction-owner attribution.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import time
import unicodedata
import urllib.request
import zipfile
import io
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse
from xml.etree import ElementTree as ET

from research.phase614_sec_13f_first_seen_capture import configure_sec_user_agent
from research import phase749_form4_v55_owner_link_xsd_audit as p749

PHASE = 750
PHASE746_RUN_ID = 46478165613
PHASE746_ARTIFACT_ID = 15407438094
PHASE746_ARTIFACT_NAME = "phase746-form4-probability-sample-primary-adjudication"
PHASE746_MANIFEST_SHA256 = "722b7241aca21eb53f7ec4987318c31372955e40b6701a3d91e6e5134e92cb52"

# OS-CSPRNG seed generated before this preregistration commit. Do not change.
SEED = "25e0047b31d51ba71fbf740a31319a0ab18af37de332f4ceb2598c04f6ed89e2"
SEED_SHA256 = hashlib.sha256(SEED.encode("ascii")).hexdigest()
EXPECTED_SEED_SHA256 = "c758a87dda7340fbb6f3733041691ed792262907efc2dd14f938dbcb573feee1"

TIME_BANDS = ("2006-2010", "2011-2015", "2016-2020", "2021-2026")
TARGET_PER_STRATUM = 25
EXPECTED_PHASE746_N = {
    "2006-2010": 47,
    "2011-2015": 76,
    "2016-2020": 73,
    "2021-2026": 104,
}
EXPECTED_POPULATION_N = {
    "2006-2010": 548,
    "2011-2015": 1128,
    "2016-2020": 1084,
    "2021-2026": 1698,
}
EXPECTED_TOTAL_POPULATION = 4458
EXPECTED_PHASE746_POSITIVE_SAMPLE = 300
EXPECTED_PHASE746_ROLE_COUNTS = {
    "POSITIVE_OPEN_MARKET_LEXICAL": 300,
    "CONTROL_BUY_WITHOUT_VENUE": 120,
    "CONTROL_PRIVATE_PURCHASE": 100,
    "CONTROL_MIXED_AMBIGUOUS": 100,
}
EXACT_STATUS = "MATCH_BULK_AND_PRIMARY_XML"
SEC_V54_URL = "https://www.sec.gov/files/edgar/filer-information/specifications/ownershipxmltechspec-v5-4.zip"
SEC_V54_INDEX = "https://www.sec.gov/submit-filings/technical-specifications"
SEC_V54_EFFECTIVE_DATE = "2023-07-17"
V55_ZIP_SHA256 = "4c1e9fb1f2c4a8a4e3d6c70cb93b6d77130dcf0a9e588841e5797507db33c3e7"

def now_utc() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")

def sha256_bytes(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()

def local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]

def text_of(node: ET.Element) -> str:
    return " ".join(x.strip() for x in node.itertext() if x and x.strip())

def normalize_name(value: str) -> str:
    value = unicodedata.normalize("NFKD", value or "")
    value = "".join(ch for ch in value if not unicodedata.combining(ch))
    value = value.casefold()
    return re.sub(r"[^a-z0-9]+", " ", value).strip()

def normalize_cik(value: str) -> str:
    digits = re.sub(r"\D", "", value or "")
    return digits.lstrip("0") or "0"

def token_contains(haystack: str, needle: str) -> bool:
    if not needle:
        return False
    return f" {needle} " in f" {normalize_name(haystack)} "

def sample_rank(accession: str, stratum: str, seed: str = SEED) -> str:
    return hashlib.sha256("|".join((seed, stratum, accession)).encode("utf-8")).hexdigest()

def validate_phase746_manifest(manifest: dict, raw_sha256: str) -> None:
    if raw_sha256 != PHASE746_MANIFEST_SHA256:
        raise ValueError("phase746_manifest_sha256_mismatch")
    if manifest.get("phase") != 746 or manifest.get("status") != "PASS_PROBABILITY_SAMPLE_PRIMARY_ADJUDICATION":
        raise ValueError("phase746_manifest_not_accepted")
    rows = manifest.get("primary_results", [])
    if len(rows) != 620 or len({x.get("accession") for x in rows}) != 620:
        raise ValueError("phase746_manifest_sample_count_or_duplicate")
    roles = dict(Counter(x.get("sample_role") for x in rows))
    if roles != EXPECTED_PHASE746_ROLE_COUNTS:
        raise ValueError("phase746_role_counts_mismatch")
    positive = [x for x in rows if x.get("sample_role") == "POSITIVE_OPEN_MARKET_LEXICAL"]
    if len(positive) != EXPECTED_PHASE746_POSITIVE_SAMPLE:
        raise ValueError("phase746_positive_sample_count_mismatch")
    if any(x.get("primary_status") != EXACT_STATUS or x.get("primary_bulk_exact_match") is not True for x in positive):
        raise ValueError("phase746_positive_primary_reconciliation_not_exact")
    plan = manifest.get("sample_design", {}).get("role_plans", {}).get("POSITIVE_OPEN_MARKET_LEXICAL", {})
    if int(plan.get("population_total", -1)) != EXPECTED_TOTAL_POPULATION:
        raise ValueError("phase746_positive_population_mismatch")
    for band in TIME_BANDS:
        frame = plan.get("strata", {}).get(band, {})
        if int(frame.get("population_count", -1)) != EXPECTED_POPULATION_N[band]:
            raise ValueError(f"phase746_population_stratum_mismatch:{band}")
        if int(frame.get("sample_count", -1)) != EXPECTED_PHASE746_N[band]:
            raise ValueError(f"phase746_first_stage_sample_mismatch:{band}")

def load_phase746_manifest(path: Path) -> tuple[dict, str]:
    raw = path.read_bytes()
    digest = sha256_bytes(raw)
    return json.loads(raw.decode("utf-8")), digest

def select_nested_probability_sample(manifest: dict, target_per_stratum: int = TARGET_PER_STRATUM, seed: str = SEED) -> tuple[list[dict], dict]:
    if hashlib.sha256(seed.encode("ascii")).hexdigest() != EXPECTED_SEED_SHA256:
        raise ValueError("phase750_seed_commitment_mismatch")
    positive = [x for x in manifest["primary_results"] if x.get("sample_role") == "POSITIVE_OPEN_MARKET_LEXICAL"]
    selected = []
    plan = {}
    for band in TIME_BANDS:
        rows = [x for x in positive if x.get("sampling_stratum") == band]
        expected_n = EXPECTED_PHASE746_N[band]
        population_n = EXPECTED_POPULATION_N[band]
        if len(rows) != expected_n or target_per_stratum > len(rows):
            raise ValueError(f"phase750_nested_frame_mismatch:{band}")
        ranked = sorted(rows, key=lambda x: sample_rank(x["accession"], band, seed))
        chosen = ranked[:target_per_stratum]
        for row in chosen:
            url = row.get("primary_submission_url", "")
            parsed = urlparse(url)
            if parsed.scheme != "https" or parsed.netloc != "www.sec.gov" or "/Archives/edgar/data/" not in parsed.path:
                raise ValueError("invalid_phase746_sec_submission_url")
            expected_hash = row.get("primary_submission_sha256", "")
            if not re.fullmatch(r"[0-9a-f]{64}", expected_hash):
                raise ValueError("invalid_phase746_primary_hash")
            selected.append({
                "accession": row["accession"],
                "issuer_cik": row["issuer_cik"],
                "filing_date": row["filing_date"],
                "quarter": row["quarter"],
                "sample_stratum": band,
                "sample_role": row["sample_role"],
                "semantic_positive": int(row.get("same_sentence_positive_row_count", 0)) > 0,
                "same_sentence_positive_row_count": int(row.get("same_sentence_positive_row_count", 0)),
                "primary_submission_url": url,
                "expected_primary_submission_sha256": expected_hash,
                "phase746_sampling_rank_sha256": row.get("sampling_rank_sha256"),
                "phase750_sampling_rank_sha256": sample_rank(row["accession"], band, seed),
                "phase746_first_stage_n": expected_n,
                "phase750_second_stage_n": target_per_stratum,
                "population_stratum_n": population_n,
                "inclusion_probability": target_per_stratum / population_n,
                "sampling_weight": population_n / target_per_stratum,
            })
        plan[band] = {
            "population_count": population_n,
            "phase746_first_stage_sample_count": expected_n,
            "phase750_second_stage_sample_count": target_per_stratum,
            "unconditional_inclusion_probability": target_per_stratum / population_n,
            "sampling_weight": population_n / target_per_stratum,
            "selection_method": "independent_seeded_sha256_rank_subsample_of_phase746_stratified_SRSWOR",
        }
    accessions = [x["accession"] for x in selected]
    if len(selected) != target_per_stratum * len(TIME_BANDS) or len(accessions) != len(set(accessions)):
        raise ValueError("phase750_nested_sample_size_or_duplicate_failure")
    return selected, {
        "method": "two_stage_nested_stratified_SRSWOR",
        "target_population": "4,458 full-history lexical BUY_OPEN_MARKET_EXPLICIT Form 4 P/A accessions",
        "sampling_unit": "unique accession-level Form 4 P/A filing",
        "first_stage": "Phase 746 preregistered stratified SRSWOR, 300 of 4,458, four time strata",
        "second_stage": "independent committed SHA-256 rank subsample, 25 of each Phase 746 stratum sample",
        "unconditional_design": "nested uniform subsampling yields a stratified SRSWOR of 25 from each original population stratum",
        "seed": seed,
        "seed_sha256": hashlib.sha256(seed.encode("ascii")).hexdigest(),
        "seed_committed_before_live_selection": True,
        "issuer_deduplication": False,
        "selected_total": len(selected),
        "selected_by_stratum": {k: target_per_stratum for k in TIME_BANDS},
        "strata": plan,
    }

def extract_ownership_xml(submission: bytes) -> ET.Element:
    text = submission.decode("utf-8", errors="replace")
    blocks = re.findall(r"<XML>\s*(.*?)\s*</XML>", text, flags=re.IGNORECASE | re.DOTALL)
    for block in blocks:
        try:
            root = ET.fromstring(block.strip())
        except ET.ParseError:
            continue
        if local_name(root.tag) == "ownershipDocument":
            return root
    raise ValueError("ownership_document_xml_not_found_or_parse_failed")

def parse_owner_and_transaction_breadth(root: ET.Element) -> dict:
    owners = []
    for node in root.iter():
        if local_name(node.tag) != "reportingOwner":
            continue
        cik = ""
        name = ""
        for child in node.iter():
            tag = local_name(child.tag)
            if tag == "rptOwnerCik" and not cik:
                cik = text_of(child)
            elif tag == "rptOwnerName" and not name:
                name = text_of(child)
        if not name:
            parts = []
            for child in node.iter():
                tag = local_name(child.tag)
                if tag in {"rptOwnerFirstName", "rptOwnerMiddleName", "rptOwnerLastName", "rptOwnerSuffix"}:
                    value = text_of(child)
                    if value:
                        parts.append(value)
            name = " ".join(parts)
        owners.append({"cik": normalize_cik(cik), "name_norm": normalize_name(name), "has_cik": bool(cik), "has_name": bool(name)})

    owner_ciks = [x["cik"] for x in owners if x["has_cik"]]
    duplicate_owner_cik = len(owner_ciks) != len(set(owner_ciks))
    footnotes = {}
    for node in root.iter():
        if local_name(node.tag) == "footnote":
            footnote_id = node.attrib.get("id", "").strip()
            if footnote_id:
                footnotes[footnote_id] = text_of(node)

    transactions = []
    for tx in root.iter():
        if local_name(tx.tag) not in {"nonDerivativeTransaction", "derivativeTransaction"}:
            continue
        refs = set()
        for child in tx.iter():
            if local_name(child.tag) == "footnoteId":
                footnote_id = child.attrib.get("id", "").strip() or text_of(child)
                if footnote_id:
                    refs.add(footnote_id)
        linked_texts = [footnotes[x] for x in sorted(refs) if x in footnotes]
        name_matches = set()
        cik_matches = set()
        for idx, owner in enumerate(owners):
            for linked_text in linked_texts:
                if owner["name_norm"] and len(owner["name_norm"].split()) >= 2 and token_contains(linked_text, owner["name_norm"]):
                    name_matches.add(idx)
                if owner["has_cik"]:
                    cik = owner["cik"]
                    if cik and re.search(rf"(?<!\d)0*{re.escape(cik)}(?!\d)", linked_text):
                        cik_matches.add(idx)
        matched = name_matches | cik_matches
        transactions.append({
            "linked_footnote_count": len(refs),
            "resolved_linked_footnote_count": sum(1 for x in refs if x in footnotes),
            "name_match_owner_count": len(name_matches),
            "cik_match_owner_count": len(cik_matches),
            "unique_explicit_owner_candidate": len(matched) == 1,
            "ambiguous_explicit_owner_candidate": len(matched) > 1,
        })

    unique_candidates = sum(1 for x in transactions if x["unique_explicit_owner_candidate"] and len(owners) > 1)
    ambiguous_candidates = sum(1 for x in transactions if x["ambiguous_explicit_owner_candidate"])
    name_candidate_lines = sum(1 for x in transactions if x["name_match_owner_count"] > 0)
    cik_candidate_lines = sum(1 for x in transactions if x["cik_match_owner_count"] > 0)
    linked_lines = sum(1 for x in transactions if x["linked_footnote_count"] > 0)
    unresolved_refs = sum(max(0, x["linked_footnote_count"] - x["resolved_linked_footnote_count"]) for x in transactions)
    owner_count = len(owners)
    transaction_count = len(transactions)
    return {
        "schema_version": next((text_of(x) for x in root if local_name(x.tag) == "schemaVersion"), None),
        "reporting_owner_count": owner_count,
        "reporting_owner_blocks_missing_cik": sum(1 for x in owners if not x["has_cik"]),
        "reporting_owner_blocks_missing_name": sum(1 for x in owners if not x["has_name"]),
        "duplicate_reporting_owner_cik": duplicate_owner_cik,
        "transaction_line_count": transaction_count,
        "transaction_lines_with_footnote_references": linked_lines,
        "unresolved_transaction_footnote_reference_count": unresolved_refs,
        "single_owner_filing_grain_line_count": transaction_count if owner_count == 1 else 0,
        "single_owner_identified_filing_grain_line_count": transaction_count if owner_count == 1 and owners[0]["has_cik"] and not duplicate_owner_cik else 0,
        "multi_owner_quarantined_line_count": transaction_count if owner_count > 1 else 0,
        "no_owner_line_count": transaction_count if owner_count == 0 else 0,
        "multi_owner_unique_explicit_footnote_candidate_lines": unique_candidates,
        "ambiguous_explicit_footnote_candidate_lines": ambiguous_candidates,
        "owner_name_mention_candidate_lines": name_candidate_lines,
        "owner_cik_mention_candidate_lines": cik_candidate_lines,
        "owner_to_transaction_attribution_performed": False,
        "multi_owner_lines_admitted": False,
    }

def fetch_submission(url: str, expected_sha256: str, user_agent: str, attempts: int = 3) -> tuple[bytes | None, dict]:
    parsed = urlparse(url)
    if parsed.scheme != "https" or parsed.netloc != "www.sec.gov" or "/Archives/edgar/data/" not in parsed.path:
        return None, {"status": "INVALID_SOURCE_URL", "attempts": 0}
    last_status = None
    for attempt in range(1, attempts + 1):
        req = urllib.request.Request(
            url,
            headers={"User-Agent": user_agent, "Accept-Encoding": "identity", "Accept": "text/plain, */*"},
            method="GET",
        )
        try:
            with urllib.request.urlopen(req, timeout=35) as response:
                raw = response.read()
                status = response.status
            digest = sha256_bytes(raw)
            if status != 200:
                last_status = f"HTTP_{status}"
            elif digest != expected_sha256:
                return None, {"status": "SOURCE_HASH_MISMATCH", "attempts": attempt, "response_sha256": digest}
            else:
                return raw, {"status": "PASS_EXACT_SOURCE_HASH", "attempts": attempt, "response_sha256": digest}
        except Exception as exc:
            last_status = type(exc).__name__
        if attempt < attempts:
            time.sleep(attempt)
    return None, {"status": "FETCH_FAILED", "attempts": attempts, "last_error_type": last_status}

def binary_sample_variance(successes: int, sample_n: int) -> float:
    if sample_n <= 1:
        return 0.0
    p = successes / sample_n
    return sample_n / (sample_n - 1) * p * (1.0 - p)

def hypergeom_pmf(population_n: int, population_successes: int, sample_n: int, observed_successes: int) -> float:
    if observed_successes < 0 or observed_successes > sample_n:
        return 0.0
    if observed_successes > population_successes or sample_n - observed_successes > population_n - population_successes:
        return 0.0
    denominator = __import__("math").comb(population_n, sample_n)
    numerator = (
        __import__("math").comb(population_successes, observed_successes)
        * __import__("math").comb(population_n - population_successes, sample_n - observed_successes)
    )
    return numerator / denominator

def exact_hypergeom_equal_tail_bounds(population_n: int, sample_n: int, observed_successes: int, alpha: float) -> tuple[int, int]:
    """Invert hypergeometric tails for an exact finite-population confidence set."""
    from math import comb
    if not (0 <= observed_successes <= sample_n <= population_n):
        raise ValueError("invalid_hypergeometric_bounds_inputs")
    denominator = comb(population_n, sample_n)
    tail_alpha = alpha / 2.0
    lower_candidates = []
    upper_candidates = []
    for K in range(population_n + 1):
        lo = max(0, sample_n - (population_n - K))
        hi = min(sample_n, K)
        probs = []
        for x in range(lo, hi + 1):
            probs.append(
                comb(K, x) * comb(population_n - K, sample_n - x) / denominator
            )
        p_ge = sum(p for x, p in zip(range(lo, hi + 1), probs) if x >= observed_successes)
        p_le = sum(p for x, p in zip(range(lo, hi + 1), probs) if x <= observed_successes)
        if p_ge >= tail_alpha:
            lower_candidates.append(K)
        if p_le >= tail_alpha:
            upper_candidates.append(K)
    lower = min(lower_candidates) if lower_candidates else 0
    upper = max(upper_candidates) if upper_candidates else population_n
    return lower, upper

def design_estimate(rows: list[dict], outcome_key: str) -> dict:
    total_population = sum(EXPECTED_POPULATION_N.values())
    point = lower = upper = variance = 0.0
    missing_total = observed_total = success_total = 0
    by_stratum = {}
    alpha_per_stratum = 0.05 / len(TIME_BANDS)
    for band in TIME_BANDS:
        group = [x for x in rows if x.get("sample_stratum") == band]
        n = TARGET_PER_STRATUM
        N = EXPECTED_POPULATION_N[band]
        if len(group) != n:
            raise ValueError(f"phase750_estimate_sample_count_mismatch:{outcome_key}:{band}")
        observed = [x for x in group if x.get(outcome_key) is not None]
        missing = n - len(observed)
        successes = sum(1 for x in observed if bool(x.get(outcome_key)))
        lower_successes = successes
        upper_successes = successes + missing
        weight = N / total_population
        fpc = 1.0 - n / N
        lower_K, _ = exact_hypergeom_equal_tail_bounds(N, n, lower_successes, alpha_per_stratum)
        _, upper_K = exact_hypergeom_equal_tail_bounds(N, n, upper_successes, alpha_per_stratum)
        lower += lower_K / total_population
        upper += upper_K / total_population
        if missing == 0:
            p = successes / n
            point += weight * p
            variance += weight * weight * fpc * binary_sample_variance(successes, n) / n
        observed_total += len(observed)
        missing_total += missing
        success_total += successes
        by_stratum[band] = {
            "population_count": N,
            "sample_count": n,
            "observed_count": len(observed),
            "missing_count": missing,
            "success_count": successes,
            "nonresponse_lower_success_count": lower_successes,
            "nonresponse_upper_success_count": upper_successes,
            "exact_finite_population_lower_success_count": lower_K,
            "exact_finite_population_upper_success_count": upper_K,
            "finite_population_correction": fpc,
            "per_stratum_alpha_bonferroni": alpha_per_stratum,
        }
    se = variance ** 0.5
    return {
        "outcome": outcome_key,
        "population_count": total_population,
        "sample_count": TARGET_PER_STRATUM * len(TIME_BANDS),
        "observed_count": observed_total,
        "missing_count": missing_total,
        "success_count": success_total,
        "design_weighted_estimate": point if not missing_total else None,
        "design_standard_error": se if not missing_total else None,
        "exact_finite_population_95pct_bonferroni_lower_bound": lower,
        "exact_finite_population_95pct_bonferroni_upper_bound": upper,
        "confidence_method": "exact_hypergeometric_equal_tail_per_stratum_with_Bonferroni_across_four_strata",
        "nonresponse_method": "all missing are failures for lower bound and successes for upper bound",
        "variance_method": "stratified_SRSWOR_with_finite_population_correction",
        "strata": by_stratum,
    }

def audit_v54_schema(user_agent: str) -> dict:
    result = p749.download_zip(SEC_V54_URL, user_agent, max_attempts=3)
    analysis = result.get("analysis", {})
    complete = (
        result.get("status") == "DOWNLOADED_AND_CRC_VALID"
        and bool(result.get("xsd_files"))
        and not analysis.get("parse_errors")
    )
    return {
        "official_index": SEC_V54_INDEX,
        "official_effective_date": SEC_V54_EFFECTIVE_DATE,
        "url_from_current_sec_link_target": SEC_V54_URL,
        "status": result.get("status"),
        "complete": complete,
        "http_status": result.get("http_status"),
        "content_type": result.get("content_type"),
        "attempts": result.get("attempts"),
        "response_bytes": result.get("response_bytes"),
        "zip_sha256": result.get("zip_sha256"),
        "file_count": result.get("file_count"),
        "xsd_count": len(result.get("xsd_files", [])),
        "xsd_file_inventory": result.get("xsd_files", []),
        "analysis": analysis,
        "v55_comparison_reference": {
            "v55_zip_sha256": V55_ZIP_SHA256,
            "v55_xsd_count": 8,
            "v55_schema_owner_link_found": False,
            "comparison_status": "AGGREGATE_ONLY; v5.5 per-file hashes are retained in Phase 749 artifact",
        },
        "error": result.get("error"),
    }

def persist(result: dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")

def run_live(input_path: Path, output_path: Path) -> dict:
    manifest, digest = load_phase746_manifest(input_path)
    validate_phase746_manifest(manifest, digest)
    selected, sample_design = select_nested_probability_sample(manifest)
    user_agent = configure_sec_user_agent()
    result = {
        "phase": PHASE,
        "title": "SEC Form 4 single-owner filing-grain and explicit footnote-link probability sample",
        "status": "RUNNING",
        "generated_utc": now_utc(),
        "source": {
            "phase746_run_id": PHASE746_RUN_ID,
            "phase746_artifact_id": PHASE746_ARTIFACT_ID,
            "phase746_artifact_name": PHASE746_ARTIFACT_NAME,
            "phase746_manifest_sha256": digest,
            "phase746_positive_population": EXPECTED_TOTAL_POPULATION,
            "raw_filing_xml_persisted": False,
            "raw_footnote_text_persisted": False,
            "reporting_owner_names_persisted": False,
            "reporting_owner_ciks_persisted": False,
        },
        "sample_design": sample_design,
        "schema_v54_audit": {"status": "PENDING"},
        "selected_accessions": [
            {k: v for k, v in row.items() if k not in {"primary_submission_url", "expected_primary_submission_sha256"}}
            for row in selected
        ],
        "primary_results": [],
        "estimates": {},
        "guardrails": {
            "single_owner_used_only_at_filing_grain": True,
            "multi_owner_transaction_lines_remain_quarantined": True,
            "footnote_matches_are_candidates_not_assignments": True,
            "block_order_or_signature_order_used": False,
            "owner_names_or_ciks_persisted": False,
            "raw_footnote_text_persisted": False,
            "prices_or_returns_accessed": False,
            "event_study_or_alpha_tested": False,
            "chronological_oos_tested": False,
            "bootstrap_loo_tested": False,
            "holdout_used": False,
            "signal_promoted": False,
            "production_changed": False,
            "paid_data_spend_usd": 0,
            "f80_baseline_frozen": "F80_TOP20_PARTIAL50_BASELINE_C20",
        },
    }
    persist(result, output_path)
    for i, row in enumerate(selected, start=1):
        started = now_utc()
        raw, fetch_meta = fetch_submission(row["primary_submission_url"], row["expected_primary_submission_sha256"], user_agent)
        item = {
            "accession": row["accession"],
            "issuer_cik": row["issuer_cik"],
            "filing_date": row["filing_date"],
            "quarter": row["quarter"],
            "sample_stratum": row["sample_stratum"],
            "semantic_positive": row["semantic_positive"],
            "same_sentence_positive_row_count": row["same_sentence_positive_row_count"],
            "sampling_weight": row["sampling_weight"],
            "inclusion_probability": row["inclusion_probability"],
            "retrieval_started_utc": started,
            "retrieval_received_utc": now_utc(),
            **fetch_meta,
        }
        if raw is not None:
            try:
                root = extract_ownership_xml(raw)
                parsed = parse_owner_and_transaction_breadth(root)
                item.update(parsed)
                item["status"] = "PASS_EXACT_HASH_AND_OWNER_PARSE"
            except Exception as exc:
                item["status"] = "OWNER_XML_PARSE_FAILED"
                item["parse_error_type"] = type(exc).__name__
        else:
            item["status"] = fetch_meta.get("status", "FETCH_FAILED")
        result["primary_results"].append(item)
        result["generated_utc"] = now_utc()
        persist(result, output_path)
        if i < len(selected):
            time.sleep(0.15)

    for key in ("single_owner_filing_grain", "single_owner_identified_filing_grain", "multi_owner_filing", "semantic_positive", "semantic_positive_and_single_owner", "semantic_positive_and_single_owner_identified", "semantic_positive_and_multi_owner", "multi_owner_with_explicit_footnote_candidate"):
        for row in result["primary_results"]:
            if key == "semantic_positive":
                # This outcome is already adjudicated in the immutable Phase 746 sample;
                # it does not depend on a successful second-stage owner fetch.
                row[key] = bool(row.get("semantic_positive"))
            elif row.get("status") != "PASS_EXACT_HASH_AND_OWNER_PARSE":
                row[key] = None
            elif key == "single_owner_filing_grain":
                row[key] = int(row.get("reporting_owner_count", -1)) == 1 and int(row.get("transaction_line_count", 0)) > 0
            elif key == "single_owner_identified_filing_grain":
                row[key] = int(row.get("reporting_owner_count", -1)) == 1 and int(row.get("transaction_line_count", 0)) > 0 and int(row.get("reporting_owner_blocks_missing_cik", 1)) == 0 and not bool(row.get("duplicate_reporting_owner_cik"))
            elif key == "multi_owner_filing":
                row[key] = int(row.get("reporting_owner_count", -1)) > 1 and int(row.get("transaction_line_count", 0)) > 0
            elif key == "semantic_positive":
                row[key] = bool(row.get("semantic_positive"))
            elif key == "semantic_positive_and_single_owner":
                row[key] = bool(row.get("semantic_positive")) and int(row.get("reporting_owner_count", -1)) == 1 and int(row.get("transaction_line_count", 0)) > 0
            elif key == "semantic_positive_and_single_owner_identified":
                row[key] = bool(row.get("semantic_positive")) and int(row.get("reporting_owner_count", -1)) == 1 and int(row.get("transaction_line_count", 0)) > 0 and int(row.get("reporting_owner_blocks_missing_cik", 1)) == 0 and not bool(row.get("duplicate_reporting_owner_cik"))
            elif key == "semantic_positive_and_multi_owner":
                row[key] = bool(row.get("semantic_positive")) and int(row.get("reporting_owner_count", -1)) > 1 and int(row.get("transaction_line_count", 0)) > 0
            elif key == "multi_owner_with_explicit_footnote_candidate":
                row[key] = int(row.get("reporting_owner_count", -1)) > 1 and int(row.get("multi_owner_unique_explicit_footnote_candidate_lines", 0)) > 0
        result["estimates"][key] = design_estimate(result["primary_results"], key)

    result["schema_v54_audit"] = audit_v54_schema(user_agent)
    exact = sum(1 for x in result["primary_results"] if x.get("status") == "PASS_EXACT_HASH_AND_OWNER_PARSE")
    result["coverage"] = {
        "selected_total": len(selected),
        "primary_exact_hash_and_owner_parse": exact,
        "fetch_or_parse_incomplete": len(selected) - exact,
        "reporting_owner_count_distribution": dict(sorted(Counter(
            str(x.get("reporting_owner_count")) for x in result["primary_results"]
            if x.get("status") == "PASS_EXACT_HASH_AND_OWNER_PARSE"
        ).items())),
        "multi_owner_explicit_footnote_candidate_lines": sum(
            int(x.get("multi_owner_unique_explicit_footnote_candidate_lines", 0))
            for x in result["primary_results"] if x.get("status") == "PASS_EXACT_HASH_AND_OWNER_PARSE"
        ),
        "ambiguous_explicit_footnote_candidate_lines": sum(
            int(x.get("ambiguous_explicit_footnote_candidate_lines", 0))
            for x in result["primary_results"] if x.get("status") == "PASS_EXACT_HASH_AND_OWNER_PARSE"
        ),
        "owner_to_transaction_attribution_performed": False,
        "owner_name_match_method": "normalized_full_name_sequence_or_exact_CIK",
        "owner_name_match_order_sensitive": True,
        "footnote_candidate_assignments": 0,
    }
    all_exact = exact == len(selected)
    schema_ok = result["schema_v54_audit"].get("complete") is True
    result["status"] = "PASS_PHASE750_SOURCE_AND_OWNER_AUDIT" if all_exact and schema_ok else "INCOMPLETE_PHASE750_AUDIT"
    result["generated_utc"] = now_utc()
    persist(result, output_path)
    return result

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    if not args.live:
        raise SystemExit("explicit --live is required; offline tests do not make network requests")
    result = run_live(args.input, args.output)
    print(json.dumps({
        "phase": result["phase"],
        "status": result["status"],
        "coverage": result.get("coverage"),
        "estimates": {
            k: {
                "estimate": v.get("design_weighted_estimate"),
                "ci": v.get("normal_approximation_95pct_ci"),
                "missing": v.get("missing_count"),
            } for k, v in result.get("estimates", {}).items()
        },
        "v54": {
            "status": result["schema_v54_audit"].get("status"),
            "complete": result["schema_v54_audit"].get("complete"),
            "xsd_count": result["schema_v54_audit"].get("xsd_count"),
            "schema_owner_link_found": result["schema_v54_audit"].get("analysis", {}).get("schema_owner_link_found"),
        },
    }, sort_keys=True), flush=True)
    if result["status"] != "PASS_PHASE750_SOURCE_AND_OWNER_AUDIT":
        raise SystemExit("phase750_live_audit_incomplete; inspect partial metadata artifact")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
