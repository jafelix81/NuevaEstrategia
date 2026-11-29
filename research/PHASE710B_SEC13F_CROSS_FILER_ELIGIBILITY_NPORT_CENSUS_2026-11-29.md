# Phase 710B — cross-filer SEC 13F reportability and N-PORT NSIN census

**Date:** 2026-11-29  
**Status:** LIVE VALIDATION PASSED  
**Scope:** public SEC data-quality / reportability audit only; no signal research

## Executive result

The 2026 June–August Form 13F bulk archive contains **2,700 non-option-like CUSIP check-digit mismatch rows**. We matched 2,678 rows to the correct quarter-specific SEC Official List versions (2025Q4, 2026Q1, 2026Q2). **Zero of 2,398 quarter-specific unique as-filed identifiers appeared on their matching list.** The remaining 22 rows are from older report quarters whose archived lists have not yet been parsed; they remain unresolved, not presumed eligible or ineligible.

The N-PORT cross-source screen also shows that the NSIN/ISIN pattern is **not solely a Pacer issue**: 80 exact normalized-issuer + valid non-US ISIN/NSIN keys, covering 77 distinct as-filed CUSIPs and 99 Form 13F rows, were found across 10 reporting-manager CIKs. Nine of those filers are not Pacer. All 80 keys are absent from the 2026Q2 Official List.

## 1. Correct report-period Official List coverage

| 13F report quarter | 13F mismatch rows | Unique as-filed IDs | Filers | Official List unique IDs | Listed | Not listed |
|---|---:|---:|---:|---:|---:|---:|
| 2025Q4 | 7 | 6 | 2 | 12,282 | 0 | 6 |
| 2026Q1 | 898 | 898 | 5 | 22,659 | 0 | 898 |
| 2026Q2 | 1,773 | 1,494 | 162 | 23,277 | 0 | 1,494 |
| **Covered total** | **2,678** | **2,398 quarter-specific IDs** | **164** | — | **0** | **2,398** |

The 22 additional mismatch rows are outside the supported text-list quarters: 2019Q2 (13), 2021Q3 (1), 2024Q4 (2), and 2025Q3 (6). They are explicitly counted and quarantined from the eligibility decision pending parsing of the corresponding archived SEC PDF lists. No list from another quarter is substituted.

Other source controls: 3,830,274 INFOTABLE rows processed; 1,838 Pacer rows (68.07% of the 2,700 mismatch rows); 26,190 option-marked mismatches excluded; 193 unclassified 9X mismatches excluded. The supported report-quarter cohort contains 2,607 issuer/class/filer clusters.

## 2. Cross-filer N-PORT ISIN/NSIN identity screen

N-PORT snapshot: report date 2026-06-30; conservative selection cutoff 2026-09-13; latest NPORT-P/P-A by series with filing date no later than report date + 75 days.

| N-PORT selection / scan | Count |
|---|---:|
| Candidate submissions | 7,059 |
| Selected accessions / series | 6,553 |
| Selected NPORT-P | 6,541 |
| Selected NPORT-P/A | 12 |
| Submissions without series ID | 492 |
| Selected holdings rows scanned | 2,068,236 |
| Target-issuer equity/long holdings retained | 112,367 |
| Identifier rows examined for target issuers | 176,478 |
| Exact issuer + valid non-US ISIN/NSIN matches | 13,661 |
| Unique issuer/NSIN keys matched | **80** |
| Distinct as-filed CUSIPs | **77** |
| Form 13F rows / clusters represented | **99 / 99** |
| Reporting-manager CIKs represented | **10** |

The 80 matched keys cover 10 CIKs: 0001616667 (Pacer), 0001034549, 0000315297, 0001317583, 0002056690, 0001013538, 0001133742, 0001640951, 0002131047 and 0000040729. Nine are non-Pacer filers. Pacer appears in 56 keys (40 Pacer-only and 16 shared); 24 keys are non-Pacer-only. Nineteen keys are reported by two filers; the other 61 by one filer.

