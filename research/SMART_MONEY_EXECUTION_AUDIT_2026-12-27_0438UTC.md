# Smart Money Research execution audit — 2026-12-27 04:38 UTC

## Scope
- Read `research/SMART_MONEY_RESEARCH_CONTROL_CENTER.md` first and the 2026-12-01 cross-chat audit before work.
- Inspected the newest 100 Actions runs (98 success, 2 failures; all 100 completed), 100 most recently updated open PRs, 200 branches across two pages, and the latest 100 artifact metadata entries (4,701 total artifacts reported).
- No active/queued run appeared in the newest 100. Coordinator dry run [52025271192](https://github.com/jafelix81/NuevaEstrategia/actions/runs/52025271192) explicitly found zero other queued/in-progress research runs, zero dispatches and zero vendor/data requests.
- No workflow was dispatched or duplicated; Short Flow was not run and no unverified Short Flow result was imported.

## Latest workflow evidence
- Form 144 [52029394956](https://github.com/jafelix81/NuevaEstrategia/actions/runs/52029394956): offline-regression and live-capture jobs both succeeded. The live log confirms the append-only ledger push to main and successful upload of the seven expected evidence artifacts. Cumulative state remains 3,909/3,909 structured accessions and 14,777 sale-detail rows; 1,393 acceptance timestamps recovered in the cumulative reconciliation; zero unresolved acceptance clocks or integrity conflicts; public-availability-certified = 0 and signal-eligible = 0. The Form 144/Form 4 crosswalk remains 44 proposed-sale rows across 41 Form 4 accessions, not execution evidence.
- ETFIQ Phase 787 [51915491805](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51915491805): scheduled event on `main`; offline and live jobs passed. Artifact 17899805723 is unexpired. Latest captured flow is as-of 2026-12-23, first received 2026-12-26 07:28:28Z. 1,166 valid Stocks-category ETFs; positive-flow breadth 18.7822%; 64.5% coverage-index daily asset coverage for Stocks category. Candidate selects SH (breadth below 50%); 20-session SPY momentum is +2.5069%, so the frozen comparator selects SPY. The signal is eligible, known at 2026-12-26 07:28:28.758601Z, entry 2026-12-28 close, exit 2026-12-29 close. This is the second distinct eligible signal, not a completed outcome.
- Current committed `analysis.json` still has only **one completed independent outcome**. In that completed trade (flow as-of 2026-12-16), both candidate and comparator selected SH; paired excess was exactly 0.00 bps at each cost scenario, with both net returns -0.7587% at 10 bps/side. Thus the new candidate-vs-momentum divergence has no realized outcome yet; inference remains `INSUFFICIENT_INDEPENDENT_OBSERVATIONS`. No threshold, horizon, cost or execution rule was changed.
- Latest Form 4 [51888017916](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51888017916), 13F [51885182806](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51885182806), and CFTC TFF [51883785551](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51883785551) remain successful captures with no new eligible signals; no price/return test was run.
- The two failures among the newest 100 are historical Market History pilot attempts: [51654643508](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51654643508) failed before any request due to a literal escaped newline causing a Python SyntaxError; [51626732202](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51626732202) reached the live capture but failed its final quality gate. The subsequent Phase 789 run [51636284224](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51636284224) passed endpoint smoke tests, and Phase 790's corrected r2 branch is a separate open draft. Neither failure represents a strategy result.

## Repository / PR reconciliation
- First 100 open PRs and first 200 branches inspected; no PR or branch was changed.
- PR #356 (Phase 790) remains a draft, 2 commits ahead / 92 behind main, and non-mergeable. Its collector requests a 20,000-row catalogue page without `bars=1`; it therefore cannot substantiate per-instrument daily-bar counts.
- PR #354 (Phase 789) remains a draft, 3 commits ahead / 89 behind main, and non-mergeable; its successful run was only a bounded endpoint/schema smoke test.
- PR #351 (Phase 787) is a stale divergent draft (18 ahead / 345 behind main). Its claim that scheduled capture is not running on the default branch is now superseded: main contains the Phase 787 workflow and the latest capture [51915491805] was explicitly triggered by `schedule` on `main`. The workflow is already operating; do not merge the stale branch or duplicate it.
- PRs #348/#349 and the 13F stack remain drafts; no merge was justified. No open branch/PR was force-updated or pruned.

## Market History current-source check
Official documentation was searched again on this run:
- [API reference](https://getmarkethistory.com/docs/api/reference) says `/api/v1/universe` with `bars=1` counts exact daily bars, drops instruments with no bars in the window, and returns at most 1,000 instruments per page. This mode requires authentication; the unmetered no-key catalogue request is not equivalent. The exact-count operation does not consume bars, but requires a free account/API key.
- [Exports guide](https://getmarkethistory.com/docs/exports/) explicitly states `bars=1` returns 401 without authentication. Therefore PR #356's no-key 20,866 catalogue rows remain catalogue-only, not a verified daily-history universe.
- [Changelog](https://getmarkethistory.com/docs/changelog) continues to document the 2026-12-14 method-4 gap fill and flags, plus the ongoing departed-name backfill. Preserve `is_gap` and `gap_fill_method`; do not silently blend method-4 rows into ordinary consolidated bars.
- [Reliability guide](https://getmarkethistory.com/docs/reliability/) confirms historical bars can be corrected and that correction logs identify publication time/range/fields, but do not furnish a full immutable first-publication vintage of every bar. Prospective raw response snapshots, headers, hashes and local receipt clocks remain necessary.
- [US equity guide](https://getmarkethistory.com/docs/guides/historical-stock-market-data/) describes inactive histories and ongoing departed-name additions. Coverage completeness and historical identity remain unproven.
- No API key/account was created, no billed route or bulk export was called, and no paid data was purchased. Human prerequisite remains a free account/key and adding GitHub Actions secret `MARKET_HISTORY_KEY`; no further work can honestly certify the exact per-symbol daily coverage gate without that credential.

## Decision / maturity
- Keep Market History as a conditional candidate, not an admitted strict-PIT stock panel.
- Continue the already-running, preregistered ETFIQ prospective experiment without tuning. Wait for the 2026-12-28/29 signal outcome; do not treat it as evidence until both label points are available.
- Do not extend harness-only phases. Independent Alpha harness remains implementation validation only; no admitted broad price panel or stock alpha test.
- Phase 499 remains the controlling MOM120 rejection; Phase 426 is not a fresh holdout; F80 remains optional.
- Global maturity remains **15.0%**. Statistical edge, net economic edge and independent chronological OOS gates remain zero. No strategy, capital, exposure or production change; paid-data spend USD 0.
