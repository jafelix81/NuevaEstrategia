# Phase 748 — Cboe options data feasibility audit
Date: 2026-11-30
Repository: `jafelix81/NuevaEstrategia`
Baseline: `F80_TOP20_PARTIAL50_BASELINE_C20` unchanged
Budget constraint: USD 0; no purchase, provider quote request, subscription inquiry, or credit-card trial.

## Objective

Evaluate whether historical options data can support a reproducible, point-in-time hypothesis about informed or institutional activity. The audit distinguishes:
- exchange-level volume from full OPRA coverage;
- participant identity/capacity from trade-side inference;
- opening/closing activity from raw volume;
- historical observation date from actual availability time;
- historical data availability from permission to acquire and use it.

No signal or trading hypothesis is promoted by this feasibility audit.

## Executive decision

| Dataset | History / coverage | Information content | Feasibility under USD 0 |
|---|---|---|---|
| Option Sentiment | Jan 2012–present; daily historical panel with multi-exchange volume fields | Model-classified initiating side, premium/delta, customer/firm/MM volume, OI, IV30/IV90, 25-delta skew, DTE/size buckets | NO-GO: paid; highest-priority daily options candidate if budget is later authorized |
| Volatility Surfaces | Aug 2011–present; daily 9:40 and EOD snapshots | Full delta-relative and price-relative IV surfaces at constant maturities and listed expiries | NO-GO: paid; highest-priority skew/term-structure complement if budget is later authorized |
| Free Cboe historical volume/P-C data | Public Cboe exchange aggregates; selected series 2006–2019 plus current pages | Volume and put/call ratios; no participant or open/close identity | Conditional, low-priority market-regime proxy only |
| Cboe Open-Close Summary | C1 EOD from 2005; other Cboe venues from 2018; selected intraday history | Participant type, buy/sell, open/close, size buckets | NO-GO: proprietary paid product; venue coverage incomplete |
| OPRA Option Trades | Jan 2012–present, all listed U.S. options | Every print, price/size, exchange, NBBO; optional point-in-time IV/Greeks | NO-GO: paid |
| OPRA Option Quotes | Jan 2012–present, listed U.S. options | NBBO, volume, OHLC; optional IV/Greeks and OI | NO-GO: paid and very large |
| Option EOD Summary | Jan 2012–present | 3:45 p.m. and EOD quotes/volume, optional IV/Greeks/OI | NO-GO: paid; potentially the most manageable future daily panel |

## 1. Free Cboe historical options volume

Cboe's public historical-data page says historical options volume can be downloaded by one symbol, product type, or all symbols for a month or year across Cboe exchanges. It also exposes historical Cboe total, index, equity, ETP and VIX volume/put-call-ratio series:
- Total, index, equity and ETP series: 2006-11-01 through 2019-10-04.
- VIX series: 2006-02-24 through 2019-10-04.
- The monthly equity-option volume archive runs through August 2019; Cboe says the download form is used from September 2019 onward.
- 2006 and 2007 equity-option volume files are sorted by total average daily volume (ADV).

Limitations:
1. These are Cboe exchange observations, not consolidated OPRA market-wide volume.
2. The free aggregate put/call series has no participant capacity, no opening/closing classification, no trade direction, no per-contract IV/skew surface, and no reliable open-interest history.
3. The page explicitly disclaims a guarantee of accuracy.
4. The 2006–2007 ADV sorting must not be mistaken for a contemporaneous investable universe or used to reconstruct historical eligibility. It can create selection/survivorship bias if top rows are treated as the historical universe.
5. The published historical aggregates stop in 2019-10-04; a current page or recent 30-day download does not by itself establish a continuous 2019–2026 history.

Decision: not a Smart Money signal source. Retain only as a possible low-priority broad-market options-risk proxy after a separate completeness and vintage audit. Do not merge it with OPRA-wide totals.

Source: https://www.cboe.com/us/options/market_statistics/historical_data/

