# Phase 721 — SEC Form 4 precision-aware bulk-to-primary reconciliation

Date: 2026-11-29

## Disposition

**PASS — the full deterministic Phase 718 sample of 170 accessions is now reconciled against original SEC ownership XML under explicit precision-aware rules.** This is a source-integrity milestone, not an economic signal or alpha result.

## Why this phase was required

Phase 718 retrieved and parsed 170/170 primary submissions, with issuer CIK and reporting-owner counts matching 170/170. However, its exact full-row fingerprint matched only 116/170 and its exact footnote-reference fingerprint matched 114/170.

Phase 719 rechecked the 67-accession union of prior row and footnote residuals. It found that the remaining row differences were concentrated in numeric representation: price mismatches in 50 accessions and share mismatches in eight. Across 131 non-numeric-key groups, price and shares distributions matched at two decimal places; maximum sorted absolute difference was 0.005. Phase 720 also corrected the bulk-field mapping for transaction-code footnote references.

A full fingerprint that includes price and shares can make otherwise identical footnote references appear unmatched. Phase 721 therefore compares (a) stable non-numeric row keys, (b) multiplicity-preserving row multisets after explicit two-decimal normalization of shares and price, and (c) footnote references grouped by stable non-numeric key, bulk field and footnote ID. This is representation reconciliation only; it is not full-precision equality or unique transaction attribution where duplicate stable keys exist.

## Live evidence

- GitHub Actions live run: [46316078498](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46316078498)
- Artifact: [15330979582](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46316078498/artifacts/15330979582)
- Artifact ZIP SHA-256: `322ec07060ffefdf79c6637d7f24759f1b984691837d891bf783408b9eb93a7c`
- Extracted JSON SHA-256: `4e71f5cade8052755f244e3ce57e5409dfe39988a25c92963949c1e23bf8498`
- Offline regression: 105 tests passed.
- Both `offline-regression` and `live-precision-aware-reconciliation` jobs succeeded.
- Twelve source archives (162,130,840 bytes) were re-downloaded and all 12 SHA-256 hashes matched the Phase 714 catalog.

## Results

| Check | Result |
|---|---:|
| Deterministic Phase 718 sample reconstructed | 170/170 |
| Phase 721 primary filings retrieved and parsed | 74/74 |
| Issuer CIK matches | 74/74 |
| Reporting-owner count matches | 74/74 |
| Stable non-numeric row-key multisets | 74/74 |
| Row multisets after explicit 2dp normalization | 74/74 |
| Stable-key footnote reference multisets | 74/74 |
| Mapped footnote field/ID multisets | 74/74 |
| Unmapped XML-only / XML footnote fields | 0 |
| Accession classification bucket changes | 0 |
| After-filing-date targets | 15/15 |
| After-filing row counts and 2dp row multisets | 15/15 |
| Exact full fingerprints within the 74 rechecked targets | 20/74 |
| Maximum sorted absolute price/share difference | 0.005 |

The 74 targets comprise the 67 Phase 719 residual accessions plus seven prior exact-match after-filing controls. The 54 prior row-fingerprint residuals now reconcile under the explicit two-decimal representation rule; the remaining 20 rechecked targets also retain exact full fingerprints. Combined with the 96 Phase 718 accessions outside the residual/control target union that already had exact row and footnote matches, the 170-accession sample is reconciled under the documented comparator rules.

All 15 after-filing-date targets contain 25 P/A rows in total. Their date counts and row multisets match the original XML after the same two-decimal numeric normalization. This establishes that these dates are present in the primary source and are not bulk-only artifacts. It does **not** explain their legal or economic semantics, establish execution after filing, or make transaction date a public-availability timestamp. A focused semantic adjudication remains necessary.

Within the 74 rechecked filings, primary XML contained textual mentions of open-market context/transaction fields in 2/8 cases respectively, private-purchase context/transaction fields in 1/7 cases respectively, and open-market wording in remarks in one case. These are keyword mentions only, not proof of venue, execution, discretion or informed intent.

## Guardrails and interpretation

- Two-decimal equivalence is not full-precision identity.
- Stable-key footnote reconciliation preserves multiplicity but does not uniquely attribute duplicate-key rows to a transaction or reporting owner.
- P-code remains open-market **or private** purchase, not proof of exchange execution.
- Footnote/remarks mentions are not treated as truth, polarity or intent.
- Transaction date is not used as public availability; EDGAR acceptance is not treated as exact first public receipt.
- Multi-owner transactions are not attributed to individual owners.
- No historical F80 membership is inferred from current symbols.
- No returns, alpha, chronological OOS, bootstrap/LOO or holdout test was run.
- No signal was promoted; no production or strategy settings changed; data spend USD 0.

## Next gate

Investigate the 15 primary-source-confirmed after-filing-date cases and 25 rows to understand the date semantics and document context. In parallel, prioritize effective-dated security identity and historical F80 membership before expanding Form 4 backfills. Only after these gates should an insider feature panel be tested against frozen LTM/F80.

`F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.
