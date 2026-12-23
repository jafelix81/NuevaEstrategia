# Smart Money Research execution audit — 2026-12-23 04:38 UTC

## Scope
Read the canonical Control Center and 2026-12-01 cross-chat audit first. Rechecked repository-wide latest 30 Actions runs, latest run jobs/steps, artifact inventory, first 100 open PRs, first 100 branches, Phase 775/776/777/787 state and current public ETFIQ pages. The returned 30 runs are all completed; none is queued or in progress. This is a recent-window check, not a complete historical workflow census. PR and branch listings are page-limited.

## Incremental Actions state
The newest repository run remains Phase 403 Form 144, [51232964832](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51232964832), created 2026-12-23 02:57:20Z and completed 02:58:17Z on main at `f6992929de6ef5bc15cd8aeaaefc9f39c7349856`. Both jobs succeeded:
- offline-regression [158250611849]: compile/tests, offline Form 144/Form 4 crosswalk and reproducible join artifact all completed successfully.
- live-capture [158250763943]: schema migration, SEC Latest Filings capture, post-capture quality and 10b5-1 audits, Phase 665/727 joins, crosswalk refresh, append-only ledger commit and artifact upload completed successfully; failure gate was skipped because preceding checks passed.

The committed ledger head is `29cb609c70954ea89c74a46815e7eaee86f29c5e`. The prior 03:38 UTC audit contains the run's detailed counts (50 unique new primary-feed accessions, 13 new acceptance reconciliations, 13 newly parsed accessions; 3,659 research-observation-eligible headers; zero signal-eligible). Acceptance metadata is not first-public-receipt evidence. No new eligibility.

Phase 384 CFTC [51229622187](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51229622187) remains a successful no-change capture; latest report date Dec 16. Latest Form 4 [51209083355](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51209083355) and 13F [51203047282](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51203047282) remain successful source-capture runs with zero signal eligibility. Phase 787 [51002266728](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51002266728) remains the latest ETFIQ test in the returned 30-run window; no new Phase 787 outcome or test was found. No workflow was dispatched and no active run was duplicated.

The artifact listing includes the new Form 144 artifacts, including [17620283489](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51232964832/artifacts/17620283489), SHA-256 `5db7da13b2629471839a60773befead2407962bcf31a463ce2bf4e61649aadfa`; the artifact is unexpired. Other current run artifact hashes remain in prior dated records.

## Fresh ETFIQ source check and taxonomy caution
Public ETFIQ pages were rechecked on Dec 23. Flow observations remain dated Dec 18:
- Daily report: +$29.7bn across 3,802 funds.
- Aggregate page: one-week +$117.9bn across 4,018 funds.
- The flow-category page reports Stocks 1,219 / 1,990; the ETFIQ home page now displays Stocks 1,237 funds for the same Dec 18 daily aggregate context.
- Methodology says daily flow is share-count change times prior NAV, with issuer publication schedules and exclusions; flows measure fund-share demand, not investor identity or price performance.

The 1,219 vs 1,237 public Stocks count discrepancy is a new taxonomy/page-consistency warning. Neither is a verified same-vintage row-level mapping for Phase 787. The older frozen Phase 787 snapshot remains 1,044 Stocks-labelled rows, 986 valid after row gates, 197 positive, 19.9797% breadth, and 1,348 in its coverage index. Do not subtract current public counts from 986 as if they shared vintage/identity/eligibility rules. Preserve raw vintages, frozen 1,000 minimum and all prior observations; no relabeling, threshold change or backfill. The candidate and momentum comparator previously selected the same asset (SH), so no incremental selection was demonstrated.

Sources: [ETFIQ daily report](https://etfiq.com/flows/daily/), [aggregate flows](https://etfiq.com/flows/), [methodology](https://etfiq.com/methodology/flows), [home/category panel](https://etfiq.com/).

## Independent-alpha priority and source feasibility
The cross-chat audit remains controlling. Phase 775 is a corrected deterministic harness only; Phase 776/777 add return-vintage and strict-PIT clock/universe gates but remain draft scaffolding. No admitted broad PIT price/terminal-return panel or candidate performance result is present. Phase 29 remains inadmissible because historical costs were not applied and Yahoo/static universe is not survivorship-free/PIT. Phase 499 remains the MOM120 standalone rejection; Phase 426 is not a fresh holdout.

Market History remains a conditional feasibility candidate, not an admitted panel: provider coverage includes inactive names but departed-company backfill is incomplete; historical effective-dated membership and per-bar first-publication replay are not established; corrections and corporate-action vintages need retention; no-key history is too limited for broad multi-year testing. No account, key, purchase or paid endpoint used. Continue only if a concrete no-cost source/clock gate can unblock an economic test; do not add another harness-only phase.

## Branches, PRs and ownership
The first 100 open PRs and first 100 branches were inspected. PR #351 remains draft/stale and non-mergeable; #339–#341 remain draft independent-alpha/PIT scaffolding; #348 remains a limited Market History pilot; #342 remains ETFIQ source pilot. Numerous older SEC lineage drafts remain open. No PR or branch was modified. Listing pagination is incomplete; no full historical census is claimed. Short Flow was not fetched or duplicated and no unverified Short Flow finding was integrated.

## Decision
Global maturity remains **15.0%**. Infrastructure/source capture activity does not change the evidence gates: incremental statistical edge 0, net economic edge 0, independent chronological OOS 0. No strategy, capital, exposure, production or paid-data change. Next priority remains admission of a genuinely PIT price/universe/terminal-return panel and then an untouched chronological candidate-vs-baseline test, while continuing only necessary 13F source/lineage closure.
