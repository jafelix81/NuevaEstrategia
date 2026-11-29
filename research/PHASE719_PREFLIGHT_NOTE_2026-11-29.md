# Phase 719 preflight — Form 4 reconciliation residuals

Date: 2026-11-29

## Why this phase exists

The Phase 718 live artifact retrieved and parsed all 170 selected original Form 4 submissions, with 170/170 issuer CIK and reporting-owner-count matches. It reported 116/170 exact row-fingerprint matches and 114/170 exact field-footnote-reference matches. The accession-level buckets did not change.

Those two exact-match rates were not enough to diagnose the remaining differences. Phase 719 rechecks only the 67-accession union of the 54 row-fingerprint mismatches and 56 footnote-reference mismatches. The target list is pinned in `phase719_phase718_reconciliation_target_manifest_2026-11-29.json`; the selection is accession-level and de-duplicated.

## Corrections before the targeted rerun

1. Added field-by-field normalized multiset diagnostics for transaction date, code, acquired/disposed indicator, shares, price, security title and direct/indirect ownership. Only mismatch field names and counts are emitted; no transaction values are persisted.
2. Expanded the XML-to-bulk footnote map to the footnote-bearing fields documented for SEC `NONDERIV_TRANS`: security title, transaction date, deemed execution date, equity-swap indicator, timeliness, shares, price, acquired/disposed code, shares/value following transaction, and ownership nature.
3. Marked a footnote attached to XML `transactionCoding.transactionCode` as an XML-only field because the SEC `NONDERIV_TRANS` table definition has `TRANS_CODE` but no `TRANS_CODE_FN` column. It is not counted as an unexplained missing bulk field.
4. Separated date-anomaly confirmation from complete row identity. The original Phase 718 sample had 15/15 date-count matches between bulk and primary XML; only 8/15 also had exact full-row fingerprints. A date anomaly is now confirmed by matching the after-filing row count, while exact row identity remains a separate flag.

## Primary source

SEC, *Insider Transactions Data Sets*, table definitions for `NONDERIV_TRANS`:
https://www.sec.gov/files/insider_transactions_readme.pdf

The SEC documentation describes the bulk files as as-filed extracts and cautions that they may contain redundancies, inconsistencies and discrepancies relative to original filings. This is why primary-document reconciliation is required.

## Guardrails

- No owner names, raw XML, footnote prose, remarks or transaction values are persisted.
- No P-code observation is assumed to be an open-market execution.
- Footnote mentions remain context hypotheses, not proof of transaction venue or insider intent.
- Multiple-owner accessions remain at filing grain; no owner-to-transaction attribution is invented.
- Acceptance datetime is not treated as exact first public receipt.
- No returns, alpha, OOS, bootstrap, LOO or holdout analysis is run.
- `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.
- Data spend remains USD 0.

The first live diagnostic localized the 54 row-fingerprint mismatches to numeric fields: 50 accessions had a price-field multiset mismatch and 8 had a shares-field multiset mismatch; the other five fields matched in all 67 targeted accessions. It also found 32 footnote references attached to the `transactionCoding` container, which is not a `NONDERIV_TRANS` bulk footnote column. The parser now classifies that container as a known XML-only transaction field and adds within-non-numeric-key precision sensitivity diagnostics (rounding grids and sorted value-distribution differences, with no values persisted). The second live run rechecks the same 67 accessions against the same 12 hash-pinned archives. No signal is promoted in this phase.


## Mapping correction after Phase 720 field diagnosis

The prior diagnostic temporarily treated footnotes attached directly to `transactionCoding` as XML-only. Phase 720 showed that all 18 remaining accession-level reference mismatches were in bulk column `EQUITY_SWAP_TRANS_CD_FN` (32 bulk references, zero XML references under the old map). The SEC *EDGAR Ownership XML Technical Specification* explicitly maps the `transactionCoding` container and its `footnoteId` to Table I's Transaction Code column. The parser now maps the container and its children to `EQUITY_SWAP_TRANS_CD_FN`; the earlier XML-only classification is superseded and will be revalidated across all 67 accessions.


## Post-correction full-sample rerun

The parser now maps all `transactionCoding` footnote locations to `EQUITY_SWAP_TRANS_CD_FN`, consistent with the SEC XML technical specification. This live rerun rechecks all 67 Phase 718 residual accessions across the same 12 hash-pinned quarterly archives. Acceptance criterion: 67/67 primary parses, 12/12 archive hashes, zero unmapped XML footnote fields, and a fresh mapped field/ID reference match count.
