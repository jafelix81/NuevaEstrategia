# Phase 743 — CFTC TFF Public Reporting Environment metadata/PIT feasibility

**Date:** 2026-11-30  
**Status:** COMPLETE_METADATA_FEASIBILITY_AUDIT  
**Parent phase:** [Phase 742 — full archive integrity and PIT constraints](PHASE742_CFTC_TFF_ARCHIVE_INTEGRITY_AND_PIT_CONSTRAINTS_2026-11-30.md)

## Executive result

The CFTC Public Reporting Environment is a useful current query/download interface for TFF, but its dataset-level metadata does **not** establish historical first-publication timestamps or as-published revision vintages. It cannot by itself solve the point-in-time problem.

## Dataset metadata observed

| Dataset/view | Dataset ID | Rows shown | Columns | Date created | Last updated |
|---|---|---:|---:|---|---|
| TFF — Futures Only | gpe5-46if | 47.5K | 90 | 2022-09-12 | 2026-11-20 |
| TFF — Combined | yw9f-hn96 | 47.6K | 90 | 2022-09-12 | 2026-11-20 |
| TFF_All | udgc-27he | 95.1K | 87 | 2020-12-16 | 2026-11-20 |

Additional metadata:
- Futures-Only view metadata last updated 2022-10-17.
- Combined view metadata last updated 2022-09-21.
- TFF_All metadata last updated 2026-07-17.
- TFF_All reports: “No changes have been archived yet.”
- TFF_All contains both Futures-Only and Futures-and-Options-Combined records; consumers must filter correctly or use the two filtered views to avoid double-counting.

## PIT assessment

The listed schema exposes report-date/week fields and position data, but not a per-row original publication date/time or a revision timestamp that can be treated as first availability. Dataset-level “Date Created” (2020/2022) and “Last Updated” (2026-11-20) describe the reporting environment/dataset, not when each historical weekly observation first became public.

The CFTC says the traditional reports and Public Reporting Environment draw from the same source data. The Public Reporting Environment is therefore a retrieval interface, not an independent as-published archive. Its current update timestamp cannot be back-propagated to the historical report dates.

The CFTC user guide describes the normal weekly release as Friday, using positions as of the prior Tuesday. That schedule is only a default. Phase 742 documented historical backfill, holiday delays, 2023 ION disruptions and the 2025 shutdown catch-up. Actual availability still requires a dated release ledger.

## Decision

- **GO:** use the DataHub/API as a current retrieval and reconciliation interface, with explicit Futures-Only vs Combined filters.
- **NO-GO:** use DataHub dataset creation/update metadata as historical publication timestamps, revision timestamps, or PIT proof.
- Continue using the compressed archives for reproducible raw position history, but keep the Phase 742 backfill restriction and derived-field inconsistencies.
- Phase 744 should build the report-date-to-actual-publication-date ledger from official release schedules and historical special announcements, then separately track corrections/revisions. For pre-launch rows dated 2006-06-13 through 2010-07-13, first availability remains no earlier than 2010-12-03.

No model feature, backtest, OOS, bootstrap, LOO or holdout test was run. No signal promoted. No paid data or vendor contact. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.

## Primary sources

- [CFTC TFF Futures-Only view](https://publicreporting.cftc.gov/Commitments-of-Traders/TFF-Futures-Only/gpe5-46if)
- [CFTC TFF Combined view](https://publicreporting.cftc.gov/Commitments-of-Traders/TFF-Combined/yw9f-hn96)
- [CFTC TFF_All dataset](https://publicreporting.cftc.gov/Commitments-of-Traders/TFF_All/udgc-27he/about_data)
- [CFTC Public Reporting User Guide](https://publicreporting.cftc.gov/stories/s/COT-Help/p2fg-u73y/)
- [CFTC Release Schedule](https://www.cftc.gov/MarketReports/CommitmentsofTraders/ReleaseSchedule/index.htm)
- [CFTC Historical Special Announcements](https://www.cftc.gov/MarketReports/CommitmentsofTraders/HistoricalSpecialAnnouncements/index.htm)
