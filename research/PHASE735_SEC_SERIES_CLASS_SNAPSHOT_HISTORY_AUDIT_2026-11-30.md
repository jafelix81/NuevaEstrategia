# Phase 735 — SEC Investment Company Series/Class annual snapshot history audit

**Audit date:** 2026-11-30  
**Status:** COMPLETE — 17/17 annual CSV snapshots parsed; identity-only result, not historical F80 membership.

## 1. Executive result

The SEC annual Investment Company Series/Class source is technically feasible as a dated fund-class identity observation panel. All 17 listed annual CSV snapshots from 2010 through 2026 were retrieved, hashed and parsed.

- 17/17 snapshots parsed; zero unavailable years.
- 133,564,515 source bytes processed (about 133.6 MB).
- 713,470 source rows across the 17 snapshots; 713,299 rows had valid CIK/Series/Class identifiers and 171 rows were invalid and excluded from identity counts.
- No conflicting identity tuple for a Class ID within any individual snapshot.
- The 2012 file contained 285 extra repeated Class-ID rows; these did not create a conflicting identity tuple.
- Across snapshots, the number of tickers mapped to multiple Class IDs ranged from 101 to 414. A ticker alone is therefore not a safe security or class key.
- The frozen 335-symbol input was verified against Git blob SHA-1 7edbd62b4fb34a6123276e4ce45cb3c1c62479c7.
- The 28 current fund-class targets from Phases 685/686 were all present by Class ID in the 2026 snapshot. 27/28 matched the full expected CIK + Series ID + Class ID + ticker tuple. IEFA is the one persistent Series-ID discrepancy and remains quarantined.
- Seven expected Class IDs exhibited more than one observed ticker version across annual snapshots. These are dated snapshot observations, not effective-date intervals.

The result supports a fund-class identity-history research layer. It does **not** establish the historical F80 constituent universe, historical listing intervals, first-public availability, or CUSIP/ISIN continuity.

## 2. Official source and coverage

Official SEC source page: https://www.sec.gov/data-research/sec-markets-data/investment-company-series-class-information

The SEC page displayed annual CSV/XML coverage from January 2010 through June 2026 and was last updated 2026-06-01. The 17 CSV snapshots were retrieved for years 2010–2026.

The SEC page did not provide a publication date for the 2010, 2011 and 2012 CSV entries; those three dates remain unknown. The SEC page explicitly lists the 2022 CSV as Updated 6/27/22 (official page lines 62–63). The initial Phase 735 manifest omitted this page-displayed date. Phase 736 corrects the source metadata and adds regression tests; the original Phase 735 artifact remains immutable, and no source CSV was re-downloaded because the correction does not affect source bytes, row counts or hashes. The other 14 dates are retained as page-displayed snapshot update dates, not row-level effective dates.

## 3. Annual coverage summary

| Snapshot | Source rows | Valid identity rows | Invalid rows | 335 target tickers observed | 28 target Class IDs present | Exact full-tuple matches |
|---|---:|---:|---:|---:|---:|---:|
| 2010 | 39,867 | 39,821 | 46 | 15 | 16 | 15 |
| 2011 | 39,204 | 39,085 | 119 | 16 | 16 | 16 |
| 2012 | 39,634 | 39,633 | 1 | 18 | 18 | 18 |
| 2013 | 39,937 | 39,937 | 0 | 19 | 19 | 18 |
| 2014 | 40,532 | 40,528 | 4 | 19 | 23 | 18 |
| 2015 | 42,617 | 42,617 | 0 | 24 | 25 | 23 |
| 2016 | 43,344 | 43,344 | 0 | 25 | 25 | 24 |
| 2017 | 45,638 | 45,638 | 0 | 25 | 25 | 24 |
| 2018 | 45,349 | 45,349 | 0 | 25 | 25 | 24 |
| 2019 | 44,894 | 44,894 | 0 | 26 | 26 | 25 |
| 2020 | 43,194 | 43,194 | 0 | 26 | 26 | 25 |
| 2021 | 42,209 | 42,209 | 0 | 27 | 26 | 25 |
| 2022 | 41,721 | 41,721 | 0 | 26 | 27 | 25 |
| 2023 | 40,692 | 40,692 | 0 | 27 | 27 | 26 |
| 2024 | 40,694 | 40,694 | 0 | 27 | 27 | 26 |
| 2025 | 40,822 | 40,822 | 0 | 27 | 27 | 26 |
| 2026 | 43,122 | 43,121 | 1 | 28 | 28 | 27 |

The target-ticker column counts exact ticker presence in this investment-company class dataset, not membership in F80. The 307 symbols without a class row in the 2026 snapshot are simply not observed in this fund-class registry; their absence does not establish inactivity, delisting, non-membership or lack of historical eligibility.

