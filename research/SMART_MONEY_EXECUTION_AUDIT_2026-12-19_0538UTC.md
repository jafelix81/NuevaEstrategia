# Smart Money Research execution audit — 2026-12-19 05:38 UTC

## Scope and source order
Read `research/SMART_MONEY_RESEARCH_CONTROL_CENTER.md` first, then `research/SMART_MONEY_RESEARCH_CROSS_CHAT_AUDIT_2026-12-01.md`. The canonical global maturity remains 15.0%; no edge gate has passed. Phase 499 remains the controlling MOM120 rejection; Phase 426 is not a fresh holdout; F80 is optional.

## Current repository and Actions inspection
- Latest main commit at inspection: `eb6d5c5fcde95314381e5f2dc9645999c58571ab` (Control Center update at 04:40:09 UTC).
- Scheduled coordinator run `50445628679` completed successfully at 04:52 UTC. Its job `155651899596` completed successfully; the log explicitly reports zero other queued or in-progress workflow runs and zero workflows dispatched. No artifacts were expected for this dry run.
- Recent SEC Form 144 run `50433286861`: both jobs successful. Its live job committed the append-only capture and uploaded seven unexpired artifacts. The post-capture crosswalk remains descriptive: 32 proposed-sale rows, 29 matched Form 4 accessions, 13 multi-owner accessions quarantined, and zero signal-eligible matches. Acceptance reconciliation reports zero unresolved acceptance-clock rows.
- SEC 13F run `50432982800`: both jobs successful; all feed continuity gates passed. No new accessions, no holdings/XML downloaded, and zero research-observation or signal-eligible rows. Artifact `17286553292` is unexpired.
- CFTC TFF run `50425035326`: prospective capture job successful; artifact `17283801242` unexpired. The log reports 3,063 total rows and zero signal-eligible historical rows. This does not create a new candidate signal.
- Phase 787 runs `50367601677` and `50368086836`: both offline/live jobs successful; artifacts `17256899600` and `17257852946` remain unexpired. The latest Phase 787 analysis on main still reports zero independent completed observations, no cost estimates, and `INSUFFICIENT_INDEPENDENT_OBSERVATIONS`.
- PR #350 is merged. Open PR search returned the first 50 results; branch search returned the first 100 with a continuation cursor. These inventories are not exhaustive. The latest 30-run repository inventory is not exposed by the connected GitHub interface in this run; the scheduled coordinator's zero-active/queued check is the available current global check.
- No workflow was dispatched and no Short Flow task was duplicated.

## Phase 787 — missed scheduled capture
The merged workflow on main contains `schedule: 30 1 * * 2-6` (UTC), in addition to branch-push and manual triggers. For the Friday 2026-12-18 US session, the next scheduled post-close capture was due Saturday 2026-12-19 01:30 UTC. At the 05:38 UTC inspection, no Phase 787 scheduled run appeared in the commit-scoped scheduled-run query for the latest main head; only the unrelated SEC 13F scheduled run was returned for the older merge commit, and the latest-main scheduled run was the coordinator dry run. The last Phase 787 run remains `50368086836` from Dec. 18.

This is a confirmed missed/absent scheduled execution, not a market-data failure. No manual dispatch was made because the prospective protocol requires the scheduled capture and the task explicitly prohibits duplicate/manual captures. The next weekday-aligned post-close slot is expected after the Monday Dec. 21 US session (Tuesday Dec. 22 01:30 UTC). The collector should then record first-seen TRI labels for the Dec. 18 entry and Dec. 21 exit sessions, preserving the actual project receipt timestamp; no outcome should be backdated.

Frozen signal state on main:
- Flow as-of 2026-12-16; 1,063 Stocks rows seen, 1,031 valid, 210 positive; breadth 20.368574%.
- SPY 20-session TRI momentum: -4.954686%.
- Candidate and momentum comparator both selected SH.
- Signal known 2026-12-18 19:07:04.399 UTC; entry Dec. 18 close; exit Dec. 21 close.
- One signal, zero completed outcomes, no net cost estimates, no statistical inference. Thresholds, assets, horizon and cost schedule remain unchanged.

## Fresh public-source check
A fresh web search on this run confirms ETFIQ's latest public daily flow edition is still dated Dec. 16, 2026: 3,173 funds with daily data, 1,044 Stocks-category funds, +$27.4bn total ETF flow and +$23.0bn Stocks-category flow. Sixteen late-reporting funds are excluded from that daily total. ETFIQ's public page and methodology do not identify who bought or sold; flows are not returns. The Phase 787 capture's 1,063 raw Stocks rows / 1,031 valid rows remains unreconciled with the public 1,044 category count; do not impute or alter the preregistered feature.
- https://etfiq.com/flows/daily/
- https://etfiq.com/flows/daily/2026-12-16/
- https://etfiq.com/methodology/flows
A separate ETF Channel report dated Dec. 18 uses a different coverage universe and methodology; it is not substituted into the ETFIQ prospective series.

## Disposition
No new alpha, statistical significance, net economic edge, independent OOS validation, or verified Short Flow result. Global maturity remains **15.0%**. No strategy, capital, exposure, parameter, production, or paid-data change. Keep Phase 787 frozen; monitor the next scheduled post-close capture and use only first-seen labels. If the scheduler misses again, treat it as an operational blocker and repair scheduling before any manual collection.
