# Phase 710B — full cross-filer SEC 13F reportability and N-PORT NSIN census

**Date:** 2026-11-29  
**Status:** bounded live census pending  
**Parent:** PR #280, Phases 707–710  
**Scope:** public SEC data-quality and reportability audit only

## Why Phase 710B exists

The first Phase 710 pilot correctly extracted the 2026 Q1/Q2 mismatch cohort, but its report-period list coverage was incomplete. The 2026 June–August 13F archive contains late-filed amendments for several older report quarters. The first pass found 22 non-option-like mismatch rows outside Q1/Q2. Seven additional rows belong to 2025Q4; the remaining 22 are from 2019Q2, 2021Q3, 2024Q4 and 2025Q3.

The SEC provides a machine-readable TXT Official List for 2025Q4, but it contains 12,282 lines. The prior generic 20,000-line guard was therefore too strict. Phase 710B uses a quarter-specific completeness guard: 10,000 lines for 2025Q4 and 20,000 for 2026Q1/Q2. The 22 mismatches from older quarters remain explicitly unresolved because those historical SEC lists are PDF-only in the current archive path; no cross-quarter substitution is allowed.

## Design

- Download the 2026 June–August Form 13F bulk archive and attribute each row using SUBMISSION.CIK.
- Include 13F-HR / 13F-HR/A positions with report periods 2025-12-31, 2026-03-31 or 2026-06-30.
- Select nine-character check-digit mismatches classified as NON_OPTION_LIKE; preserve every as-filed value.
- Match each report period to its own Official List: 2025Q4, 2026Q1 or 2026Q2. No cross-quarter fallback.
- Count and quarantine mismatch rows from other report quarters; never silently drop them or treat them as eligible.
- For Q2 only, compare exact normalized issuer names and exact ISIN[2:11] == CUSIP_as_filed against the N-PORT 2026Q3 archive (report date 2026-06-30), requiring a valid non-US ISIN check digit.
- N-PORT selection is latest NPORT-P/P-A per series with filing date no later than report date + 75 days. This is an identity screen only; dataset dissemination and first-public-availability are not certified.
- N-PORT ISSUER_TITLE is not treated as equivalent to 13F TITLEOFCLASS; no fuzzy issuer aliases, current ticker mapping, ADR substitution or class inference.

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

Pending the final bounded SEC Actions run. The artifact will include source URLs, bytes, SHA-256 hashes, report-period-specific Official List counts, filer concentration, unsupported historical-quarter diagnostics, N-PORT selection diagnostics and exact NSIN/ISIN matches.
