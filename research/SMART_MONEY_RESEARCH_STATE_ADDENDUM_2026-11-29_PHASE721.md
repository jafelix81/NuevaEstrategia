# Smart Money Research state addendum — Phase 721 (2026-11-29)

## Result

Phase 721 completed the precision-aware bulk-to-primary reconciliation of the deterministic 170-accession Phase 718 SEC Form 4 sample.

- Phase 718 initially parsed 170/170 original filings, but exact full-row and footnote fingerprints matched 116/170 and 114/170.
- Phase 719 rechecked the 67-accession union of residuals. The remaining numeric discrepancies were consistent with representation precision: maximum sorted absolute price/share difference 0.005; distributions matched at two decimals across 131 non-numeric-key groups.
- Phase 720 corrected the transaction-code footnote field mapping.
- Phase 721 rechecked 74 accessions (67 residuals + 7 after-filing controls) across 12 hash-pinned quarters. All 74 parsed; issuer CIK, reporting-owner count, stable non-numeric row keys, two-decimal row multisets, stable-key footnote references and mapped footnote field/ID multisets matched 74/74. Zero unmapped/XML-only fields and zero bucket changes.
- 20/74 rechecked targets retained exact full fingerprints; the 54 prior numeric residuals reconciled at explicit two-decimal normalization. The other 96 Phase 718 sample accessions were already exact row/footnote matches. The full 170-accession sample is therefore reconciled under these comparator rules.
- All 15 after-filing-date targets (25 P/A rows) matched primary XML on date counts and two-decimal row multisets. This confirms primary-source presence, not the legal/economic meaning of future-dated rows or public availability.
- Textual open-market/private mentions in the 74 primary filings remain descriptive keywords only.

## Evidence

- Live run [46316078498](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46316078498), artifact [15330979582](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46316078498/artifacts/15330979582).
- Artifact ZIP SHA-256: `322ec07060ffefdf79c6637d7f24759f1b984691837d891bf783408b9eb93a7c`.
- Extracted JSON SHA-256: `4e71f5cade8052755f244e3ce57e5409dfe39988a25c92963949c1e23bf8498`.
- Offline regression: 105 tests; live and offline jobs both succeeded.
- Report: [Phase 721](PHASE721_SEC_FORM4_PRECISION_AWARE_PRIMARY_RECONCILIATION_2026-11-29.md).

## Next gate

Adjudicate the 15 after-filing-date cases and 25 rows from original XML context, without assuming the date fields imply post-filing execution. Build effective-dated issuer/security/class/listing identity and historical F80 membership before expanding Form 4 event backfills or testing insider features.

No alpha/OOS/bootstrap/LOO result, no holdout use, no signal promotion, no production change, no paid data. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen; data spend USD 0.
