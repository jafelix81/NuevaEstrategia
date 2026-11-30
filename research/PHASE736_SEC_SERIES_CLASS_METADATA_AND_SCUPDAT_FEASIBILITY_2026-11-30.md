# Phase 736 — SEC Series/Class snapshot metadata correction and SCUPDAT source lead

**Date:** 2026-11-30  
**Status:** metadata correction completed; SCUPDAT public-history feasibility is a next-phase hypothesis, not yet tested.

## 1. Correction to Phase 735 snapshot metadata

The official SEC Investment Company Series and Class Information page lists the 2022 CSV as **Updated 6/27/22** (page lines 62–63): https://www.sec.gov/data-research/sec-markets-data/investment-company-series-class-information

The initial Phase 735 SnapshotSpec and live manifest incorrectly left the 2022 page-displayed date blank. Phase 736 corrects the code metadata to 2022-06-27 and adds two offline regression tests:
- 2022 published date equals 2022-06-27.
- The only annual snapshot years whose publication date remains undisplayed are 2010, 2011 and 2012.

The original Phase 735 live artifact and manifest remain immutable. This is a page-metadata correction only: no SEC CSV was re-downloaded; no source byte, SHA-256, row count, identity count, target coverage, or live result changed. The original manifest's 2022 null is explicitly superseded by the correction JSON and updated report.

Correction record: [phase736 JSON](phase736_sec_series_class_snapshot_metadata_correction_2026-11-30.json)

## 2. New primary-source lead: SCUPDAT

The SEC's official guide for obtaining and updating Investment Company Series/Class IDs states:

- Series and Class IDs are created through registration statement and pre-/post-effective amendment filings, including N-1A, N-3, N-4, N-6 and 485APOS (SEC guide lines 40–50).
- Filers maintain Series/Class names, tickers and statuses through the EDGAR Filing Website (lines 53–81).
- The update transmission has form type **SCUPDAT**; the SEC says each notification provides a summary of the changes and is delivered to the filer's email / retrievable in the filer portal (lines 82–88).
- The SEC describes status changes and name/ticker changes as separately editable fields (lines 90–107).

Official guide: https://www.sec.gov/submit-filings/filer-support-resources/how-do-i-guides/obtain-update-investment-company-series-class-ids

This is a promising source lead because it may contain the exact change event behind the annual ticker-version observations. However, the SEC guide does **not** establish that SCUPDAT transmissions are public EDGAR filings or appear in the public submissions API. Filer notification alone is not proof of public accessibility.

## 3. Public API feasibility

The SEC's EDGAR API documentation says the public Submissions API:
- exposes filing history by CIK at data.sec.gov/submissions/CIK##########.json;
- requires no API key;
- provides recent history plus additional JSON files for older filings;
- is updated as submissions are disseminated.

Official API documentation: https://www.sec.gov/search-filings/edgar-application-programming-interfaces

The next controlled test should search the complete available public submission history for SCUPDAT and relevant registration/prospectus forms for the four CIKs tied to the seven Class-ID ticker-version observations:

| CIK | Target classes / observations |
|---|---|
| 0001100663 | C000012084 (IGW/SOXX); C000119715 (IEFA Series-ID mismatch) |
| 0001579982 | C000133119–C000133122 (ARKG/ARKQ/ARKK/ARKW) |
| 0001064641 | C000161049 (XLRE) |
| 0001174610 | C000231184 (BITO) |

The audit should distinguish:
1. SCUPDAT present in public submissions history;
2. SCUPDAT absent from public history (not proof no private EDGAR maintenance occurred);
3. public N-1A / 485APOS / 485BPOS / 497-family filings that independently mention a class or ticker;
4. filings whose acceptance time is known but whose effective date or exact public first-seen time is not.

If SCUPDAT is not publicly accessible, do not treat the annual snapshots as a substitute for the missing event record. Use prospectus filings and independent issuer/exchange notices only where they explicitly support the relevant identity transition.

## 4. Guardrails

No SCUPDAT query has been executed in this phase. No filings or source data were downloaded for this lead. No raw rows, fund names or addresses were persisted. No ticker, CIK, Series ID or Class ID was repaired. No prices, returns, event study, OOS, bootstrap/LOO or holdout test was performed. No signal was promoted, no strategy/production setting changed, and no data was purchased. Data spend remains USD 0. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.

## 5. Next gate

Phase 737 should perform a bounded, reproducible public Submissions API history audit for the four CIKs, including any older JSON history files, and determine whether SCUPDAT is publicly discoverable. If present, inspect only relevant public documents and preserve acceptance/first-seen clocks separately. If absent, record a no-go for SCUPDAT as a public historical source and test prospectus/exchange evidence without inferring exact effective dates.
