# Smart Money Research — Phase 743 addendum (2026-11-30)

- Audited the CFTC TFF Public Reporting Environment metadata: Futures-Only and Combined filtered views were created 2022-09-12 and last updated 2026-11-20; TFF_All was created 2020-12-16 and last updated 2026-11-20.
- TFF_All contains both report types and has no archived dataset changelog. The filtered views have about 47.5K rows each; TFF_All about 95.1K.
- The listed fields provide report date/week and positions, not per-row first-publication timestamps or as-published revision history. Dataset-level creation/update dates are not PIT availability.
- The Public Reporting Environment and traditional CFTC reports draw from the same source data; DataHub is a retrieval interface, not an independent publication-time archive.
- **GO:** current retrieval/reconciliation with explicit Futures-Only/Combined filters. **NO-GO:** treating dataset metadata as historical publication timestamps or revision-vintage proof.
- Next: Phase 744 release-calendar and revision ledger using official CFTC schedules and special announcements. No backtest/OOS/holdout, no signal, no paid data. Baseline remains frozen.
