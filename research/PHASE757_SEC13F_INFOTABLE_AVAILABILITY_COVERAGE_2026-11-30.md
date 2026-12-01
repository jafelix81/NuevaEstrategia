# Phase 757 — SEC 13F information-table availability and identity coverage

Audit date: 2026-11-30
Status: **PASS_BOUNDED_INFORMATION_TABLE_COVERAGE**

## Scope and point-in-time controls

- Frozen denominator: 15 Phase 614 feed observations (13 13F-HR, 2 13F-HR/A), already reconciled to primary filer identity in Phase 755.
- All 15 use the Phase 756 acceptance/collector upper-bound clock; eligibility is the next XNYS session open, not quarter-end.
- The current SEC Official List for 2026Q3 (current as of 2026-09-30) is used for these 2026-11-30 filing dates. Exact initial publication timestamp is not separately certified.
- Official List rows marked *D* are treated as deleted, not currently reportable; *A* and unmarked rows remain current.
- The text file contains repeated CUSIP lines; all candidate labels/statuses are preserved. Exact issuer/class label comparisons are diagnostics, not identity corrections.
- No raw XML, shares, values, or voting quantities are persisted. CSV output contains identity/coverage metadata only.

## Results

- Information-table XML found: **15/15** filings.
- Information-table rows: **4,243** across **1,997** distinct as-filed CUSIPs.
- Current Official List status: **4,216 listed / 7 marked deleted / 20 absent / 0 status conflicts / 0 invalid**.
- CUSIP check-digit status: **4,240 matches / 3 mismatches / 0 other**.
- FIGI populated: **923/4,243** rows.
- Rows with nonblank PUTCALL: **141**.
- Repeated selected-field position fingerprints (not deduplicated): **18**.
- Official List structure: **25,789 lines, 23,719 unique CUSIPs, 2,070 repeated CUSIP lines, 767 deleted-only CUSIPs**.

### By filing

| Accession | Form | Report period | Rows | Unique CUSIPs | Current | Deleted | Absent | Conflict | Amendment |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| 0001132699-26-000008 | 13F-HR/A | 2026-09-30 | 194 | 193 | 185 | 2 | 7 | 0 | RESTATEMENT |
| 0001286478-26-000016 | 13F-HR | 2026-09-30 | 261 | 130 | 261 | 0 | 0 | 0 | — |
| 0001580642-26-007949 | 13F-HR | 2026-09-30 | 1,464 | 1,356 | 1,464 | 0 | 0 | 0 | — |
| 0001596076-26-000004 | 13F-HR | 2026-09-30 | 52 | 52 | 49 | 0 | 3 | 0 | — |
| 0001763350-26-000005 | 13F-HR | 2026-09-30 | 658 | 625 | 658 | 0 | 0 | 0 | — |
| 0001778131-26-000024 | 13F-HR/A | 2026-03-31 | 612 | 612 | 602 | 5 | 5 | 0 | RESTATEMENT |
| 0001781919-26-000007 | 13F-HR | 2026-09-30 | 207 | 206 | 203 | 0 | 4 | 0 | — |
| 0002115370-26-000010 | 13F-HR | 2026-09-30 | 530 | 530 | 530 | 0 | 0 | 0 | — |
| 0002164859-26-000002 | 13F-HR | 2024-12-31 | 38 | 38 | 37 | 0 | 1 | 0 | — |
| 0002164859-26-000003 | 13F-HR | 2025-03-31 | 35 | 35 | 35 | 0 | 0 | 0 | — |
| 0002164859-26-000004 | 13F-HR | 2025-06-30 | 38 | 38 | 38 | 0 | 0 | 0 | — |
| 0002164859-26-000005 | 13F-HR | 2025-09-30 | 37 | 37 | 37 | 0 | 0 | 0 | — |
| 0002164859-26-000006 | 13F-HR | 2025-12-31 | 40 | 40 | 40 | 0 | 0 | 0 | — |
| 0002164859-26-000007 | 13F-HR | 2026-03-31 | 39 | 39 | 39 | 0 | 0 | 0 | — |
| 0002164859-26-000008 | 13F-HR | 2026-06-30 | 38 | 38 | 38 | 0 | 0 | 0 | — |

## Interpretation and limits

- Official List status is an exact CUSIP-as-filed test. A CUSIP on a *D* line is treated as deleted; repeated/conflicting CUSIP lines are preserved rather than resolved by overwriting.
- The 2026Q3 list has duplicate CUSIP lines and fixed-width/truncated labels. Issuer/title comparisons are only exact-string diagnostics across candidate rows; no fuzzy matching or identifier repair is performed.
- Repeated position fingerprints are selected-field matches, not proof of duplicate holdings; no rows were deduplicated.
- Repeated quarterly snapshots from one filer on one filing date are not independent manager events. Amendments are not counted as new independent managers or trades.
- Historical F80 membership, effective-dated ticker/security mapping, survivorship-free universe coverage, returns, incremental alpha, chronological OOS, bootstrap/LOO, and holdout remain untested.
- Form 13F is a delayed quarterly holdings disclosure, not real-time order flow. No signal is eligible from this audit.

## Disposition

Continue only to effective-dated CUSIP/issuer/class mapping and historical-universe coverage. Manually adjudicate all deleted/absent/status-conflict CUSIPs and the three check-digit mismatches before any holdings-change feature. Do not calculate manager flow or promote a signal until identity, amendment state, filing-date Official List eligibility, and conservative availability clocks all pass.

No paid data; spend USD 0. No production or strategy change. F80 is a benchmark only, not a constraint.

## Reproduction

~~~bash
python -m unittest -v research.test_phase757_sec13f_infotable_availability_coverage
python -m research.phase757_sec13f_infotable_availability_coverage --output-dir research
~~~
