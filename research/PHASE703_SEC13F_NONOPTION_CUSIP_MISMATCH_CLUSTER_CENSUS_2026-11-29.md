# Phase 703 — SEC 13F non-option CUSIP mismatch cluster census

**Date:** 2026-11-29  
**Disposition:** completed cluster census; no identifier correction or signal admitted  
**Workflow:** [run 46236991228](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46236991228)

## Executive result

Phase 700 isolated 3,970 check-digit mismatches outside explicit option-marked rows and the unclassified 9X issue-code pattern. Phase 702 investigated three individual examples. Phase 703 now tests whether the remaining cases are isolated rows or repeat across filings, issuers and report periods.

The two official SEC archives contain **3,970 non-option-like mismatch rows**, grouped into **2,960 distinct as-filed CUSIP / issuer / class / PUTCALL keys** and **2,601 distinct as-filed CUSIPs** across the two snapshots. The recurrence profile differs sharply between the samples:

| Metric | 2018 Q1 | 2026 Jun–Aug |
|---|---:|---:|
| INFOTABLE rows | 1,879,731 | 3,830,274 |
| Non-option-like mismatch rows | 1,270 | 2,700 |
| Distinct as-filed CUSIPs | 1,130 | 1,588 |
| Issuer/class/PUTCALL clusters | 1,228 | 1,755 |
| Clusters with multiple mismatch rows | 38 | 874 |
| Rows inside repeated clusters | 80 | 1,819 |
| Clusters spanning multiple accessions | 13 | 867 |

In 2018 Q1, only 6.3% of non-option mismatch rows sit in repeated clusters. In the 2026 Jun–Aug archive, 67.4% do. The latter archive contains two report periods (2026-03-31 and 2026-06-30), so repeated accessions are not a continuous historical panel and do not by themselves prove a systematic filer error.

## 1. Candidate check-digit support is not enough

For each non-option-like mismatch, the script computes the ninth-character value implied by the first eight characters. That string is retained only as a diagnostic candidate. A second streaming pass searches for check-digit-valid rows with the exact same normalized issuer, class and PUTCALL fields.

Candidate-support dispositions:

| Candidate status | 2018 Q1 clusters | 2026 Jun–Aug clusters |
|---|---:|---:|
| Exact issuer/class support, no other issuer label observed | 31 | 0 |
| Exact issuer/class support, but other issuer labels also use candidate | 41 | 77 |
| Candidate appears only under another issuer label | 277 | 81 |
| Same issuer, other class only | 0 | 2 |
| No internal candidate support | 879 | 1,595 |

The 2026 sample has **zero unambiguous exact-support clusters** under the literal issuer-label comparison. Even where the candidate CUSIP is present in many valid rows, other issuer labels also appear against that same candidate. These may include aliases, stale issuer names, corporate-name changes or genuine conflicts. This census does not have an effective-dated issuer identity graph capable of distinguishing them.

Therefore:
- no CUSIP is corrected;
- no candidate is admitted to a security master;
- no rows are dropped or deduplicated;
- no issuer/class identity is inferred from a check digit;
- no signal or return test is created.

## 2. Repeated 2026 examples for primary-source follow-up

These are prioritization examples, not adjudicated mappings:

| As filed | Check-digit candidate only | Issuer label | Mismatch rows | Accessions | Exact candidate rows in archive |
|---|---|---|---:|---:|---:|
| 75513E105 | 75513E101 | RTX Corporation | 15 | 10 | 3,726 |
| 04609E107 | 04609E106 | Invesco QQQ Trust | 8 | 6 | 0 |
| 74762E106 | 74762E102 | Quanta Services | 8 | 6 | 2,193 |
| 28176E112 | 28176E116 | Edwards Lifesciences | 7 | 5 | 0 |
| 34959E113 | 34959E117 | Fortinet | 10 | 4 | 0 |
| 87612E110 | 87612E114 | Target Corporation | 8 | 4 | 0 |
| 92343E106 | 92343E102 | VeriSign | 6 | 3 | 1,227 |
| 37959E106 | 37959E102 | Globe Life | 5 | 3 | 941 |
| 46090E107 | 46090E103 | Invesco QQQ Trust | 5 | 3 | 4,949 |
| 03073E108 | 03073E105 | Cencora | 4 | 2 | 1,710 |

