# Phase 781 — public price-source feasibility and repository re-audit

**Audit cutoff:** 2026-12-02 09:10 UTC  
**Default branch observed HEAD:** `d3ff286f1e8aa57fb3f87280bdf789fa64c829ce`  
**Disposition:** no new source admitted; no market data downloaded; no account/API key created; no paid data or vendor contact.

## 1. Purpose

The previous audit found that the independent-alpha harness is now a useful fail-closed scaffold, but no lawful, broad, survivorship-free, bitemporal daily-price panel is admitted. This pass screened three additional public source routes and rechecked the existing ETFIQ candidate. The goal was to identify a route to a concrete economic test, not to add another parser or expand the harness.

## 2. Candidate source results

### A. Public GitHub S&P 500 dataset — NOT ADMITTED

Repository: https://github.com/Johnbrick123/sp500-data

The public README advertises a free S&P 500 history with 12,285,625 rows, 1,895 tickers and daily membership from 1970. However, the repository has no root `LICENSE` or `LICENSE.md`; public visibility is not a data-use licence. No release parquet was downloaded.

The source/code audit found material PIT and completeness limitations:
- `build_universe.py` builds historical membership from an external historical-components CSV and the current Wikipedia constituents table.
- `bridge_membership.py` replays a Wikipedia revision's change table from the 2019 snapshot and applies curated rename/hold rules. The resulting membership records are date/ticker observations, not bitemporal `known_at` / `superseded_at` vintages with first-public timestamps.
- Price history is assembled from Yahoo, Tiingo, WIKI/archive and CRSP sources; the repository's own README says historical adjusted values and source records can be revised.
- The bundled `backtest_example.py` explicitly warns that survivorship bias remains large: missing bankrupt/acquired names drop out, coverage is about 38% of the index in 1996, 48% in 2000, 63% in 2008 and 76% in 2015; missing terminal/delisting returns are set to 0% for the last month; there are no transaction costs; and signals trade at the same month-end close, a look-ahead.
- The README's broad point-in-time claim therefore conflicts with the included demonstration's own caveats. The CRSP-based reconciliation is useful QA evidence but does not itself supply a licensed, complete terminal-return and first-known membership panel.

Decision: useful lead for further provenance questions only. Do not ingest the parquet, use its returns, or treat its headline "survivorship-free" label as admission.

### B. OHLC.io — NOT ADMITTED for broad historical PIT

Public documentation: https://ohlc.io/data/historical-stock-prices  
Pricing: https://ohlc.io/pricing

The free plan is limited to six predefined tickers (AAPL, NVDA, JNJ, PEP, MSFT and QQQ), five years of EOD history and personal use. It is not a cross-sectional US-equity universe and does not include index constituents or broad inactive-name coverage. The all-US-stock Developer tier is USD 49/month, five years, personal use only; no paid plan was purchased or requested.

The API documents stable instrument IDs and `as_of`, but its stated `as_of` behavior includes corrections published since the historical date. That is not a frozen historical first-seen vintage. A first-receipt collector could preserve future prospective observations, but would not repair the missing broad universe or historical vintage problem.

Decision: do not use for the historical independent-alpha lab. A narrow prospective QQQ-only capture could be reconsidered only after explicit authorization to create a free account/API key; it would be a separate time-series experiment, not a replacement for the stock panel. No account or key was created.

### C. HistoricalData.net — NOT ADMITTED

Public coverage and terms:
- https://historicaldata.net/stocks.html
- https://historicaldata.net/survivorship.html
- https://historicaldata.net/methodology.html
- https://historicaldata.net/terms.html

The public free sample is four securities (TSLA, KO, SPY and TWTR) for July–December 2022 / 127 sessions. The full daily archive is listed at USD 190 one-time, with daily updates USD 38/month; no purchase was made. The archive starts 2003-10-01 and advertises 14,028 currently listed plus 15,507 delisted US stocks/ETFs as of 2026-11-27.

