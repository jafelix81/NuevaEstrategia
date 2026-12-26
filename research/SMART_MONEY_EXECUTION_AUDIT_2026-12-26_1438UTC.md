# Smart Money Research execution audit — 2026-12-26 14:38 UTC

## Scope
Re-read `research/SMART_MONEY_RESEARCH_CONTROL_CENTER.md` first and the 2026-12-01 cross-chat audit. Inspected the latest 30 Actions runs, queued/in-progress run endpoints, latest Form 144/Form 4/13F/CFTC/ETFIQ jobs, selected logs and artifacts, latest main commits, first 100 open PRs and first 100 branches. Branch and PR listings remain paginated.

## Current Actions and capture state
- Latest 30-run inventory ends at Form 144 scheduled run [51935874096](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51935874096), created 2026-12-26 10:38:59 UTC; it completed successfully. Explicit `in_progress` and `queued` queries both returned zero. The 30-minute coordinator [51921929568](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51921929568) completed successfully at 08:29 UTC and observed zero other active/queued runs. No workflow was dispatched or duplicated.
- Phase 787 [51915491805](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51915491805): offline and live jobs succeeded; 18/18 tests passed. Artifact [17899805723](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51915491805/artifacts/17899805723) is unexpired. Latest flow vintage remains 2026-12-23, 1,166 valid stock ETFs, positive-flow breadth 18.7822%; latest of four source receipts 2026-12-26 07:28:28.758601 UTC. Two signals / one completed outcome. Completed outcome selected SH for both candidate and momentum comparator, paired excess 0.00 bps at 5/10/20 bps per-side costs. Second signal remains prospectively scheduled for 2026-12-28 close to 2026-12-29 close; no outcome exists yet. No inference or alpha claim.
- Form 144 [51935874096]: both jobs succeeded; seven artifacts unexpired. Ledger 3,909 accessions; 3,717 research-observation eligible; 350 acceptance timestamps recovered; zero unresolved acceptance clocks; zero public-availability-certified and zero signal-eligible. Crosswalk remains descriptive only.
- Form 4 [51888017916]: both jobs succeeded; no new accessions; ten bounded accessions backfilled; 39 detail rows and 80 footnote references appended; zero signal-eligible.
- 13F [51885182806]: all four feed snapshots complete; 33 accession observations; zero new accessions, holdings downloads or signal-eligible observations.
- CFTC [51883785551]: capture/tests succeeded; 3,067 historical rows and zero signal-eligible rows.
- No new Short Flow evidence was verified for master integration. Its existing rights hold and NO-GO disposition remain.

## Material correction — Market History documentation
The fresh documentation check changes the interpretation recorded in the 10:40–13:38 notes:
- The current dataset page says `stocks/us` has 20.9K symbols and stores `1s`, `1m` and `1d` bars. The dataset documentation says ordinary `stocks/us` bars at all timeframes are from the consolidated tape; `feed=iex` is a separate IEX-only feed, with 1-second bars and roughly 2–3% of consolidated volume. Thus the prior statement that the daily `1d` series is IEX-only / ~14.7K is not supported by the current detailed dataset documentation and should not be repeated as fact. The older historical-stock guide still contains conflicting/stale wording (one-minute source and an earlier 15,760-ticker count); provider documentation is internally inconsistent and needs endpoint-level reconciliation.
- The 20,866-row Phase 790 result remains a catalogue response, not proof that every listed symbol has a complete daily history, or that departed-name backfill is finished. The provider itself says missed departed companies are being added nightly.
- A major new PIT capability is documented: the free `/api/v1/corrections` log records `published_at`, dataset/feed/timeframe/ticker, affected range, change type, fields and row count. The provider explicitly recommends polling it with an overlap window and persisting unseen IDs. This enables prospective correction-vintage tracking from now onward. It does **not** supply old field values in the correction entry, so it cannot by itself reconstruct the pre-correction value for historical dates before our own snapshots began. Start immutable raw-bar and correction-log archives together; never treat today's corrected historical bars as a historical first-seen vintage.
- Daily no-key preview is limited to one ticker per request and two years; bulk/multi-ticker and full-history queries require an API key. Current pricing/home documentation advertises a free allowance of 250,000 bars/month at 1h and longer, which includes daily bars; minute bars require purchased bars. This is a potential no-purchase pilot path, subject to account/key creation and confirming actual allowance in the dashboard. No key was available to this run; no secret was created or changed and no paid data was purchased.
- A free API key is therefore still the concrete human action needed to test a multi-ticker daily panel. Add it only as GitHub Actions secret `MARKET_HISTORY_KEY`; never place the token in chat, code, commits or artifacts.

Sources checked 2026-12-26:
- [Dataset coverage and feed semantics](https://getmarkethistory.com/docs/coverage) (stocks/us lines 145–168).
- [Current US stock product page](https://getmarkethistory.com/data/stocks/us/) (20.9K symbols; stored 1s/1m/1d).
- [Historical stock guide](https://getmarkethistory.com/docs/guides/historical-stock-market-data/) (contains conflicting earlier wording/count; retain as discrepancy, not controlling feed interpretation).
- [Reliability / corrections](https://getmarkethistory.com/docs/reliability) (correction log fields and prospective polling protocol).
- [Quickstart](https://getmarkethistory.com/docs/quickstart) and [pricing/home](https://getmarkethistory.com/) (free key/account and 250K monthly 1h+ allowance).
- [Licence summary](https://getmarkethistory.com/docs/can-i/) (internal research/backtesting permitted; raw redistribution prohibited).

## PR / branch state
- PR #356 remains open/draft, no reviews and no new response after the earlier coverage discrepancy comment. Its Phase 790 traversal is still catalogue evidence only. Add a follow-up comment correcting the prior IEX/daily interpretation and recording the corrections-log opportunity.
- PR #354 Phase 789 remains open/draft; its smoke test does not establish strict PIT historical vintages.
- Independent-alpha PR stack #339–#341 remains draft/harness-only. No market-data candidate test is admitted.
- First 100 open PRs and first 100 branches were inspected; lists are paginated. No branch cleanup or blind merges.

## Decisions and next gate
1. Keep Market History conditional, not admitted yet. Reconcile live `/api/v1/stats` and `/api/v1/symbols?dataset=stocks/us&timeframe=1d` with Phase 790 IDs; sample representative active, delisted, reused-ticker and low-volume names for actual 1d bars and full ranges.
2. Once the free key is provisioned, use a capped, cost-estimated daily pilot (e.g. a stratified cohort including delisted/reused-ticker names) within the stated free 250K-bar monthly allowance. Archive raw bars, exact query/receipt times, headers, SHA-256, correction-log snapshots and all new correction IDs. Preserve each correction's published_at; do not backdate.
3. Audit corporate-action announcement/first-seen clocks separately. The action table's effective dates are not themselves publication timestamps. Keep historical pre-archive vintages uncertified.
4. Only after universe identity, delisting terminal proceeds, adjustment semantics, correction lineage and ex-ante availability pass should the independent-alpha lab run discovery/validation. The untouched holdout remains embargoed until a new protocol explicitly freezes its boundary.
5. Do not rerun Phase 29; Phase 775–777 remain the corrected harness, not economic evidence. Phase 499 remains the controlling MOM120 rejection; Phase 426 is not a fresh holdout. F80 stays optional.

## Global maturity
15.0% unchanged. The new corrections log materially improves the prospective data-feasibility path but does not yet pass source/PIT admission, statistical alpha, net economics or independent OOS. No strategy, production, capital or exposure change. Paid-data spend USD 0.
