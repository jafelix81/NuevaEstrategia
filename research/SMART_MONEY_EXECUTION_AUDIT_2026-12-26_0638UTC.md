# Smart Money Research execution audit — 2026-12-26 06:38 UTC

## Coordination and run inventory
- Read `research/SMART_MONEY_RESEARCH_CONTROL_CENTER.md` first and reread `research/SMART_MONEY_RESEARCH_CROSS_CHAT_AUDIT_2026-12-01.md`.
- Inspected the latest 30 Actions runs, repository-wide status endpoints, relevant jobs/steps/logs and artifact metadata. At inspection: 0 in-progress and 0 queued runs; no workflow dispatched or duplicated.
- Latest relevant scheduled captures remain Form 144 [51890115975], Form 4 [51888017916], 13F [51885182806], and CFTC TFF [51883785551]. All are completed/successful. Their logs/artifacts were checked; artifacts remain available and unexpired.
- Open PR/branch inventories are paginated. PR #351 remains open, draft, unmerged, non-mergeable at the current snapshot; no submitted reviews or inline review threads. No PR or branch was merged or rewritten.

## Latest capture disposition
- **Form 144 [51890115975]:** live capture and post-capture jobs succeeded; 52 feed observations, no new accession or structured detail. Reconciliation remains 3,909 accessions / 14,777 sale events; 350 acceptance timestamps recovered, zero unresolved acceptance clocks; 50 malformed/missing first-seen intervals remain quarantined. Crosswalk 44 proposed-sale matches across 41 Form 4 accessions; 21 multi-owner and 10 transaction-reuse cases quarantined; public-availability certification 0; signal-eligible matches 0.
- **Form 4 [51888017916]:** both feeds complete and watermark-bounded; no new accession/event. Ten previously bounded accessions backfilled (39 transaction rows, 80 footnote references, 12 owner rows); no duplicate entity-key groups or signal eligibility.
- **13F [51885182806]:** four feed snapshots complete (two nonempty and two explicitly empty); 33 accession observations, zero new accessions/duplicates/bounded metadata/research/signal eligibility; no holdings downloaded.
- **CFTC TFF [51883785551]:** 17/17 tests passed, no new reports/revisions; 3,067 rows unchanged; zero historical signal-eligible rows.
- No new Short Flow evidence was verified. Do not integrate unrelated ETFIQ data as Short Flow.

