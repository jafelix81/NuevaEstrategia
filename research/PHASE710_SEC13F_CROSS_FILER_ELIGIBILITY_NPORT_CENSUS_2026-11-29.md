# Phase 710 — cross-filer SEC 13F reportability and N-PORT NSIN census

**Date:** 2026-11-29  
**Status:** report-period coverage expanded; bounded live census pending  
**Parent:** PR #280, Phases 707–709  
**Scope:** public SEC data-quality and reportability audit only

## Research question

Are the 62 Pacer NSIN/ISIN candidates a Pacer-specific anomaly, or do other filers' non-option-like 13F check-digit mismatches also contain foreign NSIN identifiers? How many mismatches across the full 2026 June–August bulk archive are present in the correct report-period SEC Official List?

## Coverage correction

The first Phase 710 pilot covered 2026Q1 and 2026Q2 only. It counted 2,671 non-option-like mismatch rows in those supported quarters and left 29 rows outside that quarter mapping. The SEC also publishes a machine-readable 2025Q4 Official List, so this phase now includes that quarter rather than silently omitting it. The SEC states that its Official List is updated quarterly and that securities not on the list should not be reported on Form 13F.

## Design

- Download the 2026 June–August Form 13F bulk archive and attribute each row using SUBMISSION.CIK.
- Include only 13F-HR / 13F-HR/A positions with report periods 2025-12-31, 2026-03-31 or 2026-06-30.
- Select nine-character check-digit mismatches classified as NON_OPTION_LIKE; preserve every as-filed value.
- Match each report period to its own Official List: 2025Q4, 2026Q1 or 2026Q2. No cross-quarter fallback.
- For Q2 only, compare exact normalized issuer names and exact ISIN[2:11] == CUSIP_as_filed against the N-PORT 2026Q3 archive (report date 2026-06-30), requiring a valid non-US ISIN check digit.
- N-PORT selection is latest NPORT-P/P-A per series with filing date no later than report date + 75 days. This is an identity screen only; N-PORT dataset dissemination and first-public-availability are not certified.
- N-PORT ISSUER_TITLE is not treated as equivalent to 13F TITLEOFCLASS; no fuzzy issuer aliases, current ticker mapping, ADR substitution or class inference.
- Mismatches from any other report quarter are counted separately as unsupported, never silently treated as eligible.

## Primary sources

- SEC Form 13F data sets: https://www.sec.gov/data-research/sec-markets-data/form-13f-data-sets
- SEC Official List archive: https://www.sec.gov/rules-regulations/staff-guidance/official-list-section-13f-securities
- SEC Form 13F FAQ: https://www.sec.gov/rules-regulations/staff-guidance/frequently-asked-questions-about-form-13f
- 2025Q4 text list: https://www.sec.gov/files/investment/13flist2025q4.txt
- 2026Q1 text list: https://www.sec.gov/files/investment/13flist2026q1.txt
- 2026Q2 text list: https://www.sec.gov/files/investment/13flist2026q2-txt.txt

## Controls

No source identifier changes, CUSIP repair, ADR substitution, fuzzy matching, historical F80 membership, PIT availability certification, signal, return/alpha test, OOS, bootstrap/LOO, holdout use, production change or paid data. Data spend USD 0. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.

## Live result

Pending the final bounded SEC Actions run. The JSON artifact will contain source URLs, bytes, SHA-256 hashes, report-period-specific Official List counts, filer concentration, unsupported-quarter diagnostics, N-PORT selection diagnostics and exact NSIN/ISIN matches.
