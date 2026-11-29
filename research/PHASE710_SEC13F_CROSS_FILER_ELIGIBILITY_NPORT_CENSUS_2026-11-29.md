# Phase 710 — cross-filer SEC 13F reportability and N-PORT NSIN census

**Date:** 2026-11-29  
**Status:** implementation added; bounded live census pending  
**Parent:** PR #280, Phases 707–709  
**Scope:** public SEC data-quality and reportability audit only

## Research question

Are the 62 Pacer NSIN/ISIN candidates a Pacer-specific anomaly, or do other filers' non-option-like 13F check-digit mismatches also contain foreign NSIN identifiers? At the same time, how many of the full 2026 Q1/Q2 non-option-like mismatch cohort are present in the correct report-period SEC Official List?

## Design

- Download the 2026 June–August Form 13F bulk archive and attribute each row using SUBMISSION.CIK.
- Include only 13F-HR / 13F-HR/A positions with report periods 2026-03-31 or 2026-06-30.
- Select only nine-character check-digit mismatches classified as NON_OPTION_LIKE; preserve every as-filed value.
- Match each report period to its own Official List (2026Q1 for March 31, 2026; 2026Q2 for June 30, 2026). No cross-quarter fallback.
- For Q2 only, compare exact normalized issuer names and exact ISIN[2:11] == CUSIP_as_filed against the N-PORT 2026Q3 archive (report date 2026-06-30), requiring a valid non-US ISIN check digit.
- N-PORT selection is latest NPORT-P/P-A per series with filing date no later than report date + 75 days. This is an identity screen only; N-PORT dataset dissemination and first-public-availability are not certified.
- N-PORT ISSUER_TITLE is not treated as equivalent to 13F TITLEOFCLASS; no fuzzy issuer aliases, current ticker mapping, ADR substitution or class inference.

## Controls

No source identifier changes, CUSIP repair, ADR substitution, fuzzy matching, historical F80 membership, PIT availability certification, signal, return/alpha test, OOS, bootstrap/LOO, holdout use, production change or paid data. Data spend USD 0. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.

## Live result

Pending the bounded SEC Actions run. The final JSON artifact will contain source URLs, bytes, SHA-256 hashes, report-period-specific Official List counts, filer concentration, N-PORT selection diagnostics and exact NSIN/ISIN matches.
