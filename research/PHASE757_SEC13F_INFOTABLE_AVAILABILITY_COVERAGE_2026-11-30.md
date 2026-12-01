# Phase 757 — SEC 13F information-table availability and identity coverage

Audit date: 2026-11-30
Status: **PASS_BOUNDED_INFORMATION_TABLE_COVERAGE**

## Scope and point-in-time controls

- Frozen denominator: 15 Phase 614 feed observations (13 13F-HR, 2 13F-HR/A), already reconciled to primary filer identity in Phase 755.
- All 15 use the Phase 756 acceptance/collector upper-bound clock; eligibility is the next XNYS session open, not quarter-end.
- Each filing is matched to the SEC Official List for its own report-period quarter (2024Q4–2026Q3), not to the latest list at filing date. The SEC describes each list as current as of quarter-end and suitable for filings for that quarter.
- Exact initial public-release timestamps for the archived lists are not independently captured; the SEC's quarter-specific archive files and report-period applicability are preserved.
- Official List rows marked *D* are treated as deleted for that quarter; *A* and unmarked rows remain current.
- Repeated CUSIP lines are preserved. Exact issuer/class label comparisons are diagnostics, not identity corrections.
- No raw XML, shares, values, or voting quantities are persisted. CSV output contains identity/coverage metadata only.

## Results

- Information-table XML found: **15/15** filings.
- Information-table rows: **4,243** across **1,997** distinct as-filed CUSIPs.
- Report-period Official Lists used: **8** distinct quarter versions.
- Current Official List status: **4,227 listed / 2 marked deleted / 14 absent / 0 status conflicts / 0 invalid**.
- CUSIP check-digit status: **4,240 matches / 3 mismatches / 0 other**.
- FIGI populated: **923/4,243** rows.
- Rows with nonblank PUTCALL: **141**.
- Repeated selected-field position fingerprints (not deduplicated): **18**.

### Official List versions

| Quarter | Current as of | Lines | Unique CUSIPs | Deleted-only CUSIPs | Repeated CUSIP lines |
|---|---|---:|---:|---:|---:|
| 2024Q4 | 2024-12-31 | 11,419 | 11,419 | 585 | 0 |
| 2025Q1 | 2025-03-31 | 11,418 | 11,418 | 424 | 0 |
| 2025Q2 | 2025-06-30 | 11,659 | 11,659 | 443 | 0 |
| 2025Q3 | 2025-09-30 | 11,418 | 11,418 | 424 | 0 |
| 2025Q4 | 2025-12-31 | 12,282 | 12,282 | 445 | 0 |
| 2026Q1 | 2026-03-31 | 24,641 | 22,659 | 695 | 1,982 |
| 2026Q2 | 2026-06-30 | 25,333 | 23,277 | 742 | 2,056 |
| 2026Q3 | 2026-09-30 | 25,789 | 23,719 | 767 | 2,070 |

### By filing

| Accession | Form | Report period | List quarter | Rows | Unique CUSIPs | Current | Deleted | Absent | Conflict | Amendment |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 0001132699-26-000008 | 13F-HR/A | 2026-09-30 | 2026Q3 | 194 | 193 | 185 | 2 | 7 | 0 | RESTATEMENT |
| 0001286478-26-000016 | 13F-HR | 2026-09-30 | 2026Q3 | 261 | 130 | 261 | 0 | 0 | 0 | — |
| 0001580642-26-007949 | 13F-HR | 2026-09-30 | 2026Q3 | 1,464 | 1,356 | 1,464 | 0 | 0 | 0 | — |
| 0001596076-26-000004 | 13F-HR | 2026-09-30 | 2026Q3 | 52 | 52 | 49 | 0 | 3 | 0 | — |
| 0001763350-26-000005 | 13F-HR | 2026-09-30 | 2026Q3 | 658 | 625 | 658 | 0 | 0 | 0 | — |
| 0001778131-26-000024 | 13F-HR/A | 2026-03-31 | 2026Q1 | 612 | 612 | 612 | 0 | 0 | 0 | RESTATEMENT |
| 0001781919-26-000007 | 13F-HR | 2026-09-30 | 2026Q3 | 207 | 206 | 203 | 0 | 4 | 0 | — |
| 0002115370-26-000010 | 13F-HR | 2026-09-30 | 2026Q3 | 530 | 530 | 530 | 0 | 0 | 0 | — |
| 0002164859-26-000002 | 13F-HR | 2024-12-31 | 2024Q4 | 38 | 38 | 38 | 0 | 0 | 0 | — |
| 0002164859-26-000003 | 13F-HR | 2025-03-31 | 2025Q1 | 35 | 35 | 35 | 0 | 0 | 0 | — |
| 0002164859-26-000004 | 13F-HR | 2025-06-30 | 2025Q2 | 38 | 38 | 38 | 0 | 0 | 0 | — |
| 0002164859-26-000005 | 13F-HR | 2025-09-30 | 2025Q3 | 37 | 37 | 37 | 0 | 0 | 0 | — |
| 0002164859-26-000006 | 13F-HR | 2025-12-31 | 2025Q4 | 40 | 40 | 40 | 0 | 0 | 0 | — |
| 0002164859-26-000007 | 13F-HR | 2026-03-31 | 2026Q1 | 39 | 39 | 39 | 0 | 0 | 0 | — |
| 0002164859-26-000008 | 13F-HR | 2026-06-30 | 2026Q2 | 38 | 38 | 38 | 0 | 0 | 0 | — |

## Interpretation and limits

- Official List status is an exact CUSIP-as-filed test. A CUSIP on a *D* line is treated as deleted for that report-period quarter; repeated/conflicting CUSIP lines are preserved rather than resolved by overwriting.
- The archived lists contain duplicate CUSIP lines and fixed-width/truncated labels. Issuer/title comparisons are exact-string diagnostics across candidate rows; no fuzzy matching or identifier repair is performed.
- Repeated position fingerprints are selected-field matches, not proof of duplicate holdings; no rows were deduplicated.
- Repeated quarterly snapshots from one filer on one filing date are not independent manager events. Amendments are not counted as new independent managers or trades.
- Historical F80 membership, effective-dated ticker/security mapping, survivorship-free universe coverage, returns, incremental alpha, chronological OOS, bootstrap/LOO, and holdout remain untested.
- Form 13F is a delayed quarterly holdings disclosure, not real-time order flow. No signal is eligible from this audit.

## Disposition

Continue only to effective-dated CUSIP/issuer/class mapping and historical-universe coverage. Manually adjudicate all deleted/absent/status-conflict CUSIPs and check-digit mismatches before any holdings-change feature. Do not calculate manager flow or promote a signal until identity, amendment state, report-quarter Official List eligibility, and conservative availability clocks all pass.

No paid data; spend USD 0. No production or strategy change. F80 is a benchmark only, not a constraint.

## Reproduction

~~~bash
python -m unittest -v research.test_phase757_sec13f_infotable_availability_coverage
python -m research.phase757_sec13f_infotable_availability_coverage --output-dir research
~~~
