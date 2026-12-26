# Smart Money Research execution audit — 2026-12-26 23:38 UTC

## Scope and coordination
- Read the canonical Control Center first, then the 2026-12-01 cross-chat audit.
- Inspected the latest 30 repository Actions runs. All 30 were completed; no queued or in-progress run appeared in that window.
- Latest coordinator dry run [52025271192](https://github.com/jafelix81/NuevaEstrategia/actions/runs/52025271192) completed successfully at 23:31:18 UTC. Its decoded job log explicitly reports zero other queued/in-progress runs, zero research workflows dispatched, and zero vendor/data requests.
- No workflow was dispatched or duplicated. The Short Flow monitor was not run or duplicated; no new Short Flow evidence was integrated.

## Actions evidence inspected
- Coordinator [52025271192](https://github.com/jafelix81/NuevaEstrategia/actions/runs/52025271192): job `inspect-active-work` successful; no artifact expected.
- Form 144 [52004387901](https://github.com/jafelix81/NuevaEstrategia/actions/runs/52004387901): offline regression and live capture both successful; seven artifacts inspected and unexpired (IDs 17934165793, 17934011078, 17933752467, 17933478468, 17933457553, 17933453579, 17933143322).
- ETFIQ Phase 787 [51915491805](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51915491805): both jobs successful; artifact 17899805723 unexpired.
- Form 4 [51888017916](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51888017916): both jobs successful; artifact 17888089957 unexpired.
- 13F [51885182806](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51885182806): both jobs successful; artifact 17887775343 unexpired.
- CFTC TFF [51883785551](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51883785551): prospective capture successful; artifact 17886467393 unexpired. Log reports 3,067 stored rows, no new report/revision, zero signal-eligible historical rows and alpha test not authorized.

## Latest research dispositions
- Form 144: 3,909/3,909 structured accessions; 14,777 sale-detail rows; 3,717 research-observation eligible; 1,682 formal plan dates; 1,612 both plan-date and research-observation eligible. Acceptance reconciliation recovered 350 timestamps, with zero unresolved rows or integrity mismatches. Public-availability certified = 0; signal eligible = 0.
- Form 144/Form 4 crosswalk: 44 proposed-sale rows across 41 Form 4 accessions; 21 multi-owner accessions quarantined; 36 Form 4 accessions without single-owner identity; 10 transaction-reuse cases quarantined; zero signal-eligible matches. The live log confirms these are proposed-sale matches, not execution evidence.
- Form 4: no new accession event in run 51888017916; 10 bounded accessions parsed without parse errors (nine single-owner, one multi-owner); no signal-eligible rows.
- 13F: 33 accession observations, zero new accessions, zero research-observation or signal-eligible rows. No new holdings/source lineage to promote.
- ETFIQ Phase 787: latest live capture has flow as-of 2026-12-23, positive-flow breadth 18.7822%, and two prospective signals with one completed outcome. The completed paired observation selected SH for both candidate and comparator (0.00 bps paired excess; both net returns -0.7587% at 10 bps per side). The other SH-versus-SPY-momentum observation is pending for the scheduled 2026-12-28/29 close window. With one completed outcome, no inference or promotion is warranted.
- Phase 499 remains the controlling MOM120 standalone rejection. Phase 426 is not a fresh holdout. Phase 775–777 remain deterministic offline harness validation (43/43), not a market-data backtest or alpha result.

## New public-source/licensing update — Market History
Checked the live [Terms of Service](https://getmarkethistory.com/docs/terms), [changelog](https://getmarkethistory.com/docs/changelog), [US equity guide](https://getmarkethistory.com/docs/guides/historical-stock-market-data/), and [reliability documentation](https://getmarkethistory.com/docs/reliability/) on 2026-12-26.

- Terms effective 2026-12-16 now explicitly allow a company one account for itself or its parent/subsidiary group; internal storage/processing/research/backtesting; and sending raw Data to ChatGPT/Codex for the user's own processing, provided the AI service does not republish/redistribute it. Raw bulk redistribution remains prohibited. This removes the prior licensing ambiguity for internal company research and AI-assisted analysis, subject to the stated restrictions.
- The free account monthly allowance covers 1h and longer bars; daily bars qualify. Bulk/multi-ticker historical pulls still require a key. No account or key was created in this run, and no billed route was queried. Human action remains: create the free account/key and add it as GitHub Actions secret `MARKET_HISTORY_KEY` before a bulk pilot. No purchase is required for the free allowance.
- The current product page advertises about 20.9K symbols and newest bars through 2026-12-24, while the guide's explicit count is 15,760 tickers as of 2026-11-10. Treat the counts as differently dated and not a coverage-completeness proof. The guide states inactive histories are retained, but the provider is still adding departed companies missed by the universe; the 2026-12-12 changelog says up to 1,280 no-merger-record delisted companies are being added. Completeness is therefore still unproven.
- The 2026-12-14 correction filled missing minutes for 414 of 847 frequently trading names using another vendor's records. These bars carry `is_gap=true` and `gap_fill_method=4`; derived 1h/1d bars are flagged too. Any panel must preserve the flags and predeclare exclusion/sensitivity treatment.
- Corrections have `published_at` and affected ranges/fields, but do not provide superseded values or a full per-bar initial-publication history. Historical first-seen PIT cannot be reconstructed from today's bars plus the correction log. Immutable raw snapshots, headers, hashes and project receipt clocks are still required prospectively.
- Provider reliability documentation still states no SLA and a single host. Official close additions can revise served 1h/1d aggregate volume, trade_count and vwap; raw capture and corrections ledger remain mandatory.

## Repository state
- Main at audit start: `d48f2b4273e6ee10b9148a64478128f641965915`.
- First 100 open PRs and first 100 branches were inspected; both inventories are paginated. Relevant open drafts remain #356 (Phase 790; 2 commits ahead / 85 behind main), #354 (Phase 789; 3 ahead / 89 behind), #351 (Phase 787), #348 (Phase 785), and the 13F stack #332/#335. No PR or branch was merged, closed, or modified. Do not merge divergent pilot branches blindly.
- No new Short Flow evidence was verified. No capital, exposure, strategy, or production setting changed. Paid-data spend = USD 0.

## Decision
Market History's internal-use/AI-processing licence is no longer the blocker. The remaining human blocker is provisioning a free API key for bulk historical retrieval. Even after key provisioning, source admission remains conditional on a bounded, stratified daily-bar pilot that verifies security identity, missing/delisted names, corporate-action semantics, gap-fill flags, corrections, terminal outcomes and prospective first-receipt vintages. Do not run a stock alpha backtest until those checks pass.

Global maturity remains **15.0%**: no statistical edge, net economic edge or independent chronological OOS gate changed. F80 remains optional.
