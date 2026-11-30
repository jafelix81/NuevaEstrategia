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


## Live result — Phase 750 completed

- First push run [46521936967](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46521936967) stopped before any SEC request because the cross-run artifact token was emitted with a literal escape. The workflow expression was corrected; no source retrieval occurred in the failed run.
- Final run [46522132859](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46522132859) passed. Offline regression: 14/14 tests. Live primary-source coverage: 100/100 original SEC complete submissions retrieved, exact SHA-256 matched to Phase 746, and ownership XML parsed. No raw XML, names, owner CIKs, footnote text, prices or share quantities were persisted.
- Final artifact: [15427722782](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46522132859/artifacts/15427722782), ZIP SHA-256 233bcd0c857390483d8785778d53f89c04202b58ac4ebb6ba4b035d0a49c90c0; contained manifest SHA-256 a82f86ce088366b2fe6e98cf0489c1b32026b98283500eaa6f82a9445344fa45.

### Owner-breadth result

- Sample: 100 nested probability-sample accessions, 25 from each original time stratum; all 100 source hashes and XML parses passed.
- Reporting-owner distribution: 82 single-owner filings and 18 multi-owner filings; no filing had zero reporting-owner blocks. All 82 single-owner filings had exactly one nonblank, unique reporting-owner CIK.
- Design-weighted single-owner filing-grain eligibility: **79.8941%**, exact finite-population 95% Bonferroni interval **55.3163%–93.6070%**.
- Design-weighted multi-owner prevalence: **20.1059%**, exact interval **6.3930%–44.6837%**.
- Joint Phase 746 semantic-positive and identified single-owner filing-grain eligibility: **74.3993%**, exact interval **48.5419%–91.4311%**.
- The sample is nested in the 4,458-accession lexical candidate frame. These are source/eligibility estimates, not return or alpha estimates.

### Footnote candidate result — not an attribution result

- The order-sensitive full-name/CIK screen found 16 unique-candidate transaction lines across 11 filings, plus 10 ambiguous lines across six filings. The design-weighted prevalence of filings with at least one such candidate was 12.1166%, exact interval 3.2526%–34.9260%.
- **A manual primary-document spot-check exposed a false-unique risk in the current name matcher.** In [SEC accession 0001144692-12-000017](https://www.sec.gov/Archives/edgar/data/9235/000114469212000017/xslF345X03/primary_doc.xml), the XML reporting-owner name uses surname-first order, while a transaction-linked footnote uses given-name-first order. The current exact-order matcher missed the second reporting owner and therefore understated the set of owners mentioned in the linked footnotes. The filing also distinguishes the purchasing entity in a transaction-shares footnote from a second person who may be deemed a beneficial owner in post-transaction footnotes.
- In [SEC accession 0000899243-15-004270](https://www.sec.gov/Archives/edgar/data/801645/000089924315004270/xslF345X03/doc4.xml), three reporting owners are present; a transaction-linked footnote identifies a direct holder, while the remarks describe additional indirect ownership. That is a direct-holder candidate, not proof of a unique beneficial owner.
- These two primary-source examples show that a filing-wide or transaction-row-wide union of footnotes is too coarse. The next phase must preserve the exact XML field to which each footnote is attached and distinguish purchaser/transaction actor from direct holder, indirect beneficial owner and deemed beneficial owner. Name matching must be order-invariant for personal names and remain conservative for entities.
- Accordingly, the 16 unique-candidate lines are **screening hits only**. None is promoted to an owner assignment. All multi-owner lines remain quarantined.

### Historical schema v5.4 recovery

- The current SEC Technical Specifications index resolved the archived v5.4 ZIP to the updated static-file path. Download succeeded with HTTP 200, content type application/zip, 1,106,158 bytes, 28 package files, eight XSDs, valid CRCs and zero XSD parse errors.
- v5.4 ZIP SHA-256: a597c8a1dfa5cacdf519df55a61c06420b780123ddc3b5f19c862ab4dabafe2f.
- v5.4 also has no schema-defined transaction-to-reporting-owner link.
- Compared by XSD basename against v5.5: all eight filenames exist in both; six XSD hashes are identical; only edgarSubmission.xsd.xml and ownershipDocumentCommon.xsd.xml differ. Neither version defines an owner join under transaction types. This closes the v5.4/v5.5 gap but does not establish the same for pre-v5.4 historical vintages.

## Decision and next gate

- **GO:** single-owner filing-grain cohort construction, subject to reporting-owner CIK identity, conservative public-availability clocks, effective-dated security identity and historical F80 membership.
- **NO-GO:** automatic multi-owner transaction-owner assignment from the current ordered-name candidate screen.
- Phase 751 should reprocess only the 18 multi-owner filings in this frozen Phase 750 sample, using field-specific footnote references and order-invariant person-name matching. This is a targeted diagnostic census, not a new probability estimate. Keep direct purchaser, direct holder, indirect/deemed beneficial owner and transaction context as separate labels.
- No prices/returns, event study, incremental alpha, chronological OOS, bootstrap, LOO or holdout. No signal promoted, no production or portfolio change, paid data spend USD 0. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.
