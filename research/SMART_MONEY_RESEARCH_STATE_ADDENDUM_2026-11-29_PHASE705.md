# Smart Money Research State Addendum — 2026-11-29 (Phase 705)

## Phase 705 — Pacer primary SEC XML crosscheck

- Both Pacer primary information-table XMLs were downloaded and compared against the SEC 2026 Jun–Aug quarterly archive.
- Both raw-vs-bulk identity multisets and full-row multisets matched exactly; row counts also matched. The tested full-row fields include CUSIP, issuer, title, value, share/principal amount and type, put/call, investment discretion, other-manager and voting-authority fields.
- Q1 amendment 0000894189-26-017939: 2,354 rows; 868 non-option-like check-digit mismatches (36.87% of rows). The primary document confirms amendment number 1 / RESTATEMENT.
- Q2 original 0000894189-26-022265: 2,626 rows; 970 non-option-like check-digit mismatches (36.94% of rows). It is not an amendment.
- The raw XMLs contain the same mismatch counts as the quarterly archive. Therefore these CUSIP strings are present in Pacer's as-filed primary documents; they were not introduced by our bulk parser. Root cause and valid alternative identifiers remain unresolved.
- Across the two filing-level mismatch sets, 806 of 1,032 distinct as-filed CUSIP strings are shared (78.10% Jaccard overlap). This suggests persistence, not a confirmed economic signal.
- The Q1 filing is a RESTATEMENT and supersedes the original Q1 filing; it must replace rather than supplement that state. SEC EDGAR Filer Manual describes this distinction.
- Live run [46243222598](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46243222598) passed; four offline tests passed; artifact [15303055962](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46243222598/artifacts/15303055962).
- Next: extract the 1,032 Pacer mismatch CUSIPs and compare them against independent SEC 13F/N-PORT/13D/G evidence and a dated security master. No automatic correction or signal is authorized.

No OOS/return, bootstrap/LOO or holdout work was performed. No data spend. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.