Several candidates have large exact-string support but also other issuer labels. For example, the candidate for RTX is associated with other issuer strings in the same archive; the result must be treated as an identity-collision warning, not as corroboration sufficient to replace the as-filed value. Some issuer labels may be aliases or historical names, but that needs independent evidence.

The full artifact contains all clusters, bounded row examples, report-period and filing-date ranges, and candidate-status counts. The source ZIP hashes are preserved in the manifest.

## 3. Method and controls

- Re-downloaded the two public SEC archives using the repository's SEC User-Agent configuration.
- Verified the archive SHA-256 values against the previously audited datasets.
- Read SUBMISSION once and streamed INFOTABLE twice: first to build mismatch clusters, then to count valid candidate-CUSIP rows by exact issuer/class/PUTCALL identity.
- Kept explicit option-marked rows separate and kept the 9X issue-code pattern unclassified.
- Retained only cluster-level counters, accession sets and bounded examples; no full row table was materialized.
- Required zero unjoined INFOTABLE accessions and zero duplicate SUBMISSION accessions.
- Preserved all as-filed CUSIPs. Candidate values are diagnostic only.

### Reproducibility

- Offline tests: **9/9 passed**.
- Live archive census: completed successfully.
- Run: [46236991228](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46236991228).
- Artifact: [phase703-sec13f-cusip-mismatch-cluster-census](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46236991228/artifacts/15299877985).
- Artifact ZIP SHA-256: `14776689623a63286d00ce25f1a8b90e84d19d9f7f1e4f5ffc611d8b0714a8f3`.
- 2018 archive SHA-256: `a233fd802ed028f47743af5a82974adea2e44223ac02978bb6db4ef6e2af6cff`.
- 2026 archive SHA-256: `4db97d5652e262de51617971104e06313211de4d092e6bcb5d7bf34ee7efe054`.
- Data spend: USD 0.

## 4. Research disposition and next work

The 2026 recurrence is sufficiently large to justify targeted primary-source adjudication, but the candidate collision rate makes automatic correction unsafe. Prioritize repeated multi-accession clusters with:
1. raw SEC XML from at least two independent filers;
2. an independent SEC N-PORT, 13D/G or issuer filing that identifies the same security;
3. issuer identity resolved through CIK/LEI or a documented corporate-name history;
4. security class and effective dates resolved separately from the CUSIP check digit.

Do not rank a candidate as high confidence merely because its corrected check digit is valid or because many other rows use it. The next phase should adjudicate a small, preregistered set of repeated clusters (RTX, Quanta, Invesco QQQ, Edwards, Fortinet and Target are initial candidates) and keep any unresolved issuer collision quarantined.

After the security master is resolved, the remaining gates are unchanged: manager-period reconstruction through original/restatement/NEW HOLDINGS/13F-NT chains, conservative public-availability clocks, historical F80 membership, and only then a holdings-change hypothesis tested against LTM/F80 with chronological OOS validation and identical exposure/costs.

No new signal promoted, no incremental alpha demonstrated, no return/OOS/bootstrap/LOO result, and no holdout use. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen. No parameter, universe, exposure, cost, capital or holding-period change.


## 5. Mainline integration

PR [#276](https://github.com/jafelix81/NuevaEstrategia/pull/276) was squash-merged after the pull-request regression passed. Merge commit: `b228accad82b491da4341693c8168a5a0d76689b`. Main HEAD at integration: the same commit. PR workflow [46237277884](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46237277884) passed the 9/9 offline regression; the live archive scan was correctly skipped on the pull-request event because it had already completed on push in run [46236991228](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46236991228).

This is research-only code, tests, workflow and documentation. No production strategy files were changed.
