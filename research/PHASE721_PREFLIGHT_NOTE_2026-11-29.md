# Phase 721 preflight — precision-aware Form 4 primary-source reconciliation

Date: 2026-11-29

## Why this phase exists

Phase 718 parsed all 170 deterministic sample filings and matched issuer CIK and reporting-owner counts 170/170. Phase 719 then rechecked the 67-accession union of row-fingerprint and footnote-reference residuals. The latest post-correction Phase 719 run retrieved and parsed 67/67 documents, matched issuer CIK and owner counts 67/67, and matched mapped footnote field/ID multisets 67/67.

The remaining 54 exact row-fingerprint mismatches are concentrated in numeric fields: 50 accessions show a price multiset mismatch and eight show a shares mismatch. Across all 131 non-numeric-key groups, price and shares distributions match at two-decimal rounding (131/131 groups for each field). The maximum sorted absolute difference is 0.005. This is consistent with the SEC bulk representation rounding values relative to the primary XML, but it is not full-precision row identity.

The prior exact footnote-reference comparison embedded the full row fingerprint, including the numeric fields. Therefore a price/share precision difference can cause a footnote reference to appear unmatched even when the same field and footnote ID occur on the same stable non-numeric row key. Phase 721 compares reference multisets by stable non-numeric row key, preserving multiplicity without pretending that duplicate-key rows have a unique transaction-level identity.

## Fixed sample

- 67 Phase 719 residual accessions, pinned to run 46315066924 / artifact 15331531668.
- Seven Phase 718 after-filing exact-match controls, bringing the sample to 74.
- Original Phase 718 stratum reasons are preserved exactly; residual/control membership is carried in separate manifest accession lists so deterministic sample reconstruction is not altered.
- All 15 Phase 718 after-filing-date accessions are included.
- The deterministic Phase 718 sample remains 170 accessions across the same 12 quarters.
- All 12 archive hashes must continue to match the Phase 714 catalog.

## Acceptance criteria

1. 74/74 primary filings retrieved and parsed.
2. 74/74 issuer CIK and reporting-owner-count matches.
3. 74/74 non-numeric row-key multiset matches.
4. 74/74 full row multisets match after explicit two-decimal normalization of shares and price.
5. 74/74 footnote reference multisets match when grouped by stable non-numeric row key, field and footnote ID.
6. 74/74 mapped footnote field/ID multisets match; zero XML-only or unmapped fields.
7. No accession-level classification bucket changes.
8. All 15/15 after-filing date counts and precision-aware row multisets reconcile.

Two-decimal equivalence is a representation reconciliation only; it is not full-precision identity, proof of transaction execution, or unique row attribution where duplicate stable keys exist.

## Guardrails

No raw submissions, XML, transaction values, footnote IDs/prose, remarks or reporting-owner names are persisted. No P-code inference, owner attribution for multi-owner filings, current-ticker lookback, or transaction-date-as-availability. Acceptance time remains distinct from first public receipt. No returns, alpha, chronological OOS, bootstrap/LOO or holdout test. No data purchase. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.


## Implementation corrections after first CI attempt

- The first synthetic rounding fixture straddled a half-cent boundary (12.345 versus 12.3441), so ROUND_HALF_UP correctly produced different cents. The test now uses 12.3449 versus 12.3441 to test sub-cent equivalence without crossing a rounding boundary.
- The first manifest draft mixed stratum labels into the deterministic Phase 718 sample-reason list and duplicated the seven controls. The corrected manifest preserves the original Phase 718 reasons exactly and stores the 67 residual / seven control accession sets separately. The live job failed before any SEC archive download on the invalid draft; no second live data pull was made for that failed manifest.