## 2. Cboe Open-Close Volume Summary

This is the most directly relevant Cboe dataset for a participant-behavior hypothesis. It categorizes options volume by:
- customer, professional customer, broker-dealer and market maker;
- buy versus sell;
- opening versus closing;
- customer/pro-customer size buckets: below 100, 100–199, and 200+ contracts.

It is available as EOD summaries and intraday 10-minute/1-minute snapshots, but captures only options with volume on the selected Cboe exchanges (BZX, C1, C2 and EDGX), not the full OPRA universe.

Published historical starts:
- C1 EOD: 2005-01-03.
- C1 10-minute: 2011-01-03.
- C1 1-minute: 2019-10-07.
- BZX/C2/EDGX EOD: 2018-01-02.
- BZX/C2/EDGX interval data: 2019-03-01.

Important historical conventions that must be normalized before any test:
- C1 open interest / previous open interest values are shifted one day ahead through 2019-10-04.
- C2 open interest / previous open interest values are shifted one day ahead through 2018-05-11.
- C2 Total Industry Volume is doubled through 2018-05-11.
- C1 Total Exchange Volume used (buy + sell) / 2 through 2019-10-04; the current convention is buy + sell.
- Total Industry Volume and Open Interest are third-party value-add fields on a best-effort basis, not direct Cboe exchange-sourced fields.
- EOD files are delivered overnight after midnight Eastern; intraday snapshots arrive minutes after each interval closes.
- Intraday 1-minute/10-minute files changed again on 2026-11-08: field names were normalized, trade corrections/breaks/busts are reflected, cancelled/busted trades are removed in subsequent snapshots, indicative/unsettled trades are removed, and the final interval schedule changed. A pre/post-2026-11-08 schema/version boundary is required.

These are material point-in-time and comparability hazards. A naive join to same-date stock returns or open interest could leak future information or create false structural breaks.

The product is proprietary to Cboe, licensed for internal use, and paid. The published C2 fee schedule lists EOD Open-Close subscription at USD 500/month and intraday 10-minute at USD 1,000/month; historical ad-hoc charges also apply. No purchase or quote request was made.

Decision: high research value but NO-GO under the current zero-dollar authorization. Even if later authorized, start with a small EOD sample and C1-only or exchange-stratified design; do not assume full-market coverage. Preserve the historical OI/volume convention breaks as explicit versioned transforms.

Sources:
- https://datashop.cboe.com/cboe-options-open-close-volume-summary
- https://www.cboe.com/us/options/membership/fee_schedule/c2/
- https://cdn.cboe.com/resources/regulation/rule_filings/approved/2023/SR-CBOE-2023-040.pdf
- https://cdn.cboe.com/resources/regulation/rule_filings/approved/2022/SR-CBOE-2022-023.pdf

## 3. Option Sentiment — highest-priority daily options candidate

The Cboe Option Sentiment specification describes a daily and historical panel assembled from proprietary trade-level systems that attempt to identify the initiating side of nearly five million executions per day. The DataShop FAQ lists historical coverage from January 2012.

The published field set is unusually rich for a daily F80-style study:
- call/put/total volume, trade counts, average sizes, underlying volume and call/put premium;
- net option delta and directional buy/sell call/put premium/volume;
- call and put open interest, including OTM call/put OI;
- IV30, IV90, 20-day realized volatility, normalized 30-day 25-delta put/call skew, vega and implied borrow;
- OCC clearing customer, firm and market-maker volume;
- exchange-level volume fields across Cboe, Nasdaq, NYSE, MIAX, BOX and other listed options venues;
- trade-size buckets and days-to-expiration buckets.

