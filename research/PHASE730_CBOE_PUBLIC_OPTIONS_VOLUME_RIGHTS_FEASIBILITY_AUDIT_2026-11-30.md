# Phase 730 — Cboe public historical options-volume archive and rights feasibility audit

**Audit cutoff:** 2026-11-30 UTC  
**Scope:** Public Cboe website historical options-volume and put/call-ratio materials, compared with the separately licensed Cboe DataShop products already assessed in Phase 547.  
**Purpose:** Determine whether a no-purchase, public-source options activity series can be ingested, stored, and used in reproducible quantitative research. This is a source-rights and coverage audit only.

## Executive decision

**NO-GO for automated ingestion, persistence, feature construction, or model use of the Cboe public website's historical options-volume materials without prior written consent.**

The public page advertises useful historical aggregates and an interactive historical-volume download form, but the page incorporates Cboe website terms that materially restrict copying, electronic storage, derivative works, and use of website materials absent prior written consent (subject to the terms' stated exceptions). The page expressly disclaims accuracy; the general website terms separately disclaim accuracy, timeliness, and completeness. We therefore do not treat "publicly viewable/downloadable" as equivalent to an open data license.

No file was downloaded. No account was created, terms were accepted, vendor contacted, quote requested, or data purchased. No data or derived feature was added to the repository.

The paid DataShop alternatives remain conditional research candidates only. They are not approved for purchase or use. This Phase 730 addendum does not supersede Phase 547's broader OPRA/Open-Close audit or Phase 527's Volatility Surfaces audit.

## 1. Public Cboe historical page: advertised coverage

Official page: [Cboe US Options Historical Data](https://www.cboe.com/us/options/market_statistics/historical_data/).

The page currently describes two distinct public materials:

### 1.1 Market-wide volume and put/call-ratio files

The page lists recent daily historical series with these advertised ranges:

| Series | Advertised history |
|---|---|
| Total exchange volume and put/call ratios | 2006-11-01 to 2019-10-04 |
| Index volume and put/call ratios | 2006-11-01 to 2019-10-04 |
| Equity volume and put/call ratios | 2006-11-01 to 2019-10-04 |
| Exchange-traded product volume and put/call ratios | 2006-11-01 to 2019-10-04 |
| VIX volume and put/call ratios | 2006-02-24 to 2019-10-04 |

The page also links older total, index, equity, and SPX archives. It describes a separate Cboe Equity Option Volume Archive with monthly XLS files and notes that, beginning September 2019, historical equity-options volume can be obtained through the interactive Historical Options Data download form.

**Important limits:** the static page does not establish a complete post-2019 schema, field definitions, symbol coverage, correction/vintage history, or an exact first-publication/receipt timestamp. It is not sufficient evidence that the 2006–2019 aggregate series and the post-2019 download form are one continuous, schema-stable panel. The page expressly says the volume and put/call data are furnished without responsibility for accuracy and that accuracy is not guaranteed.

### 1.2 Equity option volume archive

The page describes monthly XLS files, but the current static rendering does not expose a verifiable file-level manifest or a reproducible field specification for the archive. It notes that 2006 and 2007 files are sorted by total average daily volume. The post-August-2019 retrieval path is an interactive form that can request a symbol, product type, or all symbols for a month or year.

No inference is made that these files contain contract-level trades, participant capacity, opening/closing status, signed aggressor side, open interest, implied volatility, or Greeks. Those fields are not established by the public page's description.

## 2. Website-use rights gate

Official terms: [Cboe Terms and Conditions for Use of Cboe Websites](https://www.cboe.com/terms/).

The currently published terms page says it was last updated 2022-11-16. It permits a user to view, print, and download one copy of website materials for personal non-commercial use, subject to retaining notices. It then restricts other copying, reproduction, alteration, storage in an electronic retrieval system, derivative works, publication, distribution, and other uses without prior written consent, subject to the stated fair-use exception.

For this project, the intended workflow would require repeatable electronic retrieval, persistence of historical observations or source files, feature construction, and potentially model/indicator development. The generic website permission is not a sufficient affirmative license for that workflow. We therefore fail closed rather than infer that a web download can be automated or retained for research.

This is a source-rights gate, not a conclusion that every possible personal use is prohibited. If written permission or a distinct applicable license is later obtained, its exact scope must be reviewed before any ingestion.

## 3. Separately licensed Cboe DataShop alternatives

These products may contain richer fields, but they are proprietary products and are not approved under the current zero-data-spend constraint.

### 3.1 Open-Close Volume Summary

Official product page: [Cboe Open-Close Volume Summary](https://datashop.cboe.com/cboe-options-open-close-volume-summary).

The product describes options activity by participant capacity (customer, professional customer, broker-dealer, market maker), buy/sell action, open/close position, and customer/pro-customer contract-size buckets. It is a useful *hypothesis source* for distinguishing opening customer activity from market-maker or closing activity, but none of those categories establishes beneficial ownership or proves that the customer is institutional or informed.

Advertised historical starts:
- C1 EOD: 2005-01-03.
- BZX, C2, EDGX EOD: 2018-01-02.
- C1 10-minute: 2011-01-03; C1 1-minute: 2019-10-07.
- BZX/C2/EDGX 10-minute and 1-minute: 2019-03-01.

The product page says EOD delivery is overnight after midnight US Eastern and the data is licensed for internal use; raw-data external redistribution is prohibited, while external distribution of derived data requires additional licensing fees and approval. Subscriptions are rolling monthly; prior days require a separate order.

Known convention breaks that would require explicit normalization and independent tests:
- C1 open interest / previous open interest is shifted one day ahead through 2019-10-04.
- C2 open interest / previous open interest is shifted one day ahead through 2018-05-11.
- C2 total-industry volume was doubled through 2018-05-11.
- C1 total-exchange volume used (buy + sell) / 2 through 2019-10-04, versus buy + sell under the later convention.

These breaks make naive cross-era joins unsafe. Exact first receipt, correction vintages, full symbol/date coverage, pricing, and strategy/model-development permissions remain unverified. Phase 547 already records the broader Cboe product/rights and PIT limitations.

### 3.2 Option Quotes

Official product page: [Cboe Option Quotes](https://datashop.cboe.com/option-quote-intervals).

The product page advertises historical data from January 2012 to present, covering listed US stock, ETF, and index options disseminated over OPRA. Interval records can include NBBO, sizes, OHLC, and volume; implied volatility and Greeks are optional, as is open interest. Intraday files are described as delayed 15 minutes after each snapshot; daily files are delivered overnight or early the following morning. Full-market historical purchases do not include underlying bid/ask for index products.

This is a potentially useful broad-market quote/IV/OI dataset, but it is a DataShop product, not a free public archive. No price, entitlement, first-receipt/correction vintage, or strategy-development permission was verified in this audit. No purchase or quote request is authorized.

### 3.3 PITCH / trade-by-trade data

Cboe PITCH is a separate depth-of-book and execution feed, with the DataShop page advertising historical availability from October 2019. It is proprietary and has internal-use / redistribution restrictions. Trade-by-trade execution detail is a separate, higher-granularity product. Neither is a zero-cost substitute for public data.

## 4. Point-in-time and universe implications

Even if an applicable license were obtained, the source would not immediately be signal eligible:

1. **Receipt clock:** an EOD file described as overnight after midnight does not establish a historical exact receipt time. A live prospective collector would need to record request start, response completion, status, file hash, row count, and schema version. Historical rows without a reliable first-receipt or conservative publication bound must remain unavailable until a defensible next-session rule is established.
2. **Venue coverage:** Open-Close covers Cboe exchanges, not the whole OPRA market. Venue share and venue-selection effects must be measured; it must not be labeled all-market flow.
3. **Identity:** historical underlying-symbol and adjusted-option-contract reference data are needed. A current symbol directory cannot be backfilled as if it were historically effective.
4. **Meaning:** customer/pro-customer capacity, buy/sell, open/close, and contract-size buckets are observable classifications, not beneficial-owner identities. Opening customer volume can still be hedging, spreads, covered calls, rolls, or volatility trades.
5. **Baseline comparison:** any eventual feature must be evaluated only after the historical F80 membership and price/return panel are aligned. It must be compared incrementally with frozen LTM/F80 using identical exposure, costs, chronological splits, bootstrap/LOO, and untouched holdout discipline.

## 5. Disposition

| Candidate | Disposition | Reason |
|---|---|---|
| Public Cboe website historical volume / put-call materials | **NO-GO for automated model use without written consent** | Website terms restrict electronic storage/derivative use; accuracy/timeliness disclaimer; schema and PIT receipt not certified |
| DataShop Open-Close | Conditional only; no purchase | Rich capacity/open-close fields, but proprietary, venue-limited, convention breaks, and PIT/rights/price gates remain |
| DataShop Option Quotes | Conditional only; no purchase | Stronger NBBO/IV/OI coverage from 2012, but paid product and PIT receipt/correction/rights gates remain |
| Cboe PITCH / TBT | Deferred | Proprietary, higher-cost/high-volume microstructure products; not justified before cheaper source and identity gates |

**No feature, signal, event study, backtest, OOS test, bootstrap, LOO, or holdout test was performed.** No historical price data was inspected. No vendor contact, quote request, trial, account creation, purchase, or license acceptance occurred. Data spend remains USD 0.

## 6. Next research priority

Do not spend further effort on the public Cboe web archive unless written permission or an applicable license expressly allows automated storage and model research. Keep DataShop products in the conditional queue; do not contact vendors or purchase without new authorization.

The next low-cost research priority remains the existing SEC 13F/N-PORT identity adjudication in draft PR #280 and the historical security/F80 identity problem. CFTC TFF remains public and historically deep, but its historical archive publication clock is not globally PIT-certified; the preregistered prospective crowding/downside-risk hypothesis must continue to use actual prospective receipts rather than backcast archive Updated dates. SEC FTD remains a parser/source-integrity pass only, not an admitted security-level feature.

## 7. Guardrails

- `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.
- No CAGR target or fixed holding period is imposed.
- No data spend or vendor contact.
- No signal promotion or production change.
- No historical public Cboe website data is committed to the repository.
