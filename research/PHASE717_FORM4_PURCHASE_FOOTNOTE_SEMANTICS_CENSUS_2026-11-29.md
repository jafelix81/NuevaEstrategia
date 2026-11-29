# Phase 717 — SEC Form 4 P/A purchase footnote-semantics census

**Status: COMPLETE — 83/83 quarterly archives passed the full source-vintage and semantic-census gate.**  
**Coverage:** 2006Q1–2026Q3.  
**Live run:** [46290073873](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46290073873).  
**PR regression:** [46290078932](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46290078932).  
**Artifact:** [15322142080](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46290073873/artifacts/15322142080).  
**Artifact ZIP SHA-256:** `5b8663179a51b8ad4f56a6f4f8c1eb2828109faa13e7411c1bfdcc58c41940c5`.  
**Artifact JSON SHA-256:** `ccc99752cda54889944dbbfbccfc5fd76ccc2103a6b978107a2dd6cd96183d6d`.

## Executive result

All 83 official SEC quarterly archives from 2006Q1 through 2026Q3 were downloaded and processed: **930,565,342 bytes**. Every archive SHA-256 exactly matches the corresponding Phase 714 hash-catalog entry (83/83); there are no source-hash drift quarters, download failures, or un-compared quarters.

The original Form 4 non-derivative Table-I cohort contains **809,273 P/A rows** across a quarter-summed **393,127 accession events**. All 83 Phase 713 core-cohort integrity checks passed with zero core integrity issues. The known auxiliary warning `duplicate_primary_keys:OWNER_SIGNATURE` is present in all 83 quarterly audits; OWNER_SIGNATURE remains quarantined and is not used for signer-level attribution.

The full census status is `PASS_83_QUARTER_SEMANTICS_CENSUS_EXACT_SOURCE_VINTAGE`.

## Cohort and filing-type reconciliation

The target cohort is restricted to:

- `SUBMISSION.DOCUMENT_TYPE=4` (original Form 4);
- `NONDERIV_TRANS.TRANS_FORM_TYPE=4`;
- `TRANS_CODE=P`;
- `TRANS_ACQUIRED_DISP_CD=A`.

| Submission document type | P/A rows | Treatment |
|---|---:|---|
| Form 4 (`4`) | 809,273 | Included |
| Form 4/A (`4/A`) | 24,966 | Excluded from original-trade cohort; reported separately |
| Form 5 (`5`) | 7,605 | Excluded |
| Form 5/A (`5/A`) | 383 | Excluded |
| **All types** | **842,227** | Reconciles |

The combined Form 4 and 4/A count is 834,239. Amendments are not added as new original trades. Form 5/5-A rows are not mislabeled as Form 4 observations.

## Footnote-reference integrity

- **355,718 distinct accession/footnote pairs** referenced by candidate rows.
- 355,718 resolved through the same accession's FOOTNOTES table.
- Zero unresolved pairs, zero ambiguous duplicate pairs, and zero blank-text pairs.
- 428,754 candidate rows have at least one footnote reference; 380,519 have none.
- 746,311 field-specific footnote-reference occurrences and 699,547 distinct row-level footnote IDs were counted. Field paths remain separate in the aggregate diagnostics.
- Footnote text and transaction-level rows were not persisted. The artifact stores aggregates and source hashes only.

## Textual mention results — not transaction labels

Keyword categories overlap. They indicate only that text referenced by a candidate row contains a phrase; they do **not** prove transaction venue, execution, intent, discretion, or the truth of the statement.

| Textual mention | Candidate rows | Share of 809,273 |
|---|---:|---:|
| Open-market phrase | 11,333 | 1.40% |
| Private purchase/placement phrase | 2,464 | 0.30% |
| Rule 10b5-1 phrase | 66,544 | 8.22% |
| Trust phrase | 56,190 | 6.94% |
| Compensation/vesting phrase | 21,156 | 2.61% |
| Employee-plan phrase | 16,349 | 2.02% |
| Option/exercise/cashless phrase | 13,421 | 1.66% |
| Tax/withholding phrase | 910 | 0.11% |
| Gift/donation phrase | 148 | 0.02% |

