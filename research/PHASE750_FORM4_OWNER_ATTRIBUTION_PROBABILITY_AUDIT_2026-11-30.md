# Phase 750 — SEC Form 4 owner-breadth and explicit footnote-link probability audit

**Date:** 2026-11-30  
**Status:** preregistered; live SEC adjudication not yet run  
**Base MAIN:** 846080e25250cc6cbf1aa062024fc9800e959a7b  
**Branch:** phase750-form4-owner-attribution-probability-audit

## Research question

After Phase 749 established that current Ownership v5.5 has no schema-defined transaction-to-reporting-owner join key, can a useful share of validated open-market purchase filings still support a conservative filing-grain owner proxy, and do transaction-linked footnotes contain explicit owner references in multi-owner filings?

This phase does not infer ownership from reporting-owner order, signature order, role, name proximity, transaction order or any other heuristic.

## Frozen inputs and preregistration

- Phase 746 live run: [46478165613](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46478165613).
- Immutable artifact: [15407438094](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46478165613/artifacts/15407438094), artifact SHA-256 4f0cc01e5e5e67f1c44f422815a793d84c46d6f03bac7b18dbdb7658e1a7a0ea.
- Phase 746 manifest SHA-256: 722b7241aca21eb53f7ec4987318c31372955e40b6701a3d91e6e5134e92cb52.
- Phase 746 positive lexical frame: 4,458 accessions; first-stage sample 300, stratified across 2006–2010, 2011–2015, 2016–2020 and 2021–2026.
- Phase 750 second-stage seed was generated from an OS CSPRNG before live selection: 25e0047b31d51ba71fbf740a31319a0ab18af37de332f4ceb2598c04f6ed89e2; SHA-256 commitment c758a87dda7340fbb6f3733041691ed792262907efc2dd14f938dbcb573feee1.
- No seed, sample, stratum allocation or inclusion probability may be changed after live selection.

## Second-stage probability design

Select 25 accessions independently by SHA-256 rank from each frozen Phase 746 positive-lexical stratum sample. This yields 100 filings total. Because the first-stage sample is stratified SRSWOR and the second-stage subsample is independently uniform within each first-stage stratum, the unconditional second-stage design is equivalent to a stratified SRSWOR of 25 from each original population stratum.

| Time stratum | Original population N_h | Phase 746 first-stage n_1h | Phase 750 n_2h | Inclusion probability n_2h/N_h |
|---|---:|---:|---:|---:|
| 2006–2010 | 548 | 47 | 25 | 25/548 |
| 2011–2015 | 1,128 | 76 | 25 | 25/1,128 |
| 2016–2020 | 1,084 | 73 | 25 | 25/1,084 |
| 2021–2026 | 1,698 | 104 | 25 | 25/1,698 |
| **Total** | **4,458** | **300** | **100** | — |

The second-stage design weight is N_h/25. Issuers are not deduplicated; accession remains the sampling unit.

## Primary-source adjudication

For each of the 100 selected filings:

1. Fetch the original SEC complete-submission document using the established SEC User-Agent.
2. Require exact SHA-256 equality with the immutable Phase 746 primary-submission hash before parsing.
3. Count reporting-owner blocks and transaction lines.
4. Associate a transaction only with footnotes actually referenced by fields inside that transaction line.
5. Search those linked footnotes for an exact normalized full reporting-owner name or an exact CIK token.
6. Persist only counts, flags, hashes and source metadata. Never persist reporting-owner names/CIKs, footnote text, raw XML, transaction prices or share quantities.

A unique exact owner mention in a transaction-linked footnote is only a **manual-review candidate**. It is not automatically accepted as a line-owner assignment. If more than one owner matches, the line remains ambiguous. If no exact owner match exists, the line remains unassigned.

### Filing-grain rule

- Exactly one reporting-owner block and at least one transaction line: structural single-owner filing-grain candidate.
- For an identified filing-grain proxy, the sole reporting-owner CIK must be present and unique; a missing CIK is not eligible.
- More than one reporting owner: all transaction lines remain quarantined unless a candidate is independently adjudicated later.
- Zero reporting owners: no owner proxy.
- A single reporting owner does not prove the execution account, beneficial recipient, discretion or informed status.

## Statistical treatment

For binary outcomes, calculate the stratified SRSWOR estimate and finite-population correction. Confidence bounds use exact hypergeometric equal-tail inversion within each stratum, with Bonferroni adjustment across the four strata to retain at least 95% family-wise coverage.

For missing or quarantined primary documents:
- lower-bound scenario: all missing outcomes are failures;
- upper-bound scenario: all missing outcomes are successes.

No normal interval is allowed to collapse to a misleading [0,0] or [1,1] interval for an all-zero or all-one sample.

Predeclared outcomes:
- structural single-owner filing-grain eligibility;
- identified single-owner filing-grain eligibility (sole reporting-owner CIK present and unique);
- multi-owner filing prevalence;
- Phase 746 semantic-positive rate in the nested sample (already adjudicated and known);
- joint semantic-positive and structural single-owner eligibility;
- joint semantic-positive and identified single-owner eligibility;
- joint semantic-positive and multi-owner prevalence;
- multi-owner filings with at least one unique exact footnote-owner candidate.

## Historical schema recovery

Phase 749 audited final Ownership v5.5 and draft v5.6 but could not retrieve v5.4 because its former URL returned an HTML page. The current SEC Technical Specifications index links the archived v5.4 ZIP through the updated static-file path:

- Official index: https://www.sec.gov/submit-filings/technical-specifications
- v5.4 archive link target: https://www.sec.gov/files/edgar/filer-information/specifications/ownershipxmltechspec-v5-4.zip
- Effective date: 2023-07-17.

Phase 750 downloads only this small official schema archive, validates ZIP CRCs, inventories hashes and parses every XSD using the Phase 749 scanner. It does not assume v5.4 has the same structure as v5.5.

## Guardrails

No prices or returns, event study, incremental alpha, chronological OOS, bootstrap, LOO or holdout. No owner-specific line attribution is enabled. No production, universe, capital, exposure, cost, parameter or holding-period changes. No paid data or provider quote requests. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.

**Decision gate:** complete source retrieval and parsing, inspect owner-count distribution and exact-footnote candidates, then decide whether a bounded manual-adjudication phase is justified. If explicit links are absent or too rare, retain multi-owner quarantine and prioritize the single-owner filing-grain cohort plus effective-dated security identity/historical F80 membership.