## 4. Identity-version findings

Seven expected Class IDs had multiple observed identity versions across annual snapshots:

| Class ID | Observed versions | Interpretation limit |
|---|---|---|
| C000012084 | IGW in 2010; SOXX from 2011 onward | Same CIK/Series/Class; possible ticker change or data correction. Exact effective date unknown. |
| C000133119 | Blank ticker in 2014; ARKG from 2015 onward | Snapshot interval only. |
| C000133120 | Blank ticker in 2014; ARKQ from 2015 onward | Snapshot interval only. |
| C000133121 | Blank ticker in 2014; ARKK from 2015 onward | Snapshot interval only. |
| C000133122 | Blank ticker in 2014; ARKW from 2015 onward | Snapshot interval only. |
| C000161049 | Blank ticker in 2015; XLRE from 2016 onward | Snapshot interval only. |
| C000231184 | [NULL] ticker in 2022; BITO from 2023 onward | Snapshot interval only; the SEC page lists the 2022 snapshot update date as 2022-06-27, but this does not establish a row-level effective date. |

A separate persistent discrepancy affects IEFA: Class ID C000119715 and CIK 0001100663 appear in every snapshot from 2013 through 2026 with Series ID S000038930, while the Phase 685/686 expected identity has Series ID S000038931. The ticker and Class ID are present, but the full tuple does not match. No repair was applied.

The 2026 snapshot therefore has 28/28 expected Class IDs present, 27/28 exact full-tuple matches and one unresolved IEFA discrepancy.

## 5. Data-quality and source limitations

- SEC registrant-maintained fields are not guaranteed accurate.
- The source is not comprehensive for N-2 closed-end registrants or S-6 UITs.
- It may include classes not yet publicly selling and ceased classes not yet marked inactive.
- Class ticker is optional and can be blank.
- Many tickers map to multiple Class IDs; ticker is not a unique identity key.
- Annual snapshots show only presence in that snapshot. They do not supply row-level effective dates or exact first-public availability.
- Absence is UNKNOWN, not inactive.
- The dataset does not supply a complete historical security-class/CUSIP/ISIN continuity chain or actual historical F80 membership.

## 6. Reproducibility

- Canonical live run: https://github.com/jafelix81/NuevaEstrategia/actions/runs/46378837778
- Final PR regression run: https://github.com/jafelix81/NuevaEstrategia/actions/runs/46378847450
- Live jobs: offline-regression and live-annual-snapshot-audit both completed successfully.
- Offline regression: 23/23 tests passed.
- Aggregate-only artifact: https://github.com/jafelix81/NuevaEstrategia/actions/runs/46378837778/artifacts/15357069104
- Artifact ZIP SHA-256: 579d83c9ca85926b0118e39ce8101cf6618695e2bb5959fd6a09abf28f91355f
- Extracted manifest SHA-256: b7b015710227c9cb9970ed7a468dd1451f816197dc49e178ee35de49207709b2
- The manifest records each source URL, retrieval time, byte count, SHA-256, aggregate row/identity counts and fund-class target coverage. No raw rows, fund names, addresses or source bytes were persisted.

The final live run succeeded after bounded parser/source-link corrections. The earlier failed attempts were caused by a missing shared SEC User-Agent value, legacy CSV header/preamble variants and incorrect transcription of the 2024–2026 URLs. The final run reused the existing validated SEC User-Agent resolver; no new contact value or secret was introduced.

## 7. Research disposition

**GO:** retain the 17 snapshots as dated, aggregate-audited fund-class identity observations.

**NO-GO:** do not use these snapshots alone to reconstruct row-level ticker effective dates, historical F80 membership, listing/delisting intervals, or an investable PIT security master.

No CIK, Series ID, Class ID, ticker, CUSIP or ISIN was repaired. No absence was treated as inactive. No prices or forward returns were accessed; no event study, alpha, chronological OOS, bootstrap/LOO or holdout test was performed. No signal was promoted, no production or strategy setting changed, and no paid data or vendor contact occurred. Data spend: USD 0. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.

## 8. Next gate

Use the annual registry only to distinguish observed fund-class identities from other ticker roles at the snapshot dates. Investigate primary SEC filings and issuer/exchange evidence for the seven ticker-version histories and the IEFA Series-ID discrepancy. Separately obtain effective-dated corporate security identity, CUSIP/ISIN continuity, listing status, public-availability clocks and actual historical universe membership.

Do not backdate annual snapshots, use current tickers as historical aliases without evidence, or run Form 4/13F return tests until the identity and point-in-time gates are independently satisfied.
