# Phase 778 — FinzData free-tier price-source feasibility audit

**Audit cutoff:** 2026-12-01 21:37 UTC  
**Disposition:** **CONDITIONAL CANDIDATE ONLY — NOT ADMITTED.** Public documentation identifies a possible zero-purchase route for a narrow prospective price-capture experiment, but no account, key, sample data, or API response was accessed. The provider does not currently clear the full 335-security historical/delisted panel or strict historical price-vintage requirements.

## 1. Why this source was reviewed

Phase 475 ranked Massive Advanced, Sharadar SEP and CRSP for historical price/delisted coverage, but none was admitted under the USD 0 / no-vendor-contact constraint. A new public-documentation review found FinzData, which advertises a free API tier and survivorship-free US equity coverage. This audit is documentation-only; it is not a live data-quality test.

## 2. Publicly documented coverage and limits

FinzData's public pages claim:
- 16,097 US stocks, including 9,066 delisted names, with NYSE/Nasdaq history since January 2000; plus 5,100+ ETFs.
- Daily OHLCV bars and intraday bars, with separate unadjusted and split/dividend-adjusted forms.
- A free tier with the latest 12 months of daily stock bars and 1,000 API calls/day; the free tier also lists the latest 30 days of daily futures bars.
- Full historical stock look-back bundles beginning at USD 195 for five years, USD 290 for ten years, and USD 95 per additional five-year block, plus USD 19.95/month for daily updates.
- A separate institutional plan at USD 975 plus USD 59.95/month.

These are provider claims, not independently verified coverage results. The free-stock guide says delisted-stock history beyond the latest 12 months requires a paid look-back or institutional plan. Therefore the free tier cannot currently be assumed to satisfy Phase 475's 2016-10-24 through 2026-10-24 335-name panel, seven inactive-symbol terminal histories, or broad delisted coverage. At the 2026-12-01 audit date, a ten-year look-back measured from the purchase date would also begin about 38 days after the Phase 475 start date; exact bundle boundaries require confirmation before any future purchase decision.

## 3. Rights and account requirements

The official Terms of Service (updated 2026-10-27) state:
- An API key requires an account and valid email; creating an account, signing in, using an API key/client, or downloading data constitutes agreement to the terms.
- Free and Look-back plans license one individual's own personal research and trading only. Use for/on behalf of a business, fund, firm or employer is commercial and requires the Institutional plan.
- Derived analysis, research, charts, models, signals and trading decisions may be shared if raw/substantially raw data cannot reasonably be extracted or reconstructed.
- Raw/substantially raw data redistribution or publication is prohibited.
- Licensed third-party series may carry additional owner restrictions.
- The provider disclaims warranties for accuracy, completeness, timeliness and fitness; later corrections may occur.

**No account was created, no email was submitted, no key was requested, no vendor was contacted, and no paid plan/sample/trial was acquired.** A free account is still a new account and requires accepting a personal-use licence, so it is held for explicit owner authorization. Do not place raw provider data in this public repository or its public Actions artifacts. If later authorized, keep raw snapshots in a private environment and publish only non-reconstructable derived results.

## 4. Point-in-time and revision assessment

Public documentation contains an unresolved distinction:
- Marketing/agent pages claim tools accept an `as_of` parameter and return snapshot IDs.
- The REST quickstart's daily-price example is `/v1/prices/daily?symbol=...&start=...`; the reviewed quickstart does not show the price endpoint's `as_of` semantics or a price-vintage schema.
- The public price guide says results carry snapshot IDs, but a replayable current snapshot is not by itself proof of the value first known on a historical decision date.
- The sample specification says adjusted history is restated after each new split/dividend; its corporate-actions file exposes date/type/value, not a documented first-public/known-at/supersession clock.
- Terms explicitly allow later corrections. The status page describes equity daily bars as loaded nightly after close, by 01:30 ET Tuesday–Saturday, but does not establish the exact first-public timestamp for each bar.

Accordingly, historical price bars are **not certified strict-PIT** by the public documentation reviewed. A prospective collector could potentially create a conservative project knowledge clock from its own first successful receipt, storing the raw response privately, UTC first-seen time, provider snapshot ID, request parameters, response hash, and adjustment mode. For daily bars, do not use a bar before the collector first receives a completed post-close observation. Prefer `adjust=none` plus separately captured corporate actions; never use today's back-adjusted history as though it were the historical vintage. Corporate-action first-seen and dividend/merger cash-flow treatment would need separate validation.

## 5. Exact coverage and terminal-return gates still open

Before admission, a no-cost sample (if authorized) must test:
1. Exact coverage for the frozen 335 identifiers and the seven Phase 475 inactive names, including ticker recycling and stable security identity.
2. First and last trading dates, missing sessions, final valid trade, halts and delisting/acquisition status.
3. Whether the seven names are accessible on the free plan; current documentation indicates delisted history beyond 12 months is paid.
4. Raw OHLC, adjustment factors, dividends/splits, spinoffs, cash/share merger consideration and fractional cash-in-lieu.
5. Any provider corrections, immutable snapshot identifiers, request/retrieval timestamps and reproducible hashes.
6. Whether the provider's personal-use licence is compatible with this individual research workflow; no business/firm use and no raw data in public artifacts.

The provider's full-history claim of delisted bars through the final trading day does not establish a CRSP-equivalent terminal/delisting return or merger consideration. Those outcomes must not be invented from the last quoted close.

## 6. Possible bounded use if the free account is authorized

The free tier may be worth testing for a **prospective single-ETF or futures price-capture stream**, not as a historical replacement for the 335-name stock panel. A narrow experiment could use the free recent history only for a fixed warm-up, then store each future observation at first receipt. A preregistered weekly or monthly paper test must accumulate enough independent rebalance observations, use explicit transaction costs and a defensible exposure/risk-matched control, and remain separate from the embargoed 2024-01-01 through 2026-12-01 interval. The source's own server-side backtest/black-box result is not a substitute for reproducible local calculations.

No code or workflow was added because the API account/terms gate is unresolved and the source has not been sampled. Do not extend the Phase 775 harness again until a source is authorized and a concrete economic test can start.

## 7. Repository and strategic disposition

- FinzData: **conditional source candidate**, not admitted.
- Massive / Sharadar / CRSP: prior Phase 475 dispositions unchanged.
- Yahoo/yfinance: not used; prior automated-collection and survivorship/PIT concerns remain.
- FRED/Cboe: Phase 649 rights rejection unchanged.
- Phase 499 remains the controlling MOM120 standalone rejection; Phase 426 is not a fresh holdout.
- F80 remains optional; no strategy, universe, signal, portfolio or production change.
- Global project maturity remains **15.0%**. This documentation audit does not change any evidence gate and demonstrates no alpha, net economic edge or independent OOS.
- Paid-data spend: **USD 0**. No vendor contact, quote, account, trial, API request, or data acquisition.

## 8. Public references reviewed

- Terms: https://finzdata.com/terms
- Pricing: https://finzdata.com/pricing
- Stock coverage/history: https://finzdata.com/historical-stock-data
- API quickstart: https://finzdata.com/docs
- Point-in-time claims: https://finzdata.com/learn/look-ahead-bias and https://finzdata.com/agents
- Sample file specification: https://finzdata.com/samples
- Data freshness schedule: https://finzdata.com/status
- Free-tier limits: https://finzdata.com/guides/free-stock-data-api-python

*Audit method: public webpages and published terms only. The public CSV sample endpoints were not successfully retrieved by the available viewer, and no API/account access was attempted.*
