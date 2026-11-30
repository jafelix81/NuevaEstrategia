# Phase 729 — SEC FTD trailer and missing-price semantics correction

**Date:** 2026-11-30  
**Base:** `main` at `5f6610de7ad3340474e2d85e4f495580b041e733`  
**Disposition:** parser correction and offline regression; same two-file live rerun deferred until merge.

## 1. Preflight

- Checked latest Actions runs, jobs, artifacts, branches, open PRs, and research files before editing.
- Phase 728 / PR #294 was merged. No workflow was active or queued.
- The first bounded live sample was [Run 46338375246](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46338375246). It completed and uploaded [artifact 15341142298](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46338375246/artifacts/15341142298); no retry was started while it was running.
- Both SEC ZIP downloads returned HTTP 200. The parser then quarantined both files due to assumptions about the PRICE field and trailing records.

## 2. What the raw SEC files actually contain

The two raw ZIPs were inspected directly. Each has the expected six-column pipe-delimited header and two official trailer records:

- `Trailer record count N`
- `Trailer total quantity of shares N`

The literal `.` in PRICE is a missing-price marker, not a malformed numeric value. It must remain missing; it must never be converted to zero.

| Field | 2018A | 2026-10B |
|---|---:|---:|
| Data rows | 43,567 | 63,157 |
| `PRICE='.'` missing values | 650 | 412 |
| Invalid non-placeholder prices | 0 | 0 |
| Trailer record count | 43,567 | 63,157 |
| Parsed quantity sum | 1,225,418,614 | 2,664,792,363 |
| Trailer quantity | 1,225,418,614 | 2,664,792,363 |
| Trailer count matches | Yes | Yes |
| Trailer quantity matches | Yes | Yes |
| Exact duplicate rows | 0 | 0 |
| Duplicate settlement-date/CUSIP keys | 0 | 0 |
| Missing CUSIP | 0 | 0 |
| Missing ticker | 0 | 1 |
| CUSIP length | All 9 | All 9 |
| Settlement-date ordering | Ascending | Ascending |

The initial parser's reported 650 / 412 invalid prices were false positives caused by `.`. Its two malformed-length rows per file were the two trailer records. The SEC files themselves passed the schema, key-grain and trailer reconciliation checks.

## 3. Parser correction

Updated `research/phase728_sec_ftd_actual_file_audit.py`:

- `PRICE='.'` and blank PRICE are represented as missing, not zero.
- The two trailer records are parsed separately from six-column data rows.
- Trailer record count is compared with the number of data rows.
- Trailer total quantity is compared with the sum of parsed row quantities.
- Duplicate trailer records, missing trailers, malformed rows, duplicate exact rows, duplicate settlement-date/CUSIP keys, invalid dates/quantities and non-placeholder invalid prices trigger quarantine.
- No raw row is deduplicated or aggregated. Missing ticker and missing price remain explicit diagnostics.

Added regression tests for placeholder prices, trailer count/quantity mismatches, missing/duplicate trailers and row-grain integrity.

## 4. Reproducible source hashes from the first live artifact

| File | ZIP SHA-256 | Uncompressed SHA-256 |
|---|---|---|
| 2018A | `c442d5eeef6207e92738b0e24ddcfaa6bb2f60d5478d996b0857b8c4cbcf4f0f` | `c18d105863533e6a77ac0d7b401d9fa83daa3ccc777eee8041d943b3513c227a` |
| 2026-10B | `d54748d8ecba8c56c3caf41e8d0cd9cc1886275dff7a9dbd9b1c4da87cf56178` | `efdf72b08e20f69fe0dd94847d762b48c4bbdd0360c5e93bcef34bb4283eb19e` |

The 2018A static file reports Last-Modified 2020-12-19; 2026-10B reports Last-Modified 2026-11-16. These are file metadata, not historical publication timestamps.

## 5. Workflow and next gate

The canonical Phase 43 workflow remains the only live downloader. The PR run is offline-only. After the correction passes CI and is merged, a small mainline report update will trigger the same two-file sample once. No third file, full-history backfill, or paid data source is added.

A parser pass still would not establish effective-dated CUSIP identity, historical active-universe coverage, historical F80 membership, exact SEC publication time, or predictive value. FTD remains an aggregate settlement-balance hypothesis, not daily short-sale flow or participant-level Smart Money.

## 6. Controls

- No return or price data inspected.
- No event study, alpha test, OOS, bootstrap, LOO or holdout.
- No signal promoted; no production strategy changes.
- No vendor contact or data purchase; USD 0.
- `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.
