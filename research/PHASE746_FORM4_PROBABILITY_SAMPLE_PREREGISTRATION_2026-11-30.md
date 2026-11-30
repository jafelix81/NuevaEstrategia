# Phase 746 — SEC Form 4 probability-sample primary-source adjudication

**Preregistration date:** 2026-11-30  
**Status:** design frozen before live selection and primary-document retrieval.  
**Scope:** source-semantic classification only; no return or strategy test.

## Research question

Estimate the accession-level rate at which the full-history bulk bucket BUY_OPEN_MARKET_EXPLICIT is supported by a transaction-field-linked sentence in the original SEC Form 4 XML containing explicit purchase/acquisition and open/public-market wording. Separately estimate the same-sentence positive rate in three contrast buckets.

The estimand is textual source-semantic confirmation among Form 4 P/A accession groups. It is not actual exchange execution, discretionary intent, informed status, or investment alpha.

## Frozen population frame

- SEC Form 4 quarterly bulk archives: 2006Q1–2026Q3, 83 quarters.
- Source hashes must match the immutable Phase 714 catalog.
- Sampling unit: unique accession-level Form 4 P/A filing.
- Issuer CIKs are not deduplicated; repeated issuers remain in the accession-level target population.
- Candidate buckets are the Phase 717/733 classifications: BUY_OPEN_MARKET_EXPLICIT, BUY_WITHOUT_VENUE, PRIVATE_PURCHASE_CONTEXT, and MIXED_OR_AMBIGUOUS.

## Probability-sample design

A 256-bit seed was generated using an operating-system cryptographic random generator before the live sample was drawn and committed with this preregistration. Seed SHA-256 commitment:

84902fd636bd025069d964f7ef9de14655bfef82b76268e5d2378b7be5afa2c9

Four calendar strata are fixed in advance: 2006–2010, 2011–2015, 2016–2020, and 2021–2026. Within each role and time stratum, filings are ranked by SHA-256(seed | role | stratum | accession), then the first n_h are selected. This implements stratified simple random sampling without replacement, with known inclusion probability n_h/N_h and sampling weight N_h/n_h.

| Role | Bulk bucket | Target sample | Minimum per nonempty time stratum |
|---|---|---:|---:|
| Positive lexical cohort | BUY_OPEN_MARKET_EXPLICIT | 300 | 20 |
| Control | BUY_WITHOUT_VENUE | 120 | 10 |
| Control | PRIVATE_PURCHASE_CONTEXT | 100 | 10 |
| Control | MIXED_OR_AMBIGUOUS | 100 | 10 |
| **Maximum total** | | **620** | |

If a stratum contains fewer observations than its allocation, it is censused. Remaining allocation is distributed proportionally to remaining stratum capacity using largest-remainder rounding. No post-result substitutions are allowed.

## Estimation and missing-document treatment

For each role, calculate a stratified, finite-population-corrected estimate using N_h, n_h, and the observed binary same-sentence outcome. Report a design-based normal-approximation 95% interval. Any fetch/parse failure or bulk/primary quarantine is treated as missing, not silently classified negative.

To avoid an unverified missing-at-random assumption, report worst-case nonresponse bounds:
- Lower bound: every missing/quarantined sampled filing is non-positive.
- Upper bound: every missing/quarantined sampled filing is positive.

A point estimate is reported only if all sampled documents in that role are exactly reconciled. Otherwise only the lower/upper nonresponse bounds and the worst-case design-based interval are reported. The sampling unit is the filing accession; issuer repetitions are reported, not removed.

## Primary-source adjudication

Reuse the Phase 734 original EDGAR XML parser and sentence classifier. Require exact bulk/primary agreement on issuer CIK, P/A row count, transaction dates, transaction-field/footnote reference pairs, normalized footnote hashes, row bucket counts, and filing bucket. Any mismatch is quarantined.

Persist only accession-level metadata, hashes, timestamps, classifications, sampling probabilities/weights, and aggregate estimates. Do not persist raw XML, footnote/sentence text, reporting-owner names, transaction prices, or share quantities.

## Acceptance criteria

- All 83 archive hashes match Phase 714.
- At least 500 sampled filings are selected under the preregistered design.
- At least 95% of selected primary documents are retrieved and parsed.
- Zero bulk/primary mismatches among retrieved documents.
- Inclusion probabilities and weights are present and internally consistent for every sampled filing.
- Offline tests cover allocation, determinism, seed sensitivity, issuer non-deduplication, weights, and nonresponse bounds.

## Guardrails

No price/return data, event study, alpha test, chronological OOS, bootstrap, LOO, or holdout access. No inference of execution venue, discretion, informed status, or transaction-owner attribution. No signal promotion, no production or portfolio changes, no paid data. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.
