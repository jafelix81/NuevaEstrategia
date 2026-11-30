# Smart Money Research state addendum — Phase 728

**Date:** 2026-11-30  
**Phase:** 728 — SEC FTD current-file actual-source audit  
**Status:** offline implementation and PR validation pending; bounded live audit will run only after merge.

## Broad-source preflight

- Phase 727 Form 144 acceptance-clock reconciliation is integrated in main.
- Latest CFTC TFF run 46105422375 succeeded but recorded no new report or revision. The latest report date remained 2026-11-17; 3,043 rows are preserved across DJIA, E-mini S&P, Nasdaq Mini and Russell E-mini. No new prospective outcome observation was added.
- SEC FTD remains a distinct, public, low-frequency settlement-friction candidate. The Phase 564 source audit identifies October 2026 files `cnsfails202610a.zip` and `cnsfails202610b.zip`.
- The canonical Phase 43 workflow's generic User-Agent is replaced by the validated Phase 616 resolver: valid secret first, established Phase 401 project contact fallback, fail closed if neither is valid.

## Phase 728 design

The existing Phase 43 workflow is retained, not duplicated. PR runs are offline-only. After merge, the changed Phase 43 report path triggers exactly two SEC file requests: 2018A and 2026-10B. The new parser stores raw ZIPs and SHA-256 metadata in a 90-day artifact, checks exact schema and row grain, and never deduplicates.

## Controls

- FTD is aggregate unsettled balance, not daily short-sale flow or proof of naked short selling.
- Historical file release dates are approximate; settlement date is not the knowledge date.
- Fixed-335 overlap is not historical active-universe coverage.
- No signal, returns, OOS, bootstrap, LOO or holdout.
- No vendor contact or data purchase; USD 0.
- `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.

## Phase 729 parser correction

The first live Phase 728 run downloaded both ZIP files successfully but quarantined them due to a parser assumption. SEC uses `.` as a missing PRICE marker and appends two trailer records: record count and total quantity of shares. Raw inspection confirms both files' trailer counts and quantity totals match exactly; no duplicate settlement-date/CUSIP keys or exact duplicate rows were found. The parser is being updated to preserve missing price as null and reconcile both trailer records. No second download will occur until offline tests pass.
