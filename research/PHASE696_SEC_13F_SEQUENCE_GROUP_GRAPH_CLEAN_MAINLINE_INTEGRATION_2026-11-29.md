# Phase 696 — SEC 13F sequence-group graph clean-mainline integration

**Audit cutoff:** 2026-11-29 02:30 UTC  
**Base main HEAD:** b2905f8c0de648ec06518b162565c9895a14849c  
**Disposition:** isolated research utility and offline regression only; no holdings ingestion, position-change feature, signal or production path admitted.

## 1. Operational preflight

- Repository Actions run count: 8,438. Explicit status queries returned **0 in-progress** and **0 queued** runs.
- Branch inventory: 428 branches (five API pages traversed); open PRs: 86.
- Latest main commit at preflight: b2905f8c0de648ec06518b162565c9895a14849c.
- Latest Phase 695 clean-mainline regression [46209950456](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46209950456): compile passed; 22/22 tests passed. No artifact was produced by that PR-only workflow.
- Latest natural SEC Form 144 capture [46193932626](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46193932626): both offline and live-capture jobs succeeded. The live job completed capture, post-capture audits, persistence and artifact uploads. Five artifacts remain unexpired; the primary capture artifact is [15283215263](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46193932626/artifacts/15283215263), SHA-256 ee678ba5d5f6cb03474ce0ca0e1547fb92a777def1ec6e7b1bb05ca1a0eef274.
- Latest known natural Form 4 [46099559273](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46099559273), CFTC TFF [46105422375](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46105422375), FINRA Reg SHO [46105917821](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46105917821), and SEC 13F metadata [46084129349](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46084129349) were completed. The 13F run captured metadata only: no filing XML or holdings rows were downloaded. FINRA's run predates the rights hold and its rows remain excluded from predictive use.
- SEC 13D/G live sample remains skipped in [45988473657](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45988473657); Phase 616 still needs the authorized manual dispatch.
- The older 13F research chain remains deliberately unmerged: PR #262 is 145 ahead / 798 behind main; PR #230 is 137 / 798; PR #221 is 34 / 798; PR #224 is 77 / 798. Those branches are divergent and contain unrelated historical dependencies. No stacked branch was merged or retargeted.

No duplicate capture or workflow was started during preflight.

## 2. Why a sequence-group utility is required

Phase 607 reconciled six original EDGAR filing document sets (three 2018, three 2026) against primary-document and information-table XML. The source XML establishes that OTHERMANAGER sequence numbers identify **groups**, not necessarily individual manager rows:

- Allspring has five member rows under two sequence groups (two members in group 1 and three in group 2); all 3,632 information-table rows in that filing reference groups 1 or 2.
- OppenheimerFunds has 17 member rows across six groups; group 1 has 12 members, and 411 information-table references point to that multi-member group.
- XXEC's 23 rows preserve the literal nonnumeric label “XXEC, INC.”; it must not be split into fictitious manager identifiers.
- Marshall Wace has 1,360 nonzero references to an unmatched value 2811304; Dakota has 25 references to absent group 4. These are retained as filed exceptions, not repaired.

Source reconciliation: [Phase 607 run 45532361067](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45532361067), artifact [14985766313](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45532361067/artifacts/14985766313).

## 3. Full-quarter feasibility evidence

The existing Phase 609 bounded live audit downloaded and parsed the complete official SEC datasets for 2018 Q1 and 2026 June–August. It joined every SUBMISSION accession to a COVERPAGE record, streamed the large INFOTABLE, and reconciled the SummaryPage included-manager count to member rows with zero mismatches.

| Metric | 2018 Q1 | 2026 Jun–Aug |
|---|---:|---:|
| SUBMISSION accessions | 6,570 | 11,852 |
| COVERPAGE accessions | 6,570 | 11,852 |
| OTHERMANAGER2 member rows | 2,764 | 3,890 |
| Sequence groups | 2,744 | 3,887 |
| Multi-member groups | 6 | 2 |
| Maximum members in a group | 12 | 3 |
| SummaryPage comparisons | 5,017 | 10,036 |
| SummaryPage mismatches | 0 | 0 |
| INFOTABLE rows | 1,879,731 | 3,830,274 |
| Numeric group-reference tokens | 1,042,851 | 1,463,186 |
| Matched group tokens | 1,018,107 (97.63%) | 1,448,672 (99.01%) |
| Unmatched numeric tokens | 24,744 (2.37%) | 14,514 (0.99%) |
| Multi-member-group references | 4,086 | 3,632 |
| Zero sentinel tokens | 81,014 | 310,179 |
| Nonnumeric as-filed rows | 8,520 | 40,155 |
| Rows with no manager reference | 973,176 | 2,272,853 |

