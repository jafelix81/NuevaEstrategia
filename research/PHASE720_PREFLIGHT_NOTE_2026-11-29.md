# Phase 720 preflight — mapped Form 4 footnote-reference residuals

Date: 2026-11-29

## Starting evidence from Phase 719

- Reconstructed the 170-accession Phase 718 deterministic sample from 12 quarterly archives; all 12 SHA-256 hashes matched the Phase 714 catalog.
- Re-fetched and parsed the 67-accession union of Phase 718 row and footnote-reference residuals: 67/67 primary documents parsed, issuer CIK 67/67, reporting-owner count 67/67.
- All 67 accessions had matching multisets for transaction date, transaction code, acquired/disposed indicator, security title and direct/indirect ownership.
- Numeric differences were confined to price and shares. Within 131 groups keyed by the five non-numeric fields, both price and shares distributions matched 131/131 groups after 2-decimal rounding; maximum sorted absolute difference was USD 0.005 for price and 0.005 shares. This is consistent with a two-decimal representation difference, not yet a claim about which file is canonical.
- The 32 footnote references attached to the `transactionCoding` XML container are now classified as known XML-only fields; they are not treated as unexplained bulk omissions. Unknown/unmapped XML field references are zero.
- 49/67 accessions had matching mapped footnote field/ID multisets; 18 remain.

## Phase 720 scope

Re-fetch only those 18 residual accessions, after reconstructing the same 170-row sample and verifying the same 12 quarterly archive hashes. For each remaining mismatch, report only:
- the `NONDERIV_TRANS` footnote column name,
- bulk and XML reference instance counts,
- bulk-extra and XML-extra instance counts.

Footnote IDs and footnote prose are not persisted. The target manifest is pinned to Phase 719 artifact 15330809396 and its verified SHA-256.

## Guardrails

- XML-only fields are not counted as bulk mismatches.
- Unknown fields are not silently ignored; any remaining unmapped field fails validation.
- No owner names, footnote IDs, footnote prose, raw XML, remarks or transaction values are persisted.
- No interpretation of P/A or footnote language as proof of market execution or informed intent.
- No alpha, returns, OOS, bootstrap, LOO or holdout analysis.
- `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.
- Data spend: USD 0.


## First live attempt correction

The first Phase 720 attempt verified all 11 target-containing quarterly archive hashes, then stopped before fetching any primary filing. The 18-target subset did not itself include 2012 Q1, but the deterministic Phase 718 sample does; reconstructing the full 170-row sample therefore requires all 12 quarters, not only quarters containing residual targets. The runner now always downloads and hash-checks all 12 Phase 718 sample quarters before selecting the 18 target accessions. No primary filing was fetched in the failed attempt.


## Mapping correction from the first Phase 720 diagnostic

The first 18-accession diagnostic found that every remaining mismatch was in `EQUITY_SWAP_TRANS_CD_FN`: 32 references existed in the bulk table but zero were attributed to the XML field under the previous parser. This was a mapping error, not an XML-only field. The SEC *EDGAR Ownership XML Technical Specification* maps the `transactionCoding` container and its `footnoteId` to Table I's Transaction Code column. The parser now maps `transactionCoding`, `transactionFormType`, `transactionCode` and `equitySwapInvolved` footnotes to `EQUITY_SWAP_TRANS_CD_FN`. The 18 accessions are retained as a fixed confirmation set; the next live run must show whether this resolves the mismatch.
