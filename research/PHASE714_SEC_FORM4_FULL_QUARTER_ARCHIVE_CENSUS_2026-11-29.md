# Phase 714 — full SEC Form 3/4/5 quarterly archive coverage census

**Date:** 2026-11-29  
**Status:** PASS_83_QUARTER_CENSUS_AUXILIARY_WARNINGS  
**Source:** SEC Insider Transactions Data Sets  
**Prior feasibility gate:** Phase 713 (six stratified quarters, 72.8 MB, core cohort integrity passed).

## Research question

Does the complete SEC-listed Form 3/4/5 quarterly archive history (2006Q1–2026Q3) provide sufficient continuous historical coverage to justify building an insider-purchase event panel, while preserving source hashes, schema eras, owner multiplicity, footnote coverage and strict point-in-time limits?

## Live census result

The official SEC listing contained exactly **83 unique quarterly archives**, from 2006Q1 through 2026Q3. All 83 were downloaded once, ZIP integrity was verified, and no download failed.

- Archive bytes: **930,565,342** (930.57 MB decimal).
- Core-integrity passes: **83/83**.
- Core quarantines: **0**.
- Download failures: **0**.
- Footnote references: **355,718**, all resolved; zero unresolved.
- Original Form 4 Table-I P/A candidate rows: **809,273**.
- Quarterly-summed accession events containing at least one such row: **393,127**.
- Multi-owner candidate accessions: **37,982** (**9.6615%**); these remain unattributed at transaction-owner level.
- Exact-symbol matches to the frozen 335-symbol snapshot: **13,709 rows (1.6940%)**. This is a static symbol intersection, not historical F80 membership.
- Phase 271 anchor counts reproduced exactly: **2012Q1 = 6,702** and **2026Q3 = 5,007** P/A rows.

The official listing snapshot was 131,285 bytes, HTTP 200, SHA-256 `92601e4a333d25ec09ee675b7db6e18af851a2a6065513071e908a0aaa4a1e40`.

## Auxiliary warning disposition

All 83 quarters carry auxiliary `OWNER_SIGNATURE` duplicate-key warnings; this does **not** invalidate the core SUBMISSION / REPORTINGOWNER / NONDERIV_TRANS cohort.

Quarterly-summed auxiliary diagnostics:
- Duplicate-key rows: **15,834**.
- Affected accessions: **5,515**.
- Duplicate-key groups with multiple signature dates: **83**.
- Duplicate-key groups with same-date-only observations: **5,731**.

No OWNER_SIGNATURE records were silently deduplicated, selected or repaired. These warnings are retained as a separate auxiliary issue and do not contaminate transaction counts.

## Schema and interpretation guardrails

- `AFF10B5ONE` is absent in **68** quarters and present in **15** quarters (2023Q1–2026Q3). An absent or blank field is not treated as FALSE.
- SEC transaction code **P** covers open-market **or private** purchases. P/A rows are candidate acquisitions, not proof of exchange execution, discretionary intent, or informed trading.
- The bulk archive is an as-filed quarterly extract, not a point-in-time feed. `FILING_DATE` is date-only.
- Acceptance datetime and first-public receipt remain uncertified; original EDGAR headers/indexes are required.
- Transaction rows do not directly provide a certified reporting-owner CIK link or a permanent effective-dated security identifier.
- Static symbol overlap is not historical F80 membership.
- Amendments are not treated as new trades.

## Reproducibility and Actions

- Live census: [Run 46263548782](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46263548782), both jobs successful.
- PR regression: [Run 46263585364](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46263585364), offline regression successful; live job correctly skipped to avoid duplicate SEC downloads.
- Metadata-only artifact: [15311595254](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46263548782/artifacts/15311595254).
- Artifact ZIP SHA-256: `c8689254837205a8ccd767b4338a4b35b3598ece039901631f97194abd2b313f`.
- The artifact JSON records every quarter's URL, ZIP size and SHA-256, table counts, core-integrity results, candidate cohort metrics and auxiliary warnings. Raw ZIPs, filing XML, owner details and transaction rows were not committed.
- PR #283 was based on `f1598f3e683c909a70ba270ea16c53d4119544ed`; main advanced by one unrelated Form 144 capture commit (`e57dec60960591b3c874d6be977867d78550ceb8`). GitHub reports the PR mergeable with a clean merge base and no conflicts.

## Decision

The SEC bulk archive passes the historical-coverage and core-integrity feasibility gate for further Form 4 research. It is **not yet an admissible predictive signal**.

Next work must build a filing-level event panel using original EDGAR acceptance timestamps and first-public availability; resolve transaction-to-owner attribution for multi-owner filings; distinguish open-market from private purchases using footnotes and original filings; map securities through an effective-dated security master; and verify historical F80 membership. Only then can the signal be compared with frozen LTM/F80 using chronological validation and identical exposure/cost assumptions.

No returns, alpha, chronological OOS, bootstrap/LOO or holdout test was performed in this phase. No signal was promoted, no production code changed, data spend was USD 0, and `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.
