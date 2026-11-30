# Phase 734 — SEC Form 4 sentence-level purchase/open-market footnote context validation

**Audit date:** 2026-11-30  
**Base main HEAD:** `16ec1df1b2c0e8a6971557506aff394656126ece`  
**Status:** live primary-source validation pending; no return test or signal.

## 1. Preflight

- Reviewed the latest GitHub Actions runs, jobs, artifacts, branches, open PRs, Phase 733 report/manifest/script, and the master Smart Money Research state.
- Phase 733 PR #298 is merged. Its final live sample [46362566153](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46362566153) and metadata artifact [15351322192](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46362566153/artifacts/15351322192) remain the frozen basis for the 12 prior positive-phrase candidates.
- Phase 733 established 740 lexical BUY_OPEN_MARKET_EXPLICIT filings in its 12 sampled quarters, but its 12 positive examples were selected one per quarter and were not a representative precision sample.
- No prior workflow was active when Phase 734 was launched. The first Phase 734 live attempt exposed an archive-link list/dictionary interface mismatch; this was corrected and covered by a regression test.
- The second live attempt reached sample selection and exposed one repeated issuer CIK among the 12 prior Phase 733 positive filings (11 distinct CIKs). The selection rule was corrected to permit historical repeats in the prior cohort while keeping all 48 incremental validation/control issuers unique and disjoint from the prior cohort.

## 2. Research question

Does a transaction-field-linked Form 4 footnote contain an explicit purchase/open-market statement in the **same sentence**, or does the earlier lexical bucket combine separate, conditional, negated, private, sale-related or compensation-related context?

This is a semantic source-quality audit only. Same-sentence wording is not proof of an exchange execution, discretionary intent, informed status, or an actionable public-availability time.

## 3. Frozen sample design

The audit reuses the same 12 immutable SEC quarterly archives selected in Phase 733 (2006Q1–2026Q3), requiring exact Phase 714 archive SHA-256 matches and the Phase 713 core-integrity gate.

The 60-document cohort consists of:

- 12 prior Phase 733 positive-phrase filings, rechecked.
- 24 additional positive-phrase filings, two per quarter, selected by deterministic SHA-256 rank and issuer-distinct from the prior cohort.
- 24 contrast controls, two per quarter: one BUY_WITHOUT_VENUE filing and one PRIVATE_PURCHASE_CONTEXT or MIXED_OR_AMBIGUOUS filing.

The prior 12 contain one repeated issuer CIK across different quarters (11 distinct CIKs). The 48 incremental observations are selected with unique CIKs and no overlap with the prior cohort. This is a deterministic, stratified validation sample, not a random population sample.

## 4. Sentence/context method

Only footnotes linked to a P/A transaction row through a transaction-field reference are evaluated. Footnote text is processed in memory and is not persisted. The metadata-only output retains:

- accession, issuer CIK, as-reported symbol, quarter and filing date;
- bulk/primary source hashes and reconciliation status;
- sentence-level context labels and counts;
- SHA-256 hashes of positive sentence candidates, not the sentence text;
- separate 10b5-1/trading-plan and compensation-context flags;
- row-level direct/indirect ownership code where available, without owner-name attribution.

The classifier distinguishes same-sentence positive wording, negation, conditional/future language, private context, open-market sale, purchase and market references in separate sentences, purchase without venue, market without purchase, mixed context and unresolved references. Rule 10b5-1 and compensation mentions are context flags, not proof of discretion or non-discretion.

## 5. Point-in-time and universe limits

The archive sample does not certify historical first public receipt. Filing date, acceptance date and current research retrieval time are not substituted for first-seen availability. Effective-dated security-class identity and historical F80 membership remain unverified. The static 335-symbol file is not used as historical membership.

## 6. Research guardrails

No prices or forward returns are accessed. No event study, alpha, chronological OOS, bootstrap/LOO or holdout test is performed. No signal promotion, production change, universe/exposure/cost/parameter/capital/holding-period change or data purchase is permitted. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen. Data spend is USD 0.

## 7. Final live result

<badge>PASS_SENTENCE_CONTEXT_VALIDATION</badge>

