# Smart Money Research execution audit — 2026-12-24 15:42 UTC

## Scope and coordination
Re-read `research/SMART_MONEY_RESEARCH_CONTROL_CENTER.md` and `research/SMART_MONEY_RESEARCH_CROSS_CHAT_AUDIT_2026-12-01.md` before acting. The latest repository Actions inventory was inspected (30 most recent runs); no pre-existing run was queued or in progress. No Short Flow workflow was duplicated or its work reassigned.

## Phase 788 comparator gate — current-mainline correction
- The earlier PR #352 / run [51606658235](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51606658235) passed 43/43 deterministic tests, but its branch was based on an older main SHA and had diverged (4 commits behind). It was not accepted as current-mainline validation.
- Reapplied the 49-line `assert_matched_average_exposure` comparator and 20 lines of regression coverage onto a clean branch from current main (base SHA `8b202783ed95898daf3dfe4091f88aea38a4c249`), preserving all current Phase 775 code.
- Clean PR [#353](https://github.com/jafelix81/NuevaEstrategia/pull/353), run [51617013291](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51617013291): Python compilation and **43/43 deterministic tests passed** on the current-mainline branch. The gate enforces identical dates/rebalance calendar, equal mean gross and net exposure, finite nonnegative gross exposure and a common hard gross cap; strict daily path matching remains available.
- PR #353 was merged by squash as [`2799d874ff5134b8c329da0f8a0d974f62ee533e`](https://github.com/jafelix81/NuevaEstrategia/commit/2799d874ff5134b8c329da0f8a0d974f62ee533e). Older duplicate PR #352 was closed as superseded. This resolves a methodology/code gate only. Average exposure is not equal realized risk; future reports must still show volatility, drawdown and tail risk. No strategy was run and no alpha claim is made.

## Market History source re-check (public docs)
Reviewed the current [US equity history guide](https://getmarkethistory.com/docs/guides/historical-stock-market-data), [API reference](https://getmarkethistory.com/docs/api/reference), and [reliability/corrections guide](https://getmarkethistory.com/docs/reliability):
- Public documentation currently describes about 20.9K US stock/ETF instruments, including 7,228 delisted tickers; daily bars are available without a key for the newest 100 or a requested range within the last two years, with one dated request per address every 30 seconds.
- The free `/api/v1/universe` endpoint can enumerate instruments traded in a date range, including delisted names and earlier holders of reused tickers. Rows carry stable `symbol_id`; a reused ticker is explicitly split into instrument keys. This is materially more promising for a bounded historical-universe feasibility audit than a static current ticker list, but it is not by itself proof of complete historical coverage or ex-ante membership knowledge.
- The free `/api/v1/corrections` feed supplies `published_at`, affected ranges and changes. The provider says entries can appear after their publication time; ticker re-keying can occur without a value-change correction. A strict collector therefore still needs overlapping polls, its own UTC first-receipt bound, immutable raw responses/hashes, stable instrument IDs, and correction/version lineage. Daily bars are published about the next UTC morning for the previous session.
- Direct API endpoint probes were not retrievable through the web client in this run. No live payload, headers or correction rows were independently captured. PR #348 remains draft and its own description says its prior workflow only validated the offline snapshot writer, not a live capture.
- Disposition: **conditional candidate for a small no-key prospective capture and bounded two-year historical cohort**, not yet an admitted broad PIT price/terminal-return panel. Do not create an account/key, incur spend or request paid routes. The 2026-12-02+ untouched holdout boundary remains; the current prospective sample is too short for robust inference.

## Other evidence / dispositions
- Phase 787 latest verified outcome remains n=1: candidate and momentum comparator both selected SH; paired net excess 0.00 bps. ETFIQ flow as-of 2026-12-21 was two XNYS sessions old at the Dec 24 capture and correctly failed the frozen one-session freshness gate. No inference or signal admission.
- SEC Form 144, Form 4, 13F and CFTC captures remain source/lineage evidence only; signal eligibility remains zero as last verified. No Short Flow evidence was independently verified for master integration.
- Phase 499 remains the controlling MOM120 standalone rejection; Phase 426 is not a fresh holdout. Phase 29 is not rerun/promoted until its cost/PIT defects are corrected.
- No data vendor account/key, paid data, manual dispatch, capital/exposure/F80/production change, or strategy promotion.

## Project score and next concrete gate
**Global maturity remains 15.0%.** Phase 788 is now integrated and tested on current main, but statistical edge, net economic edge and independent chronological OOS remain zero. Do not rescore for this code-only gate.

Next: obtain a real no-key Market History capture through a repository-runner path (small fixed cohort first), audit the returned universe/symbol IDs, raw bars, headers, corrections and first-receipt clocks, then decide whether an economic experiment can be admitted. Do not begin a return test until the data and outcome lineage gates are demonstrated.
