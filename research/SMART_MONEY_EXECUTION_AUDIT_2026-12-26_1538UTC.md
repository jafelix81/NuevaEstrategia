# Smart Money Research — execution audit

**Timestamp:** 2026-12-26 15:38 UTC  
**Repository:** `jafelix81/NuevaEstrategia`  
**Disposition:** no alpha or maturity-gate change; Market History universe count requires a narrower interpretation before admission.

## 1. Coordination and Actions

- Read the default-branch `research/SMART_MONEY_RESEARCH_CONTROL_CENTER.md` first and reviewed `research/SMART_MONEY_RESEARCH_CROSS_CHAT_AUDIT_2026-12-01.md`.
- Latest coordinator dry run [51966473833](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51966473833) completed successfully. Its log reports zero other queued/in-progress workflows; no workflow was dispatched.
- Inspected current jobs, steps, logs and artifacts for Form 144 [51935874096](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51935874096), ETFIQ [51915491805](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51915491805), 13F [51885182806](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51885182806), CFTC [51883785551](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51883785551), Market History Phase 789 [51636284224](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51636284224), and Phase 790 [51654814043](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51654814043). All latest listed jobs completed successfully; no run was duplicated.
- Open relevant drafts remain PR #356 (Phase 790), #354 (Phase 789), #348 (Phase 785), #351 (Phase 787 activation) and #339 (Phase 775). No merge/rebase was attempted. PR #356 received follow-up comment [8096834464](https://github.com/jafelix81/NuevaEstrategia/pull/356#issuecomment-8096834464) documenting the universe-count caveat below.

## 2. Phase 790 — what the 20,866 count proves, and what it does not

Run 51654814043 successfully traversed two no-key `/api/v1/universe` pages for `stocks/us`, `timeframe=1d`, requested window 2016-01-01 through 2026-12-24. It returned 20,000 + 866 rows, 20,866 unique `symbol_id` values and symbol keys, no missing identity/span fields, and a terminal cursor. The raw page hashes and receipt metadata were retained in artifact [17796585902](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51654814043/artifacts/17796585902) (SHA-256 `360434ba7d46777776cc6e76ec2236ce0944f90ad6d04ba64e00ead7540e572f`).

**Important correction:** the collector did not pass `bars=1`. The current API reference says `bars=1` counts each instrument's bars in the requested window and drops instruments with no bar in that window; the exports documentation says this exact count path requires an account/API key and returns 401 without one. Therefore the 20,866 rows are a structurally complete *catalogue response under the endpoint's current pagination*, not a verified count of securities with actual daily bars in the requested interval. First/last fields describe each instrument's full stored history; they do not prove historical PIT availability or terminal proceeds. The manifest's caveats were correct; the PR title/wording must not be used to imply a complete daily-return universe.

There is a second provider-documentation reconciliation item. Current live dataset/coverage tables report about 21.3K consolidated 1m instruments but about 14.7K 1d instruments (from 2017-05-15), while the product page advertises about 20.9K symbols and the quickstart/API docs describe 1d bars as derived from consolidated 1m. The current docs are not internally consistent enough to admit a broad daily panel from the catalogue count alone. Reconcile `/v1/stats`, `/v1/timeframes`, `/v1/symbols?dataset=stocks/us&timeframe=1d`, `feed` semantics and actual sample bar responses. Do not infer that 20,866 instruments have daily return history.

## 3. Phase 789 — bounded no-key smoke test

Run 51636284224 succeeded and retained artifact [17787194589](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51636284224), ZIP SHA-256 `78e4059ebbeb478c1991b1b97f846cdce967b0a7c4a649096fd261396d76b360`. Four endpoint requests returned HTTP 200: one universe sample, an AAPL daily-bar sample (2 rows), a bounded corporate-actions sample (39 rows), and a corrections response. This verifies basic reachability/schema only. It does not establish corrections pagination, complete corporate-action history, full historical daily coverage, initial publication vintages or economic outcomes.

