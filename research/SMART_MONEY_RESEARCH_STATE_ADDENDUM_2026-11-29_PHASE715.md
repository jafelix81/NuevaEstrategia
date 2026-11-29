# Smart Money Research state addendum — Phase 715 (2026-11-29)

## Result
Original EDGAR acceptance timestamps were recovered and cross-checked in **60/60** deterministic Form 4 P/A accessions from six stratified quarters (2006Q1, 2012Q1, 2023Q1, 2023Q2, 2025Q3, 2026Q3), covering 47 unique symbols and 646 candidate accessions in the static 335-symbol snapshot.

- 60/60 HTTP 200; 0 network errors; 0 missing/invalid acceptance times; 0 accession/form/filed-date/acceptance-date mismatches.
- Acceptance clock: 40 after 16:00 ET, 18 from 09:30–16:00, 2 before 09:30.
- Latest-transaction-date to filing-date lag: median 1 calendar day, p90 4, max 188 days (one older CAT accession; quarantined for interpretation).
- The acceptance timestamp was parsed from the SGML `<ACCEPTANCE-DATETIME>` tag, converted from America/New_York to UTC.
- 21/21 offline tests passed, including Phase 713 regression.

The first attempt missed all timestamps because the parser expected a colon-delimited field. The SEC text uses an SGML tag; parser and regression tests were corrected, then the live sample passed 60/60. This was a parser-format false negative, not missing source coverage.

## PIT interpretation
The acceptance timestamp is not claimed to be the exact first public web receipt. SEC's PDS specification says accepted public submissions are immediately disseminated to subscribers and acceptance/dissemination usually takes no longer than two minutes; Regulation S-T specifies Eastern Standard/Daylight time as applicable and special same-day filing treatment for Forms 3/4/5 through 10 p.m. Eastern. Conservative backtests should use the next XNYS session open after acceptance, not same-day close or date-only FILING_DATE. That session calendar has not yet been computed.

## Evidence
- Corrected live run [46268227076](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46268227076).
- Artifact [15312882281](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46268227076/artifacts/15312882281), ZIP SHA-256 `98263c01e3de93700f6a87dbe49dba4e3e4e5643d95c114ccd7edab7f20f84db`.
- Artifact JSON SHA-256 `4157bbb5028a1c18611953166e316c90b2de964109b7d236aa9ddd84ad502ae2`.

## Guardrails
P includes open-market or private purchases; no trade venue or discretion inferred. Static ticker overlap is not historical F80 membership. Multi-owner attribution, footnote classification and effective-dated security identity remain unresolved. No returns, alpha, OOS, bootstrap/LOO or holdout test. No signal promoted; production unchanged; data spend USD 0. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.
