"""Phase 786: SEC CompanyFacts accession-clock feasibility primitives.

No strategy, return calculation, or signal admission lives in this module.
The parser is deliberately fail-closed: a fact is usable only when its exact
accession joins to an explicit timezone-aware EDGAR acceptance timestamp.
"""
from __future__ import annotations

from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
import json
import os
import re
import tempfile
from typing import Any


ACCESSION_RE = re.compile(r"^\\d{10}-\\d{2}-\\d{6}$")


def parse_utc(value: str, field: str) -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field}:missing_timestamp")
    raw = value.strip()
    if raw.endswith("Z"):
        raw = raw[:-1] + "+00:00"
    try:
        parsed = datetime.fromisoformat(raw)
    except ValueError as exc:
        raise ValueError(f"{field}:invalid_timestamp") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"{field}:explicit_timezone_required")
    return parsed.astimezone(timezone.utc)


def accession_acceptance_index(submissions: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """Build an accession -> acceptance clock index; conflicting duplicates fail."""
    recent = submissions.get("filings", {}).get("recent", {})
    required = ("accessionNumber", "acceptanceDateTime", "form", "filingDate")
    missing = [key for key in required if key not in recent]
    if missing:
        raise ValueError(f"submissions_missing_columns:{missing}")
    lengths = {len(recent[key]) for key in required}
    if len(lengths) != 1:
        raise ValueError("submissions_column_length_mismatch")
    index: dict[str, dict[str, Any]] = {}
    for accession, accepted, form, filed in zip(*(recent[key] for key in required)):
        if not isinstance(accession, str) or not ACCESSION_RE.fullmatch(accession):
            raise ValueError("invalid_submission_accession")
        clock = parse_utc(accepted, f"acceptanceDateTime:{accession}")
        row = {"accepted_at": clock, "form": str(form), "filed": str(filed)}
        prior = index.get(accession)
        if prior is not None and prior != row:
            raise ValueError(f"conflicting_submission_accession:{accession}")
        index[accession] = row
    return index


def extract_point_in_time_facts(
    companyfacts: dict[str, Any],
    submissions: dict[str, Any],
    asof: str,
) -> dict[str, Any]:
    """Return accession-linked facts known by asof, preserving all vintages.

    Unmatched/mismatched facts are quarantined. No fact is assigned availability
    from period end or filing date. Amended accessions remain separate rows.
    """
    cutoff = parse_utc(asof, "asof")
    acceptance = accession_acceptance_index(submissions)
    eligible: list[dict[str, Any]] = []
    quarantined: list[dict[str, Any]] = []
    facts = companyfacts.get("facts")
    if not isinstance(facts, dict):
        raise ValueError("companyfacts_missing_facts")
    cik = str(companyfacts.get("cik", ""))
    if not cik.isdigit():
        raise ValueError("companyfacts_missing_numeric_cik")

    for taxonomy, concepts in facts.items():
        if not isinstance(concepts, dict):
            continue
        for tag, concept in concepts.items():
            units = concept.get("units", {})
            if not isinstance(units, dict):
                continue
            for unit, observations in units.items():
                for obs in observations:
                    accession = obs.get("accn")
                    reason = None
                    submission = acceptance.get(accession) if isinstance(accession, str) else None
                    if submission is None:
                        reason = "ACCESSION_ACCEPTANCE_NOT_FOUND"
                    elif str(obs.get("form", "")) != submission["form"]:
                        reason = "FORM_MISMATCH"
                    elif str(obs.get("filed", "")) != submission["filed"]:
                        reason = "FILING_DATE_MISMATCH"
                    row = {
                        "cik": cik,
                        "taxonomy": taxonomy,
                        "tag": tag,
                        "unit": unit,
                        "value": obs.get("val"),
                        "start": obs.get("start"),
                        "end": obs.get("end"),
                        "form": obs.get("form"),
                        "filed": obs.get("filed"),
                        "fy": obs.get("fy"),
                        "fp": obs.get("fp"),
                        "frame": obs.get("frame"),
                        "accession": accession,
                    }
                    if reason:
                        quarantined.append({**row, "reason": reason})
                        continue
                    accepted_at = submission["accepted_at"]
                    if accepted_at > cutoff:
                        continue
                    eligible.append({**row, "accepted_at": accepted_at.isoformat().replace("+00:00", "Z")})

    eligible.sort(key=lambda x: (x["accepted_at"], x["accession"], x["taxonomy"], x["tag"], x["unit"], str(x["start"]), str(x["end"])))
    quarantined.sort(key=lambda x: (str(x.get("accession")), x["taxonomy"], x["tag"], x["unit"], x["reason"]))
    return {
        "cik": cik,
        "asof": cutoff.isoformat().replace("+00:00", "Z"),
        "eligible": eligible,
        "quarantined": quarantined,
        "eligible_count": len(eligible),
        "quarantined_count": len(quarantined),
    }


def write_immutable_snapshot(directory: str | Path, name: str, raw: bytes, headers: dict[str, str], received_at: str) -> dict[str, Any]:
    """Write exact response bytes and metadata without overwriting any prior file."""
    if not re.fullmatch(r"[A-Za-z0-9_.-]+", name):
        raise ValueError("unsafe_snapshot_name")
    received = parse_utc(received_at, "received_at")
    root = Path(directory)
    root.mkdir(parents=True, exist_ok=True)
    digest = sha256(raw).hexdigest()
    payload = {
        "name": name,
        "received_at": received.isoformat().replace("+00:00", "Z"),
        "sha256": digest,
        "byte_count": len(raw),
        "headers": {str(k).lower(): str(v) for k, v in headers.items()},
    }
    raw_path = root / f"{name}.{digest}.raw.json"
    meta_path = root / f"{name}.{digest}.metadata.json"
    # Exclusive creation prevents a retry from silently replacing evidence.
    for path, content in ((raw_path, raw), (meta_path, json.dumps(payload, sort_keys=True, indent=2).encode("utf-8"))):
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "wb") as handle:
            handle.write(content)
    return {"raw_path": str(raw_path), "metadata_path": str(meta_path), **payload}


def fetch_sec_json(url: str, user_agent: str, timeout: int = 30) -> tuple[bytes, dict[str, str], str]:
    """Single sequential SEC GET; requires an identified operator contact."""
    from urllib.request import Request, urlopen

    if not user_agent or "@" not in user_agent:
        raise ValueError("SEC_USER_AGENT_with_contact_email_required")
    if not url.startswith("https://data.sec.gov/"):
        raise ValueError("SEC_data_host_only")
    request = Request(url, headers={"User-Agent": user_agent, "Accept-Encoding": "gzip, deflate"})
    with urlopen(request, timeout=timeout) as response:
        raw = response.read()
        headers = dict(response.headers.items())
    received_at = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    return raw, headers, received_at
