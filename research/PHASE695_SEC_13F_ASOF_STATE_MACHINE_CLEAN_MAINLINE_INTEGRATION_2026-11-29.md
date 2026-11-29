# Phase 695 — SEC 13F as-of state machine clean mainline integration

**Audit cutoff:** 2026-11-29 01:20 UTC  
**Base:** `0d3503aca2405379335c8611c20da6b80a5e54b9`  
**Disposition:** isolate and integrate the standalone Phase 48/675 manager-period state machine and its 22-test offline suite without importing the 145-commit historical 13F stack. This is a research utility only; no live holdings, signal or production path is admitted.

## 1. Required preflight

- Main HEAD at preflight: `0d3503aca2405379335c8611c20da6b80a5e54b9`, commit message `Update Smart Money Research state after Phase 694`.
- GitHub Actions: 8,435 total runs; latest 100 = 84 success / 12 failure / 4 cancelled; zero active or queued.
- Open PRs: 86. The source PR #262 remains a draft stacked on #230.
- Source branch `phase675-13f-latest-report-period-selector` compared with current main: 145 commits ahead / 793 behind; 36 files in the branch diff. Its 13F stack includes manager-table, accession, acceptance-clock and other dependencies that are not part of this isolated helper. It was not merged or retargeted.
- Latest natural runs inspected:
  - Form 144 [46193932626](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46193932626): both jobs successful; 52 feed observations, zero new canonical accessions; ledger 1,104 accessions / 996 structured / 6,473 detail rows; 108 accessions still lack structured detail; zero signal-eligible.
  - Form 4 [46099559273](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46099559273): capture, bounded detail/footnote/owner backfills and crosswalk succeeded; the run committed 1,360 insertions / 11 deletions across nine files; no research- or signal-eligible row was admitted.
  - FINRA Reg SHO [46105917821](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46105917821): pre-rights-hold capture; 327 symbol rows were persisted for 2026-11-27, one research-observation-eligible date, zero signal-eligible rows. Phase 683/684 subsequently placed the direct CDN channel on rights hold and removed its scheduled trigger. These observations are not used for predictive research.
  - CFTC TFF [46105422375](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46105422375): no new report or revision; 3,043 rows total, zero signal-eligible historical rows.
  - SEC 13F [46084129349](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46084129349): four bounded metadata observations; zero holdings XML and zero holdings rows downloaded.
  - SEC 13D/G [45988473657](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45988473657): offline regression passed; live 44-accession sample was skipped.
- No duplicate or new live data-capture workflow was started in this preflight.

## 2. Why the clean isolation is safe

The source Phase 48 module is pure Python and uses only the standard library. It does not:
- request or download SEC data;
- read or write the repository's capture ledgers;
- infer issuer/ticker/CUSIP identity;
- calculate returns or produce a trading feature;
- change any strategy or production collector.

The helper reconstructs a manager-CIK × report-period state from supplied filing metadata and holdings rows. It distinguishes original 13F-HR, restatement amendments, new-holdings amendments and 13F-NT notices. Future filings are filtered before amendment-chain validation. Missing originals, amendment-number gaps, duplicate line keys, overlapping new-holdings rows and missing holdings payloads fail closed.

The Phase 675 selector chooses the latest visible **report period**, not the latest filing date or accession. Late originals and amendments for an older period remain historical. A blocked newest period never falls back to an older portfolio; a newer 13F-NT remains a notice-only freshness warning, not a zero-holdings portfolio. All outputs remain `signal_eligible=false`.

## 3. Availability and no-lookahead contract

The helper's current input contract uses the first supplied regular-session date strictly after the date-only `FILING_DATE`. This is deliberately conservative but is not an exact EDGAR acceptance-time clock. A caller must supply a verified XNYS session calendar with sufficient forward coverage; the helper does not invent holidays or sessions. If calendar coverage is insufficient, the result remains pending.

This isolated integration does **not** claim that Phase 611/612's exact acceptance-time or dissemination work has been integrated. The full 13F stack still requires its own ordered review.

## 4. Validation

The source branch's hosted Phase 675 regression [46092474064](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46092474064) passed 22/22 synthetic tests. The clean mainline PR adds a dedicated offline-only workflow to re-run the same suite against the current main base.

The 22 tests cover strict next-session availability, original → new-holdings supplement → restatement reconstruction, same-day filing availability, future-event exclusion, 13F-NT separation, overlap and missing-payload blocks, missing original, amendment-number gaps, duplicate line keys, late older-period filings, late restatements, blocked newest-period no-fallback, notice freshness warnings, historical gaps, pending calendars and duplicate manager/report-period input.

## 5. What this does not establish

- No actual holdings XML was downloaded or parsed.
- No representative manager/fund holdings panel exists.
- No OTHERMANAGER relationship graph was admitted.
- No effective-dated CUSIP/FIGI-to-F80 crosswalk was created.
- No historical F80 membership or issuer coverage was certified.
- No position changes were interpreted as trades or informed buying.
- No return, alpha, OOS, bootstrap, LOO or holdout test was run.

The four new metadata accessions in Phase 614 remain metadata-only. In particular, late IronOak filings for older report periods do not become new-quarter holdings or trades merely because their filing date is recent.

## 6. Research disposition and next gates

1. Keep this state machine as an isolated research utility only.
2. Do not merge the full PR #262/#230 stack as a unit; its 145/793 divergence remains a separate integration problem.
3. Obtain a bounded, representative set of actual 13F-HR/13F-HR/A XML submissions and validate the parser/state machine against real filing chains.
4. Integrate the authoritative acceptance/public-availability clock and OTHERMANAGER relationships before computing any holdings-change feature.
5. Build an effective-dated CUSIP/FIGI-to-F80 identity panel and quantify historical coverage before any return test.
6. Treat reported holdings as delayed snapshots, not transaction-level flow. Control for prior returns, size, sector, liquidity and report lag before testing incremental information against frozen LTM/F80.

`F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen. No parameters, universe, exposure, costs, capital, holding period or holdout state changed. Data spend: USD 0.


## 7. Clean-mainline validation and merge

- PR [#268](https://github.com/jafelix81/NuevaEstrategia/pull/268) was merged by squash on 2026-11-29 01:11:10 UTC. Merge commit: `ee150e9fad95a4d48082945d49ae76773791df8c`.
- New Phase 695 workflow [46209950456](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46209950456) completed successfully: compilation passed and **22/22 tests passed**.
- The changed Form 4 test path also triggered existing offline-only regression workflows: Phase 460 [46209950451](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46209950451), 16/16 tests passed; Phase 461 [46209950374](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46209950374), 21/21 tests passed. Both completed successfully; no live-capture job was run.
- Post-merge verification confirmed main at `ee150e9fad95a4d48082945d49ae76773791df8c`, PR #268 closed/merged, and zero active or queued runs in the latest Actions page.

The merge adds a reusable research utility and offline tests only. It does not integrate holdings XML, enable SEC 13F ingestion, or promote any 13F signal.
