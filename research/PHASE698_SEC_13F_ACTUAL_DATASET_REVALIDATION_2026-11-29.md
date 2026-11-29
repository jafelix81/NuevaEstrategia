# Phase 698 — SEC 13F official full-quarter revalidation on clean-mainline graph

**Audit cutoff:** 2026-11-29 04:56:55 UTC  
**Base:** `main` at `ac16d9eaa7d0c6fdc7d9339e7ef7eafe8d475e07`  
**Status:** completed; actual SEC structural revalidation passed; no signal eligibility.

## Executive result

The corrected Phase 696 sequence-group helper was run against two actual SEC Form 13F Data Set ZIP archives, not only synthetic fixtures. Both archives passed the five-column OTHERMANAGER2 contract, exact SUBMISSION/COVERPAGE accession joins, SummaryPage member-count reconciliation, and streaming INFOTABLE group-reference audit.

The combined sample contains **5,710,005 INFOTABLE rows**. The run retained no per-row group links and the 4,096-label diagnostic cap did not overflow in either data set.

This validates the clean-mainline graph against real source archives. It does **not** yet parse or reconstruct economic holdings, infer trades, establish institutional decision-makers, map CUSIPs to historical F80 securities, or create a point-in-time signal.

## 1. Reproducibility and CI

- Workflow: [Phase 698 run 46226939701](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46226939701)
- Offline regression: **27/27 tests passed** (21 Phase 696 graph tests + 6 Phase 698 dataset-integration tests).
- Live SEC audit: succeeded for both public ZIPs.
- Artifact: [15296228499 — phase698-sec13f-actual-dataset-revalidation](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46226939701/artifacts/15296228499)
- Uploaded artifact ZIP: 2,515 bytes; SHA-256 `573ddf034eff19dd4f1c666b9e0d68239397e9292d701eb726ec97cdd5ce168f`.
- Public SEC ZIP downloads were temporary and were not committed. Data spend: USD 0.
- Earlier harness attempts were corrected before the successful live run; failed attempts did not download SEC data. The final successful run was the only Phase 698 run to execute the live dataset step.

## 2. Actual dataset results

| Metric | 2018 Q1 | 2026 Jun–Aug |
|---|---:|---:|
| SEC ZIP bytes | 45,338,425 | 100,719,015 |
| ZIP SHA-256 | `a233fd802ed028f47743af5a82974adea2e44223ac02978bb6db4ef6e2af6cff` | `4db97d5652e262de51617971104e06313211de4d092e6bcb5d7bf34ee7efe054` |
| SUBMISSION accessions | 6,570 | 11,852 |
| COVERPAGE accessions | 6,570 | 11,852 |
| Common accessions | 6,570 | 11,852 |
| Missing / extra COVERPAGE | 0 / 0 | 0 / 0 |
| Duplicate SUBMISSION / COVERPAGE rows | 0 / 0 | 0 / 0 |
| 13F-NT / notice accessions | 1,572 | 1,952 |
| Notice accessions without OTHERMANAGER roster | 0 | 0 |
| OTHERMANAGER2 member rows | 2,764 | 3,890 |
| Sequence groups | 2,744 | 3,887 |
| Multi-member groups | 6 | 2 |
| Maximum members per group | 12 | 3 |
| Exact duplicate / invalid member rows | 0 / 0 | 0 / 0 |
| INFOTABLE rows streamed | 1,879,731 | 3,830,274 |
| SummaryPage comparisons | 5,017 | 10,036 |
| SummaryPage mismatches | 0 | 0 |
| SummaryPage missing / invalid counts | 0 | 0 |
| Numeric manager-reference tokens | 1,042,851 | 1,463,186 |
| Matched group-reference tokens | 1,018,107 | 1,448,672 |
| Unmatched numeric tokens | 24,744 | 14,514 |
| Multi-member GROUP_ONLY references | 4,086 | 3,632 |
| Single-member group references | 1,014,021 | 1,445,040 |
| Nonnumeric as-filed rows | 8,520 | 40,155 |
| Nonnumeric label-cap overflow rows | 0 | 0 |
| Zero sentinel tokens | 81,014 | 310,179 |
| Rows with no manager reference | 973,176 | 2,272,853 |
| Notice INFOTABLE rows | 0 | 0 |
| Orphan / unjoined INFOTABLE rows | 0 | 0 |