The mutually exclusive *mention bucket* totals are:

| Bucket | Rows |
|---|---:|
| Open-market mention only | 11,288 |
| Private mention only | 2,419 |
| Both open-market and private mentions | 45 |
| Other target-context mention(s) | 151,888 |
| Footnote reference(s), no target keyword | 263,114 |
| No footnote reference | 380,519 |
| **Total** | **809,273** |

The low frequency of open-market wording and the large unknown/no-target-keyword cohorts mean this keyword census is **not** a complete classification of market purchases. A mention can occur in any referenced field-specific footnote (including ownership/security context); it is not necessarily a transaction-venue statement. No transaction is promoted to an open-market trade from this census.

## Filing-level 10b5-1 field and ownership caveats

`AFF10B5ONE` is filing-level, not transaction-level. Its cohort counts are:

| State | Rows |
|---|---:|
| Schema absent | 724,243 |
| Present but blank/unknown | 4,880 |
| False | 76,020 |
| True | 4,130 |

Absent schema and blank values are not converted to false. A footnote mention of Rule 10b5-1 does not override the filing-level field.

There are 37,982 quarter-summed accessions with multiple reporting-owner rows, covering 148,229 candidate transaction rows. These remain at filing grain; no transaction-to-owner allocation is invented. The `OWNER_SIGNATURE` duplicate-key warning remains quarantined.

## Date diagnostics — not a public-availability clock

Across the 809,273 candidate rows:

- 685,368 transaction dates precede the filing date;
- 123,658 share the filing date;
- **247 are after the filing date** and remain flagged for source-level adjudication (not dropped);
- zero were unparseable after supporting SEC's documented DD-MON-YYYY format and ISO test inputs.

These are date-only comparisons. Filing date and quarterly archive publication are not treated as exact public-availability timestamps. Phase 715/716 acceptance and conservative XNYS mapping remain separate controls; acceptance is not asserted to be exact first-public receipt or a guaranteed fill.

## Source-vintage and reproducibility controls

- All 83 current archive hashes match the 83-entry Phase 714 hash catalog; no drift.
- The catalog was recovered from Phase 714 artifact [15311595254](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46263548782/artifacts/15311595254), with source ZIP digest `c8689254837205a8ccd767b4338a4b35b3598ece039901631f97194abd2b313f`.
- The frozen 335-symbol snapshot was recovered and both Git blob SHA and SHA-256 were verified. Any static symbol intersection is not historical F80 membership and is not used as a backtest universe.
- The corrected SEC bulk parser supports the documented DD-MON-YYYY date format.
- The Phase 713 six-quarter URL map is replaced with the full 83-quarter SEC listing before archive audits, preventing the prior sample-map lookup failure.
- The full-census artifact is emitted only after metadata is written; the live run records quarter-level progress.

## Validation and disposition

- Live full census [46290073873](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46290073873): offline regression and 83-quarter live job both succeeded.
- PR validation [46290078932](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46290078932): 43/43 offline tests passed; live job correctly skipped on pull-request event, so the archive download was not duplicated.
- Phase 713/714 regression suite is included in the 43-test run.
- No returns, event study, alpha, chronological OOS, bootstrap, LOO, or holdout were run.
- No signal was promoted; no production or strategy settings changed; no data was purchased (USD 0).

## Research decision and next gate

Phase 717 is admitted as a **source-semantics and data-quality census only**. It does not yet produce a reliable market-open purchase label. Next work should prioritize a stratified primary-filing audit of the 11,333 open-market-mention rows, 2,464 private-mention rows, 45 conflicting-mention rows, and a control sample with no target keyword. The audit must preserve which field referenced each footnote and inspect original filing context before any higher-specificity label is considered.

Separately, resolve multi-owner filing attribution and the 247 transaction-date-after-filing cases, construct an effective-dated security master and historical F80 membership, and join to conservative public-availability clocks. Only then can an insider feature be tested incrementally against frozen LTM/F80 with identical exposure/costs and chronological OOS discipline.

**No signal promoted. No alpha demonstrated. No OOS/return/bootstrap/LOO or holdout result. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.**
