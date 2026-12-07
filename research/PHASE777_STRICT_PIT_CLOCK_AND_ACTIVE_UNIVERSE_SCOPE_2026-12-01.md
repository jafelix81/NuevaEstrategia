# Phase 777 — strict PIT clocks and active-universe feature scope

**Date:** 2026-12-01  
**Disposition:** source-level audit found remaining timestamp and universe-scope defects in the Phase 775/776 independent-alpha harness. Corrections are in draft PR #341; hosted validation passed.

## Findings

1. The membership schema parser converted known_at and superseded_at with pandas UTC parsing. Pandas accepts naive/date-only values and interprets them as UTC, which can silently invent a knowledge clock.
2. The point-in-time universe, sector map, signal validation, terminal-return coverage and insider-cluster filters similarly accepted naive timestamps in some clock fields.
3. The residual-low-volatility builder enumerated every series_id present anywhere in the return-vintage file, including future-only or out-of-universe securities. It then failed on missing sector mappings rather than restricting the cross-section to the active point-in-time universe. This was fail-closed (not a look-ahead inclusion), but made the feature unusable with a realistic multi-period panel.

## Corrections in draft PR #341

- Reuse the explicit timezone-clock parser for membership/sector known_at and superseded_at.
- Require timezone-bearing timestamps for signal, feature-known, entry, label cutoff, terminal outcome, and insider first-public clocks. Economic effective dates and transaction dates remain date-grain where appropriate.
- Require timezone-aware signal timestamps instead of silently localizing naive values to UTC.
- Build residual-volatility scores over the active point-in-time security/sector map. Future-only and out-of-universe return series are ignored; a missing return history for an active security still fails closed.
- Add seven deterministic regression cases for date-only clocks, naive signal timestamps, terminal/public-availability clocks, and future-only security vintages.

## Validation and limits

- Phase 776's prior 30/30 offline tests remain evidence for its earlier return-vintage implementation only.
- Phase 777 adds seven tests to the existing 30-test suite. Hosted workflow [46725902016](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46725902016) completed successfully: the offline-gates job passed all **37/37** tests. The test-only workflow produced no artifact.
- No market data were downloaded, no backtest or economic test was run, and no candidate was selected.
- Phase 475 still admits no lawful PIT/delisted price source under the current USD 0 / no-vendor-contact constraint. No paid source or vendor contact was used.
- Phase 499 remains the controlling MOM120 standalone rejection; Phase 426 is not reused as holdout.
- No alpha, independent OOS, F80, portfolio or production claim/change.

**Next gate:** confirm the 37-test hosted regression, then stop adding harness features unless a lawful price/vintage source is available for a concrete economic test.

## Follow-up — session-close regression restored in code (2026-12-07)

A later source comparison found that the Phase 777 return-vintage schema had dropped the session_close_at field and its known_at >= session_close_at check from Phase 776. This follow-up restores both requirements in point_in_time_return_series() and adds four deterministic regressions: reject missing close clocks, reject first-seen before close, exclude a pre-close signal, and accept a post-close known return. The shared fixture now carries an explicit close field.

This is a code-contract correction only. The fixture's UTC close is synthetic; it does not authenticate real exchange session closes or prove any source's publication time. Before any economic test, populate session_close_at from a documented, versioned exchange calendar and establish the source-specific rule for when each asset, market and sector return becomes available. No market data, backtest, alpha, or OOS claim is made.
