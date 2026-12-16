# TickerInside ETF-flow source screen — 2026-12-16

**Disposition: conditional prospective ETF-flow candidate; not admitted to the research panel.**

## Newly verified public observations

The public ETF-flow page reports the close of **2026-12-14**, revised **2026-12-16**: +USD 11.62bn net across 430 measured ETFs from 473 read daily, with 58% of US stock ETF assets represented. The two most recent closes combined were -USD 2.44bn. The page describes its flow as net creations/redemptions measured independently from (a) changes in basket holdings valued at file prices and (b) fund share-count/net-asset growth; it publishes a value only when the two agree within 10%. On the reported close, 43 ETFs were not measured because the two measures disagreed.

Primary public pages:
- https://tickerinside.com/etf-flows/
- https://tickerinside.com/how-the-numbers-are-produced/
- https://tickerinside.com/legal/

## Why it is a distinct candidate

This is not simply another presentation of ETFIQ's reported aggregate. TickerInside describes a holdings-derived daily creation/redemption measure using issuer files and a two-measure reconciliation rule. It could support a narrow, prospective ETF flow hypothesis and may provide an independent cross-check against ETFIQ. The 2026-12-14 observation is descriptive only; it is not evidence of predictive alpha.

## Hard limitations and licence boundary

- Daily flow history is only available from issuer holdings files archived since **2026-09-03**, with observations dated no earlier than **2026-09-01**. This is far too short for a credible historical strategy test.
- Issuer files update at different frequencies (daily for some, monthly for others). The flow is assigned to the close reflected by the holdings file; the page is revised after the close. Exact first-public/first-received timestamps must be independently captured before any same-session use.
- The current ETF universe is the ETFs listed today; closed funds do not have history. This is survivorship-biased for historical ETF-universe inference.
- The daily page covers 473 ETFs and 58% of US stock ETF assets, not the full market. 43 ETFs were unmeasured on Dec 14 due to disagreement; missing values must not be set to zero.
- The source's own terms distinguish current computed work under CC BY 4.0 from holdings history and ETF flows. Holdings history and flows are free per request, but scheduled/systematic extraction or bulk storage through the API is expressly prohibited; polling the source's feeds with a feed reader is permitted. Issuer holdings remain subject to issuer rights. Do not create a scheduled bulk API collector or archive many funds' histories. A feed-only prospective receipt design may be considered within the stated terms, with attribution.
- The source states its price series are adjusted total returns, but EOD prices remain provider data. Do not treat its current adjusted history as immutable historical PIT vintages.

## Research disposition

Potential test, only after an allowed feed-based prospective receipt process has accumulated adequate observations: compare the aggregate flow measure and fixed-constituent flow features against ETFIQ and simple price/volume/market baselines, with aligned timestamps, unchanged exposure and explicit costs. First establish feed item schema, publication/receipt clock, missingness, revision behavior, fund membership and corporate-action handling. No return test is justified from the present short archive.

No API bulk request, feed polling, account/key, data download, vendor contact, paid purchase, backtest or strategy change was performed in this screen. No Short Flow work was run or duplicated. Global project maturity remains 15.0%; no statistical edge, net economic edge or independent OOS gate changed.
