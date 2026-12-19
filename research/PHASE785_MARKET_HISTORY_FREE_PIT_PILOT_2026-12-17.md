# Phase 785 — Market History no-key PIT/vintage pilot implementation

**Date:** 2026-12-17  
**Branch:** `phase785-market-history-free-pit-pilot`  
**Disposition:** implementation-only; not a source admission, data result, backtest or alpha result.

## Why this bounded pilot

The 2026-12-16 source audits establish that Market History has useful free daily-bar, instrument-reference, corporate-action sample and correction-log routes, but do not establish a complete survivor-free universe or historical first-public timestamps. The pilot is therefore deliberately limited to one explicitly named ticker (default AAPL), exact raw response preservation, response-header capture, a local UTC receipt clock and SHA-256. It does not calculate returns or feed the independent-alpha lab.

## Implemented

- `phase785_market_history_free_pit_pilot.py` calls only the documented public `/api/v1/` endpoints: instrument reference, daily bars, fixed corporate-action sample and the first 100 corrections.
- It never calls `/query/`, never uses an API key, never requests adjusted bars, and does not create an account.
- It stores response bytes unchanged and writes a sidecar containing request URL, HTTP status, response headers, UTC receipt time, byte length, collector name and SHA-256.
- It refuses to overwrite any existing response or manifest.
- It waits 30 seconds between requests, conservatively respecting the public preview cadence.
- Two offline unit tests cover exact-byte/hash preservation and overwrite refusal.

## Important limits

1. The no-key daily preview covers only the last two years. It cannot create the historical holdout panel required by the alpha lab.
2. The corporate-action route is a fixed sample, not a complete action history.
3. Corrections are limited to the first 100 rows in this initial diagnostic; pagination/overlap logic is not yet implemented.
4. The receipt timestamp is our own knowledge bound, not the provider's original first-publication timestamp.
5. A single ticker is schema/operations QA only; it says nothing about universe completeness, delisting proceeds or alpha.
6. The collector has been committed to this branch but has **not** been run against the live endpoint in this execution. No market data bytes or vendor responses are claimed.

## Next gate

Run the offline tests in CI, then perform one manually authorized no-key diagnostic capture and inspect the actual schemas, response headers, hashes, corrections and corporate-action rows. Only after inspecting those exact bytes should the collector be expanded to a small preregistered cohort covering active, delisted, renamed/reused-ticker, merger and bankruptcy cases. No economic test until stable instrument identity, terminal outcomes, cohort coverage and prospective receipt-vintage integrity are independently reconciled.

## Evidence and source contract

- Repository audit: `MARKET_HISTORY_PIT_PRICE_SOURCE_AUDIT_2026-12-16.md`
- Vintage semantics: `MARKET_HISTORY_API_VINTAGE_SEMANTICS_2026-12-16.md`
- API reference: https://getmarkethistory.com/docs/api/reference
- Free preview quickstart: https://getmarkethistory.com/docs/quickstart
- Corporate actions: https://getmarkethistory.com/docs/corporate-actions

No progress score change: data feasibility implementation does not demonstrate statistical edge, net economics or independent OOS validation. Phase 499 remains the controlling MOM120 rejection; Phase 426 is not reused; F80 remains optional. No paid data, account, key, vendor contact, workflow dispatch, strategy/production/portfolio/capital change.
