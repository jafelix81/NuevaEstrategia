# Smart Money Research State Addendum — 2026-11-29 (Phase 710B)

## Phase 710B — cross-filer 13F Official List and N-PORT ISIN/NSIN census

- Processed 3,830,274 rows from the SEC 2026 June–August Form 13F bulk archive. Found 2,700 non-option-like check-digit mismatch rows.
- Matched 2,678 rows to the correct report-quarter SEC Official Lists: 2025Q4 (7 rows / 6 IDs), 2026Q1 (898 / 898), 2026Q2 (1,773 / 1,494). Zero of 2,398 quarter-specific unique as-filed identifiers were listed.
- 22 mismatch rows remain unresolved in older quarters: 2019Q2 (13), 2021Q3 (1), 2024Q4 (2), 2025Q3 (6). Their archived PDF Official Lists have not yet been parsed; they are not treated as eligible or ineligible.
- Pacer accounts for 1,838 of the 2,700 mismatch rows (68.07%). The supported-quarter cohort covers 164 filer CIKs. The wider Pacer residual remains 970 identifiers / 974 clusters / 1,724 rows.
- Cross-source N-PORT 2026Q3 (report date 2026-06-30; filing-date cutoff 2026-09-13) found 80 exact normalized-issuer + valid non-US ISIN/NSIN keys, 77 distinct as-filed CUSIPs and 99 13F rows across 10 filers. Nine filers are non-Pacer. Pacer appears in 56 keys (40 Pacer-only, 16 shared); 24 keys are non-Pacer-only. All 80 are absent from the Q2 Official List.
- Country prefixes: GB 52, IE 13, JE 4, CH 3, NL 2, AU 2, IM 1, JP 1, LR 1, LU 1.
- N-PORT selection: 6,553 accessions/series (6,541 NPORT-P, 12 NPORT-P/A), 492 submissions without series ID; 2,068,236 selected holdings scanned, 112,367 target-issuer equity/long holdings, 176,478 identifier rows and 13,661 exact issuer/NSIN matches.
- This establishes a cross-filer source-quality/reportability pattern, not smart-money predictive behavior. N-PORT snapshot availability is not PIT-certified and cannot be backdated. No class equivalence, CUSIP repair, ADR substitution, fuzzy mapping or ticker mapping.
- Live run 46259670408 passed; artifact 15309671737 (ZIP SHA-256 55ce5de56692c1e17c18aa5d76324fcbba90946f81d07e9b256f63352f05c121); summary JSON SHA-256 6c4069fb600ff681750083cd80d76ab6bb5cd7955ae8dd5bc953fad65fdd2f8f. Offline Phase 710B tests 9/9; Phase 707/708, 709, 460 and 461 PR regressions passed.
- Phase 710's first pilot used only Q1/Q2 lists. Phase 710B added 2025Q4 and a quarter-specific completeness guard after discovering that the official 2025Q4 TXT list has 12,282 lines; it also made the 22 older-quarter mismatches explicit. The failed over-strict guard attempt is retained in Actions history, not as a source-data or strategy change.

Next: parse the official SEC PDF lists for the four older quarters, resolve legal names for the 10 matched filer CIKs, adjudicate the remaining 970 Pacer identifiers, then build effective-dated security identity and historical F80 membership. No signal, return/OOS, bootstrap/LOO or holdout test. Data spend USD 0. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.