Non-US ISIN country prefixes among the 80 matches: GB 52, IE 13, JE 4, CH 3, NL 2, AU 2, IM 1, JP 1, LR 1, LU 1.

All 80 matched keys are absent from the 2026Q2 Official List. Exact issuer-name normalization and exact ISIN[2:11] == as-filed CUSIP were required. No fuzzy aliases, class equivalence, ADR substitution, CUSIP repair or ticker mapping was applied.

## 3. Interpretation and limits

- This is a cross-filer **data-quality and Section 13(f) reportability** finding, not evidence of informed trading or predictive institutional behavior.
- The Official List test is performed on the value as filed and the matching report quarter. Absence is a quarantine gate for these 13F features; it is not an automatic correction.
- N-PORT provides an independent source-family identity clue, but the 2026Q3 archive is a retrospective identity screen. Its dissemination and first-public-availability are not certified; it must not be backdated to any 13F filing date.
- N-PORT ISSUER_TITLE is not equivalent to 13F TITLEOFCLASS. The join establishes issuer-name + NSIN agreement, not security-class equivalence.
- 22 older-quarter mismatch rows remain unresolved. The broader Pacer residual of 970 identifiers / 974 issuer-class clusters / 1,724 rows remains unresolved and is not assumed to share the NSIN explanation.
- No historical F80 membership, ex-ante availability clock, return test, incremental-alpha test, OOS, bootstrap/LOO or holdout test was performed.

## 4. Reproducibility

- Live workflow: [Run 46259670408](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46259670408)
- Artifact: [15309671737](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46259670408/artifacts/15309671737)
- Artifact ZIP SHA-256: 55ce5de56692c1e17c18aa5d76324fcbba90946f81d07e9b256f63352f05c121
- summary.json SHA-256: 6c4069fb600ff681750083cd80d76ab6bb5cd7955ae8dd5bc953fad65fdd2f8f

Source archives and hashes:

| Source | Bytes | SHA-256 |
|---|---:|---|
| SEC 13F 01 Jun–31 Aug 2026 | 100,719,015 | 4db97d5652e262de51617971104e06313211de4d092e6bcb5d7bf34ee7efe054 |
| SEC N-PORT 2026Q3 | 462,371,568 | 2f5ee059234d2e28f16d0451d9fcb405aab3dad5d92cded74c8ea9ffc4b66c38 |
| SEC Official List 2025Q4 | 994,842 | 6a70489393bc1d1977d00fabedb58550e904fe9c0a4a98cf35361920b91847c9 |
| SEC Official List 2026Q1 | 1,995,921 | 8c6b35079ccadbadda946d59523aadc697e5e8dc64b60ae1aae3c4c3047455fb |
| SEC Official List 2026Q2 | 2,051,973 | 42e524a7d6901bdba97d517441452453b3630466f614a6fe9d9b282b200e0849 |

The first Phase 710 pilot exposed the 2025Q4 list's 12,282-line size and the overly strict 20,000-line guard. Phase 710B corrected the guard by quarter (10,000 for 2025Q4; 20,000 for 2026Q1/Q2), added the older-quarter residual accounting, and completed the live scan. The initial failed attempt did not alter any source data or strategy.

Offline regression: **9/9 passed**. Existing Phase 707/708, Phase 709, Phase 460 and Phase 461 PR regressions also passed.

## 5. Disposition / next phase

Quarantine all 2,398 covered as-filed identifiers from Section 13(f) signal features unless an independently supported, report-period-specific identity resolution is completed. Keep the 22 older-quarter rows unresolved. Next: parse the four historical SEC Official List PDFs for 2019Q2, 2021Q3, 2024Q4 and 2025Q3; resolve manager legal names for the 10 CIKs; then adjudicate the 970 remaining Pacer identifiers and build an effective-dated security master before any historical F80 join.

No production changes, no data purchase, data spend USD 0. No signal promoted and no alpha demonstrated. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.
