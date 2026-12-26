# Smart Money Research — execution audit

**Timestamp:** 2026-12-26 1738 UTC  
**Repository:** `jafelix81/NuevaEstrategia`  
**Disposition:** no alpha or maturity-gate change; latest SEC capture reconciles existing events, while the independent stock-price panel remains blocked by the Market History account/key and historical-vintage limitations.

## 1. Coordination and current repository state

- Read the canonical Control Center first and reviewed the 2026-12-01 cross-chat audit before acting.
- Current `main` head at inspection: `cb8da2aedac5106612c3bcc6b5fe022d13e84dd8`, containing the latest scheduled Form 144 append-only capture.
- Latest 30 Actions runs inspected. The newest is Form 144 run [51976854643](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51976854643), completed successfully at 16:41 UTC. The 30-minute coordinator [51966473833](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51966473833) completed successfully at 15:13 UTC and its log reported zero other queued/in-progress runs at that time. A fresh API check at 17:38 UTC returned **zero in-progress and zero queued runs**.
- Inspected jobs, step summaries, logs and artifacts for Form 144 [51976854643], ETFIQ [51915491805], Form 4 [51888017916], 13F [51885182806], CFTC [51883785551], and Phase 790 [51654814043]. All inspected jobs completed successfully; listed artifacts are unexpired. No workflow was dispatched or duplicated.
- First page of 100 branches and first page of 100 open PRs were inspected; these are paginated listings, not claimed exhaustive. Relevant open drafts include #356 (Phase 790), #354 (Phase 789), #351 (Phase 787), #348 (Phase 785), #349 (Phase 786), #339–#341 (independent-alpha harness).
- Phase 787 is already executing on the default branch: run [51915491805](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51915491805) is a scheduled event with `head_branch=main`, and the main-branch workflow contains a schedule trigger. PR #351 remains open/draft and its branch is diverged (18 commits ahead / 329 behind main in the compare response); do not merge it blindly. The scheduled run is evidence of the current mainline capture path.
- No new Short Flow evidence was verified; the subordinate monitor was not duplicated.

## 2. Latest SEC captures

### Form 144 — run 51976854643

Both `offline-regression` and `live-capture` jobs passed. The post-capture checks report:

- 3,909 event accessions and 3,909 structured-detail accessions; 25,756 sale-detail rows.
- 3,717 research-observation-eligible accessions; 1,682 with formal plan dates; 1,612 with both plan date and research-observation eligibility.
- 350 acceptance timestamps recovered from the reconciliation sidecar; zero unresolved acceptance clocks, zero reconciliation mismatches.
- Public availability certified: **0**. Signal eligible: **0**.
- Descriptive Form 144/Form 4 crosswalk: 44 proposed-sale rows; 41 matched Form 4 accessions; 21 multi-owner accessions quarantined; 36 Form 4 accessions without a single-owner identity; 10 proposed-sale matches still lack owner identity. Crosswalk disposition remains descriptive only, with zero signal-eligible matches.
- The poll did not create a public-availability clock or authorize an alpha test. The two-file append-only update was persisted to main in commit [cb8da2a](https://github.com/jafelix81/NuevaEstrategia/commit/cb8da2aedac5106612c3bcc6b5fe022d13e84dd8).

### Other latest source captures

- Form 4 [51888017916]: both jobs passed. The poll observed no new accession events; 10 bounded accessions were parsed (39 detail rows, 80 footnote-reference rows); 9 single-owner and 1 multi-owner accession in this backfill batch. Signal eligibility remains zero.
- 13F [51885182806]: 33 accession observations, no new accessions, no holdings downloaded, no research- or signal-eligible observations.
- CFTC TFF [51883785551]: 17/17 offline tests passed; 3,067 historical rows unchanged; no new reports/revisions; zero signal-eligible historical rows; alpha test not authorized.

## 3. ETFIQ Phase 787 — latest evidence remains insufficient

Run [51915491805](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51915491805) passed 18/18 offline tests and live capture.

- Two distinct eligible signal records; one completed outcome.
- Completed 2026-12-18 entry / 2026-12-21 exit: candidate and momentum comparator both selected SH. Paired excess = 0.00 bps at every tested cost; at 10 bps per side both net returns were -0.7587%.
- Latest eligible signal: flow as-of 2026-12-23; positive-flow breadth 18.7822%; 1,166 valid stock ETFs; received 2026-12-26 07:28:28 UTC. Candidate SH vs SPY momentum comparator; planned 2026-12-28 entry / 2026-12-29 exit. It is pending and not an outcome.
- Current analysis reports one completed independent observation and `INSUFFICIENT_INDEPENDENT_OBSERVATIONS`. The preregistered no-tuning gate remains 60 independent daily observations, two 30-observation cohorts, positive leave-one-out lower bound and a 95% block-bootstrap interval above zero at 10 bps/side. No promotion or strategy change.

## 4. Market History and price-panel feasibility

Fresh public documentation checked on 2026-12-26:

- The current [coverage table](https://getmarkethistory.com/docs/coverage/) lists approximately 14K instruments with stored daily bars and 18.2K with 1-minute bars, while the [product page](https://getmarkethistory.com/data/stocks/us/) advertises about 20.9K symbols. The [historical-data guide](https://getmarkethistory.com/docs/guides/historical-stock-market-data/) describes delisted instruments and notes departed-name backfill is still being added. These figures must not be conflated.
- Phase 790 run [51654814043](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51654814043) succeeded and its 30-day artifact [17796585902](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51654814043/artifacts/17796585902) is still available. Its code requests 20,866 catalogue rows over two pages but omits `bars=1`; this is a listing census, not an exact daily-bar count or proof of complete PIT/delisted terminal proceeds. PR #356 remains draft. No source admission or progress increase.
- The [Quickstart](https://getmarkethistory.com/docs/quickstart) says no-key daily previews are one ticker per address every 30 seconds and limited to the last two years; full-history and bulk/multi-ticker pulls require a key. A free account's monthly allowance covers 1h and longer, including daily bars. The [API reference](https://getmarkethistory.com/docs/api/reference) documents the separate exact-count/bulk route. The correction log provides publication clocks and changed ranges/fields, not the superseded values; only prospective raw snapshots can preserve future vintages.
- Human action remains: create a free Market History account/key and add it only as GitHub Actions secret `MARKET_HISTORY_KEY`. No key is available to this run. No paid plan, purchase, vendor contact or data spend occurred (USD 0).

## 5. Disposition

- Independent-alpha Phase 775–777 remains an offline harness only; no admitted price panel means no valid economic test for the three candidates.
- Phase 499 remains the controlling MOM120 standalone rejection; Phase 426 is not a fresh holdout. F80 remains optional.
- **Global maturity remains 15.0%.** No statistical edge, net economic edge or independent chronological OOS gate changed. No strategy, production, capital or exposure change.
