# Phase 783 — Market History public equity-price source screen

Date: 2026-12-11  
Disposition: **CONDITIONAL PROSPECTIVE PILOT CANDIDATE; NOT ADMITTED FOR RETROSPECTIVE ALPHA OR STRATEGY VALIDATION**

## Executive finding

Market History's public `stocks/us` service is a materially stronger no-purchase candidate than the previously screened price sources. Its documentation describes consolidated-tape US equity/ETF bars from 2016 onward, inactive/delisted tickers retained, a free date-window universe endpoint, raw bars that remain stored after publication, and a free machine-readable corrections log with `published_at` timestamps. Its terms expressly license keyless data for internal research and backtesting.

This is sufficient to justify a small, controlled **prospective receipt-vintage pilot**. It is not yet sufficient to admit the source to the independent-alpha lab: the historical universe is still being backfilled, the original publication clock is only described approximately, corrections can change previously served bars, the service has no SLA, and the no-account daily-bar route is limited to the last two years and one request per address every 30 seconds. The full-history free allowance requires an account and is limited to 1h-and-longer bars; no account was created. No data endpoint was successfully queried in this screen, no files were downloaded, and no source data were admitted.

## Evidence reviewed

1. **Coverage and history.** The provider documents `stocks/us` as consolidated-tape US-listed stocks and ETFs (OTC excluded), one-minute OHLCV from 2016-01-01, with active and inactive tickers. The current dataset page reports about 20.1K symbols and says departed companies missed by the universe are still being added in nightly updates. This ongoing backfill is a material completeness risk.  
   Source: https://getmarkethistory.com/docs/guides/historical-stock-market-data/  
   Dataset coverage: https://getmarkethistory.com/data/stocks/us/

2. **Universe endpoint.** The documentation describes a free, keyless universe route listing every instrument whose listed history intersects the requested window, including instruments delisted since. This could support a window-specific traded universe rather than a current-survivor list. It does not by itself prove the catalogue is complete while the provider is still backfilling omitted departed names; snapshots and later additions must be retained as separate vintages.  
   Source: https://getmarkethistory.com/docs/exports/

3. **Historical access limits.** Without a key, daily bars for any ticker are available for the newest 100 rows or a requested range within the last two years, at one request per address every 30 seconds. A free account receives a monthly allowance for 1h-and-longer bars over full history. Shorter timeframes and other billed query routes consume purchased bars; prices begin at USD 5 per million bars. No account, API key, paid query, checkout or purchase was initiated.  
   Sources: https://getmarkethistory.com/docs/guides/historical-stock-market-data/ and https://getmarkethistory.com/docs/limits

4. **Prospective knowledge clocks and corrections.** The service says the previous session is normally published by about 12:00 UTC the next day; this is an approximate schedule, not an exact per-bar initial-publication timestamp. Its free corrections log records `published_at`, dataset/feed, ticker, affected interval, change type and changed fields. The provider recommends overlapping correction polls and deduplicating by correction ID. Raw stored bars are kept and change only through logged corrections; a missing bar may be added later and an existing bar may be replaced. Therefore a prospective collector can preserve its own first-receipt clock and the provider's correction clock, but a historical backfill cannot be assumed to reconstruct what was known on each past date.  
   Sources: https://getmarkethistory.com/docs/reliability/ and https://getmarkethistory.com/docs/changelog

5. **Corporate actions and terminal outcomes.** Corporate actions are documented from 2016, including splits, cash dividends, symbol changes, mergers and spin-offs. The provider's `adjust=all` calculation applies splits and cash dividends, but explicitly does not apply spin-offs, stock dividends or mergers. A delisted ticker's last bar is not automatically a complete investor terminal return: merger consideration, cash distributions, spin-offs, worthless removals and other exit proceeds need a separately reconciled terminal-outcome ledger. Ticker reuse must use stable instrument identity, not ticker alone.  
   Sources: https://getmarkethistory.com/docs/corporate-actions and https://getmarkethistory.com/docs/api/reference

6. **License and reliability.** Terms effective 2026-11-29 allow keyless data to be stored, processed and analyzed for internal research/backtesting and allow derived works that do not enable bulk reconstruction of raw data. Raw data may not be redistributed. The service disclaims an SLA, uptime commitment and latency guarantee, and warns that data may be late, gapped, revised or wrong. This is a conditional internal-research license screen, not legal advice or a vendor endorsement.  
   Source: https://getmarkethistory.com/docs/terms

## Gate assessment

| Dimension | Assessment | Remaining blocker |
|---|---|---|
| Historical price coverage | Partial positive | 2016 start; no-key daily history only two years; full-history 1h+ requires free account |
| Survivor/delisted coverage | Promising, not certified | Provider is still backfilling departed companies; OTC excluded; catalogue completeness unproven |
| PIT universe | Potentially useful | Freeze each window's universe response and all later catalogue additions; verify identity and completeness |
| Ex-ante price availability | Prospective only | Initial publish time is approximate; must capture first receipt and immutable raw payload hashes |
| Revisions | Better than prior candidates | Poll correction log with overlap; preserve original and replacement vintages by `published_at` |
| Terminal returns | Incomplete | Merger/spin-off/cash/worthless outcomes need independent reconciliation; adjusted bars alone are insufficient |
| License/cost | Conditional pass for keyless internal research | No raw redistribution; no paid requests or account creation authorized |
| Reliability | Bounded | No SLA; monitor freshness, gaps, revisions and backfill changes |

## Proposed next experiment (not yet run)

1. Use only documented no-key endpoints; do not create an account or API key and do not call any billed `/query/v1/` endpoint.
2. Start with a small, deterministic diagnostic cohort spanning active names, known delisted names, ticker reuse/renames, mergers and bankruptcies. Do not treat that convenience cohort as a representative alpha universe.
3. Save the exact universe response, raw daily bars, HTTP response metadata, UTC receipt time, request parameters, source URL, schema/version and SHA-256. Never overwrite a previously received payload.
4. Poll the corrections log with a one-day overlap; append new correction IDs and retain old/new row values and `published_at`.
5. Reconcile daily-bar sessions to the exchange calendar, compare a small sample against independent primary/official records, and test delisted/merger/spin-off terminal proceeds separately.
6. Measure catalogue backfill additions over repeated snapshots. If new past instruments continue to appear, historical universe completeness remains uncertified.
7. Only after these gates pass, consider a fixed, explicitly limited prospective research universe. Do not label a two-year warm-up as a long-horizon or independent historical holdout.

## Disposition

**Keep as a conditional source candidate for prospective capture and bounded feasibility testing. Do not admit historical bars to the alpha lab yet.** This screen changes source-search priority, not the evidence score: global project maturity remains 15.0%; statistical edge, net economic edge and independent OOS remain unproven. Phase 499 remains the controlling MOM120 rejection; Phase 426 is not a fresh holdout; F80 remains optional.

No paid data, account, key, vendor contact, raw data download, workflow dispatch, strategy/production/portfolio change or capital change occurred.
