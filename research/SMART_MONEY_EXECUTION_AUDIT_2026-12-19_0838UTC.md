# Smart Money Research execution audit — 2026-12-19 08:38 UTC

## Control and evidence review
Read `research/SMART_MONEY_RESEARCH_CONTROL_CENTER.md` first and the cross-chat audit `research/SMART_MONEY_RESEARCH_CROSS_CHAT_AUDIT_2026-12-01.md`. Global maturity remains 15.0%; no statistical-edge, net-economic-edge or independent chronological OOS gate has passed. Phase 499 remains the controlling MOM120 rejection; Phase 426 is not a fresh holdout; F80 remains optional.

## Phase 787 — scheduled capture now independently verified
The latest Phase 787 scheduled run is **50454912145**, workflow `Phase 787 - ETFIQ equity-flow breadth prospective test`, run number 8, event `schedule`, on main at head `ab37e56e4da0f05d9f0dcc955a12a2f70e7fbd7b`. Commit-scoped schedule lookup returned this run (correcting the prior 06:38 UTC audit's statement that the run ID could not be verified). Both jobs completed successfully:
- `offline-regression`, job 155681188348: **17/17 tests passed**.
- `live-capture`, job 155681308079: completed successfully; decoded job log independently inspected.
- Artifact 17295954000, `phase787-etfiq-flow-breadth-50454912145`, 539,524 bytes, SHA-256 `871a59434100cc39d69406e79959454aebd4b9ce6cacd986acf71a2924651b3a`, unexpired (expires 2027-03-19).

The workflow log confirms capture at 2026-12-19 06:33:50.566–06:33:51.212 UTC and append-only commit 114c095f pushed to main at 06:33:55 UTC. Thus the Dec. 19 scheduled workflow did run, but approximately five hours after its configured 01:30 UTC slot; it was not on time. No manual dispatch was made.

Live output: flow as-of 2026-12-16; last completed XNYS session 2026-12-18; flow age 2 sessions; 1,031 valid stock ETFs; positive-flow breadth 0.20368574199806014; SPY and SH TRI last date 2026-12-17; one existing signal; zero completed outcomes; `analysis_status=INSUFFICIENT_INDEPENDENT_OBSERVATIONS`; `signal_eligible=false`, reason `FLOW_ASOF_FUTURE_OR_OLDER_THAN_ONE_COMPLETED_SESSION`. The new proposed Dec. 21 entry / Dec. 22 exit was correctly rejected because the flow was two sessions stale and TRI did not advance. The existing Dec. 18 close entry / Dec. 21 close exit remains the only eligible observation; candidate and momentum comparator both selected SH. No outcome, net-cost, statistical or independent OOS result exists. Positive-flow breadth is descriptive source data, not evidence of predictive edge.

## Current public ETFIQ cross-check
Fresh web lookup on this run still identifies Dec. 16, 2026 as the latest daily flow report: +$27.4bn across 3,173 daily-reporting ETFs; the homepage classifies 1,044 Stocks ETFs and reports +$23.0bn in that category. The public methodology says daily flow is based on share-count/NAV changes or issuer-published flows, does not identify the buyer/seller, and is not a return. It also documents multiple coverage universes/cadences (4,000 daily-flow funds overall, 1,011 monthly-only SEC filers, 5,310 covered funds), so totals from the daily report, category index, and collector cannot be compared without row-level endpoint/category definitions. The Phase 787 1,063 raw / 1,031 valid rows versus 1,044 homepage Stocks count remains unreconciled; no imputation or source substitution.
- https://etfiq.com/flows/daily/
- https://etfiq.com/methodology/flows
- https://etfiq.com/

## Repository state and limitations
Recent commits show 114c095f as the Phase 787 append-only data commit and 377d57b as the prior Control Center update. Open PR search returned PR #349 (SEC CompanyFacts PIT feasibility), #348 (Market History source feasibility), #342 (ETFIQ public flow pilot), plus older draft source work; PR #350 remains merged. First-page branch search returned 100 branches with a cursor, so branch inventory is partial. The repository-wide Actions run-list endpoint was not available through the connector; targeted commit-scoped workflow lookup verified Phase 787 run 50454912145 and both job logs/artifact. No claim is made that every unrelated workflow's current state was enumerated. No branch/PR was changed and no other workflow was dispatched. No Short Flow work was duplicated or newly integrated.

## Disposition
Keep Phase 787 frozen. Preserve the late scheduled capture and stale-flow rejection. Await first-seen TRI outcome points after the Dec. 21 exit before evaluating the sole existing observation. Reconcile ETFIQ row definitions separately; do not tune thresholds or alter the signal. No strategy, exposure, capital, production or paid-data change. **Global maturity remains 15.0%.**
