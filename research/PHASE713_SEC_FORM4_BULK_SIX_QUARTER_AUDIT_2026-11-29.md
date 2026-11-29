# Phase 713 — SEC Insider Transactions six-quarter bulk-history audit

**Date:** 2026-11-29 UTC  
**Status:** LIVE_SAMPLE_PENDING  
**Source:** SEC Insider Transactions Data Sets; six immutable quarterly ZIPs  
**Control:** `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.

## Research question

Can the SEC's quarterly Form 3/4/5 bulk archives provide a reproducible, materially broader historical sample for the existing high-specificity Form 4 purchase hypothesis, while preserving the distinctions among transaction code, reporting owner, amendment vintage, security identity and public availability?

This is a source-feasibility and schema-integrity audit only. The primary cohort is original Form 4, Table I, `TRANS_FORM_TYPE=4`, `TRANS_CODE=P`, `TRANS_ACQUIRED_DISP_CD=A`. SEC defines P as open-market **or private** purchase; the cohort is not an open-market or discretionary-intent signal.

## Stratified archive sample

| Quarter | Purpose |
|---|---|
| 2006Q1 | Earliest available schema era |
| 2012Q1 | Reproduction anchor against Phase 271 |
| 2023Q1 | Pre-checkbox compliance boundary |
| 2023Q2 | Quarter straddling the 2023-04-01 Form 4/5 checkbox compliance date |
| 2025Q3 | Post-July-2025 archive update containing AFF10B5ONE |
| 2026Q3 | Latest archive listed by SEC at audit cutoff |

The six source URLs are taken from the SEC's official download table. The live workflow records exact ZIP bytes, SHA-256, response headers, member names, metadata-file hashes and all eight documented table schemas. Raw ZIPs and transaction rows are not committed.

## Integrity and cohort checks

For each archive, the audit:
- verifies ZIP integrity and hashes the exact bytes;
- checks the documented compound keys for SUBMISSION, REPORTINGOWNER, NONDERIV_TRANS, NONDERIV_HOLDING, DERIV_TRANS, DERIV_HOLDING, FOOTNOTES and OWNER_SIGNATURE when present;
- checks child-table accessions against SUBMISSION;
- counts original Form 4 P/A rows and Form 4/A P/A rows separately;
- measures exact-symbol overlap with the immutable 335-ticker snapshot, explicitly not historical F80 membership;
- counts reporting-owner multiplicity at accession grain without joining transactions many-to-many;
- reconciles transaction footnote references to the FOOTNOTES table;
- distinguishes AFF10B5ONE absent schema, blank/unknown, false and true;
- compares the 2012Q1 and 2026Q3 broad P/A row counts with Phase 271's 6,702 and 5,007 reference counts, reporting drift rather than silently forcing equality.

## Point-in-time and interpretation limits

The flattened SUBMISSION table has date-only FILING_DATE and no ACCEPTANCE-DATETIME. Acceptance must be joined from the original EDGAR filing index/header, and acceptance is still not exact first-public receipt. PERIOD_OF_REPORT and TRANS_DATE are not knowledge timestamps.

NONDERIV_TRANS does not contain RPTOWNERCIK. For multi-owner accessions, an accession-only join would multiply rows and fabricate owner-level attribution. Such accessions remain unassigned unless original XML/exhibits establish an explicit transaction-owner link.

The transaction table has SECURITY_TITLE but no permanent CUSIP/security identifier. ISSUERTRADINGSYMBOL is not an effective-dated share-class identity. The static 335-symbol intersection is only a coverage diagnostic.

AFF10B5ONE is a filing-level field, not a transaction-level label. Its absence in older schema eras is UNKNOWN, never false. Form 4/A records are amendments, not automatically new economic trades. The SEC warns that the bulk datasets are as-filed flattened extracts and may contain redundancies, inconsistencies and discrepancies; original filings remain authoritative.

## Live result

Pending execution of the isolated Phase 713 push workflow. The result manifest will record the six ZIP hashes, table row counts, schema differences, primary-key and accession-integrity checks, candidate counts, owner-count buckets, footnote-reference coverage, AFF10B5ONE field/value distributions, and static-symbol overlap.

## Decision gates

- A clean six-archive schema/key audit can promote the bulk source to a **historical candidate-census input**, not to strict PIT.
- Any duplicate keys, missing required fields or orphan accessions quarantine the affected archive/cohort.
- Phase 271 baseline drift is reported and investigated; no forced reconciliation.
- No returns, event study, alpha, chronological OOS, bootstrap/LOO or holdout test is authorized in this phase.
- No owner attribution, security identity, historical F80 membership or first-public-receipt certification is claimed.

## Sources

- SEC Insider Transactions Data Sets: https://www.sec.gov/data-research/sec-markets-data/insider-transactions-data-sets
- SEC Insider Transactions Data Sets readme: https://www.sec.gov/files/insider_transactions_readme.pdf
- SEC Accessing EDGAR Data / dissemination and index timing: https://www.sec.gov/search-filings/edgar-search-assistance/accessing-edgar-data
- SEC Form 4 instructions: https://www.sec.gov/about/forms/form4data.pdf

No paid data, vendor contact or license request. Data budget: USD 0.
