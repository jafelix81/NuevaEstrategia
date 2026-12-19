# Smart Money Research execution audit — 2026-12-19 03:38 UTC

## Repository and Actions review

- Read the canonical Control Center and the 2026-12-01 cross-chat audit before acting.
- Inspected the latest 30 Actions runs (latest: Form 144 run 50433286861), repository-wide `in_progress` and `queued` queries (both zero), the first 100 branches, first 100 open PRs, and first 100 repository artifacts. These collection endpoints are capped; branch/PR/artifact inventories are not claimed exhaustive.
- No workflow was dispatched. Short Flow was not duplicated.
- Latest Form 144 run **50433286861** completed both jobs successfully. Offline regression and live capture passed. It appended 4 new Form 144 events, with 4 XML resolutions and 4 research-observation-eligible first-seen events; public availability certified = 0, signal eligible = 0. Four acceptance reconciliations were added, zero unresolved. Feed intervals were bounded by successive complete polls, no possible feed-window gap. Artifacts 17286594779, 17286917664, 17287138008, 17287257418, 17287386537, 17287421481 and 17287640339 are present and unexpired. The live capture committed append-only changes to main as d87680c.
- Latest 13F run **50432982800** completed both jobs successfully. The live poll saw 33 candidate feed entries across four feeds; two feeds each contained one new accession, for 2 new metadata observations. Holdings were not downloaded; research-observation eligible = 0; signal eligible = 0. The 13F artifact 17286553292 is present and unexpired. These were feed metadata observations, not holdings evidence or alpha.
- CFTC TFF run **50425035326** passed its 17-test offline suite and completed its prospective capture; artifact 17283801242 is present and unexpired. The committed ledger reports 3,063 total rows and zero historical rows signal-eligible. No new signal or economic result is inferred from this capture.
- Form 4 run **50419382372** and Phase 787 baseline run **50368086836** were rechecked; their jobs succeeded and artifacts 17280757220 and 17257852946 remain unexpired. Phase 787's deterministic offline suite passed 17/17 tests. Its analysis remains `INSUFFICIENT_INDEPENDENT_OBSERVATIONS`, zero completed outcomes, and zero cost results.

## Phase 787 operational check

- The workflow `.github/workflows/phase787_etfiq_flow_breadth.yml` remains enabled with schedule `30 1 * * 2-6`, plus push and manual triggers. The scheduled slot at 2026-12-19 01:30 UTC had passed by this audit, but no schedule-triggered Phase 787 run appeared in the latest 30 runs. Repository-wide active/queued queries are both zero.
- The existing observation and signal ledgers still contain only the Dec. 18 signal: 1,031 valid Stocks ETFs, 20.3686% positive-flow breadth, SPY 20-session TRI momentum −4.9547%; candidate and comparator both selected SH, entry Dec. 18 close, exit Dec. 21 close. No outcome can yet be labelled before the exit session. The repeated same-as-of capture was suppressed.
- No manual dispatch was made: the experiment's tests explicitly prevent manual captures from becoming eligible observations. Treat the absent scheduled run as an unresolved scheduler/dispatch omission, not as a market-data failure; preserve the frozen design and do not fabricate a replacement observation.

## Public ETF-flow cross-check

- Fresh public search reconfirmed ETFIQ's latest displayed daily edition is **Dec. 16, 2026**: 3,173 funds with daily data, 1,044 Stocks-category funds, +$23.0bn net Stocks flow and +$27.4bn total ETF flow. The Phase 787 captured set remains 1,063 raw Stocks rows / 1,031 valid, so the row-count discrepancy is unresolved and definitions may differ. Do not impute or alter the strategy.
- ETFIQ's methodology says daily flow is derived from share-count/NAV changes, represents creations/redemptions rather than identified beneficial-owner trading, and is not a return. Daily data covers 4,000 ETFs; 1,011 others have monthly-only data. [Daily report](https://etfiq.com/flows/daily/2026-12-16/) · [Methodology](https://etfiq.com/methodology/flows).
- A separate ETF Channel report dated Dec. 18 reports a different universe/coverage and must not be spliced into the ETFIQ prospective series. [ETF Channel report](https://www.etfchannel.com/article/202612/etf-flows-report-for-12-18-2026-ivv-iwm-dia-tfflowreport12182026.htm).

## Repository state and disposition

- Open PR first page includes #349, #348, #342, #341, #340, #339 and older source stacks; PR #350 is merged and is not in the open list. No PR or branch was modified. The first 100 branch names include main and the Phase 787 branch.
- No new Short Flow evidence was verified or integrated.
- Global maturity remains **15.0%**. No statistical edge, net economic edge, or independent chronological OOS gate has passed. Phase 499 remains the controlling MOM120 rejection; Phase 426 is not a fresh holdout; F80 remains optional.
- No paid data, vendor contact, production/strategy/capital change, or manual experiment dispatch.
- Next: investigate why the Phase 787 scheduled event did not appear; keep its one signal frozen; after the Dec. 21 exit session, label the outcome only from first-seen TRI and continue the preregistered 30/60-observation gates.
