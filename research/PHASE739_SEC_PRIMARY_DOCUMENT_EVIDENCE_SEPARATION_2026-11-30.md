# Phase 739 — SEC submitted-document evidence separation

**Date:** 2026-11-30  
**Status:** COMPLETED — 12/12 accessions retrieved; all accession headers matched; exact submitted-document evidence separated from SEC index metadata.

## 1. Execution and reproducibility

- PR #305 merged to main: merge commit c5eec342f94e311e86078e5a868c19e1f85fcac6.
- Live run: [46391422808](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46391422808).
- Artifact: [15365070202](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46391422808/artifacts/15365070202).
- Artifact ZIP SHA-256: e381477d69aeb6eeb12bafec3fd32d6f3ab46e19c03be17a1ac9f53b1.
- Manifest SHA-256: ff3cd3de232204224c82940f2b2c2b0634ab9dfdfc682d1c066d5373d11525c6.
- 12/12 accessions and headers validated; two older filings used the SGML-header fallback and ten used the HTML index-header file.
- 13 exact submitted-document entries were configured; 12 were fetched and one was skipped under the 8 MB cap. The skipped file was the 2024 N-CSRS primary document (32,416,319 bytes); its SEC header still supplied the Series/Class mapping.
- The manifest contains hashes and extracted metadata only. Index pages and header files are excluded from submitted-document text matches.

## 2. IEFA / IXUS — primary-source crosswalk correction

The prior Phase 735 expected mapping attached Series S000038931 to IEFA. That is the IXUS Series ID.

Correct mapping:
- IEFA: CIK 0001100663, Class C000119715, Series S000038930.
- IXUS: CIK 0001100663, Class C000119716, Series S000038931.

Evidence:
- 2024 N-CSRS accession 0001193125-24-085612 contains both Class/Series pairs in its SEC header.
- 2025 NPORT-P accession 0001410368-25-043505 independently confirms IEFA Class C000119715 → Series S000038930.
- A separate 2025 Form 497, accession 0001193125-25-237066, also lists both pairs in the SEC index header: https://www.sec.gov/Archives/edgar/data/1100663/000119312525237066/0001193125-25-237066-index-headers.html

The correction is stored as a versioned overlay at [phase739_sec_series_class_crosswalk_correction_overlay_2026-11-30.json](phase739_sec_series_class_crosswalk_correction_overlay_2026-11-30.json). The Phase 735 artifact remains immutable. No effective-dated interval or ticker effective date is inferred.

## 3. Historical ticker identity findings

### IGW → SOXX

The same SEC class/series identity, Class C000012084 / Series S000004354, is associated with:
- IGW in the 2007 485BPOS, accession 0001193125-07-253283, acceptance clock 20071126172341.
- SOXX in the 2010 Form 497, accession 0001193125-10-229629, acceptance clock 20101014180807.

The 2010 prospectus identifies SOXX/NASDAQ and states that the fund name changed on 2010-10-15. This establishes the two observed ticker versions for the same class, but does not create an exact ticker-effective timestamp.

### ARK funds

The 2014 485BPOS, accession 0001144204-14-059945, has SEC acceptance clock 20141007165911. Its header maps:
- ARKG: C000133119 / S000042975.
- ARKQ: C000133120 / S000042976.
- ARKK: C000133121 / S000042977.
- ARKW: C000133122 / S000042978.

The SEC header ticker fields are blank, but the filed supplemental XBRL document R1.htm explicitly identifies all four ticker/fund-name pairs. The XBRL DocumentEffectiveDate field is 2014-09-17; it is not treated as a ticker-effective date.

### XLRE

The 2015 485APOS, accession 0001193125-15-262674, was accepted on the SEC clock 20150724152400. Its submitted prospectus names XLRE and NYSE Arca, is marked subject to completion, and states effectiveness 75 days after filing under Rule 485(a)(2).

Later filings provide the class-level mapping:
- 485BPOS accession 0001193125-15-338582, acceptance 20151006171957.
- Form 497 accession 0001193125-15-339505, acceptance 20151007174141.
- Both identify Class C000161049 / Series S000051152 / ticker XLRE.

The Phase 735 annual snapshot date 2015-09-25 precedes the later definitive/effectiveness records. A blank ticker in that snapshot is therefore not automatically a data error; disclosure, effectiveness and trading availability are separate clocks.

### BITO

The same Class C000231184 / Series S000073908 identity appears in:
- Initial 2021 485BPOS accession 0001683863-21-006052, acceptance 20211015161450; primary document f10028d1.htm names BITO and NYSE Arca.
- 2021 497K accession 0001683863-21-006059, acceptance 20211018061312; submitted document names BITO.
- 2022 497K accession 0001683863-22-005107, acceptance 20220622172136; submitted document names BITO.
- 2023 497K accession 0001683863-23-008681, acceptance 20231222114827; SEC header ticker field is BITO.

The SEC class-header ticker field was blank in the 2021 and 2022 observations even though the submitted prospectuses explicitly identified BITO. Header ticker absence is not proof that the ticker was unknown to the market.

## 4. Clock discipline and limitations

- SEC acceptance is retained as an offset-free submission clock; it is not collector first-seen or exact public dissemination.
- Prospectus document effective dates, filing acceptance, first public disclosure, exchange listing and first trade are separate clocks.
- No exact ticker-effective dates are inferred where the document does not explicitly establish them.
- No historical F80 membership is inferred from the Series/Class registry.
- The 2024 N-CSRS primary document was skipped by the size cap; its SEC header and a separate 2025 497 corroborate the class/series mapping.
- The cohort is bounded, not an exhaustive search of all historical filings for these registrants.

## 5. Current research disposition

This is a security-identity and data-quality result, not a Smart Money signal.

- New signals promoted: 0.
- Incremental alpha demonstrated: none.
- New OOS backtests: 0.
- Bootstrap / LOO: 0.
- Holdout used: no.
- Production, universe, exposure, costs or parameters changed: no.
- Paid data spend: USD 0.

Next: apply the crosswalk overlay to the historical security-master pilot, then build effective-dated ticker/class/series identity and historical F80 membership only where independent source evidence supports each interval. Keep disclosure, acceptance, effectiveness and first-seen clocks separate.

F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.
