# Smart Money Research — execution audit
Date: 2026-12-23 20:38 UTC

## Control and scope
Read `research/SMART_MONEY_RESEARCH_CONTROL_CENTER.md` first and the 2026-12-01 cross-chat audit before work. No Short Flow work was repeated or imported. No workflow was dispatched, no PR/branch was changed, and no paid data/vendor contact occurred.

## Current Actions evidence
Latest newly observed default-branch capture is SEC 13F Phase 614 run [51427759356](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51427759356), completed 2026-12-23 20:13 UTC. Both `offline-regression` and `live-capture` jobs succeeded; all capture and persistence steps completed. The live log records:
- Four feed snapshots complete; 4 feed observations.
- 5 new accessions, all 5 metadata-observation eligible: 3 in 13F-HR and 2 in 13F-HR/A.
- HR and HR/A both found their prior watermarks. NT and NT/A were empty snapshots; neither had a prior watermark, so continuity for those feeds is not established.
- No filing XML/text, holdings rows, or transaction rows downloaded/persisted.
- Research-observation eligible = 0; public availability certified = false; signal eligible = 0.
- Artifact [17702734067](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51427759356/artifacts/17702734067), 873 bytes, SHA-256 `bc0a2f47d9a4a5e8609f7d7315e2b33b35a8835b636ac9a660493f08665a9b19`.

Previously verified runs remain: Form 4 [51373733673] (both jobs success), Form 144 [51404122409] (both jobs success), and Phase 787 [51275797467] (both jobs success). The Phase 787 scheduled run is on `main`; this contradicts PR #351's stale statement that no scheduled main run exists. Do not merge #351 blindly; it remains draft. The Phase 787 live log for run 51275797467 shows 1,192 eligible Stocks ETF rows, positive-flow breadth 19.7987%, but flow as-of 2026-12-18 was two completed XNYS sessions old at capture (last completed session 2026-12-22). The fixed freshness gate rejected it; no new signal or outcome was added. The ledger still has one completed outcome, candidate and 20-session momentum both selected SH, paired excess 0.00 bps; n=1 is descriptive only and cannot support inference.

The repository connector did not provide a repository-wide Actions run listing in this pass. Run/job claims above are limited to individually inspected run IDs; no exhaustive active-run census is asserted. The first 100 branch results were inspected and returned a pagination cursor; the branch census is incomplete. The first page of up to 100 open PRs was inspected.

## Current public source check
Fresh ETFIQ pages checked 2026-12-23 report data as of 2026-12-21: daily net flow +$15.4bn across 3,768 funds and weekly +$129.7bn across 4,085 funds. ETFIQ's methodology says its computed daily flow is share-count change multiplied by the prior day's NAV; some fallback estimates are explicitly one trading day behind. These figures are descriptive, cover different windows/universes, and do not identify investor type or establish a new Phase 787 observation. The collector's frozen freshness and receipt-time rules remain unchanged. Sources: [daily report](https://etfiq.com/flows/daily/), [weekly flows](https://etfiq.com/flows/), [methodology](https://etfiq.com/methodology/flows).

## Disposition
- Phase 614 adds five metadata observations, not eligible holdings or a predictive feature. NT/NT-A watermark continuity remains unresolved.
- Phase 787 adds no eligible observation; its one completed paired outcome has zero incremental excess. No inference at n=1.
- Phase 499 remains the controlling MOM120 standalone rejection; Phase 426 is not a fresh holdout; Phase 29 remains inadmissible pending corrected cost application and strict PIT/survivorship-aware universe.
- Phase 775–777 remain deterministic corrected lab gates, not market-data experiments. PR #348/#349 remain source-feasibility pilots; PR #351 remains draft and stale on its scheduling rationale.
- No admitted lawful, reproducible PIT security master plus delisted terminal-return panel has been established. This remains the binding blocker for the broad independent-alpha lab.

Global maturity remains **15.0%**. Demonstrated incremental statistical edge, net economic edge and independent chronological OOS remain **0**. No strategy, capital, exposure, F80 or production change.
