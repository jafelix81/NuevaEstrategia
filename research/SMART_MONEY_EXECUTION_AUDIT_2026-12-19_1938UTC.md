# Smart Money Research execution audit — 2026-12-19 19:38 UTC

## Control and GitHub Actions

Read `research/SMART_MONEY_RESEARCH_CONTROL_CENTER.md` first and `research/SMART_MONEY_RESEARCH_CROSS_CHAT_AUDIT_2026-12-01.md` second. The canonical global maturity remains **15.0%**; no statistical, economic or independent OOS gate changed.

Inspected the latest 30 Actions runs (repository total **9,602**), repository-wide `in_progress` and `queued` queries (both **0**), first 100 open PRs, first 100 branches, and first 100 artifacts. These branch/PR/artifact inventories are page-limited. Newest run is Form 144 scheduled capture [50526335888](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50526335888), created 18:53:56 UTC and completed successfully. Both jobs passed:
- offline-regression job **155902714576**;
- live-capture job **155902890349**.

Both job logs were inspected. The run uploaded seven unexpired artifacts:
- **17325735431** Phase 403 first-seen capture, SHA-256 `1e7bea0e37d39815010f70d4f6aebbaad74928693b492c52a507e2a455044c12`;
- **17325610847** Phase 727 post-capture acceptance reconciliation, SHA-256 `2df21e4262fd1f9d969a5ef117645ca88bd05c0ffc3a628ec8bd8a574fe8ab54`;
- **17325585792** Phase 560 10b5-1 refresh, SHA-256 `30485fb9ae118da8b33497d71b09abea33dbdfeb00426260ed232b027d5cafbf`;
- **17325356721** Phase 727 acceptance reconciliation, SHA-256 `0fe5faf8d672763c2f582a8608f681aa7c4504eb20cbe2ed282773a697c844a4`;
- **17325042800** Phase 565 10b5-1 post-capture, SHA-256 `133c2cb735eba9ad0c0e825b85248652e21069a7d1081b56b3b2399201ee9d27`;
- **17324802760** Phase 687 Form 144/Form 4 crosswalk, SHA-256 `96e6c476ff69ae6fdf51b7076842f00ffa30832327232a1661d2c38bee1ce973`;
- **17324762958** Phase 665 accession PIT/plan-date join, SHA-256 `e79e21c8adc97c639f6c6caf9f295af682b4eb5922c678ac32c6009967c4de5b`.

The capture log records 50 feed-observation rows appended, **zero new accessions**, zero parsed new accessions and zero new structured-detail rows. Form 144's 50-entry page was bounded by successive successful polls; previous latest accession `0001477932-26-007648` was present. Form 144/A returned an empty page but its interval remains **unbounded** because of the previous-poll gap; do not infer completeness for that feed.

The structured Form 144 ledger remains **3,651 accessions / 23,635 detail rows**. Post-capture PIT join reports:
- research-observation eligible: **3,459**;
- formal plan-date accessions: **1,567**;
- both plan-date and research-observation eligible: **1,497**;
- public availability certified: **0**;
- signal-eligible accessions: **0**.
All 13,457 sale events remain reconciled with zero unresolved acceptance joins. The descriptive Form 144/Form 4 crosswalk contains 32 proposed-sale matches, but remains `DESCRIPTIVE_CROSSWALK_ONLY_NO_SIGNAL`; intraday execution time is unknown, historical F80 membership is unverified, and signal-eligible matches remain zero. This is source/lineage progress only, not an economic result.

The append-only capture commit is [cdf89d34](https://github.com/jafelix81/NuevaEstrategia/commit/cdf89d34dec183ab0c644e49fcb42a5b3f6b2d58), message `[skip ci] SEC Form 144 first-seen capture 50526335888`. The workflow head SHA was `99377d7c9b87228ff0447cf637b823356c00a35b`; the append-only commit now sits atop main.

## Phase 787 — prospective ETFIQ breadth

Inspected main-branch `analysis.json`, `observations.jsonl`, and `signals.jsonl`. No new label or return outcome has been appended. The sole eligible signal remains:
- flow as-of **2026-12-16**, first known 2026-12-18 19:07:04 UTC;
- positive-flow breadth **0.20368574199806014** from 1,031 valid Stocks ETF rows (1,063 ticker rows seen);
- 20-session SPY TRI momentum **−4.9547%**;
- candidate and momentum comparator both selected **SH**;
- entry **2026-12-18 close**, exit **2026-12-21 close**;
- completed outcomes **0**, independent observations **0**, cost results empty.

The later Dec. 19 capture remains correctly rejected: ETFIQ flow as-of was still Dec. 16 (two completed XNYS sessions old at capture) and SPY/SH TRI still ended Dec. 17. The frozen threshold, universe, execution and cost protocol were not changed. No result should be computed until the exit session and both first-seen TRI label points are available.

## Public ETFIQ check

Fresh public search on this run confirms the latest daily report is still **2026-12-17**: **+$44.1bn** across **3,534** daily-reporting funds. The one-day report excludes 185 funds whose Dec. 17 count spans two sessions (+$7.8bn); six extreme fund-days remain held pending a confirming share-count observation. The weekly page reports **+$83.6bn** across 3,620 funds, with weekly Stocks +$62.5bn, Bonds +$12.9bn and Commodities −$2.1bn. Homepage Stocks +$40.3bn/1,111 funds is a one-day view; weekly Stocks +$62.5bn/999 funds is a one-week view, not a same-window contradiction. Methodology states flows are based on share-count/NAV or issuer-published flow inputs; they do not identify beneficial buyers/sellers and are not returns. Public figures were not manually inserted into the frozen prospective ledger.

Sources:
- https://etfiq.com/flows/daily/2026-12-17/
- https://etfiq.com/flows/
- https://etfiq.com/methodology/flows
- https://etfiq.com/

## PRs, branches and disposition

Open PR first page remains led by #349 (CompanyFacts), #348 (Market History), #342 (ETFIQ pilot), and #339–#341 (corrected independent-alpha lab); all remain draft/unmerged. The independent-alpha PRs still contain offline-only PIT/cost gates and no market-data backtest. PR #348 has no live Market History payload; #349 has no historical submissions/security identity cohort. No PR was merged, no branch was changed, and no overlapping workflow was dispatched. No new Short Flow evidence was verified or integrated.

**Conclusion:** the new Form 144 run improves the latest prospective feed/lineage record but admits zero signal-eligible events. Phase 787 still has only one unfinished prospective trade. No statistical edge, net economic edge, or independent chronological OOS result exists. **Global maturity remains 15.0%.** Phase 499 remains the controlling MOM120 rejection; Phase 426 is not a fresh holdout; F80 remains optional. No paid data, vendor contact, strategy, exposure, production or capital change.