Combined, the two datasets contain 18,422 accessions and 5,710,005 information-table rows. Of 2,506,037 numeric reference tokens, 2,466,779 match a group (98.43%); 39,258 remain unmatched (1.57%). These are parser/identity coverage diagnostics, not issuer/F80 coverage or economic signals.

Phase 609 evidence: [run 45533301261](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45533301261), artifact [14984944160](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45533301261/artifacts/14984944160), SHA-256 a4d74a21afc88d4fb91847e31108445730a58dc8fa2a0baf2aa499c350234a91. Its offline suite passed 5/5. The earlier Phase 608 graph suite passed 11/11 on [run 45532947764](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45532947764).

## 4. Phase 696 implementation

A clean branch from current main carries a standalone, deterministic group graph:

- Natural group key is (ACCESSION_NUMBER, SEQUENCENUMBER).
- Every OTHERMANAGER2 member row is preserved, including exact repeated rows; exact duplicates are counted, not silently deleted.
- Member identity uses explicit CIK and/or Form 13F file number. A name alone is not a stable identity.
- INFOTABLE references attach to the sequence group, not to an individual member.
- Multi-member groups are explicitly GROUP_ONLY; no individual manager or beneficial owner is inferred.
- Unmatched numeric references remain unresolved; no auto-repair.
- Zero sentinel, no-reference, and nonnumeric as-filed labels remain distinct.
- SummaryPage counts are reconciled to member rows.
- The graph status now fails to REVIEW if member rows are invalid or exact duplicates are present, SummaryPage counts mismatch or are invalid, or numeric references do not resolve.
- All outputs remain signal_eligible=false.

The deterministic demo is explicitly synthetic and based on source-confirmed Allspring/XXEC structures. It is not a new live-universe run.

## 5. Validation and boundary

The new Phase 696 PR-only workflow compiles the helper, runs 16 offline regressions, builds a deterministic demo and uploads its JSON artifact. It has no network access, no SEC credentials, no collector/ledger writes, and no signal or production side effects.

This does **not**:
- download or parse live 13F holdings as part of main;
- integrate the full-quarter SEC TSV downloader into main;
- establish historical F80 CUSIP/FIGI/ticker coverage;
- establish exact public-dissemination/collector availability for every filing;
- turn holdings snapshots into transaction-level trades or informed buying;
- create a return, alpha, OOS, bootstrap, LOO or holdout result.

Phase 695's manager-period amendment state machine remains a separate, tested utility. Its conservative date-only first-session rule does not replace the missing end-to-end 13F acceptance + first-seen collector clock. Phase 610 found exact Accepted timestamps in 6/6 sampled filing-detail pages, but that small sample is not a complete historical clock census.

## 6. Next gates

1. Integrate this graph with a bounded, reproducible real SEC TSV ingestion path, keeping the raw source hashes and accession-level provenance.
2. Expand source-XML reconciliation across more forms, years, amendments and multi-manager structures.
3. Join manager-period amendment state with group membership without assigning group holdings to one individual.
4. Use actual EDGAR Accepted time plus prospective first-seen capture and a validated XNYS calendar; never use report-period date as knowledge time.
5. Build effective-dated CUSIP/FIGI/ticker-to-F80 identity and quantify historical coverage before computing any holdings-change feature.
6. Treat changes in reported positions as delayed snapshots, not trades; control for prior returns, size, sector, liquidity and report lag before any incremental test versus frozen LTM/F80.

No signal was promoted. No alpha, OOS, bootstrap or LOO result is claimed. Holdout untouched. No parameters, universe, exposure, costs, capital or holding period changed. Data spend: USD 0. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.

## 7. Post-merge verification

- PR [#269](https://github.com/jafelix81/NuevaEstrategia/pull/269) was marked ready after CI and squash-merged on 2026-11-29 02:36:11 UTC.
- Merge commit: 06c87338c2802728d3b4873566e91efc4923ecc2. Main HEAD was rechecked at this commit.
- Phase 696 workflow [46216528293](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46216528293) completed successfully. The log confirms compilation and **16/16 offline tests passed**; the deterministic demo reported PASS_GROUP_STRUCTURE and signal_eligible=false.
- Artifact [15291524750](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46216528293/artifacts/15291524750) was uploaded, remains unexpired, and has SHA-256 58068ee1a341be4837dc9fdb62bedd9d0188a2f1a6fae698ffa30e1a6b435b61.
- PR #269 is closed/merged. Post-merge Actions status queries returned 0 in-progress and 0 queued runs.
- Mainline now contains the group-graph utility and its tests. It is still not connected to the live 13F collector and does not create a holdings feature or signal.
