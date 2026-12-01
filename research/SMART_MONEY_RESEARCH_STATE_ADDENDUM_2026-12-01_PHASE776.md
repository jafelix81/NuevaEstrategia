# Smart Money Research state addendum — Phase 776 (2026-12-01)

## Completed: point-in-time return-vintage gates

- Audited the Phase 775 candidate feature builders and found that asset, market and sector returns were still passed as ordinary date-indexed latest-value panels. These inputs lacked per-observation first-seen/supersession clocks and immutable source hashes, so later corrections to an already-observed date could leak into a historical signal.
- Added a long-form bitemporal return-vintage schema with `series_id`, `observation_date`, `value`, `known_at`, `superseded_at`, `source_id`, and `source_sha256`.
- Require explicit timezone-aware first-seen/supersession timestamps, source ID and 64-character SHA-256. Reconstruct only the version known at signal time; reject overlapping active versions, date-only clocks, invalid intervals, values known before their observation date, missing provenance and non-finite values.
- Reworked residual-low-volatility and volatility-target feature builders to consume the as-of vintage reconstruction, not a current corrected history.
- Added six regression tests covering late publication, later revision of an already-observed date, same-day not-yet-seen values, overlapping active vintages, date-only first-seen timestamps and missing/invalid source hashes.
- Hosted offline workflow [46719913666](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46719913666) passed 30/30 deterministic tests. One offline-gates job succeeded; no artifact was generated.
- [PR #340](https://github.com/jafelix81/NuevaEstrategia/pull/340) is draft and stacked on draft PR #339.

## Limits and decisions

- No market data was fetched; no candidate strategy was backtested, selected or promoted. The phase validates a necessary PIT gate, not a data source or economic edge.
- Phase 475 still admits no stock-price source under current USD 0/no-vendor-contact authorization. Massive Advanced, Sharadar SEP and CRSP remain conditional paid candidates; no sample, trial, contact or purchase was made.
- Phase 649's FRED/Cboe rights restrictions remain unchanged. No alternate broad-market price source is admitted.
- 2024-01-01 through 2026-12-01 remains embargoed; 2026-12-02 is only the earliest untouched holdout boundary and has no observations yet.
- Phase 499 remains the controlling MOM120 standalone rejection; Phase 426 is not reused as a fresh holdout.
- No F80, universe, portfolio, production or parameter change. Paid-data spend USD 0.
- Global progress remains pending re-baseline; no percentage increase for this implementation correction.