Important interpretation limits:
1. The initiating-side label is a proprietary classification, not an exchange-reported aggressor flag. The specification defines directional trades relative to the midpoint: above midpoint is treated as a buy and below midpoint as a sell; complex, late and tied trades are excluded. Cancelled trades are backed out.
2. OCC clearing customer/firm/market-maker volume is a participant-class proxy, not beneficial-owner identity and not automatically “institutional smart money.”
3. The product's open-interest fields must be interpreted using the DataShop FAQ: option OI uses the previous night's OCC end-of-day open interest at the start of the trading day. It is not same-day closing OI.
4. The preliminary subscription file is expected after market close on the same day (around 8–9 p.m. ET); the complete file is expected the next morning by 5–6 a.m. ET. Historical-order files are delivered at the end of the day. The general DataShop FAQ says daily files are typically uploaded between 00:05 and 03:00 ET the following day, but delays can push delivery until after the market opens. Actual receipt timestamps are therefore essential; do not assume a guaranteed pre-open availability.
5. The historical file is a later reconstruction, not proof of the exact first vintage delivered contemporaneously. A historical backtest must use a conservative availability lag unless prospective first-receipt records exist.

Research hypotheses (not assumptions):
- net option delta / underlying dollar volume and its persistence;
- customer-versus-firm-versus-market-maker activity, normalized by total directional volume;
- call/put premium imbalance and changes in 25-delta skew;
- changes in IV30/IV90 term structure, vega demand and implied borrow;
- DTE- and size-conditioned directional flow;
- whether any of these add information beyond LTM/F80 after controlling for recent underlying returns, volatility and event-driven volume.

Decision: **highest-priority daily options source if a data budget is later authorized**, because it combines market-wide-style exchange coverage and daily flow/volatility/OI features in one panel. It remains NO-GO under the current USD 0 authorization. No sample, quote, trial, provider contact or purchase was initiated. Before any acquisition, require a small sample to verify actual symbol coverage against historical F80, field missingness, first-vintage/revision behavior, split handling, and delivery timestamp reliability.

Sources:
- https://datashop.cboe.com/Documents/Cboe_OptionSentiment_Specs.pdf
- https://datashop.cboe.com/faqs

## 4. Volatility Surfaces — highest-priority skew/term-structure complement

Cboe's Volatility Surfaces product provides start-of-day (9:40 ET) and end-of-day snapshots (15:45, 16:00 and, for eligible indices, 16:15 ET). It offers four surface families:
- constant-maturity delta-relative;
- constant-maturity price-relative;
- expiration-specific delta-relative;
- expiration-specific price-relative.

The surface engine is Cboe Hanweck Volera, a proprietary model that produces model-derived, arbitrage-free theoretical volatilities. Historical data is listed from August 2011. Each trading day is delivered as one zipped CSV containing four files.

Why it matters:
- It provides a richer skew/term-structure panel than a single 25-delta skew and ATM IV30/IV90 observation.
- It can support tests of skew steepening/flattening, term-structure dislocations, wing demand and surface changes around earnings or corporate events.
- It complements Option Sentiment's directional-flow and participant-class features.

Point-in-time limitations:
1. The product is historical/EOD delivery; a 9:40 snapshot inside an EOD file must not be treated as available at 9:40 for a same-day trade. Without a real-time subscription and contemporaneous receipt logs, use the file only after its verified delivery time.
2. The surface is model-derived, not raw exchange IV. Model version, input quality, sparse quotes, corporate actions and changes in the Volera engine need versioned controls.
3. The public page does not establish complete historical F80 symbol coverage or missing-date behavior. A sample must be checked before any acquisition.
4. The 16:15 snapshot is available only for indices that trade through 16:15 ET; do not assume it exists for every underlying.

Decision: **high-priority daily skew/term-structure candidate if a data budget is later authorized**, but NO-GO under USD 0. No sample, quote, trial or purchase was initiated.

Source: https://datashop.cboe.com/volatility-surfaces

## 5. OPRA Option Trades

Cboe's Option Trades product describes a trade-by-trade record across the entire OPRA universe: every listed U.S. option print, including execution price/size, executing exchange and prevailing NBBO. Optional calculations add point-in-time implied volatility and Greeks at execution. Published history starts January 2012.

