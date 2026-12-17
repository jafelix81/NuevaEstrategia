# Phase 785 — Market History public coverage clarification

**Checked:** 2026-12-17 05:38 UTC  
**Scope:** public documentation/status cross-check only; no API payloads captured in this run.

## Current public evidence

- Market History's status page was checked at **2026-12-17 02:18:57 UTC**. The website and Query API were operational; `stocks/us` was green with last successful refresh **2026-12-16 15:13 UTC**. This is a freshness indicator, not an SLA or proof of complete historical coverage.
- The US-stock marketing/data page lists **20.8K symbols** and says delisted tickers are included, but explicitly says departed companies the universe missed are still being added.
- The live dataset coverage table distinguishes products: **1-minute bars: 21.2K instruments from 2016-01-01; daily bars: 14.6K instruments from 2017-05-15**. Therefore the 20.8K catalogue headline must not be treated as the daily-bar research universe. The 5.6K ended / 12.8K still-trading counts on the coverage page are useful catalogue context, not proof that every ended security has complete daily terminal outcomes.
- The free no-key daily preview is restricted to one ticker per request, latest 100 rows by default, or a date range within the last two years at one request per address every 30 seconds. This can support a small schema/receipt pilot, not a full-history cross-sectional return panel.
- The public corrections endpoint records changes and their `published_at` time. That is a correction-publication clock, not the original first-publication timestamp for each historical bar. Corporate-action samples are fixed-window samples, not a complete action ledger.

## Execution and admission status

- The Phase 785 collector remains an implementation-only draft in [PR #348](https://github.com/jafelix81/NuevaEstrategia/pull/348). GitHub Actions run [49985610312](https://github.com/jafelix81/NuevaEstrategia/actions/runs/49985610312), on head commit `7d294e7f5ccf2134029e578bb06dcc6b64cc1215`, completed successfully on 2026-12-17 05:40 UTC; its `offline-tests` job passed both unit tests. This validates byte/hash/receipt-metadata preservation and overwrite refusal only; it does not test live API compatibility or source coverage. The PR remains open and in draft.
- The public API endpoints for the four planned snapshots (instrument reference, daily bars, fixed corporate-action sample and corrections) were inaccessible through the current web retrieval path. The official live AAPL preview page renders sample rows, but this is not a retained raw response with response headers, receipt timestamp and SHA-256.
- No API key, paid route, account, or vendor purchase was used. No market-data bytes were archived. Do not claim the Phase 785 collector has been live-executed or that its offline tests passed.
- The latest SEC 13F capture (run 49968565385) completed both jobs successfully; 37 offline tests passed, four feed snapshots were complete, and **zero new accessions** were found. It downloaded no filing XML or holdings and left signal eligibility at zero.
- The latest Form 144 capture (run 49962850172) completed both jobs successfully; it added 34 unique new accessions and 209 detail rows. Research-observation eligibility was 3,182 accessions in the joined ledger, but public availability certification and signal eligibility remained zero.
- The latest CFTC TFF run (49960317761) passed 17/17 tests; no new prospective report observation was appended.
- Form 4 run 49939407775 completed successfully and passed 92/92 tests; 617 new accession events were captured, with 26 transaction-detail rows appended. Public availability and signal eligibility remained zero.

## Disposition

Keep Market History **conditional** for a bounded no-key prospective/schema pilot only. Do not admit it for historical daily-bar alpha testing until the 14.6K daily universe is reconciled to an effective-dated, survivorship-aware instrument panel with terminal outcomes, and per-bar first-public/receipt vintages and corporate-action history are reproducible. The difference between catalogue symbols and daily-bar instruments is a material coverage caveat, not evidence of alpha.

Global project maturity remains **15.0%**: no statistical edge, net economic edge, or independent chronological OOS evidence changed. Phase 499 remains the controlling MOM120 rejection; Phase 426 is not a fresh holdout; Phase 29 remains unrerun/unpromoted; F80 remains optional.

## Public sources

- https://getmarkethistory.com/status
- https://getmarkethistory.com/data/stocks/us/
- https://getmarkethistory.com/docs/datasets-live
- https://getmarkethistory.com/docs/api/reference
- https://getmarkethistory.com/docs/quickstart
- https://getmarkethistory.com/explore/
- https://www.sec.gov/data-research/sec-markets-data/form-13f-data-sets
