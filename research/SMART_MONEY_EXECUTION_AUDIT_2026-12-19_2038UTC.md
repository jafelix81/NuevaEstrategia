# Smart Money Research execution audit — 2026-12-19 20:38 UTC

## Control and repository state

Read the canonical Control Center first and the 2026-12-01 cross-chat audit. The latter confirms the governing dispositions: Phase 499 is the controlling MOM120 rejection; Phase 426 is not a fresh holdout; Phase 29's cost/PIT defects must not be ignored; Phase 775–777 are one corrected offline-harness cluster, not market evidence. The global score remains 15.0%, with statistical edge, net economics and independent OOS all at zero.

Inspected the latest 30 Actions runs (repository total **9,603**), plus repository-wide `in_progress` and `queued` queries (both **0**). Newest run is coordinator dry-run **50531252447**, successful at 19:42:15 UTC. Its sole job **155918038321** was inspected: observational-only, zero dispatches, zero vendor/data requests and zero strategy/production changes. The run had no artifacts.

Latest scheduled Form 144 run **50526335888** completed successfully. Both jobs (**155902714576**, **155902890349**) were inspected; both passed. Seven artifacts remain unexpired, including primary capture **17325735431** (SHA-256 `1e7bea0e37d39815010f70d4f6aebbaad74928693b492c52a507e2a455044c12`) and post-capture reconciliation **17325610847** (SHA-256 `2df21e4262fd1f9d969a5ef117645ca88bd05c0ffc3a628ec8bd8a574fe8ab54`). Append-only capture commit **cdf89d34** is on main.

The latest Form 144 poll appended 50 feed observations but found zero new accessions, zero new parsed accessions and zero new detail rows. Form 144 feed interval is bounded; Form 144/A returned an empty snapshot but remains unbounded due to the prior-poll gap. Ledger remains 3,651 accessions / 23,635 detail rows. The post-capture join covers 13,457 sale events; public availability certified = 0 and signal-eligible = 0. The crosswalk remains descriptive only, with execution-time and historical-universe limitations.

Other latest source runs were rechecked:
- SEC 13F **50432982800**: both jobs successful; 37 offline tests passed. One unexpired artifact **17286553292**. Live poll logs show no holdings rows downloaded and signal-eligible count 0; feed candidates remain suppressed when completeness gates fail.
- CFTC TFF **50425035326**: capture job successful; 17 offline tests passed, 3,063 historical rows and zero signal-eligible historical rows. Artifact **17283801242** unexpired.
- SEC Form 4 **50419382372**: both jobs successful; 92 offline tests passed. Artifact **17280757220** unexpired. Crosswalk remains descriptive; 32 proposed-sale rows, multi-owner/transaction-reuse quarantines, signal-eligible matches = 0.

## Phase 787 prospective ETFIQ test

Run **50454912145** was rechecked: both jobs successful, 17/17 offline tests passed, artifact **17295954000** unexpired (SHA-256 `871a59434100cc39d69406e79959454aebd4b9ce6cacd986acf71a2924651b3a`). Main-branch `analysis.json`, `observations.jsonl` and `signals.jsonl` were inspected.

The sole eligible signal remains flow as-of 2026-12-16, first known 2026-12-18 19:07:04 UTC; positive-flow breadth 0.20368574199806014 from 1,031 valid Stocks ETF rows (1,063 ticker rows seen); 20-session SPY TRI momentum −4.9547%; candidate and momentum comparator both select SH; entry Dec. 18 close, exit Dec. 21 close. A duplicate capture of the same as-of flow is ineligible; the later Dec. 19 receipt is rejected because the flow is two completed XNYS sessions old and TRI ends Dec. 17. Completed outcomes = 0, independent observations = 0, cost results empty. No outcome can be computed before the exit session and first-seen TRI labels arrive. Frozen thresholds/universe/execution/cost protocol unchanged.

## Fresh public ETFIQ check

Fresh web lookup confirms the latest daily edition remains **Dec. 17, 2026**: +$44.1bn across 3,534 funds. The page explicitly excludes 185 two-session observations (+$7.8bn); including them yields +$51.9bn. Six extreme fund-days remain held pending a confirming share-count observation. The weekly page reports +$83.6bn across 3,620 funds, with weekly Stocks +$62.5bn (999 funds), Bonds +$12.9bn and Commodities −$2.1bn. Homepage Stocks +$40.3bn/1,111 funds is the one-day window, while weekly Stocks +$62.5bn/999 funds is a one-week window; these are not same-window conflicting values. ETFIQ methodology says flows are computed from share-count/NAV or issuer-published inputs and do not identify beneficial buyers/sellers or measure returns. No public figure was injected into Phase 787.

Sources:
- https://etfiq.com/flows/daily/2026-12-17/
- https://etfiq.com/flows/
- https://etfiq.com/methodology/flows
- https://www.sec.gov/data-research/sec-markets-data/form-13f-data-sets (SEC 13F dataset range currently listed through Nov. 2026; quarterly cadence, not a daily event signal).

## PRs, branches and decisions

The first 100 branches and artifacts and first 30 open PRs were inspected; inventories are page-limited. Relevant open PRs #349, #348, #342 and #339–#341 remain draft/unmerged. No PR/branch was changed, no workflow was dispatched, and no Short Flow work was duplicated. No new Short Flow evidence was verified.

**Conclusion:** no new statistical edge, net economic edge or independent chronological OOS result. The Form 144 capture is source-lineage maintenance only. Global maturity remains **15.0%**. Phase 499 remains the controlling MOM120 rejection; F80 remains optional. No paid data, vendor contact, strategy, exposure, production or capital change.
