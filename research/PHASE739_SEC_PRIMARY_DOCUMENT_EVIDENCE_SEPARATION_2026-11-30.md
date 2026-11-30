# Phase 739 — SEC submitted-document evidence separation

**Date:** 2026-11-30  
**Status:** IMPLEMENTED — live retrieval gated to a main-branch commit containing [run-live].

## Research question

Phase 738 confirmed the selected SEC identity relationships, but its text-match aggregation included accession index pages as well as submitted documents. Phase 739 separates those evidence classes and uses exact, predeclared primary-document filenames from each accession directory.

## Bounded cohort

Twelve accessions cover:
- IGW (2007) and SOXX (2010).
- ARKK, ARKG, ARKQ and ARKW (2014).
- XLRE pre-effective (2015), definitive registration and Form 497 (2015).
- BITO initial 485BPOS (2021), 497K supplement (2021), 497K supplement (2022), and 497K (2023).
- IEFA/IXUS N-CSRS (2024) and IEFA NPORT-P (2025).

For each accession the script fetches index.json, SEC header (with the Phase 738 SGML fallback), and only the exact primary document plus explicitly declared supplemental XBRL files. Index pages are not included in submitted-document text matches. The 2024 N-CSRS primary document is expected to exceed the 8 MB cap; its SEC header still supplies Series/Class identity.

## Findings to be confirmed in the live manifest

- IEFA Class C000119715 maps to Series S000038930; IXUS Class C000119716 maps to Series S000038931. Two distinct accessions support the IEFA pair, and the 2024 filing contains both pairs. This corrects the Phase 735 internal expected mapping, which had assigned IXUS's Series ID to IEFA.
- The 2007 and 2010 iShares prospectuses tie Class C000012084 / Series S000004354 to IGW and SOXX respectively. The 2010 prospectus states the fund name changed on 2010-10-15 and identifies SOXX/NASDAQ; this is not treated as a precise ticker-effective timestamp without separate evidence.
- The 2014 ARK filing ties four Class IDs to four Series IDs; its filed XBRL summary explicitly names ARKK, ARKG, ARKQ and ARKW even though the SEC header ticker fields are blank.
- XLRE is named in the July 24, 2015 subject-to-completion 485APOS, which states effectiveness 75 days after filing under Rule 485(a)(2). The October 6 485BPOS and October 7 497 headers identify Class C000161049 / Series S000051152 / ticker XLRE. The September 25, 2015 annual snapshot predates those later definitive/effectiveness records; its blank ticker is not automatically a data error.
- BITO's initial 2021 485BPOS and later 2021/2022 prospectus supplements name BITO in submitted documents, while the SEC header ticker field remains blank until the 2023 497K. A blank class-header ticker is therefore not proof that the market did not know the ticker.

## Timing and scope controls

SEC acceptance remains a submission timestamp, not exact public dissemination or collector first-seen. Prospectus document effective dates are not automatically ticker effective dates. No F80 membership, holdings, prices, returns or event-study results are inferred. No Smart Money signal is created.

## Strategy guardrails

No production, universe, exposure, costs, parameters or holding period changes. No paid data or vendor contact. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.
