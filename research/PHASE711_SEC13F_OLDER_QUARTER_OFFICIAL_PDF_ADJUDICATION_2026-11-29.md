# Phase 711 — older-quarter SEC Official List PDF adjudication

**Date:** 2026-11-29  
**Status:** bounded live adjudication pending  
**Parent:** PR #280, Phases 707–710B  
**Scope:** reportability / source-quality audit only

## Question

Phase 710B left 22 non-option-like 13F check-digit mismatch rows unresolved because their report quarters precede the 2025Q4 TXT-list rollout. This phase re-extracts those rows from the 2026 June–August 13F bulk archive and compares each as-filed CUSIP against its own historical SEC Official List PDF: 2019Q2, 2021Q3, 2024Q4 and 2025Q3.

## Method

- Rebuild the 22-row older-quarter cohort from the SEC 13F bulk archive using SUBMISSION.CIK and the same check-digit / non-option filters as Phase 710B.
- Download the four primary SEC Official List PDFs and record byte size and SHA-256.
- Extract selectable PDF text with pypdf, reconstruct CUSIP segments printed as 6+2+1, and validate page count, extracted text length and unique CUSIP count before using a list.
- Match only the list corresponding to the report period. Preserve as-filed values and classify LISTED_AS_FILED or NOT_LISTED_AS_FILED; no corrections or substitutions.
- Fail closed if PDF text extraction is incomplete.

## Primary sources

- SEC Official List archive: https://www.sec.gov/rules-regulations/staff-guidance/official-list-section-13f-securities
- 2019Q2 PDF: https://www.sec.gov/divisions/investment/13f/13flist2019q2.pdf
- 2021Q3 PDF: https://www.sec.gov/files/investment/13flist2021q3.pdf
- 2024Q4 PDF: https://www.sec.gov/files/investment/13flist2024q4.pdf
- 2025Q3 PDF: https://www.sec.gov/files/investment/13flist2025q3.pdf

## Controls

No source identifier changes, CUSIP repair, ADR substitution, fuzzy matching, historical F80 membership, PIT availability certification, signal, return/alpha test, OOS, bootstrap/LOO, holdout use, production change or paid data. Data spend USD 0. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.

## Live result

Pending bounded SEC Actions run. The final JSON artifact will preserve all 22 source rows, per-quarter PDF metadata, PDF hashes, extracted CUSIP counts and exact membership results.
