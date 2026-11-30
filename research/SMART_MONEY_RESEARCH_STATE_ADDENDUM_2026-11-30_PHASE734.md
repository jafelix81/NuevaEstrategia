# Smart Money Research state addendum — Phase 734 (2026-11-30)

## Result

Phase 734 completed the sentence-level/context validation of the SEC Form 4 BUY_OPEN_MARKET_EXPLICIT lexical cohort.

- 12 immutable SEC quarterly archive hashes matched Phase 714.
- The sampled quarters contain 58,075 Form 4 P/A accessions and 740 lexical explicit buy/open-market candidates.
- 60/60 original EDGAR Form 4 submissions were retrieved; 60/60 reconciled exactly to the bulk dataset; zero quarantines, fetch/parse failures or unresolved transaction-footnote references.
- The sample comprised 12 prior Phase 733 positives, 24 additional positive-phrase filings (two per quarter) and 24 contrast controls (one BUY_WITHOUT_VENUE plus one PRIVATE_PURCHASE_CONTEXT or MIXED_OR_AMBIGUOUS per quarter).
- All 36 positive-phrase filings had at least one transaction-row-linked footnote sentence containing both purchase/acquisition and open/public-market language. None of the 24 contrast controls did.
- The sample is deterministic and stratified, not a random population sample. These results do not estimate the population precision/recall of all 740 candidates and do not prove venue, discretion, informed status or alpha.
- Three documents mentioned a 10b5-1/trading plan; zero carried the compensation-context flag. Plan mention does not establish automatic execution.
- The prior 12 examples contain one issuer CIK repeated across two quarters: 11 distinct CIKs. The 48 incremental positive/control filings are issuer-distinct and disjoint from the prior cohort; 59 distinct CIKs appear across all 60 documents.

## Reproducibility

- Final GitHub Actions run: https://github.com/jafelix81/NuevaEstrategia/actions/runs/46366228651
- Final metadata artifact: https://github.com/jafelix81/NuevaEstrategia/actions/runs/46366228651/artifacts/15353110153
- Artifact ZIP SHA-256: `2a0b335caa5c759762122cda011081242be3febc2a0c8cc21c615a0e84d78825`
- Offline regression: 79/79 passed.
- The manifest stores source hashes, row-level context labels/counts and hashes of positive sentence candidates; no raw XML, footnote text or reporting-owner names.

## Interpretation

This is a source-semantic quality result, not an economic signal. The lexical positive candidates survive a same-sentence check in this stratified cohort, while the contrast controls do not. No prices or forward returns were accessed, no public-availability clock was certified, no security-class or historical F80 membership was verified, and no event study/OOS/bootstrap/LOO/holdout test was run.

## Next gate

Resolve effective-dated issuer/security/class identity, historical F80 membership and conservative first-public-availability clocks. Only then test incremental information versus frozen LTM/F80 using identical exposure/costs and chronological OOS discipline.

Data spend: USD 0. No signal promoted. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.
