# Smart Money Research state addendum — Phase 729

**Date:** 2026-11-30  
**Phase:** 729 — SEC FTD trailer and missing-price semantics correction  
**Status:** completed; offline and live two-file parser gates passed.

## Finding

The first bounded Phase 728 live run downloaded both SEC files successfully (HTTP 200) but the parser quarantined them. The SEC files contain two trailer rows (record count and total quantity) and use `.` in PRICE to mean missing. The initial parser treated both conventions as errors.

Raw inspection confirms:
- 2018A: 43,567 data rows; 650 missing-price markers; trailer count 43,567; total quantity 1,225,418,614.
- 2026-10B: 63,157 data rows; 412 missing-price markers; trailer count 63,157; total quantity 2,664,792,363.
- Both trailer counts and totals match exactly.
- Zero exact duplicate rows and zero duplicate settlement-date/CUSIP keys.
- No missing CUSIP; one missing ticker in 2026-10B.

## Correction

The parser now treats dot/blank price as missing (never zero), parses both trailers, and verifies count and quantity totals. Missing or duplicate trailers and duplicate economic keys remain quarantine conditions. No row is deduplicated.

## Controls

The same two files will be rerun only after offline CI passes. No historical backfill, return test, signal, OOS, bootstrap, LOO or holdout. No vendor contact or data purchase; USD 0. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.

## Final validation

- PR #295 merged at `24cdf25cc9813a4778b295882d9ce75fa04b1bf4`.
- 38 offline tests passed in Run 46338769806.
- The same two SEC files passed the live parser/trailer gate in Run 46338820516.
- Artifact 15340808939 contains raw ZIPs and summary; no duplicate rows or settlement-date/CUSIP keys; trailer counts and quantity sums match exactly.
- No active-universe, effective-dated CUSIP, exact-publication-time or alpha conclusion follows from this parser pass.
