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

## Final result — 2026-11-30

**Status:** PASS_FULL_HISTORY_PRIMARY_CONTEXT_VALIDATION; live validation complete.

### Full-history source and cohort

- All 83 quarterly SEC Form 4 archives from 2006Q1 through 2026Q3 matched the immutable Phase 714 SHA-256 catalog: **83/83 exact hashes**.
- Processed **930,565,342 bytes**. The original Form 4 P/A cohort contains **393,127 accession-level groups** and **809,273 transaction rows**.
- Core archive integrity issues: **0** across all quarters. Each quarter retained one auxiliary owner-signature warning; these warnings do not change the core cohort pass and signer-level attribution remains quarantined.
- Transaction-field footnote extraction used 155,212 references; no unresolved or ambiguous footnote-reference pairs were found in the selected primary documents.
- Full-history lexical buckets: 4,458 BUY_OPEN_MARKET_EXPLICIT; 68,404 BUY_WITHOUT_VENUE; 22 MARKET_MENTION_AMBIGUOUS; 6,073 MIXED_OR_AMBIGUOUS; 1,199 PRIVATE_PURCHASE_CONTEXT; 34 SELL_OR_DISPOSAL_CONTEXT; 26,947 OTHER_TRANSACTION_FOOTNOTE; 285,990 NO_TRANSACTION_FOOTNOTE_REFERENCE. These are source-text buckets, not venue truth.

### Primary-document sample

- Deterministic SHA-256-ranked, quarter-stratified sample: **249 filings**, up to three per quarter, one positive lexical candidate and two contrast controls per quarter.
- 83 positive lexical candidates, 83 buy-without-venue controls, and 83 private/mixed controls were selected.
- 216 distinct issuer CIKs appear in the full sample; 33 issuer repetitions occur across quarters. Issuers are distinct within each quarter.
- This is **not a probability sample**. No population precision estimate, confidence interval, or extrapolation to all 4,458 lexical candidates is authorized.
- **248/249** primary documents were retrieved, parsed, and reconciled exactly to bulk; zero bulk/primary mismatches or quarantines. One control retrieval/parse failure remains: accession 0001209191-24-001957 (2024Q1, BUY_WITHOUT_VENUE). The compact result does not establish the failure cause.
- Positive cohort: **79/83** retrieved positive lexical candidates contain a transaction-field-linked sentence with explicit purchase/acquisition and open/public-market wording; 2 were conditional/future context and 2 fell into other transaction-footnote context.
- Controls: **0/165** successfully retrieved control documents contained the same-sentence positive pattern (82 buy-without-venue and 83 private/mixed).
- The 79/83 result is a conditional validation rate for this deterministic sample only, not an estimate of classifier precision in the population. Same-sentence language still does not prove an exchange execution, discretionary intent, or informed trading.
- Plan-context mentions occurred in 20 documents; compensation-context mentions in 2. No reporting-owner-to-transaction attribution was invented.

### Reproducibility

- Immutable source commit for the frozen inputs: `954fc41acab845d08ce7b899efa9485c971509db`.
- Phase 714 archive-catalog SHA-256: `5cc655d020812e144594fcbaf2af860a81a34291af9f86e5a5e6fce6c288faad`.
- SEC listing snapshot request: 2026-11-30 12:37:15–12:37:16 UTC; response SHA-256 `e42643c5733e1a58541ec892669326cbd29ac779669568741660170f47cd886a`.
- Live Actions run [46420344836](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46420344836): offline-regression and live-primary-source-validation jobs both succeeded; **88/88 offline tests** passed.
- Metadata-only artifact [15378444362](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46420344836/artifacts/15378444362), ZIP SHA-256 `cb65d544841f05f241b3ab7b7018ce6a74fc5f583aeba374b8e41a78d4f86cf7`; inner manifest SHA-256 `08bfc616b8326602dcf30e3bd6f116a40ce3284c622239a4903e1179de6cb69a`. The artifact contains metadata and hashes only; no raw XML, footnote text, owner names, shares, or prices.

### Disposition and next gate

Phase 745 confirms that the sentence-context classifier is stable across a broad deterministic sample spanning the full 83-quarter history, while also exposing four positive-bucket false confirmations and one control retrieval failure. It does **not** establish population precision or economic predictiveness.

Before any return test: (1) design a true probability sample or adjudicate a broader/census cohort to estimate classifier error; (2) resolve transaction-to-owner attribution without inventing links; (3) build effective-dated issuer/security/class identity and historical F80 membership; and (4) establish conservative public-availability clocks from prospective first-seen evidence. Only then test incremental information versus frozen LTM/F80 with identical exposure and costs, chronological OOS, bootstrap and LOO.

No prices or forward returns were accessed. No event study, alpha test, chronological OOS, bootstrap, LOO, or holdout test was run. No signal promoted; no paid data; spend USD 0. No production or strategy changes. `F80_TOP20_PARTIAL50_BASELINE_C20` remains **FROZEN**.
