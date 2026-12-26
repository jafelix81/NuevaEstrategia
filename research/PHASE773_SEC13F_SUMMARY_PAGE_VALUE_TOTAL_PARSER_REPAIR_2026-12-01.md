# Phase 773 — SEC 13F Summary Page value-total parser repair

Date: 2026-12-01  
Status: parser/test patch committed to the existing Phase 765 draft branch; bounded live rerun required.

## Finding

The Phase 765 cover parser searched for `tableEntryTotal` and `tableValueTotal` beneath `coverPage`. In the SEC 13F XML document structure these totals are children of the separate `summaryPage` element. The two Phase 772 primary-cover reconciliations independently confirmed the actual values for NewEdge ($10,835,279,141) and Kilter ($288,288,757), while the Phase 765 ledger incorrectly left the cover total missing.

## Repair

- Parse `summaryPage` separately from `coverPage`; do not infer or scrape totals from the wrong subtree.
- Preserve raw entry/value total text alongside parsed integer fields.
- Add filing-ledger fields for Summary Page presence, raw/parsed cover totals, table-value sum, and the existing diagnostic comparison.
- Distinguish missing cover totals, non-integer cover totals, missing/non-integer table values, exact 1x matches, diagnostic 1,000x / 0.001x ratios, and no exact match.
- Keep all unit checks diagnostic. Do not rescale raw values or infer units from magnitudes.
- Do not change amendment links, Official List membership, row eligibility, point-in-time clocks, raw holdings, or production.

## Regression coverage

The updated fixture uses the SEC structure with sibling `coverPage` and `summaryPage` elements. Tests assert raw and parsed entry/value totals, reject totals placed only under `coverPage`, and distinguish missing, malformed, exact-match and non-match cases.

## Required live gate

The existing Phase 765 workflow is configured with `[run-sec-live]` in PR #332. Its normal PR run will re-fetch the frozen 61-filing cohort, persist the revised JSON/CSV/report, and expose per-filing Summary Page diagnostics. Expected structural counts remain 61 filings and 84,292 as-filed rows; any changed amendment, Official List, row, or clock count is an unexpected regression. No new source, paid vendor, or manual capture is authorized.

## Interpretation limits

A cover/table value match validates arithmetic consistency under the declared raw fields; it does not independently certify economic exposure, valuation timestamp, reportability beyond the existing Official List screen, public availability, or predictive information. Signal eligibility remains zero and no price/return/alpha/OOS test is performed.
