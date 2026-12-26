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
