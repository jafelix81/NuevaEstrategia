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

The live run will decide whether the residual differences are explained by field-level normalization, schema omissions, row pairing or unresolved source discrepancies. The first live attempt revalidated all 12 source-archive hashes but stopped before primary-filing requests because the target rows lacked the deterministic sample-reason metadata required by the Phase 718 adjudicator. The runner now restores those reasons from the independently reconstructed 170-row sample and verifies them against the pinned manifest before fetching any primary filing. No signal is promoted in this phase.