Both datasets returned `PASS_STRUCTURE_WITH_DATA_EXCEPTIONS`; the combined run returned `PASS_ALL_STRUCTURAL_REVALIDATIONS`.

## 3. Interpretation and unresolved exceptions

- The official five-column OTHERMANAGER2 contract is accepted by the clean-mainline helper. Optional CRD / SEC file-number enrichments remain optional.
- All 5,710,005 INFOTABLE rows were streamed. Per-row links remained disabled. Nonnumeric-label cardinality was capped at 4,096; neither sample exceeded the cap, so the retained nonnumeric label counts are complete for these samples.
- There are **39,258 unmatched numeric group-reference tokens** across the two datasets (24,744 in 2018; 14,514 in 2026). They remain unresolved and are not repaired.
- Only **7,718** matched references point to multi-member groups (4,086 and 3,632). Those holdings remain group-level; no member is promoted to a beneficial owner or decision-maker.
- Nonnumeric values, zero sentinels and no-reference rows remain separate. 13F-NT notices are not interpreted as zero-holdings portfolios.
- The zero SummaryPage mismatches validate included-manager member counts, not the economic correctness of positions or beneficial ownership.

## 4. What this does not establish

This phase did not:
- parse CUSIP, issuer, class, value, shares, put/call, discretion or voting authority into an economic holdings panel;
- apply Phase 695's manager-period amendment state machine to actual filing chains;
- establish exact EDGAR acceptance or first public-availability timestamps;
- construct a date-effective CUSIP/FIGI/ticker crosswalk or historical F80 membership;
- distinguish purchases/sales from price-driven 13F value changes;
- run returns, event studies, alpha, chronological OOS, bootstrap, LOO or holdout tests.

The two datasets are structural samples, not a complete quarterly historical census. The current SEC 13F first-seen ledger still has no certified public-availability clock. All Phase 698 outputs remain `signal_eligible=false`.

## 5. Next research gates

1. Build a streaming INFOTABLE holdings parser for CUSIP, class, value, amount, amount type, put/call, discretion and voting authority, preserving source rows and units.
2. Join actual filings to Phase 695's conservative amendment state machine, including 13F-NT separation, restatements and additive amendments.
3. Use filing-date/next-full-XNYS-session availability only as a conservative fallback; retain the lack of exact acceptance/public-release certification as a limitation.
4. Build an effective-dated CUSIP/FIGI/ticker and historical F80 security master before any universe join.
5. Reconcile value units and corporate actions without silently rescaling source data.
6. Only then form group-level ownership-change hypotheses and test incremental information versus frozen LTM/F80, controlling for momentum and price effects.

## 6. Strategy disposition

- New signals promoted: **0**.
- Incremental alpha demonstrated: **none**.
- New valid OOS / bootstrap / LOO results: **0**.
- Holdout used: no.
- `F80_TOP20_PARTIAL50_BASELINE_C20`: unchanged and frozen.
- No production, universe, parameter, exposure, cost, capital or holding-period changes.
- Data spend: USD 0.

## 7. Mainline integration

- [PR #271](https://github.com/jafelix81/NuevaEstrategia/pull/271) passed all four PR workflows: Phase 696, Phase 698, Phase 460 and Phase 461 offline regressions. Phase 698 PR validation did not repeat the live SEC download.
- PR #271 was marked ready and squash-merged. Merge commit: `9be0a07fd9ccf970fc6970d190bdfceea656a214`; subsequent documentation-only follow-ups updated the report and research state on main.
- The merged PR contained 15 commits and 9 changed files. No strategy or production files were changed.
