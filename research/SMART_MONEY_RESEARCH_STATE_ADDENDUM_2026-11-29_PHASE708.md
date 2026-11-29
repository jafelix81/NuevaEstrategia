# Smart Money Research State Addendum — 2026-11-29 (Phase 708)

## Phase 708 — Pacer 13F non-US ISIN/NSIN cross-source candidates

- Offline re-analysis of Phase 707 artifact '15305791684' (summary.json SHA-256 '1854cab97a9864a856e768149af05584450575f2b4161870b859d5b4028c31ca') found 62 unique Pacer as-filed 13F column-3 values that exactly equal ISIN[2:11] for valid non-US ISINs in N-PORT rows with exact normalized issuer-name agreement.
- Those 62 identifiers cover 64 issuer/class clusters and 114 Pacer 13F rows in the N-PORT 2026Q3 archive (report date 2026-06-30). Country prefixes: GB 56, IE 3, JE 2, IM 1. Persistence: 51 identifiers across all three snapshots, 5 across two, 6 in one.
- The 2019Q4 / 2023Q4 / 2026Q3 N-PORT archives correspond to report dates 2019-09-30 / 2023-09-30 / 2026-06-30. The 2026Q3 snapshot must not be backdated to earlier Pacer filing dates.
- This is a different explanation from a bad CUSIP check digit: for these cases the filed nine-character value matches the NSIN component of a valid non-US ISIN. SEC Form 13F instructions still specify a nine-digit CUSIP; therefore retain the as-filed value and classify it as NON_US_ISIN_NSIN_CANDIDATE, not as a valid CUSIP or an automatic correction.
- Form N-PORT asks for CUSIP if any and at least one of ISIN/ticker/other. N-PORT ISSUER_TITLE is an issue title/description and is not text-equivalent to Form 13F TITLEOFCLASS; Phase 707's zero exact-title count is not a failed identity test.
- Two CUSIPs have two 13F title variants with the same ISIN (Compass Group and InterContinental Hotels Group); all variants remain separate, with no deduplication.
- Remaining cohort: 970 unique identifiers, 974 issuer/class clusters and 1,724 Pacer rows are not explained by the NSIN screen.
- Phase 708 script and 17 offline tests added. Derived CSV SHA-256: '7987ca18f93763d8bbd8c03ccc3dc8b56b3e745ae4b8193bf7cbeb54682185ab'.
- This does not reopen the killed N-PORT share-balance-growth or amendment-delta hypotheses. No CUSIP changes, security master, ticker mapping, historical F80 membership, PIT certification, signal, alpha, return/OOS, bootstrap/LOO or holdout test. Data spend USD 0. 'F80_TOP20_PARTIAL50_BASELINE_C20' remains frozen.

Next: validate the 62 candidate crosswalks against independent issuer/security-class evidence, extend the NSIN screen to other filers, and resolve the remaining cohort before any historical F80 join.


## Superseding Phase 709 eligibility gate

All 62 Phase 708 NSIN/ISIN candidates were absent from the SEC 2026Q1, 2026Q2 and 2026Q3 Official Lists. Under the SEC FAQ, do not treat them as reportable Section 13(f) securities; quarantine them from 13F signal features. The crosswalk is an identity/data-quality clue only. See Phase 709 report and manifest.
