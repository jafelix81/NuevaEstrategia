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

## 7. Live result

Pending GitHub Actions run and metadata-only artifact. This section will be completed only from the final artifact and job logs.
