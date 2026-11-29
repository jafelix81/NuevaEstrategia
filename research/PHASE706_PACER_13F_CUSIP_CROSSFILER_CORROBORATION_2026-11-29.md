# Phase 706 — Pacer 13F CUSIP cross-filer corroboration census

**Date:** 2026-11-29  
**Status:** implementation and bounded live scan pending  
**Scope:** data-quality adjudication only; no security master or signal

## Objective

Phase 705 proved that 1,838 non-option-like CUSIP check-digit mismatches are present in Pacer's original SEC 13F XML filings. This phase extracts the 1,032 distinct as-filed CUSIPs / 1,038 issuer-class clusters and tests whether the check-digit-only candidate appears in other managers' 13F rows with the same issuer, class and report period.

Two SEC archives are scanned: 2018 Q1 as a historical cross-period reference and 2026 Jun–Aug for same-report-period cross-filer evidence. The actual filer identity comes from SUBMISSION.CIK, never the accession prefix.

## Interpretation limits

- A candidate is formed by replacing only the ninth check digit; it is a diagnostic string, not a correction.
- Same-archive cross-filer agreement is corroboration within one SEC source family, not independent issuer/security proof.
- Exact issuer/class string matching is intentionally strict. Aliases and corporate actions are not fuzzily resolved.
- 2018 matches are historical context only; they do not establish 2026 effective identity.
- No public-availability clock, historical F80 membership, returns, OOS, bootstrap, LOO or holdout test is performed.

## Reproducibility

The live workflow downloads the official SEC 2018 Q1 and 2026 Jun–Aug 13F datasets, records byte sizes and SHA-256 hashes, extracts Pacer's two verified accessions, then scans other filers for both as-filed and check-digit-only candidate CUSIPs. Source values and row multiplicity are preserved.

## Controls

No CUSIP repair, row deletion, deduplication, security-master mapping, ticker assignment, signal, production change, paid data or vendor contact. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.