The current no-key preview permits one ticker's daily bars over a maximum two-year range, one request per address every 30 seconds; bulk and full-history access require a key. Corrections expose `published_at` and changed fields, but not the previous values. A prospective collector must archive its own original payloads and hashes before corrections arrive; corrections cannot reconstruct vintages before collection began.

## 4. ETFIQ Phase 787 — prospective evidence, no alpha

Run [51915491805](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51915491805) passed 18/18 offline tests and live capture; artifact [17899805723](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51915491805/artifacts/17899805723) remains available.

- Two distinct eligible signal records exist; only one completed outcome exists.
- Completed outcome (entry 2026-12-18, exit 2026-12-21): candidate and comparator both selected SH. Both returned -0.5587% gross; -0.6587%, -0.7587%, and -0.9587% net at 5/10/20 bps per side respectively. Paired excess is exactly 0.00 bps.
- Latest eligible signal: flow as-of 2026-12-23, receipt 2026-12-26 07:28:28.758601 UTC, positive-flow breadth 18.7822%, 1,166 valid stock ETFs, one-session flow age. Candidate selects SH; momentum comparator selects SPY. Scheduled entry/exit: 2026-12-28 / 2026-12-29 XNYS closes. This is pending, not an outcome.
- Other intervening snapshots failed freshness or coverage gates and were not admitted. The preregistered promotion threshold remains at least 60 independent daily observations and positive paired net excess in both 30-observation cohorts, with LOO and block-bootstrap gates. Current inferential status is insufficient observations. Do not tune or promote.

## 5. SEC/CFTC and Short Flow

- Form 144 run 51935874096: both jobs succeeded; seven artifacts retained. Reconciliation covered 3,909 accessions / 14,777 sale events; 1,393 sale-event acceptance timestamps are now recovered in the full ledger, 350 recovered in this poll's join; zero unresolved acceptance clocks; 3,717 research-observation eligible; public-availability certified 0; signal-eligible 0. Descriptive Form 144/Form 4 crosswalk has 44 proposed-sale rows, zero eligible matches.
- Latest Form 4 run 51888017916, 13F run 51885182806 and CFTC run 51883785551 remain successful; no new eligible signals were identified in the latest inspected run inventory.
- No new Short Flow evidence was verified or integrated. Its scheduled monitor remains a separate subordinate stream and was not duplicated.

## 6. Disposition and next gate

- Keep Market History as a **conditional prospective price-source candidate**, not an admitted broad PIT stock panel.
- Do not use the 20,866 Phase 790 count as proof of daily-bar coverage. Reconcile catalogue, timeframe/feed counts and instrument-level bars. For exact window bar counts/bulk free allowance, a free account/API key is required; no key/account was created and no paid request or purchase was made.
- If a free key is provisioned later, store it only as GitHub Actions secret `MARKET_HISTORY_KEY`. Use it only for a bounded, preregistered feasibility cohort; first verify account free allowance, cost endpoint, query semantics and license. Do not buy bars.
- Phase 775–777 remain offline harness validation, not economic results. Phase 499 remains controlling MOM120 rejection; Phase 426 is not a fresh holdout; F80 remains optional.
- Global maturity stays **15.0%**. No new source/PIT admission, statistical edge, net economic edge or independent OOS gate passed. No strategy, production, exposure or capital change; paid-data spend USD 0.

## Current public documentation checked 2026-12-26

- [API reference — universe and `bars=1`](https://getmarkethistory.com/docs/api/reference)
- [Exports — universe semantics and API-key requirement for exact bar counts](https://getmarkethistory.com/docs/exports/)
- [Live dataset coverage](https://getmarkethistory.com/docs/datasets-live/)
- [Coverage page](https://getmarkethistory.com/coverage/)
- [US stock data product page](https://getmarkethistory.com/data/stocks/us/)
- [Quickstart — free no-key daily preview limits](https://getmarkethistory.com/docs/quickstart)
- [Reliability — correction log semantics](https://getmarkethistory.com/docs/reliability/)