Strengths:
- Broad market coverage rather than a single Cboe venue.
- Actual prints plus contemporaneous NBBO support quote-based aggressor-side inference.
- Optional trade-time IV/Greeks are more useful for testing volatility demand than daily end-of-day IV.

Limitations:
- Paid historical product.
- No disclosed participant identity/capacity or explicit opening/closing flag in the described base fields; these must not be inferred as fact from trade direction or size.
- Trade-side classification remains an estimate and needs quote-condition, complex-order, auction, and correction filters.

Decision: NO-GO under USD 0. If budget is ever authorized, this is a stronger full-market flow candidate than single-venue Open-Close, but the resulting “informed flow” label would still be a hypothesis.

Source: https://datashop.cboe.com/option-trades

## 6. OPRA Option Quotes / intervals

Cboe Option Quotes provides 1-minute or custom N-minute snapshots for listed U.S. options, including NBBO quote/size, OHLC and interval trade volume. Optional fields include IV/Greeks and open interest. Published history starts January 2012. Intraday snapshots are delayed 15 minutes; daily files arrive overnight or early the next morning.

The full-market data burden is substantial:
- All symbols, 1-minute with calculations: about 2,300 GB compressed per year.
- All symbols, 15-minute with calculations: about 155 GB compressed per year.
- All symbols, 60-minute with calculations: about 40 GB compressed per year.
- Selected index/ETF symbols are materially smaller, but no F80-specific storage estimate has been validated.

Additional PIT issues:
- The vendor documents a quote-size convention change effective 2026-06-22; pre-change sizes represent the latest price/size in the interval, while post-change sizes are captured at the time of the most recent price change.
- Index underlying bid/ask and active underlying values have licensing restrictions.
- EOD OI is not the same as intraday open interest and must be treated as a separate timestamped field.

Decision: NO-GO under USD 0 and current storage constraints. A selected-symbol 15- or 60-minute panel could be reconsidered only after an authorized cost and storage review. No all-market download.

Source: https://datashop.cboe.com/option-quote-intervals

## 7. Option EOD Summary

Cboe describes two daily snapshots:
- 15:45 ET: NBBO bid/ask and size for each option series; optional IV and Greeks are calculated at this snapshot.
- End of day: OHLC, trade volume, VWAP, NBBO and open interest.

Historical data is listed from January 2012 and the product covers listed U.S. stock, ETF and index options over OPRA. Underlying bid/ask is included for stocks and ETFs by default; index fields may require an additional Cboe Global Indices license. Files are delivered daily, one file per day or month.

This daily panel is operationally more manageable than intraday full OPRA data and may be sufficient for daily skew/IV/OI hypotheses. It remains a paid product. The 15:45 IV/Greeks snapshot, EOD open interest, and the actual file-receipt time must be kept separate. Because no guaranteed historical delivery timestamp is provided, a backtest must not assume the EOD file was available at that day's close; availability should be set from a prospective collector's verified receipt (or a conservative next-session rule).

Decision: NO-GO under USD 0; highest-priority daily options dataset to re-evaluate if the user later authorizes a data budget.

Source: https://datashop.cboe.com/option-eod-summary

## 8. API trial

Cboe All Access advertises a 14-day free trial with 500 points/day, but requires credit-card authorization; licensed data-provider access is optional and not included in the base API fee. No trial was started and no payment details were entered.

Source: https://datashop.cboe.com/cboe-all-access-api

## 9. Adjacent market-microstructure candidates

### CFE Futures Trades — VIX-futures regime / liquidity hypothesis

Cboe's CFE Futures Trades product covers all CFE futures trades, including TAS and block trades. Records include trade price/size, prevailing bid/ask, whether buyer or seller initially added liquidity, cancellation flags/timestamps, buy/sell order IDs, number of complex-order legs and fill counts. Historical availability begins March 2018; RTH is included and GTH is an additional selection. Files are delivered daily at EOD. The product is proprietary and paid.

