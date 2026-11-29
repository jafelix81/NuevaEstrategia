# Phase 714 — full SEC Form 3/4/5 quarterly archive coverage census

**Date:** 2026-11-29  
**Status:** LIVE_CENSUS_PENDING  
**Source:** SEC Insider Transactions Data Sets  
**Prior feasibility gate:** Phase 713 (six stratified quarters, 72.8 MB, core cohort integrity passed).

## Research question

Does the complete SEC-listed Form 3/4/5 quarterly archive history (expected 83 quarters, 2006Q1–2026Q3) provide sufficient continuous historical coverage to justify building an insider-purchase event panel, while preserving source hashes, schema eras, owner multiplicity, footnote coverage and strict point-in-time limits?

## Method

- Fetch the SEC official data-set listing once and hash the exact HTML snapshot.
- Extract all links matching the quarterly `*_form345.zip` archive pattern; require exactly 83 unique quarter URLs from 2006Q1 through 2026Q3.
- Download each archive once, one request per 1.1 seconds, verify ZIP integrity and record bytes/SHA-256.
- Reuse the Phase 713 parser to count original Form 4 Table-I P/A rows, amendments separately, exact-symbol intersection with the immutable 335-ticker snapshot, owner multiplicity, footnote references, AFF10B5ONE schema/value eras and core table-key/accession integrity.
- Retain aggregate metadata only. No raw filing XML, owner details or transaction rows are committed.

## Interpretation guardrails

SEC code P means open-market **or private** purchase. The bulk archive is an as-filed quarterly extract, not a PIT feed. FILING_DATE is date-only; acceptance/first-public timestamps require original EDGAR headers/indexes. Transaction rows lack a direct reporting-owner CIK and permanent effective-dated security identifier. Static exact-symbol overlap is not historical F80 membership.

## Live result

Pending the full 83-quarter Actions run and metadata-only artifact.

## Decision gates

- All 83 archives must be downloaded and hash-verified; any missing quarter or failed download keeps the census incomplete.
- Core SUBMISSION / REPORTINGOWNER / NONDERIV_TRANS schema, keys and accession joins must pass. OWNER_SIGNATURE duplicate-key warnings remain auxiliary and do not silently invalidate or repair the core cohort.
- No returns, alpha, chronological OOS, bootstrap/LOO or holdout testing in this phase.
- F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen; no production changes; data spend USD 0.

## Sources

- SEC data-set listing: https://www.sec.gov/data-research/sec-markets-data/insider-transactions-data-sets
- SEC readme: https://www.sec.gov/files/insider_transactions_readme.pdf
- Phase 713 six-quarter audit: https://github.com/jafelix81/NuevaEstrategia/blob/main/research/PHASE713_SEC_FORM4_BULK_SIX_QUARTER_AUDIT_2026-11-29.md