Canonical final run: [GitHub Actions 46366228651](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46366228651)  
Metadata-only artifact: [15353110153](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46366228651/artifacts/15353110153)  
Artifact ZIP SHA-256: `2a0b335caa5c759762122cda011081242be3febc2a0c8cc21c615a0e84d78825`  
Offline regression: **79/79 tests passed**, including the Phase 713, 714, 717 and 733 regression suites.

### Source reconciliation

- All 12 selected quarterly archive hashes matched the immutable Phase 714 catalog.
- The sampled quarters contain 58,075 Form 4 P/A accessions and the Phase 733 lexical cohort counts are unchanged: 740 BUY_OPEN_MARKET_EXPLICIT, 9,397 BUY_WITHOUT_VENUE, 183 PRIVATE_PURCHASE_CONTEXT, 884 MIXED_OR_AMBIGUOUS, 2 ambiguous market mentions, 4 sell/disposal contexts, 3,965 other transaction-footnote contexts and 42,900 with no transaction-field footnote reference.
- **60/60** original EDGAR Form 4 submissions were retrieved and parsed; **60/60** matched the bulk dataset exactly on issuer CIK, P/A row count, transaction-date set, transaction-field/footnote reference pairs, footnote hashes, row-level bucket counts and filing-level bucket.
- Primary fetch/parse failures: **0**. Bulk/primary quarantines: **0**. Unresolved transaction-footnote references: **0**.

### Sentence/context result

| Cohort | Filings | Same-sentence explicit purchase/market wording | Other result |
|---|---:|---:|---|
| Prior Phase 733 positive recheck | 12 | **12/12** | — |
| Independent positive-phrase validation | 24 | **24/24** | — |
| BUY_WITHOUT_VENUE controls | 12 | **0/12** | 12/12 BUY_WITHOUT_MARKET |
| MIXED_OR_AMBIGUOUS controls | 6 | **0/6** | 6/6 document-level BUY_WITHOUT_MARKET |
| PRIVATE_PURCHASE_CONTEXT controls | 6 | **0/6** | 5 private-context; 1 buy-without-market |

Thus, **36/36** positive-phrase filings had at least one transaction-row-linked footnote sentence that explicitly contained both a purchase/acquisition verb and open/public-market wording. **0/24** contrast controls had such a sentence. This is a deterministic, quarter-stratified semantic validation sample, not a random sample; these ratios are not population precision/recall estimates and do not establish that the reported transaction was in fact executed on an exchange.

Across the 60 documents, three mentioned a 10b5-1/trading plan; none contained the classifier's compensation-context flag. A plan mention is not proof of automatic execution or lack of discretion. No owner names were persisted or attributed to individual transaction rows.

### Issuer-repeat accounting correction

The 12 prior Phase 733 examples contain one issuer CIK repeated across two different quarters, so that prior cohort has **11 distinct CIKs**. Phase 734 therefore does not claim 60 unique issuers across all 60 documents: the final sample has **59 distinct issuer CIKs**. The 48 incremental validation/control filings are all issuer-distinct and disjoint from the prior 12's issuer set. The manifest records `issuer_unique_across_sample=false` and `incremental_issuer_unique_and_disjoint_from_prior=true`.

Two implementation issues were caught before the final run: the SEC archive-link parser returns quarter/URL pairs rather than a dictionary, and the prior sample contains a repeated issuer CIK. Both were corrected and regression-tested. The final run used the corrected metadata flag; earlier failed/superseded attempts are not treated as results.

## 8. Interpretation and next gate

Phase 734 improves confidence that the selected lexical BUY_OPEN_MARKET_EXPLICIT examples are not merely combining a purchase mention in one sentence with a market mention in another. It does **not** establish exchange execution, discretionary intent, informed status, first public availability, historical F80 membership or return predictability.

Next, resolve effective-dated issuer/security/class identity and historical F80 membership, then establish conservative public-availability clocks. Only after those gates pass should an insider feature be tested against frozen LTM/F80 with identical exposure and costs, chronological OOS validation, bootstrap/LOO and no holdout leakage.

No prices or forward returns were accessed. No event study or alpha test was performed. No signal was promoted; no production, universe, exposure, cost, capital, parameter or holding-period change was made. Data spend remains USD 0. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.
