# Phase 776 — point-in-time return-vintage gates for independent alpha

**Date:** 2026-12-01  
**Disposition:** Corrected a material omission in the Phase 775 candidate feature builders. No market data were fetched, no strategy was backtested, and no alpha/OOS claim is made.

## Finding

Phase 775 enforced bitemporal security membership and sector assignments, but its residual-low-volatility and volatility-target feature functions still accepted ordinary date-indexed return panels. Those panels had no per-observation first-seen or supersession timestamps. A current corrected historical series could therefore pass the date-only cutoff even if a value revision became known after the historical signal. The prior tests perturbed future dates but did not test late publication or revisions to already-observed dates.

This was a real PIT gap in the draft harness. Phase 775's prior 25/25 result validated its existing tests, not this missing condition.

## Correction

- Added a long-form return-vintage schema: `series_id`, `observation_date`, `value`, `known_at`, `superseded_at`, `source_id`, and `source_sha256`.
- Require explicit timezone-aware timestamps for `known_at` and `superseded_at`; date-only clocks fail closed.
- Require an immutable source identifier and a 64-character SHA-256 on every value vintage.
- Reconstruct each series as of the signal timestamp using both observation date and the vintage's known/superseded interval.
- Reject overlapping active vintages, invalid intervals, values known before their observation date, missing source provenance, and non-finite values.
- Reworked residual-low-volatility and volatility-target feature builders to consume only these as-of return series. The date-indexed latest-value panel is no longer an admissible input to either feature.
- Kept the existing PIT security/sector map, next-session execution, cost, exposure, delisting, holdout, bootstrap and LOO controls.

## Regression coverage

Added deterministic tests for:
- Selecting the historical version that was actually known at the signal time, rather than a later correction.
- Excluding same-day returns whose first-seen timestamp is after the signal.
- Rejecting overlapping active versions.
- Rejecting date-only first-seen timestamps and missing/invalid source hashes.
- Confirming that later observations and later corrections do not alter historical residual-volatility or volatility-target features.

## Data-source disposition

Phase 475 still admits no full-universe price source. Massive Advanced and Sharadar SEP remain conditional paid candidates; CRSP remains the preferred delisting-return benchmark if legitimate access exists. No credentials, sample, trial, vendor contact, quote, purchase or data download was made. FRED/Cboe restrictions identified in Phase 649 remain in force. The Phase 775 candidate hypotheses remain untested.

The return-vintage gate is an implementation requirement, not a substitute for an admitted source. A future source must preserve immutable raw snapshots, exact first-seen timestamps, corrections/supersession, corporate actions, and rights appropriate to this research workflow.

## Validation

The Phase 775 workflow compiled the module and ran the deterministic regression suite on the Phase 776 pull request. [Run 46719913666](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46719913666) completed successfully: one offline-gates job passed and all **30/30** tests passed. No artifact was generated because the workflow is test-only. This validates the deterministic implementation gates, not a market-data source or strategy performance.

## Decision

- Do not run any stock-universe or broad-market candidate on date-only current-value histories.
- Do not use the 2024-01-01 through 2026-12-01 embargoed interval as a new holdout.
- Keep 2026-12-02 as the earliest untouched holdout boundary; it has no observations yet.
- Phase 499 remains the controlling MOM120 standalone rejection; Phase 426 is not a fresh holdout.
- No candidate selected, no F80 change, no production change, and paid-data spend remains USD 0.

**Next concrete gate:** find a lawful, reproducible source that can populate this bitemporal return-vintage schema, or keep the economic tests blocked. Do not use a survivor-only stock panel or silently treat vendor observation dates as first-public timestamps.


## Follow-up — daily session-close availability gate (2026-12-06)

A further review found that `known_at >= observation_date` was insufficient for daily close-to-close returns: a bar could be first seen intraday before the session had finished. The return-vintage schema now additionally requires a timezone-aware, source/calendar-verified `session_close_at` for every observation and rejects any vintage with `known_at < session_close_at`. This rule is applied centrally by `point_in_time_return_series`, so asset, market and sector return inputs share the same gate. Synthetic fixtures now carry explicit session-close clocks and include a regression where a daily value first seen one second before close must be rejected.

The code and test changes were committed to the Phase 776 branch as `9c0134548183e6870ffd752b0f45c486b4c02619` and `793e16b923475e668beea01709c8f8f489e3152b`. The pull-request workflow lookup for the exact test commit returned no run at audit time. Therefore this correction is **implemented but CI-unverified**; it does not close the gate until the exact updated head passes the offline suite and the session-close field is populated from a documented exchange calendar/source contract. No market data or backtest was run.
