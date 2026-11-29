# Smart Money Research — Phase 699 addendum (2026-11-29)

## SEC 13F holdings integrity: source is feasible, but not yet signal-ready

Phase 699 extends Phase 698 from manager-group metadata into actual economic holdings fields. Two official quarterly SEC data sets were parsed: 2018 Q1 (6,570 filings / 1,879,731 INFOTABLE rows) and 2026 Jun–Aug (11,852 filings / 3,830,274 rows), 5,710,005 rows total.

### What is reliable enough to continue
- CUSIP is present and nine characters on 100% of rows in both samples.
- Zero duplicate accession/INFOTABLE_SK keys, orphan rows, or missing line keys.
- 2026 FIGI coverage is only 11.69%; 2018 has no populated FIGI values. CUSIP remains the primary crosswalk key.
- Amendment roles and confidential-omission flags can be read from COVERPAGE/SUMMARYPAGE and used to avoid comparing additive amendments or confidentially omitted tables as complete portfolios.

### What is not reliable enough for a signal
After excluding confidential-omission filings and NEW HOLDINGS amendments, 4,758 (2018) and 9,674 (2026) full-table filings remain comparable. Entry totals still mismatch in 245 and 149 filings. Large value-total mismatches remain in 229 (4.81%) and 130 (1.34%) filings respectively, even after a conservative rounding bound. No automatic correction is permitted.

Primary XML adjudication confirms:
1. AMS 2026-11-27: 15 raw rows sum exactly to the cover total 289,276, but Phase 680's retrospective price screen suggests a 1,000x scale candidate. Since the filing is post-2023, nearest-dollar reporting is required; this is an as-filed anomaly candidate, not a legacy-thousands convention.
2. Ascentis Q2 2026: the original and restatement have identical information-table XML hashes (1,917 rows / 37,141,506) while both cover pages state 67,453 entries / 1,714,726,809. Quarantine this manager-period; the restatement did not repair the discrepancy.
3. BSN Q1 2026: 14 rows / 1,803,547,507 are an explicitly marked NEW HOLDINGS amendment. Treat it as additive under Phase 48; do not compare it to a full portfolio total of 1 / 0.

The SEC states that EDGAR acceptance confirms receipt, not substantive correctness. Its current FAQ also states that the value rounding regime changed on 2023-01-03 from nearest thousand to nearest dollar, and that 13F does not report short positions or written options. Therefore 13F is a delayed quarterly long-side holdings source, not net exposure or real-time institutional flow.

### Next
- Adjudicate remaining large discrepancies against raw XML, prioritizing the 1,000x candidates and large row-count anomalies.
- Apply the Phase 48 amendment state machine to actual manager/report-period chains.
- Build a point-in-time CUSIP/security-class master and historical F80 membership.
- Recover conservative acceptance/first-seen clocks for the target universe; the four raw index timestamps in this phase are sample-only and their timezone is not labelled.
- Only after those gates, construct quarterly position-change features and test incremental information against frozen LTM/F80 with chronological OOS and identical exposure/costs.

### Controls
Final run 46230057469 passed 15/15 offline tests and the bounded live audit. Artifact 15297374281 is linked from the Phase 699 report. Data spend USD 0. No signals, alpha, OOS, bootstrap, LOO or holdout results. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.

PR #272 was squash-merged after Phase 699 15/15 offline tests and Phase 460/461 regressions passed. Merge commit: f4798106d34f9bc4695c29c6821604638f4b355a. The live audit remains the successful run 46230057469; PR validation skipped live downloads.