This is potentially useful for a **VIX-futures risk-regime or volatility-hedging hypothesis**, not an individual-stock Smart Money signal. Order IDs and side-added-liquidity fields are more granular than CFTC weekly positioning, but only cover CFE instruments and the sample is much shorter than the equity baseline.

Decision: NO-GO under USD 0; retain as a secondary candidate if the future research objective includes a volatility-regime overlay.

Source: https://datashop.cboe.com/cfe-futures-trades

### Cboe U.S. Options Multicast PITCH — venue-specific depth/order-flow hypothesis

Cboe's PITCH archive contains depth-of-book and execution information for C1, C2, BZX and EDGX, with daily files typically available after 8 p.m. ET. Historical availability begins October 2019. It is proprietary, paid, and limited to Cboe venues rather than consolidated OPRA.

This could support venue-specific order-book imbalance, queue depletion and liquidity-taking hypotheses, but it cannot be interpreted as the full options market or all institutional activity. Its daily archive delivery time must be logged; the event timestamps inside the feed are not the same as the historical file's first public/usable receipt.

Decision: NO-GO under USD 0; revisit only for a narrowly scoped microstructure experiment after a data-budget and storage review.

Source: https://datashop.cboe.com/cboe-us-options-multicast-pitch

## Historical-coverage conflict requiring sample verification

The current Cboe product pages list January 2012 as the start date for Option Trades, Option Quotes and Option EOD Summary, while the general DataShop FAQ coverage table lists January 2010 for those same three products. This is an unresolved vendor-documentation conflict. The audit uses the more conservative product-page start date (January 2012) and will not backfill 2010–2011 unless a sample or actual order manifest proves the data exist and the field schema is comparable. No quote request or sample order was made.

Sources:
- https://datashop.cboe.com/faqs
- https://datashop.cboe.com/option-trades
- https://datashop.cboe.com/option-quote-intervals
- https://datashop.cboe.com/option-eod-summary

## Recommended acquisition order if a budget is later authorized

This is a research-value ranking, not a purchase recommendation:
1. **Option Sentiment** — best single daily panel for directional flow, OCC participant-class proxies, OI, IV/skew and DTE/size context.
2. **Volatility Surfaces** — best complement for full skew and term-structure shape; model-derived values require version controls.
3. **Open-Close EOD** — useful explicit open/close and participant categories, but venue-limited and requires historical convention corrections.
4. **Option EOD Summary** — simpler OPRA daily NBBO/volume/OI panel; less flow classification than Option Sentiment.
5. **OPRA Option Trades/Quotes** — highest granularity and broadest coverage, but more costly/storage-intensive and requires custom trade-side/complex-order handling.
6. **CFE Futures Trades / Options PITCH** — secondary VIX-futures or venue-specific microstructure experiments, not broad equity-level features.

For any future sample, first verify historical F80 symbol/date coverage, data vintage and revision policy, first receipt timestamps, field missingness, corporate-action/symbology treatment, and licensing. Only then design a preregistered incremental test against frozen LTM/F80.

## Research disposition

- No Cboe data were downloaded or purchased.
- No provider quote or subscription inquiry was initiated.
- No signal, feature, or strategy change was created.
- No historical coverage claim is made for the user's F80 universe.
- No backtest, OOS test, bootstrap, or LOO was run.

If a data budget is later authorized, the first low-cost decision point should be a Cboe Open-Close EOD sample to quantify actual F80 ticker overlap, C1 versus other-exchange coverage, historical convention breaks, and daily file availability. If the goal is full-market options flow rather than Cboe-specific participant behavior, OPRA Option Trades/Option EOD Summary is conceptually preferable but requires a separate cost/storage decision.

Until then, the free Cboe aggregate series remains only a possible market-regime proxy. It must not be described as institutional flow or “smart money.”
