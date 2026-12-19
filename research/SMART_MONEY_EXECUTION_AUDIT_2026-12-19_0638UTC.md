# Smart Money Research execution audit — 2026-12-19 06:38 UTC

## Source order and scope
Read the canonical Control Center first, then `research/SMART_MONEY_RESEARCH_CROSS_CHAT_AUDIT_2026-12-01.md`. Global maturity remains 15.0%; no statistical, net-economic or independent chronological OOS gate has passed. Phase 499 remains the controlling MOM120 rejection; Phase 426 is not a fresh holdout; F80 remains optional.

## New Phase 787 capture evidence
The latest main commit at this inspection is [114c095f](https://github.com/jafelix81/NuevaEstrategia/commit/114c095f32f912df88d586a6a38cb10a67852a84), created 2026-12-19 06:33:53 UTC with message `data: record Phase 787 ETFIQ prospective observation`. Its diff adds a third observation row and immutable metadata for ETFIQ flow, index, SH TRI and SPY TRI responses. HTTP 200 responses were received 2026-12-19 06:33:50.566–06:33:51.212 UTC; response SHA-256 values are retained in the repository.

The new observation is **not signal eligible**:
- Source flow as-of remains 2026-12-16; last completed XNYS session at capture is 2026-12-18, making flow age two sessions.
- The frozen maximum is one completed session; rejection reason is `FLOW_ASOF_FUTURE_OR_OLDER_THAN_ONE_COMPLETED_SESSION`.
- The proposed 2026-12-21 entry / 2026-12-22 exit has no new momentum value because TRI last-seen date remains 2026-12-17.
- The existing Dec. 18 entry / Dec. 21 exit signal remains the only eligible signal; candidate and comparator both selected SH.
- No outcome rows, cost results, or independent completed observations exist. The Dec. 21 exit is still in the future at this audit.

This is a useful source-freshness/operational observation, not alpha. The previously absent Dec. 19 scheduled slot was followed by a later capture commit at 06:33 UTC, but the connected GitHub interface in this run does not expose a repository-wide Actions run listing. A commit-scoped schedule query for this commit returned no scheduled workflow runs. Therefore the precise workflow run ID, job logs, and artifact inventory for this late capture could not be independently verified here; do not describe the 06:33 commit as proof that the 01:30 scheduled job ran on time.

## ETFIQ public cross-check
Fresh public lookup still shows Dec. 16, 2026 as the latest daily flow edition: 3,173 funds with daily data, +$27.4bn total and +$23.0bn Stocks-category flow; ETFIQ's homepage lists 1,044 Stocks-category funds. Its current methodology/index pages expose additional, differently scoped counts (e.g. 4,000 daily-flow index funds and 1,316 Stocks index funds). These are not directly interchangeable with the report's 3,173/1,044 counts or the collector's 1,063 raw / 1,031 locally valid rows. The coverage discrepancy therefore remains a row-definition/endpoint reconciliation task; do not impute, substitute ETF Channel's separate universe, or alter the frozen signal. ETFIQ says flow is derived from shares outstanding/NAV or issuer-provided flow, not investor identity or return.
- [Daily report](https://etfiq.com/flows/daily/2026-12-16/)
- [Current coverage overview](https://etfiq.com/)
- [Flow methodology](https://etfiq.com/methodology/flows)

## Repository/connector inspection and limits
- Control Center and cross-chat audit were read.
- Latest commits were inspected; Phase 787 PR #350 remains merged.
- Open PR search was first-page/limited and returned the older open research stack; no PR was changed.
- Phase 787 branch search returned `phase787-etfiq-equity-flow-breadth-oos`; no branch was changed.
- The connected GitHub actions interface available in this run exposes commit-scoped workflow runs, job/log and artifact fetches, but not a repository-wide latest-runs/active-runs endpoint. The commit-scoped scheduled query for 114c095f returned zero runs. No workflow was dispatched.
- No new Short Flow evidence was independently verified; no Short Flow work was duplicated.

## Disposition
Keep Phase 787 frozen. Preserve the rejected stale-flow observation; do not backdate or convert it into a signal. Wait for the Dec. 21 exit TRI to be first-seen and captured before evaluating the existing signal. Reconcile ETFIQ endpoint/category row definitions separately from the prospective outcome test. No strategy, threshold, capital, exposure, production or paid-data change. **Global maturity remains 15.0%.**
