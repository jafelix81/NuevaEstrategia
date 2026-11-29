# Phase 707 — SEC N-PORT independent cross-source CUSIP feasibility pilot

**Date:** 2026-11-29  
**Status:** implementation and bounded live pilot pending  
**Scope:** independent identifier coverage only; no security master or alpha test

## Motivation

Phase 706 killed the blind check-digit-only crosswalk hypothesis for Pacer's 1,032 non-option-like mismatch CUSIPs: none of the computed candidates appeared in other filers' 2018 Q1 or 2026 Jun–Aug 13F rows. The original as-filed values recurred, but without exact issuer/class support.

Phase 707 tests a different SEC source family: Form N-PORT. The SEC describes N-PORT as monthly portfolio holdings for registered funds, disseminated quarterly; the data set contains only filings disseminated by the Commission, is as-filed, includes amendments, and may contain redundancies or discrepancies. See the SEC N-PORT data-set page and readme.

## Pilot design

- Rebuild the Pacer cohort from the verified 2026 Jun–Aug 13F archive using SUBMISSION.CIK and the two Phase 705 accessions.
- Test all original and check-digit-only candidate CUSIPs, plus exact normalized issuer/title matches, against N-PORT holdings.
- Snapshots: 2019-09-30, 2023-09-30 and 2026-06-30.
- Per series and report date, select the latest NPORT-P / NPORT-P/A filing with FILING_DATE no later than REPORT_DATE + 75 calendar days.
- Include only equity common (ASSET_CAT=EC) long/blank-payoff holdings.
- Match issuer and title exactly after deterministic punctuation/whitespace normalization. No fuzzy aliases and no current ticker mapping.
- Retain N-PORT CUSIP, issuer name/title, issuer LEI, ISIN, ticker, registrant CIK/name, series ID/name, accession, filing date and report date for matched holdings.

## PIT and coverage limitations

N-PORT data sets are published quarterly and include only disseminated filings. The pilot uses FILING_DATE at date precision and a 75-day cutoff; it does not recover EDGAR acceptance time or the historical quarterly data-set publication timestamp. Therefore it is a cross-source identity feasibility audit, not a PIT-certified trading panel.

The three snapshots are an endpoint/midpoint pilot, not continuous quarterly coverage. If coverage is meaningful, expand to all quarterly archives and independently reconstruct acceptance/publication availability before any return test.

## Legacy work disposition

The unmerged Phase 27M branch was inspected but not reused: it is based on a 335-ticker universe and materializes entire holdings/identifier tables in memory. Phase 707 instead uses the Pacer CUSIP cohort directly, avoids any ticker universe, and streams the holdings/identifier tables.

## Controls

No CUSIP correction, row deletion/deduplication, fuzzy mapping, security master, historical F80 membership, signal, return/OOS, bootstrap/LOO or holdout use. No vendor contact or data spend. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.
