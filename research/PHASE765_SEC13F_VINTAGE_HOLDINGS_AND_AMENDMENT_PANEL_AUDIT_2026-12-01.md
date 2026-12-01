# Phase 765 — SEC 13F filing-vintage and amendment-chain panel audit

Status: PASS_COHORT_PARSED_WITH_PARENT_QUARANTINE

- Filings parsed: 61/61; covers passed: 61/61; Information Tables: 61/61.
- As-filed rows: 84,292; distinct CUSIPs: 8,460; Official List versions: 15.
- Summary Pages present: 61/61; cover entry totals: 61/61; cover value totals: 61/61.
- Cover value/table-sum diagnostics: {"MATCH_1X": 55, "NO_EXACT_MATCH": 6}; no unit scaling is applied.
- Amendments: 26; unique parent candidates: 5; unresolved: 21.
- Bounded panel-eligible rows: 19,660; signal-eligible rows: 0; public-availability-certified rows: 0.

## Controls

- All original and amended vintages are preserved separately; no CUSIP repair, deduplication, row deletion or amendment overwrite.
- Report-quarter Official List is applied to raw CUSIPs. 2025Q3 uses the PDF because Phase 758 found the TXT endpoint duplicated 2025Q1.
- First-seen receipt is an upper bound; the next XNYS open after it is the conservative daily-bar gate. Exact first-public time remains uncertified.
- Parent links require same CIK, report period, Form 13F file number, prior sequence and earlier filing time. Unresolved links remain quarantined.
- Raw values/shares are retained; cover-total reconciliation is diagnostic only. Parent-table comparison and corporate-action normalization remain separate gates.
- No prices, returns, alpha or OOS testing. No production change; paid data USD 0.

- SEC Official List archive: https://www.sec.gov/rules-regulations/staff-guidance/official-list-section-13f-securities
- SEC Form 13F FAQ: https://www.sec.gov/rules-regulations/staff-guidance/frequently-asked-questions-about-form-13f
- Phase 763 source SHA-256: 93d4b5d7428fa57ff8ccbee9d013bb06be323a35a70caf543c2311b2b7e23e9d
