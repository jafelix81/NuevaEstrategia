# Market History — PIT price-source feasibility update

**Checked:** 2026-12-16 UTC  
**Disposition:** CONDITIONAL PRICE-OUTCOME SOURCE; NOT ADMITTED AS A COMPLETE PIT/SURVIVOR-FREE UNIVERSE.

## What is newly verified

The public coverage page currently reports `stocks/us` daily bars from **2017-05-15 through 2026-12-14**, 14.6 million daily bars across 14.6K tickers. It separately lists 12.3K still-trading and 8.5K ended instruments. Delisted, merged and renamed tickers retain history, but the provider explicitly says departed companies missed by its universe (including SVB Financial and First Republic) are still being added in nightly updates. Therefore this is materially broader than a static active-only price panel, but it is **not yet evidence of a complete survivor-free historical universe**.

The status page was checked at **2026-12-16 00:19:27 UTC**: the query API and website were operational, but `stocks/us` remained red; last successful refresh was **2026-12-15 08:10 UTC**, with next expected refresh **2026-12-16 12:00 UTC**. The coverage page nevertheless shows daily bars through Dec 14. Record these as separate facts: latest published coverage is through Dec 14, while the latest refresh attempt remains unhealthy.

## PIT, corporate actions and licensing

- Bars are raw as traded; splits, dividends, symbol changes and mergers are supplied separately. Adjusted histories are computed from corporate actions on query and can be restated. Any return panel must preserve raw bars plus the exact action vintage used.
- The API exposes a corrections log and per-instrument `revised_at`; the public documentation does not establish a per-bar historical first-public timestamp. Do not infer PIT availability from the bar date or current response.
- Terms effective **2026-11-29** permit storage, processing and analysis for internal research/backtesting and distribution of non-reconstructable derived works. Raw bulk redistribution is prohibited. Data may be late, gapped, revised or wrong.
- No-account daily preview is limited to one ticker per request, up to the latest 100 bars or a date range within the last two years, at one request per address every 30 seconds. The free account allowance is **250,000 bars/month** at 1h and longer, with a 10-request/minute limit. No account, key, paid bars or vendor contact was used.

## Research disposition

This is a plausible no-purchase route for daily price outcomes and future first-receipt capture, especially for a bounded ETF or stock cohort. It does **not** by itself solve:
1. effective-dated historical universe membership;
2. missing departed companies still being backfilled;
3. exact first-seen/correction vintages for historical bars;
4. a full broad-universe download within the no-account preview limits.

Before any economic test, run a small free-sample schema/corporate-action/corrections audit, then decide whether the free 250K monthly daily-bar allowance (if an account is ever separately authorized) is sufficient for the exact preregistered cohort. Do not create an account or buy bars in this audit. Do not use adjusted history without preserving raw/action vintages.

Sources:
- [Coverage](https://getmarkethistory.com/coverage/)
- [Status](https://getmarkethistory.com/status/)
- [Terms of Service, effective 2026-11-29](https://getmarkethistory.com/docs/terms)
- [API reference](https://getmarkethistory.com/docs/api/reference)
- [Limits and billing](https://getmarkethistory.com/docs/limits)
- [Quickstart](https://getmarkethistory.com/docs/quickstart)

No backtest, return calculation, alpha test, OOS validation or production change was performed. This is source-feasibility evidence only.