## Material new code-review finding — Phase 787 / PR #351
Independent source/test review found a frozen-protocol execution-clock defect in `research/phase787_etfiq_flow_breadth.py` on `phase787-etfiq-equity-flow-breadth-oos`:
- The preregistration says `signal_known_at` is the latest first-receipt timestamp among flow, coverage-index, SPY TRI and SH TRI.
- `run_live()` fetches `flow_index` and records its metadata, but computes `signal_known_at = max(flow_meta, spy_meta, sh_meta)`; it omits `index_meta["received_at_utc"]`.
- If the coverage-index response is the last input received, especially if it arrives after an XNYS close, the recorded knowledge clock and entry session can be earlier than availability of the full frozen input set. That violates the preregistered execution/no-lookahead rule.
- Existing offline tests do not exercise this multi-source receipt ordering or the close-boundary case.
- Posted a PR conversation comment [#351](https://github.com/jafelix81/NuevaEstrategia/pull/351) documenting the defect and exact correction/test: include index receipt in the max; add a test where index receipt is deliberately latest and crosses a session close; assert entry is the first close strictly after that timestamp.
- **Disposition: do not merge or enable scheduled capture until corrected and regression-tested.** No branch edits, manual dispatch, or outcome manufacture. This is the ETFIQ experiment, not the Short Flow monitor.

## Current public ETFIQ context (not admitted as project PIT evidence)
- Fresh public ETFIQ pages currently report daily flows as of 2026-12-23 and 3,598 daily-reporting funds. ETFIQ's methodology describes daily flow as changes in shares outstanding valued at NAV; public page availability does not establish the project's historical first-receipt clock or authorize a retrospective PIT backfill.
- No current public ETFIQ page changes the Phase 787 prospective-only rule. Do not backfill historical signals or outcomes from the public archive.
- Sources: https://etfiq.com/flows/daily/ ; https://etfiq.com/methodology/flows ; https://etfiq.com/data/flows/daily/latest.json

## Strategy and progress disposition
- Phase 787 still has only one frozen prospective signal/outcome record in its branch state and no statistically interpretable sample; current branch analysis file reports zero completed independent outcomes in its captured state. Do not count newer public website values as project observations.
- Phase 775–777 remain corrected harness validation only; no admissible strict-PIT stock-return panel or independent-alpha economic test.
- Phase 499 remains the controlling MOM120 standalone rejection; Phase 426 is not a fresh holdout. F80 remains optional.
- **Global maturity remains 15.0%.** Statistical edge, net economic edge and independent chronological OOS gates remain unpassed. No strategy/F80/production/capital/exposure change; no paid data/vendor purchase (USD 0).


## Correction and hotfix — 2026-12-26 06:45 UTC
- Rechecked the default branch after reading the historical PR discussion. The Phase 787 workflow, collector and tests are already on `main`; workflow blob SHA is `5d0417d09ed0749d92f3d1d6fbe2c3868340866d`. The prior diagnosis that PR #351 was needed to activate scheduled capture is superseded. PR #351 is a stale/divergent duplicate and must not be merged to activate the workflow.
- The receipt-clock defect is present in the current `main` collector too (source blob `838dc0ef0e3822781dfc7168a1c0967588625b5b`): `index_meta` is omitted from `signal_known_at`; current tests lack the delayed-index/close-boundary case.
- Created clean hotfix branch `phase787-index-receipt-clock-fix` and PR [#357](https://github.com/jafelix81/NuevaEstrategia/pull/357). It adds `latest_source_receipt_at(flow,index,SPY,SH)`, uses all four first-receipt clocks, adds a Friday-after-close regression asserting Monday close entry, and adds offline-only CI. No live data capture, manual dispatch, historical backfill or signal/outcome was created.
- CI run [51910744402](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51910744402) was queued at 06:42:20 UTC; do not duplicate it. PR #357 remains open pending that test result. PR #351 remains stale; a corrective comment was posted there.
- Latest Phase 787 scheduled run in the latest 100 Actions runs is [51749829766](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51749829766) (2026-12-25 07:46 UTC). Main analysis remains n=1 completed outcome; candidate equals momentum baseline with 0.00 bps paired excess at all cost cases. No inference possible. The expected 2026-12-26 schedule run is not yet visible at this check; previous schedule delay means continue checking before declaring a missed run.


## Hotfix completion — 2026-12-26 06:46 UTC
- PR [#357](https://github.com/jafelix81/NuevaEstrategia/pull/357) merged to `main` at 06:43:10 UTC (merge commit `5b68c05c6ef2d57de9d05410c3eeef229b694fcb`). Current main source blob `d55484dd7d71d75d5af09199a9d4a867f14ca878` contains the four-source receipt helper; current test blob `52684bd1a74be2df6d05aad09273d9645bfaaa8e` contains the Friday-after-close / Monday-entry regression.
- Offline CI succeeded on both push run [51910744402](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51910744402) and PR run [51910754634](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51910754634); 18/18 Phase 787 tests passed, including the new receipt-clock boundary case. No live capture was run and no signal/outcome was created by the hotfix.
- PR #351 remains stale/divergent; do not merge. Its purpose is not needed for default-branch activation, and the correction is now on main.
- Latest Phase 787 scheduled run remains [51749829766] (2026-12-25 07:46 UTC); no 2026-12-26 scheduled run is visible in the latest 100-run inventory as of this note. No manual dispatch was used. Continue checking because prior scheduled capture was delayed by several hours.
- The fix closes a concrete execution-clock defect, improving protocol integrity, but it does not add independent return observations or demonstrate alpha. **Global maturity remains 15.0%.**
