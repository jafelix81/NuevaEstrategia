# Market History source follow-up — 2026-12-12

**Disposition: improved historical identity/backfill prospect; still not admitted to the independent-alpha lab.**

A fresh read of the provider's public API reference and 2026-12-12 changelog found a meaningful change after the 2026-12-11 Phase 783 screen:

- The provider says it is adding **up to 1,280 companies delisted since 2020 that have no corporate-action record**, under their old ticker through their last trading day. This is an active backfill statement, not evidence that all 1,280 are already present or that the historical universe is complete.
- Duplicate ticker histories that are bar-for-bar identical to another instrument are now listed once in the universe/symbol/search indexes. Old ticker requests continue to resolve, but returned rows carry the surviving instrument's `symbol`/`symbol_id` and an `X-Ticker-Issuers` header describing the historical ticker mapping. This reduces duplicated issuer histories but makes preservation of response headers and dated identity/catalogue snapshots essential.
- The API reference documents `/api/v1/universe` as a free catalog route, with a date-window universe and optional exact bar-count/cost preview. It is unmetered catalog data, not a bars download.
- The no-account daily-bar route remains limited to the newest 100 rows or a requested date range within the last two years, one request per address every 30 seconds. Full-history daily bars remain unavailable without an account/key; the free-account allowance is for 1h and longer. No account or key is authorized.
- The published stock dataset still has no SLA. Raw bars can be changed through the corrections log; ticker re-keying is separately described and therefore cannot be reconstructed from bar corrections alone.

**Research consequence.** Market History is a stronger candidate for a narrow prospective identity/catalogue and daily-receipt pilot than it was on December 11. The new delisted-name backfill is a positive feasibility change, but it is ongoing and does not establish completeness. The two-year no-key daily limit still prevents a full historical discovery/validation panel for the preregistered residual-low-volatility and other multi-year stock hypotheses. The free universe route may support a date-window catalogue audit, but it cannot replace first-receipt capture, correction-vintage retention, independent corporate-action/terminal-return reconciliation, or stable security identity.

**Holdout clock.** The previously embargoed period ended 2026-12-01 and the untouched holdout boundary (2026-12-02) has now begun. This does not create an OOS sample by itself: no eligible candidate/price observations have been admitted, so independent OOS evidence remains zero.

**Actions in this audit.** Documentation only. No API endpoint was queried, no market data or files were downloaded, no account/key created, no paid/billed endpoint used, no vendor contacted, and no workflow dispatched. The current 15.0% global maturity score is unchanged; no statistical edge, net economic edge or independent OOS result is claimed.

## Public source references

- API reference: https://getmarkethistory.com/docs/api/reference/
- US stock data guide: https://getmarkethistory.com/docs/guides/historical-stock-market-data/
- Changelog, 2026-12-12: https://getmarkethistory.com/docs/changelog#2026-12-12
- Reliability/corrections: https://getmarkethistory.com/docs/reliability
- Phase 783 baseline screen: https://github.com/jafelix81/NuevaEstrategia/blob/main/research/PHASE783_MARKET_HISTORY_PUBLIC_PRICE_SOURCE_SCREEN_2026-12-11.md


## Documentation reconciliation — 2026-12-13

A follow-up read of the live API reference and the separate Exports guide found a documentation conflict that must remain an admission caveat:

- The API reference describes `/api/v1/universe` as free and lists `bars=1` as an optional exact-count/cost preview.
- The Exports guide says the ordinary universe listing is free, but adding `bars=1` requires an account/API key and returns 401 without one.

Until the provider reconciles these statements, treat only the no-`bars=1` catalogue listing as documented unmetered access. Do not claim exact bar-count/cost previews are keyless or free, and do not use them. The catalogue endpoint itself could not be retrieved through the available browser path in this audit, so no live universe response, count, symbol list, or coverage statistic was acquired. No bars query, account, key, billing, or vendor contact occurred.

References: [API reference](https://getmarkethistory.com/docs/api/reference/) · [Exports guide](https://getmarkethistory.com/docs/exports).
