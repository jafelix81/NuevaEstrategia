# Smart Money Research execution audit — 2026-12-22 02:42 UTC

## Control Center and cross-chat audit
- Read `research/SMART_MONEY_RESEARCH_CONTROL_CENTER.md` first and `research/SMART_MONEY_RESEARCH_CROSS_CHAT_AUDIT_2026-12-01.md` before acting.
- Default branch at final inspection: `main`, HEAD `3c31ed67751509c996316d91efbf0eec0e229fcb`.
- Actions latest 30: all completed; explicit `in_progress` and `queued` queries each returned zero.
- Latest coordinator: [50943047603](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50943047603), success, observational only.
- Latest source run: [Phase 403 / 50948803037](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50948803037), scheduled, success. Both jobs completed successfully:
  - `offline-regression`: all steps successful, including committed-ledger crosswalk and post-capture audits.
  - `live-capture`: SEC feed capture, post-capture quality checks, PIT/plan-date join, acceptance reconciliation, crosswalk, state commit and artifact upload all successful.
- Downloaded and inspected artifact [17501850365](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50948803037/artifacts/17501850365), ZIP SHA-256 `ca4530a06e104df955900d84d58dd0613fb7b3c38f0660e44d1d763fa6a00651`. It contains eight files, including the poll summary and Phase 516/525/549/665/727 post-capture summaries. Job log archive endpoints were not readable through the connector; job step statuses and artifact contents were independently inspected.

## New Form 144 evidence — Phase 403
- Poll 50948803037 ran 2026-12-22 01:54:52–01:55:14 UTC.
- Form 144 feed: two complete pages, 200 raw entries, 91 new unique accessions, previous latest accession found; interval bounded by successive successful polls.
- Form 144/A feed: zero entries; previous latest accession absent; `PREVIOUS_POLL_GAP_INTERVAL_UNBOUNDED`; possible feed-window gap = true. Do not claim complete 144/A coverage.
- 91 new accessions resolved to XML and parsed; 821 structured detail rows appended; zero parse errors and zero source-hash mismatches. Ledger totals: 3,767 accessions / 24,673 detail rows.
- Research-observation eligible = 91; public-availability certified = 0; signal eligible = 0.
- Post-capture Phase 727 reconciliation: 14,083/14,083 sale events reconciled; 1,393 acceptance timestamps recovered; zero unresolved acceptance rows; public-availability-certified sale events = 0.
- Phase 525 descriptive crosswalk: 34 proposed-sale matches, 15 multi-owner accessions quarantined, 22 Form 4 accessions without single-owner identity, 10 ambiguous transaction-reuse cases quarantined, zero signal-eligible matches. Historical F80 membership is not verified.
- Phase 549 remains no-alpha: formal plan dates are descriptive only; no accession-level PIT plan-date join, no event study, bootstrap, LOO, OOS or signal admission.
- No production, F80, strategy, capital or exposure change.

## Phase 787 — material scheduling blocker
- Inspected branch `phase787-etfiq-equity-flow-breadth-oos`, head `bc55df29c99b733e51d248f7777a33d27d1be75c`, and its full recursive tree, workflow, preregistration, analysis and all three ledgers.
- The branch workflow contains `schedule: 30 1 * * 2-6`, but GitHub scheduled workflows run only from the default branch. The branch has seven runs and all seven are `push` events; there are no scheduled runs. The latest successful run [50368086836](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50368086836) passed both jobs, including offline regression and live capture, on Dec. 18. The workflow is not on `main`, so it has not been collecting prospective observations on its intended schedule.
- Ledgers remain unchanged: one eligible signal, one duplicate-flow exclusion, zero completed independent outcomes and empty cost results. The eligible signal uses ETFIQ flow as-of Dec. 16; entry Dec. 18 close; exit Dec. 21 close. No verified exit TRI label has been committed.
- No Phase 787 scheduled run appears in the latest 100-run inventory; the latest Phase 787 run remains Dec. 19 run 50454912145 on main (pre-branch work). The dedicated branch history confirms no scheduled event. No manual dispatch or price substitution was made.
- Created draft [PR #351](https://github.com/jafelix81/NuevaEstrategia/pull/351) from the Phase 787 branch to main to request review and enable the schedule after review/merge. It remains draft and unmerged; no merge was attempted. Human review is needed before the scheduled prospective experiment can operate from the default branch.

## Current public-source check (2026-12-22)
- ETFIQ daily page's latest published trading-day report is Dec. 18, 2026: +$23.0bn across 2,893 funds. The Dec. 17 daily report is +$44.1bn across 3,534 funds. Daily populations differ; no public page receipt time was used as a Phase 787 first-seen timestamp. [ETFIQ Daily](https://etfiq.com/flows/daily/)
- ETFIQ's current aggregate page shows +$111.5bn over its one-week window / 4,019 funds and a fixed 859-fund Dec. 14–18 comparison of +$86.6bn. These are different populations/window constructions and are not substituted for one another or backfilled into the experiment. [ETFIQ flows](https://etfiq.com/flows/)
- ETFIQ methodology says daily flow is primarily share-count change multiplied by the prior count's NAV, with special cases and explicitly labelled estimates; a fund flow does not identify the beneficial buyer/seller. [Methodology](https://etfiq.com/methodology/flows)
- SEC 13F datasets remain July 2013–November 2026, updated quarterly. [SEC 13F datasets](https://www.sec.gov/data-research/sec-markets-data/form-13f-data-sets)
- Cboe lists FINRA short-interest files through Dec. 18, 2026. Listing metadata only was checked; no Short Flow file was downloaded or duplicated. [Cboe Short Interest](https://www.cboe.com/markets/us/equities/market-statistics/short-interest/)

## PRs, branches and disposition
- Open PR inventory was inspected. PRs #339–#342 and #348–#349 remain open/draft; #350 remains merged; new #351 is draft.
- Branch inventory first page was inspected; targeted Phase 787 branch was checked directly. Inventory is paginated.
- No Short Flow finding was independently verified for integration.
- Global maturity remains **15.0%**. Data capture improved, but PIT/public availability, statistical edge, net economic edge and independent chronological OOS gates remain unpassed. Phase 499 remains the controlling MOM120 rejection; Phase 426 is not a fresh holdout; Phase 29 remains inadmissible; F80 is optional.
- No paid data, vendor contact, manual workflow dispatch, production, strategy, capital or exposure change.
