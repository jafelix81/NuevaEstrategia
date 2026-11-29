# Phase 715 — SEC Form 4 EDGAR acceptance-header PIT audit

**Date:** 2026-11-29  
**Status:** LIVE_SAMPLE_PENDING  
**Source:** SEC Insider Transactions bulk archives and original EDGAR complete-submission text  
**Prior coverage gate:** Phase 714 (83/83 quarterly archives, 2006Q1–2026Q3).

## Research question

Can the SEC acceptance timestamp be reproducibly recovered from original EDGAR submission headers for a deterministic, stratified sample of original Form 4 P/A accession events?

## Sampling design

- Reuse the six Phase 713 stratified quarters: 2006Q1, 2012Q1, 2023Q1, 2023Q2, 2025Q3 and 2026Q3.
- Select original Form 4 accessions only (`DOCUMENT_TYPE=4`) with at least one Table-I non-derivative `TRANS_FORM_TYPE=4`, `TRANS_CODE=P`, `TRANS_ACQUIRED_DISP_CD=A` row.
- Restrict only for feasibility to the immutable 335-symbol snapshot; this is a static exact-symbol intersection, not historical F80 membership.
- Deterministic SHA-256 ordering, at most one accession per symbol and ten accessions per quarter.
- Fetch the original SEC complete-submission text using issuer CIK and accession, then compare header accession, form type and filed-as-of date with the bulk archive.
- Parse `ACCEPTANCE-DATETIME` as Eastern time and convert to UTC. Retain response hashes and aggregate metadata only; no raw filings or owner details.

## Interpretation guardrails

SEC code P includes open-market **or private** purchases. The acceptance timestamp is not assumed to equal first public receipt. The coarse premarket/regular-hours/after-hours bucket is descriptive only; no XNYS next-session timestamp is computed in this phase.

No historical F80 membership, transaction-owner attribution or effective-dated security identity is inferred. No returns, alpha, OOS, bootstrap/LOO or holdout test.

## Live result

Pending the stratified SEC archive/header sample and metadata-only Actions artifact.

## Decision gates

- Preserve all six quarter archive hashes and the deterministic accession sample.
- Quarantine any HTTP failures, missing acceptance timestamps, or accession/form/filed-date mismatches; do not silently substitute other URLs or current ticker mappings.
- A complete header match is evidence of EDGAR acceptance-time recoverability, not proof of first public receipt or an executable timestamp.
- F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen; no production changes; data spend USD 0.

## Sources

- SEC Insider Transactions Data Sets: https://www.sec.gov/data-research/sec-markets-data/insider-transactions-data-sets
- SEC filing archive: https://www.sec.gov/Archives/edgar/data/
- Phase 713: [six-quarter Form 4 bulk audit](PHASE713_SEC_FORM4_BULK_SIX_QUARTER_AUDIT_2026-11-29.md)
- Phase 714: [83-quarter archive census](PHASE714_SEC_FORM4_FULL_QUARTER_ARCHIVE_CENSUS_2026-11-29.md)
