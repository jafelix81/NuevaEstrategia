# Market History API vintage semantics — 2026-12-16

**Checked:** 2026-12-16 22:38 UTC  
**Disposition:** useful correction-vintage metadata exists; historical first-publication PIT remains unproven. No source admission or alpha test.

## Verified API semantics

The current public API reference documents:

- Free, no-key daily-bar preview for one ticker, limited to the newest 100 bars by default; date-range paging is limited to the most recent two years and one request per address every 30 seconds. The generic sample endpoint returns at most 100 rows from a fixed instant per ticker and sends X-Sample-Start / X-Sample-End; it is a reproducible sample, not a historical PIT replay.
- A public corrections endpoint records changes to already-published history with published_at, dataset/feed/timeframe/ticker, affected range, change type, rows and note. It is pageable and filterable by publication time. Discovery's revised_at is only the latest correction publication for that ticker.
- Corporate actions are published from 2016 onward and updated nightly as the primary feed announces them, potentially up to 90 days ahead. Withdrawn announcements remain recorded with withdrawn_at. Bars are stored raw; adjusted histories are computed from corporate actions when requested.

This creates a practical distinction: **correction events have publication timestamps**, but the documentation does not provide a per-bar immutable initial-publication timestamp or complete historical vintages before each correction. A current bar plus its correction log cannot automatically reconstruct the exact value first available to a strategy at every historical decision time.

## Research implications

1. Preserve every raw response byte-for-byte with retrieval UTC, URL/parameters, response headers, SHA-256, and collector version.
2. Capture corrections append-only; never overwrite prior bar vintages. Apply a correction only after its own observed/published clock, conservatively using project first receipt if exact source publication cannot be trusted.
3. Capture corporate-action announcement/update/withdrawal states prospectively; do not backdate today's current action table into historical knowledge.
4. Use the fixed sample only for schema/field QA. The no-key preview's two-year range and one-ticker/30-second limit do not support a broad retrospective stock universe.
5. Before any economic test, prove symbol identity, terminal proceeds/delist coverage, action-vintage handling and a reproducible first-receipt process on a preregistered cohort. Do not treat the provider's broad coverage claim as a complete survivor-free universe.

## Run and repository audit

- Latest 30 Actions runs: all completed. Repository-wide in_progress and queued queries each returned zero.
- Latest coordinator dry-run [49681436442](https://github.com/jafelix81/NuevaEstrategia/actions/runs/49681436442) completed successfully; its log confirms zero other active/queued runs at 00:14 UTC and zero dispatches. A fresh repository-wide status query at 22:38 UTC also returned zero/zero.
- Form 144 [49694300974](https://github.com/jafelix81/NuevaEstrategia/actions/runs/49694300974): offline and live jobs succeeded. The final crosswalk has 29 rows, 13 multi-owner accessions quarantined, 13 Form 4 accessions without single-owner identity and zero signal-eligible matches. Acceptance reconciliation covers 3,214 accessions, recovers 350 acceptance timestamps and leaves zero unresolved acceptance rows; this remains filing acceptance, not public dissemination. All seven artifacts are unexpired and their registry digests match the upload log.
- Fully paged branch inventory: 512 branches (100/100/100/100/100/12; terminal page empty). Open PR inventory: 105 (100 + 5); #339–#342 remain Draft. No branch/PR was changed.
- ETFIQ public reports remain as of 2026-12-11. Daily: -USD 4.6bn across 3,217 funds. Weekly: +USD 392m across 3,325 funds, while the fixed 837-fund comparison cohort reports -USD 13.7bn for Dec 7–11. Preserve cohorts separately; these are not directly comparable totals and are not project-owned PIT receipts.

## Decision

No sample endpoint response was successfully retrieved in this pass; the documentation was inspected, but no bars/actions/corrections were downloaded. No account, key, paid data, vendor contact, workflow dispatch, Short Flow execution, strategy or production change. Global project maturity remains **15.0%**: no statistical edge, net economic edge or independent chronological OOS validation has been demonstrated.

Sources:
- [API reference](https://getmarkethistory.com/docs/api/reference)
- [Corporate actions](https://getmarkethistory.com/docs/corporate-actions)
- [US stock coverage](https://getmarkethistory.com/data/stocks/us/)
- [ETFIQ methodology](https://etfiq.com/methodology/flows)
- [ETFIQ weekly report](https://etfiq.com/flows/)
- [ETFIQ daily report](https://etfiq.com/flows/daily/)
