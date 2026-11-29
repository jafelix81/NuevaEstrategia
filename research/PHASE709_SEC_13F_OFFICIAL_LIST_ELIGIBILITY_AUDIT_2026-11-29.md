# Phase 709 — SEC Official List eligibility audit for Pacer non-US ISIN/NSIN candidates

**Date:** 2026-11-29  
**Status:** PASS — all 62 unique as-filed identifiers are absent from the 2026Q1, 2026Q2 and 2026Q3 Official Lists  
**GitHub Actions:** [Run 46253189067](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46253189067)  
**Artifact:** [15305869846](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46253189067/artifacts/15305869846)  
**Artifact ZIP SHA-256:** `e69098cedca4ffdad0c2dd7f9fe1689bbc3b785e754abecfc012be1e657b96cc`

## Executive result

The 62 unique Pacer 13F column-3 values identified in Phase 708 as exact NSIN components of valid non-US ISINs were screened against the SEC's quarterly Official Lists of Section 13(f) Securities for 2026Q1, 2026Q2 and 2026Q3.

**Result: 0 of 62 appear in any of the three lists; 62 of 62 are absent in each list.**

This materially changes the Phase 708 disposition. The ISIN/NSIN match is useful for identifying the likely foreign security represented by the raw value, but it does **not** make the value a reportable Section 13(f) security. These rows should be quarantined from 13F institutional-position features unless separate, documented evidence establishes eligibility of the exact instrument.

## 1. Official List membership

| SEC list version | Lines | Unique CUSIPs parsed | Phase 708 IDs tested | Present | Absent |
|---|---:|---:|---:|---:|---:|
| 2026Q1 | 24,641 | 22,659 | 62 | **0** | **62** |
| 2026Q2 | 25,333 | 23,277 | 62 | **0** | **62** |
| 2026Q3 | 25,789 | 23,719 | 62 | **0** | **62** |

All three downloaded files were HTTP 200, passed the 20,000-line completeness guard, and were hashed before parsing.

| List | SHA-256 |
|---|---|
| 2026Q1 | `8c6b35079ccadbadda946d59523aadc697e5e8dc64b60ae1aae3c4c3047455fb` |
| 2026Q2 | `42e524a7d6901bdba97d517441452453b3630466f614a6fe9d9b282b200e0849` |
| 2026Q3 | `bf6d2cd21d238ba21ebef7a18824e71f40b269fa5961767dc0721513de213179` |

Official source files:
- [2026Q1 Official List](https://www.sec.gov/files/investment/13flist2026q1.txt)
- [2026Q2 Official List](https://www.sec.gov/files/investment/13flist2026q2-txt.txt)
- [2026Q3 Official List](https://www.sec.gov/files/investment/13flist2026q3.txt)
- [SEC Official List landing page](https://www.sec.gov/divisions/investment/13f/13flists.htm)

## 2. Regulatory interpretation and quarantine

The SEC Form 13F FAQ states that securities not on the Official List should not be reported on Form 13F. The FAQ also explains that foreign issuer shares traded on foreign exchanges are not reportable; foreign issuer securities traded on U.S. exchanges or quoted on Nasdaq may be reportable if they meet the Section 13(f) requirements and appear on the list.

The SEC further notes that acceptance of an electronic filing does not mean the filing's contents have been verified as correct. Therefore, the fact that Pacer's filing was accepted does not override the Official List eligibility screen.

- [SEC Form 13F FAQ — Official List and foreign securities](https://www.sec.gov/divisions/investment/13ffaq.htm)
- [SEC Form 13F](https://www.sec.gov/pdf/form13f.pdf)

The Phase 708 crosswalk found that each of these 62 nine-character values equals the NSIN component of a valid non-US ISIN and has an exact normalized issuer-name match in N-PORT. The country prefixes are GB 56, IE 3, JE 2 and IM 1. This strongly suggests that the 13F column-3 values represent foreign national identifiers/local ordinary shares rather than reportable U.S.-traded Section 13(f) securities.

Do not substitute an issuer's ADR or another U.S.-listed class for the foreign instrument. That would be a different security and could create false institutional accumulation.

## 3. Scope and residual uncertainty

| Measure | Result |
|---|---:|
| Pacer non-option-like mismatch cohort | 1,838 rows |
| Distinct as-filed identifiers | 1,032 |
| Phase 708 NSIN/ISIN matches | 62 identifiers |
| Phase 708 issuer/class clusters | 64 |
| Pacer rows represented in 2026Q3 N-PORT snapshot | 114 |
| Rows quarantined from Section 13(f) features | 114 |
| Remaining unexplained identifiers | 970 |
| Remaining issuer/class clusters | 974 |
| Remaining rows | 1,724 |

The 114 rows are approximately 6.2% of the 1,838-row mismatch cohort. This is a Pacer-specific result; do not generalize the same rate to other filers.

The 970 remaining identifiers are not adjudicated by this screen. They may include other foreign identifiers, issuer/class mismatches, filing errors, or valid CUSIPs with different anomalies. They remain unresolved.

## 4. Reproducibility

The live workflow is intentionally separate from the Phase 707 N-PORT download; it only retrieves the three small SEC Official List text files.

- [Phase 709 workflow](https://github.com/jafelix81/NuevaEstrategia/blob/phase707-nport-pacer-independent-cusip-audit/.github/workflows/phase709_sec_13f_official_list_eligibility_audit.yml)
- [Phase 709 audit script](phase709_sec_13f_official_list_eligibility_audit.py)
- [9 Phase 709 offline tests](test_phase709_sec_13f_official_list_eligibility_audit.py)
- [Phase 709 JSON manifest](phase709_sec_13f_official_list_eligibility_audit_2026-11-29.json)

Validation:
- Phase 708 + Phase 709 offline suite: **26/26 passed** in the Phase 709 run.
- Phase 707/708 offline suite: **24/24 passed**.
- Phase 707/708 PR check, Phase 709 PR check, and Phase 460/461 regressions: successful.
- The first Phase 709 live attempt failed before any SEC request because the script did not add the repository root to `sys.path`; this was corrected. The final live run downloaded all three lists and completed successfully.

## 5. Research decision

**Disposition:** `NOT_ON_2026Q1_Q2_OFFICIAL_LIST_QUARANTINE`.

- Preserve all raw 13F values and rows for audit.
- Exclude these 62 identifiers / 64 clusters / 114 rows from Section 13(f) institutional-position features.
- Do not apply CUSIP check-digit repairs.
- Do not map to current tickers or ADRs.
- Do not treat N-PORT presence as evidence of 13F reportability.
- Do not reopen the previously killed N-PORT share-balance-growth or amendment-delta hypotheses.
- Extend the Official List + NSIN screen to other filers before constructing any institutional accumulation feature.

No production changes, no source-value changes, no data purchase, no alpha/OOS test. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.
