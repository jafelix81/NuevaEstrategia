# Phase 712 — SEC 13F Official List membership as of filing date

**Date:** 2026-11-29  
**Status:** LIVE VALIDATION PASSED  
**Scope:** SEC public-source reportability/data-quality audit; no trading-signal research

## Executive result

Phase 712 re-ran the complete 2026 June–August Form 13F bulk cohort using the **latest SEC Official List available on each filing date**, rather than selecting a list solely from the quarter-end report period.

Across **3,830,274 INFOTABLE rows**, the scan found **2,700 non-option-like CUSIP check-digit-mismatch rows**. All 2,700 as-filed identifiers were absent from the Official List version selected by filing date:

- 895 rows used the 2026Q1 list (filing dates 2026-06-01 through 2026-06-30, with June 30 conservatively assigned to Q1 because the list's intraday publication order is not established by date-only bulk data).
- 1,805 rows used the 2026Q2 list (filing dates 2026-07-01 through 2026-08-31).
- Listed as filed: **0 / 2,700**.
- Not listed as filed: **2,700 / 2,700**.

This confirms the prior report-quarter result for the 2,678 rows that had a corresponding 2025Q4/2026Q1/2026Q2 list comparison, and resolves the 22 older-report-quarter rows under the list available when their 2026 amendments were filed.

## 1. Why the time basis matters

SEC Rule 13f-1(c) allows a manager to rely on the **most recent Official List published by the Commission** when determining Section 13(f) securities. SEC's Form 13F FAQ says securities not on the Official List should not be reported. Therefore, a late amendment should not be adjudicated solely against the list edition associated with its historical report period.

Phase 711's comparison of 22 old-report-quarter rows against their historical quarter lists was a useful descriptive check, but not the controlling as-of-filing-date test for amendments submitted in 2026. Phase 712 corrects that temporal basis.

Official list dates:
- 2026Q1 list: current as of 2026-03-31; conservatively used for filings from 2026-04-01 through 2026-06-30.
- 2026Q2 list: current as of 2026-06-30; conservatively used from 2026-07-01 onward.

The June 30 boundary is deliberately conservative: the PDF records an intraday run time, while the bulk SUBMISSION dataset provides a filing date rather than a complete acceptance/publication ordering for every row. The new list is therefore not applied to June 30 filings.

## 2. Actual-data coverage

| Metric | Result |
|---|---:|
| INFOTABLE rows scanned | 3,830,274 |
| Non-option-like check-digit mismatch rows | 2,700 |
| Rows with a filing-date-matched Official List | 2,700 |
| Listed as filed | **0** |
| Not listed as filed | **2,700** |
| Unique as-filed CUSIPs across cohort | 1,588 |
| Accession/security clusters | 2,652 |
| Accessions with target rows | 179 |
| Distinct filer CIKs | 167 |
| Explicit-option / unclassified-9X mismatch rows excluded | 26,383 |

### By list available on filing date

| Official List | Rows | Unique as-filed CUSIPs | Listed | Not listed |
|---|---:|---:|---:|---:|
| 2026Q1 | 895 | 895 | 0 | 895 |
| 2026Q2 | 1,805 | 1,510 | 0 | 1,805 |
| **Total** | **2,700** | **1,588 overall** | **0** | **2,700** |

The unique-CUSIP counts by list version are not additive because some identifiers recur across the two filing-date cohorts.

### Older report periods resolved by current filing-date list

The 22 rows previously examined in Phase 711 are all included in the 2,700-row Phase 712 cohort:

| Historical report period | Rows | Filing-date list | Listed as filed |
|---|---:|---|---:|
| 2019Q2 | 13 | 2026Q2 | 0 |
| 2021Q3 | 1 | 2026Q2 | 0 |
| 2024Q4 | 2 | 2026Q1 | 0 |
| 2025Q3 | 6 | 2026Q2 | 0 |
| **Total** | **22** | — | **0** |

Thus, the older-quarter finding survives the correct filing-date test; the basis is now legally and temporally aligned with the latest list available for the 2026 filings.

## 3. Comparison with the prior report-quarter screen

For the 2,678 rows whose report periods mapped to the 2025Q4, 2026Q1 or 2026Q2 lists:

- Report-period list: 0 listed / 2,678 not listed.
- Filing-date list: 0 listed / 2,678 not listed.
- 12 rows used a different list version when selected by filing date:
  - 7 transitioned from 2025Q4 to 2026Q2.
  - 5 transitioned from 2026Q1 to 2026Q2.
- Rows reclassified to listed: **0**.
- Rows reclassified to not listed: **0**.

The 22 older-report-period rows had no supported text-list comparison in Phase 710B; Phase 711's historical-PDF check and Phase 712's filing-date check both show all 22 absent.

## 4. Interpretation and limitations

- This is a **reportability/data-quality quarantine**, not evidence of informed trading, intent, fraud, or predictive institutional behavior.
- The membership test is exact on the as-filed nine-character identifier. No check-digit repair, fuzzy issuer matching, ADR substitution, or security-class equivalence was applied.
- Absence of the as-filed identifier does not prove the intended underlying security identity. A malformed CUSIP, non-13(f) instrument, foreign ordinary share, bond, deposit/money-market item, or other source-label issue may explain individual rows.
- The cohort is selected on a CUSIP check-digit-mismatch hypothesis; it is not a census of all 13F reporting errors.
- The filing-date list selection is day-level. June 30 uses the prior Q1 list conservatively because same-day ordering is not established by the available bulk timestamp.
- The audit does not establish first public availability for every accession, historical F80 membership, or a point-in-time security master.
- No trading signal, return test, incremental-alpha test, OOS, bootstrap/LOO, or holdout test was performed.

## 5. Integration and reproducibility

- PR [#281](https://github.com/jafelix81/NuevaEstrategia/pull/281) was squash-merged into main; merge commit `dee9696c84b448ecd39b7199173e360b78b61340`.
- Workflow: [Run 46261206699](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46261206699)
- Artifact: [15310491018](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46261206699/artifacts/15310491018)
- Artifact ZIP SHA-256: `a3170edb43e73ad6407856f36d1280554f9b023999c0030416dabc19d976afb8`
- Artifact `summary.json` SHA-256: `5fb890f5ab66da0a83f9ccf9b3f5b3703000306d1384d2483ca4efbd469a2e80`
- Offline tests: **8/8 passed**.
- Source archive SHA-256: `4db97d5652e262de51617971104e06313211de4d092e6bcb5d7bf34ee7efe054`.
- Official List 2025Q4 SHA-256: `6a70489393bc1d1977d00fabedb58550e904fe9c0a4a98cf35361920b91847c9`.
- Official List 2026Q1 SHA-256: `8c6b35079ccadbadda946d59523aadc697e5e8dc64b60ae1aae3c4c3047555fb`.
- Official List 2026Q2 SHA-256: `42e524a7d6901bdba97d517441452453b3630466f614a6fe9d9b282b200e0849`.

## 6. Disposition

Quarantine all 2,700 as-filed identifiers from Section 13(f) signal features unless a separate, independently supported, report-date- and filing-date-aware identity adjudication establishes the intended reportable security. Preserve source values and filing clocks. Do not repair identifiers or substitute ADRs.

Next: apply this filing-date list selection rule to other historical 13F cohorts; then build an effective-dated CUSIP/issuer/class security master and first-public-availability ledger before any historical F80 join.

No production changes, no data purchase, data spend USD 0. No signal promoted and no alpha demonstrated. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.
