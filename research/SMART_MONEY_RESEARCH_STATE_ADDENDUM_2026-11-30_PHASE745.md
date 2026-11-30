# Smart Money Research State Addendum — 2026-11-30 (Phase 745)

## SEC Form 4 full-history primary-source sentence/context validation

Phase 745 completed the full 83-quarter (2006Q1–2026Q3) SEC Form 4 primary-source context audit.

- 83/83 SEC quarterly archive hashes matched the immutable Phase 714 catalog; 930,565,342 bytes processed.
- Original Form 4 P/A cohort: 393,127 accession-level groups and 809,273 transaction rows.
- Core integrity issues: 0. One auxiliary owner-signature warning per quarter remains quarantined; no signer-level inference.
- Full-history lexical buckets: 4,458 BUY_OPEN_MARKET_EXPLICIT; 68,404 BUY_WITHOUT_VENUE; 22 MARKET_MENTION_AMBIGUOUS; 6,073 MIXED_OR_AMBIGUOUS; 1,199 PRIVATE_PURCHASE_CONTEXT; 34 SELL_OR_DISPOSAL_CONTEXT; 26,947 OTHER_TRANSACTION_FOOTNOTE; 285,990 NO_TRANSACTION_FOOTNOTE_REFERENCE.
- Deterministic quarter-stratified sample: 249 filings (83 per role), 216 distinct issuer CIKs and 33 cross-quarter issuer repeats; issuer CIKs are unique within each quarter. This is not a probability sample and cannot estimate population precision.
- 248/249 original documents reconciled exactly with bulk; zero mismatches/quarantines. One BUY_WITHOUT_VENUE control failed retrieval/parse: accession 0001209191-24-001957 (2024Q1); failure cause not established in the compact artifact.
- Positive lexical sample: 79/83 retrieved documents contained a transaction-field-linked sentence with explicit purchase/acquisition and open/public-market wording; 2 were conditional/future and 2 other transaction-footnote context. Controls: 0/165 successfully retrieved buy-without-venue/private-or-mixed controls contained the same-sentence positive pattern.
- The 79/83 figure is a result for a deterministic sample only, not population precision. Same-sentence wording does not prove exchange execution, discretion or informed trading.
- 20 plan-context and 2 compensation-context documents. No raw XML, footnote text, owner names, shares or prices persisted.

Live run [46420344836](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46420344836) passed both jobs; 88/88 offline tests passed. Metadata-only artifact [15378444362](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46420344836/artifacts/15378444362), ZIP SHA-256 `cb65d544841f05f241b3ab7b7018ce6a74fc5f583aeba374b8e41a78d4f86cf7`; inner manifest SHA-256 `08bfc616b8326602dcf30e3bd6f116a40ce3284c622239a4903e1179de6cb69a`.

**Disposition:** source-semantics validation only. No historical public-availability clock, transaction-owner mapping, effective-dated security identity or historical F80 membership certified. No prices/returns, event study, alpha, chronological OOS, bootstrap, LOO or holdout. No signal promoted, no paid data, no production changes. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.

Next: use a true probability sample or broader/census adjudication to estimate classifier error; resolve owner attribution and effective-dated issuer/security identity and historical F80 membership; establish conservative public-availability clocks from prospective first-seen evidence. Only then evaluate incremental information versus frozen LTM/F80.
