# Smart Money Research — live repository audit

**Audit cutoff:** 2026-12-02 12:47 UTC  
**Default branch HEAD:** `f49bec976993a6c9f41284e59fbd78dcd3481b6d`  
**Disposition:** no new alpha evidence; no workflow dispatched; global maturity unchanged.

## Actions, jobs, logs and artifacts

- Repository history reports 9,422 workflow runs. The latest 100 contain **0 queued / 0 in-progress** runs (49 success, 20 failure, 21 action-required, 10 cancelled). Newest is SEC 13F Phase 614 [run 46870102791](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46870102791), followed by Form 4 Phase 476 [run 46866383380](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46866383380). No Short Flow run appears in this latest-100 window; its separate monitor was not duplicated.
- Form 4 run 46866383380: both jobs successful; offline regression **92/92**. Its live job log and artifact [15596176005](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46866383380/artifacts/15596176005) were inspected from the downloaded ZIP. It records 477 new bounded accessions; 1,017 entity-observation rows; 529 reporting-entity occurrences across multi-entity accessions; zero exact duplicate entity-key groups/observation rows; and nine cross-feed overlaps. The bounded backfill parsed 10 accessions (21 transaction rows, 19 footnote references) and added 10 owner rows. The descriptive crosswalk has 20 proposed-sale rows across 18 Form 4 accessions; nine multi-owner accessions remain quarantined and 13 sale accessions lack single-owner identity. Public availability certified = 0; research-observation eligible = 0; signal eligible = 0. No raw XML or price/outcome test.
- 13F run 46870102791: both jobs successful; offline regression **37/37**. Its live job log and artifact [15597128589](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46870102791/artifacts/15597128589) were inspected from the downloaded ZIP. All four feeds completed; nine new 13F-HR and six new 13F-HR/A metadata observations were bounded. NT and NT/A were complete empty snapshots. No filing XML/text or holdings were downloaded; research-observation eligible = 0, public availability certified = false, signal eligible = 0.
- Older retention flags were rechecked: FINRA artifact [12562171831](https://github.com/jafelix81/NuevaEstrategia/actions/runs/40098425254/artifacts/12562171831), 145,921,861 bytes, still unexpired (2027-01-22); ETFIQ artifacts [15546194075](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46762170229/artifacts/15546194075) and [15548033662](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46762297832/artifacts/15548033662), about 1.13 MB each, still unexpired (2027-03-01). Owner rights/retention review remains outstanding; this connector cannot delete Actions artifacts.

## Branches and pull requests

- All **508** branch names were enumerated across six API pages. The open-PR collection contains **106** PRs across two pages; priority PRs remain drafts and have no submitted reviews in the reviewed set.
- Commit comparisons against current main `f49bec9` show all priority research branches have diverged:
  - 13F stack: #332 12 ahead / 93 behind; #333 27/93; #334 49/93; #335 84/93; #338 20/93.
  - Related source audits: #336 5/81; #337 2/73.
  - Independent alpha: #339 11/52; #340 16/52; #341 21/52.
  - ETFIQ #342: 17/30; observational coordinator #343: 2/15.
- The 13F dependency stack must not be merged blindly. Refresh/rebase in dependency order and rerun affected source/lineage gates before integration. PR #343 remains an unmerged, unexecuted dry-run workflow; it dispatches no research jobs and does not replace the hourly research automation.

## Research disposition

- The latest Short Flow report remains 2026-12-01: last trade date 2026-11-27, 327/335 symbols, 28 duplicate row occurrences quarantined, zero signal-eligible observations. No new subordinate evidence was integrated.
- No new lawful PIT/delisted price panel, return test, incremental alpha, net economics, bootstrap/LOO or independent OOS evidence was found. Phase 499 remains the controlling MOM120 rejection; Phase 426 is not a fresh holdout. F80 remains optional; production unchanged; paid-data spend USD 0.
- The single global maturity estimate remains **15.0%**. These metadata captures and repository audits do not change any scored evidence gate.
