# Smart Money Research execution audit — 2026-12-24 14:40 UTC

## Scope and repository state
- Read the canonical Control Center first and reviewed the required 2026-12-01 cross-chat audit before acting.
- Default branch: `main`, HEAD `68261eed59219a4af07cd157fbc78597da429572` at PR #352 creation.
- Queried the latest 30 Actions runs. Before this execution's new PR, all returned runs were completed; no queued/in-progress run was duplicated. Current run inventory now includes Phase 775 workflow run [51606658235](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51606658235), triggered by PR #352, queued at 14:39:44Z. It is the only active job observed; do not dispatch another.
- Current tree contains 1,401 entries and is not truncated. The first 100 branch results are only a partial branch inventory; do not claim an exhaustive branch census.
- Relevant open PRs checked: #339 (old Phase 775 branch; draft and stale), #348 (Market History pilot; draft), #349 (CompanyFacts clock feasibility; draft), #351 (ETFIQ Phase 787; draft, stale branch), and new #352 (Phase 788 comparator gate; draft). #339/#348/#349/#351 remain unmerged and are not used as bases.

## Latest verified Actions evidence
- **Form 144 — run 51570450748:** both `offline-regression` and `live-capture` jobs succeeded; 125 offline tests passed. Post-capture accession PIT join reconciled 3,909 structured accessions and 3,909 events; 3,717 research-observation eligible; 1,682 with formal plan dates; 1,612 both plan-date and research-observation eligible. Public availability certified = 0; signal eligible = 0. Acceptance reconciliation covered all 3,909 events, zero unresolved acceptance clocks. Crosswalk: 38 proposed-sale rows; 16 multi-owner accessions and 10 transaction-reuse cases quarantined; 28 Form 4 accessions without single-owner identity. Seven artifacts retained/unexpired at inspection.
- **Form 4 — run 51566488069:** both jobs succeeded; 92 offline tests passed. Five new feed accession candidates were captured; ten accessions were parsed with zero parse errors. Both Form 4/Form 4-A watermark/continuity gates passed. Research-observation eligible = 0; signal eligible = 0; public availability certified = 0. Artifact 17759508145 retained.
- **13F — run 51539937274:** both jobs succeeded; 37 offline tests passed; all four feed snapshots completed; zero new accessions and no new holdings/signal.
- **CFTC TFF — run 51494294014:** scheduled prospective capture succeeded; no new economic result reported.
- **ETFIQ Phase 787 — run 51536804026:** both jobs succeeded; 17/17 tests passed; 1,241 valid daily stock ETFs, positive-flow breadth 13.5375%; latest flow as-of 2026-12-21 was two completed XNYS sessions old at capture and correctly rejected. SPY/SH TRI was current through 2026-12-22. Only one paired outcome is complete: candidate and momentum both held SH; paired net excess 0.00 bps, n=1. No inference or signal admission.

## Fresh public Market History re-check — 2026-12-24
- The current coverage pages have moved since the prior check: public coverage now reports approximately 21.3K US stock/ETF tickers, 12.4K still trading and 8.4K ended; 1-minute bars begin 2016-01-01, while the separate 1-day series begins 2017-05-15. The US stock endpoint describes consolidated-tape minute bars and includes inactive/delisted tickers, but says departed companies missed by the catalogue are still being added in nightly updates. This is not a complete survivor-free universe certificate.
- No-key daily history is limited to newest 100 bars or requested ranges within two years, one request per address per 30 seconds. A signed-in free account receives a monthly allowance for 1h-and-longer bars over full history; multi-ticker/bulk history requires an API key. No account, key, paid query, vendor contact or purchase was made.
- The corrections endpoint exposes immutable correction events with `published_at`, ticker, range, fields and added/replaced/withdrawn status. This can support a **prospective** vintage collector that stores first receipt, raw response hash, polling bounds and correction sequence. It does not reconstruct first-public values before collection began. Corrections can affect historical bars, and reused-ticker history can be re-keyed without a correction event when values do not change; security identity must therefore use stable IDs and effective-dated reference data, not ticker alone.
- The current docs also state that official closing-auction prints are added after initial bars and corrections record affected fields. That must be incorporated into any daily return vintage policy. Market History remains conditional for a narrow prospective pilot only; not admitted for retrospective broad-stock alpha or untouched historical holdout.

## Phase 788 — comparator methodology repair
- The previous blocker was confirmed in current-main `research/phase775_independent_alpha_gate.py`: `assert_matched_exposure` requires date-by-date identical gross/net exposure. This is appropriate for a strict paired-book test but prevents a meaningful variable-weight volatility-target versus constant-weight comparator.
- Created draft PR [#352](https://github.com/jafelix81/NuevaEstrategia/pull/352), branch `phase788-matched-average-exposure-gate`, from current main. It adds `assert_matched_average_exposure`: identical dates/rebalance calendar, equal mean gross and net exposure, finite/nonnegative gross exposure and common hard gross-exposure cap. The original strict daily-path gate is retained. Added positive and fail-closed negative regression cases.
- The new gate explicitly does **not** claim equal realized risk or alpha; subsequent economic work must still preregister common dates, exposure cap, cost schedule, turnover accounting, risk metrics, bootstrap/LOO and untouched OOS.
- PR #352 is draft; its Phase 775 Actions check [51606658235](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51606658235) is queued. No test result is claimed and no merge was made.

## Disposition
- No new Short Flow evidence was independently verified; the stream remains owned by its separate monitor.
- Phase 499 remains the controlling MOM120 standalone rejection; Phase 426 is not a fresh holdout. Phase 29 remains inadmissible. No candidate has demonstrated incremental statistical alpha, net economic edge, bootstrap/LOO promotion or independent chronological OOS.
- No strategy, F80, universe, production, portfolio, capital or exposure change. Paid-data spend USD 0.
- Global maturity remains **15.0%**; no gate score changed. This run adds a methodology gate and improves prospective source understanding, but neither is evidence of alpha.

## Sources checked
- [US stock coverage](https://getmarkethistory.com/data/stocks/us/)
- [Dataset coverage](https://getmarkethistory.com/docs/coverage/)
- [Historical stock data access limits](https://getmarkethistory.com/docs/guides/historical-stock-market-data)
- [Correction/vintage semantics](https://getmarkethistory.com/docs/reliability)
- [Current changelog](https://getmarkethistory.com/docs/changelog)


## Phase 788 CI completion — 2026-12-24 14:40 UTC
- PR #352 Actions run [51606658235](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51606658235) completed successfully. The `offline-gates` job compiled the module/tests and ran **43/43 deterministic tests**, including the new average-exposure pass case, average-exposure mismatch rejection, gross-cap rejection and rebalance-calendar mismatch rejection.
- This validates the comparator gate implementation only. It does not validate a market-data panel, equal realized risk, any strategy return, statistical alpha, net economic edge or OOS performance. PR #352 remains draft/unmerged. No additional workflow was launched.
