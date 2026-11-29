# Smart Money Research State Addendum — 2026-11-29 (Phase 709)

## Phase 709 — SEC Official List eligibility gate for Pacer NSIN/ISIN candidates

- Screened all 62 unique Phase 708 as-filed 13F column-3 identifiers against SEC Official Lists 2026Q1, 2026Q2 and 2026Q3.
- Result in every list: 0 present / 62 absent. List sizes: 22,659 / 23,277 / 23,719 unique CUSIPs. Line counts: 24,641 / 25,333 / 25,789.
- Source SHA-256: Q1 '8c6b35079ccadbadda946d59523aadc697e5e8dc64b60ae1aae3c4c3047455fb'; Q2 '42e524a7d6901bdba97d517441452453b3630466f614a6fe9d9b282b200e0849'; Q3 'bf6d2cd21d238ba21ebef7a18824e71f40b269fa5961767dc0721513de213179'.
- SEC Form 13F FAQ says securities not on the Official List should not be reported; foreign-exchange shares of foreign issuers are not reportable. Acceptance of a filing does not establish content correctness. The 62 Phase 708 NSIN matches are therefore identity evidence for likely foreign local shares, not eligible Section 13(f) securities.
- Quarantine 62 identifiers / 64 issuer-class clusters / 114 Pacer rows from Section 13(f) institutional-position features. Do not map to ADRs or other U.S.-listed classes; those are different instruments.
- Residual Pacer cohort remains 970 unique identifiers, 974 clusters and 1,724 rows; unresolved, not automatically non-reportable.
- Phase 709 live run 46253189067 succeeded; artifact 15305869846; ZIP SHA-256 'e69098cedca4ffdad0c2dd7f9fe1689bbc3b785e754abecfc012be1e657b96cc'.
- Phase 708 + Phase 709 offline tests 26/26; Phase 707/708 offline tests 24/24; Phase 460/461 regressions passed.
- This is a data eligibility gate, not an alpha signal. No source changes, no CUSIP repair, no ticker mapping, no F80 membership, no PIT certification, no returns/OOS, bootstrap/LOO or holdout. Data spend USD 0. 'F80_TOP20_PARTIAL50_BASELINE_C20' remains frozen.

Next: apply the same official-list membership gate and NSIN/ISIN analysis across other filers' repeated foreign-identifier anomalies; keep the remaining 970 Pacer identifiers quarantined from signal use until adjudicated.
