# Smart Money Research — Phase 773 state addendum

Date: 2026-12-01  
Status: **offline patch passed; live SEC cohort rerun in progress**

## Source-integrity defect

Phase 772 independently reconciled the all-lines value sums for NewEdge and Kilter against their primary SEC Summary Pages ($10,835,279,141 and $288,288,757). Phase 765 nevertheless reported `MISSING_COVER_TOTAL` for the filing ledger because its parser looked for `tableEntryTotal` and `tableValueTotal` inside `coverPage`.

The SEC Form 13F specifies the Information Table Entry Total and Value Total on the separate Summary Page. The parser therefore read the wrong XML subtree.

## Patch committed to existing PR #332

Commit: `a50d6c56e809352a8d171744b326d2c5ec2fa659`  
Branch: `phase765-sec13f-vintage-holdings-amendment-panel`

Changes:
- Parse `summaryPage` separately from `coverPage`.
- Preserve raw Summary Page entry/value text and parsed integer fields.
- Add filing-ledger fields for Summary Page presence, entry total, value total, table-value sum and diagnostic status.
- Distinguish missing/non-integer cover totals and missing/non-integer table values from exact matches, 1,000x / 0.001x ratios and non-matches.
- Keep all raw holdings values unchanged; no scaling or inferred unit correction.
- No changes to amendment lineage, Official List membership, CUSIPs, point-in-time clocks, panel gates or production.

## Validation

- Offline regression: **7/7 passed**.
- Live cohort rerun: [GitHub Actions run 46677719727](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46677719727), currently in progress at the time of this addendum.
- Expected baseline: 61 filings and 84,292 as-filed rows. The live output must be compared for any changes in row counts, parent resolution, Official List statuses, clocks or panel eligibility before the parser repair is accepted as complete.

## Research disposition

This is a source-integrity correction, not an investment finding. Cover/table value reconciliation is diagnostic; no raw value is rescaled. Public availability certified = 0, signal eligible = 0, no prices/returns/alpha/OOS/bootstrap/LOO, no production change, paid data spend USD 0. Global progress remains pending re-baseline.

Sources:
- [SEC Form 13F](https://www.sec.gov/about/forms/form13f.pdf) — Summary Page includes the Information Table Entry Total and Value Total.
- [SEC Form 13F technical specifications](https://www.sec.gov/submit-filings/technical-specifications).
- [PR #332](https://github.com/jafelix81/NuevaEstrategia/pull/332).
- [Phase 773 report and patch](https://github.com/jafelix81/NuevaEstrategia/blob/phase765-sec13f-vintage-holdings-amendment-panel/research/PHASE773_SEC13F_SUMMARY_PAGE_VALUE_TOTAL_PARSER_REPAIR_2026-12-01.md).
