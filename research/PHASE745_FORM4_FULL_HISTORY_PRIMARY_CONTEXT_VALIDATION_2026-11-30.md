# Phase 745 — SEC Form 4 full-history primary-source sentence/context validation

**Date:** 2026-11-30  
**Status:** live full-history validation pending; no return test or signal.

## Research question

Phase 734 verified sentence-level purchase/open-market wording in a deterministic sample drawn from 12 quarters. Phase 745 tests whether that semantic result is stable across the complete 83-quarter Form 4 archive history (2006Q1–2026Q3), rather than assuming the selected 12-quarter sample represents the full history.

The question is limited: when a bulk-data filing is classified as BUY_OPEN_MARKET_EXPLICIT, does its original SEC Form 4 XML contain a transaction-field-linked footnote sentence with both purchase/acquisition and open/public-market wording? Contrast controls test whether the same sentence-level pattern appears in filings classified as buy-without-venue, private-purchase or mixed/ambiguous.

This is not a test of actual exchange execution, discretionary intent, informed status or return predictability.

## Frozen source and integrity controls

- Use the immutable Phase 714 83-quarter archive SHA-256 catalog.
- Require all 83 official SEC quarterly archives and exact hash agreement with Phase 714.
- Run the Phase 713 core integrity audit on each archive.
- Reuse the Phase 733 transaction-field footnote extraction and Phase 734 primary-XML sentence classifier.
- Retrieve original EDGAR Form 4 submissions only for the bounded sample.
- Raw archives, primary XML, footnote text, reporting-owner names, shares and prices are not persisted in the artifact.

The 335-symbol file remains only an input to the legacy archive-integrity routine. It is not historical F80 membership.

## Preregistered sample design

For each quarter, select at most three filings using deterministic SHA-256 ranking within the quarter and lexical bucket:

1. One BUY_OPEN_MARKET_EXPLICIT candidate, if present.
2. One BUY_WITHOUT_VENUE control, if present.
3. One PRIVATE_PURCHASE_CONTEXT or MIXED_OR_AMBIGUOUS control, alternating the preferred bucket by quarter and using the other only as a fallback.

The sample enforces distinct issuer CIKs within each quarter. Issuers may recur across quarters; those repeats are reported and are not treated as independent observations. Missing candidate buckets are recorded, not fabricated. The deterministic hash-ranked design is not a probability sample, so no population precision estimate or confidence interval is authorized.

## Primary-source reconciliation

Each sampled original submission is compared with the corresponding bulk record on issuer CIK, Form 4 P/A row count, transaction dates, transaction-field/footnote reference pairs, normalized footnote hashes, row-level bucket counts and filing-level bucket. Any mismatch remains quarantined.

The sentence classifier runs only on transaction-field-linked footnotes. It separately flags negation, conditional/future language, private-purchase context, open-market sales, Rule 10b5-1 mentions and compensation context. A sentence-level match is still a textual disclosure, not proof of venue or intent.

## Point-in-time and economic limits

- Filing date and EDGAR acceptance are not treated as exact first-public-receipt timestamps.
- No historical public-availability clock is certified by this phase.
- No transaction-to-individual-owner attribution is invented for multi-owner filings.
- No effective-dated security/class identity or historical F80 membership is inferred.
- No prices, forward returns, event study, alpha, chronological OOS, bootstrap, LOO or holdout data are accessed.
- F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen; data spend is USD 0.

## Acceptance criteria

- All 83 archive hashes match the Phase 714 catalog.
- Every selected accession is unique; issuer CIKs are unique within each quarter.
- At least 80% of requested primary documents are retrieved and parsed.
- Bulk/primary mismatches and retrieval failures are retained explicitly.
- No raw footnote text, sentence text, XML or reporting-owner names are persisted.
- Offline tests cover deterministic sampling, missing-bucket handling, issuer clustering and guardrails.

## Final result

Pending the live GitHub Actions run and metadata-only artifact. The result section will be updated from the completed run before integration.