The provider explicitly says the stock archive does not supply historical index constituents, historical fundamentals, delisting reasons, acquisition terms or complete terminal proceeds. Its methodology says later dividends/splits and corrections can revise earlier adjusted values. Thus the free sample is only a format/QA fixture; the full archive would still require a separately licensed historical-universe and terminal-value solution and a vintage policy.

Decision: no download beyond public documentation; no paid archive or subscription.

### D. Existing ETFIQ source — STILL BLOCKED

Fresh public reads of the daily flow file and coverage index on 2026-12-02 still report `asOf = 2026-11-27`. The daily file declares 2,845 funds, its actual array contains 2,855 rows, and the coverage index reports 2,952 daily funds / 57.7% of assets. The 10-row aggregate/array and 97-row index/array differences remain unexplained. The prior 24-ETF TRI snapshot remains a frozen warm-up only, not a historical PIT panel. No flow row is current-session feature-eligible and no signal was generated.

Public endpoints:
- https://etfiq.com/data/flows/daily/latest.json
- https://etfiq.com/data/flows/index.json

## 3. Repository / execution audit

- The latest full 100-run Actions inventory remains the 2026-12-02 08:08 UTC audit: 0 queued / 0 in progress. The known newest completed run remains Form 144 [46778950488](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46778950488), attempt 2. Its live-capture log confirms commit `a37ba304` pushed five append-only files to main; the acceptance crosswalk still reports zero public-availability-certified sale events and zero signal-eligible accessions.
- Phase 780 [46778743510](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46778743510) passed 16/16 offline tests; the live source job was skipped. The main HEAD audit commit `d3ff286` was a documentation-only `[skip ci]` commit; the GitHub connector returned no PR-triggered workflow runs for it. The connector used in this pass does not expose a repository-wide list-runs endpoint, so the 08:08 full-run queue state is the last complete run-list observation.
- Enumerated all 508 branches (five full pages plus the final eight); no branch was deleted.
- Priority PRs remain open drafts with no submitted reviews. Commit comparison against current main shows #332 12 ahead / 84 behind; #333 27/84; #334 49/84; #335 84/84; #338 20/84. Independent-alpha PRs #339–#341 are 11/16/21 ahead and 43 behind; ETFIQ PR #342 is 17 ahead / 21 behind; coordinator PR #343 is 2 ahead / 6 behind. Although PR metadata currently reports `mergeable=true`, these comparisons show divergence; do not merge or refresh the stacked 13F chain blindly. Preserve dependency order and rerun gates after any future refresh.
- The subordinate Short Flow report remains dated 2026-12-01: last prospective trade date 2026-11-27, 327/335 symbols, 28 duplicate row occurrences quarantined and zero signal-eligible observations. No newer monitor evidence was integrated or duplicated.

## 4. Decision and next gate

1. No candidate above is admitted for a retrospective stock-alpha backtest. Do not download the public S&P 500 release parquet without a licence and full lineage review.
2. Do not extend Phase 775–777 harness code: the current gates already cover costs, bitemporal membership/return vintages, signal clocks, terminal returns, exposure matching and untouched holdouts. No market data means no concrete economic test.
3. Keep the 13F PR chain unmerged until it is refreshed in dependency order and the six cover/table value mismatches remain explicitly quarantined.
4. Keep ETFIQ blocked until a fresh daily flow snapshot, count reconciliation and complete frozen-basket coverage are observed.
5. No account/API key, vendor contact, data download, purchase, workflow dispatch, strategy change, F80 change or production change was made.

**Evidence disposition:** no new predictive, statistical, net-economic, bootstrap/LOO or independent-OOS result. Phase 499 remains the controlling MOM120 rejection; Phase 426 is not a fresh holdout. F80 remains optional. Paid-data spend remains USD 0. The single global maturity estimate remains **15.0%**.
