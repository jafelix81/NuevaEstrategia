# Phase 738 — SEC Series/Class primary-document identity audit

**Date:** 2026-11-30  
**Status:** IMPLEMENTED — offline parser validation pending; live SEC retrieval is gated to a deliberate main-branch dispatch.

## 1. Research question

Can public SEC filing headers and underlying prospectus/registration documents resolve selected ticker-version observations from annual Series/Class snapshots, and can primary filings adjudicate the IEFA/IXUS Series-ID crosswalk?

This is an identity-evidence audit only. It does not establish historical F80 membership, an exact ticker effective date, or an independently measured first-public-availability clock.

## 2. Bounded primary-source cohort

The audit is limited to 11 known accessions:

- IGW/SOXX: a 2007 prospectus and a 2010 Form 497.
- ARK: a 2014 Form 485BPOS covering ARKK, ARKG, ARKQ and ARKW.
- XLRE: a 2015 485APOS, 485BPOS and 497 around the fund launch.
- BITO: a 2021 initial 497K, a 2022 497K and a 2023 497K.
- IEFA/IXUS: a 2024 N-CSRS and a 2025 NPORT-P.

The cohort is bounded and is not an exhaustive search of every filing by these registrants. The first live attempt exposed two implementation issues before any research conclusion was drawn: one accession header endpoint returned HTTP 404, and current SEC headers use OWNER-CIK / CLASS-CONTRACT-TICKER-SYMBOL rather than the legacy tag names assumed by the first parser. Phase 738B adds the documented SGML-header fallback and tests the current SEC tag schema.

## 3. Primary-source leads identified before live retrieval

- 2007 iShares prospectus text identifies the semiconductor fund with ticker IGW: https://www.sec.gov/Archives/edgar/data/1100663/000119312507253283/d485bpos.txt
- 2010 iShares Form 497 text identifies the semiconductor fund as SOXX: https://www.sec.gov/Archives/edgar/data/1100663/000119312510229629/d497.htm
- ARK's 2014 485BPOS XBRL summary identifies ARKK, ARKG, ARKQ and ARKW; its XBRL fields show document creation 2014-09-16 and document effective date 2014-09-17: https://www.sec.gov/Archives/edgar/data/1579982/000114420414059945/R1.htm
- XLRE's 2015 485APOS was filed as a subject-to-completion prospectus and specifies effectiveness 75 days after filing under Rule 485(a)(2): https://www.sec.gov/Archives/edgar/data/1064641/000119312515262674/d99362d485apos.htm
- BITO's initial 2021 prospectus identifies BITO and NYSE Arca even though the accession header ticker field is blank: https://www.sec.gov/Archives/edgar/data/1174610/000168386321006059/0001683863-21-006059-index.htm
- The 2022 BITO 497K body identifies the fund, while the index page shows its Class ID with no ticker tag: https://www.sec.gov/Archives/edgar/data/1174610/000168386322005107/0001683863-22-005107-index.html
- The 2023 BITO 497K index page shows Class C000231184 with ticker BITO: https://www.sec.gov/Archives/edgar/data/1174610/000168386323008681/0001683863-23-008681-index.html
- A 2024 iShares N-CSRS index page maps IEFA Class C000119715 to Series S000038930 and IXUS Class C000119716 to Series S000038931: https://www.sec.gov/Archives/edgar/data/1100663/000119312524085612/0001193125-24-085612-index.htm
- A 2025 iShares NPORT-P index page independently maps IEFA Class C000119715 to Series S000038930: https://www.sec.gov/Archives/edgar/data/1100663/000141036825043505/0001410368-25-043505-index.htm

These leads motivate the reproducible live audit. The final manifest must validate original index JSON, SEC-HEADER and bounded document bytes before any crosswalk correction is accepted.

## 4. Live retrieval and parser design

For each accession the script retrieves:

1. SEC accession-directory index.json, to enumerate submitted documents.
2. SEC -index-headers.html, to extract accession, form, filed-as-of date, acceptance datetime, CIK, Series ID, Class ID and optional ticker.
3. Up to six bounded HTML/XML/text documents, with an 8 MB per-document limit, to test whether ticker and fund-name terms appear in the same local context. The parser supports the SEC header tags OWNER-CIK and CLASS-CONTRACT-TICKER-SYMBOL; if the HTML header endpoint returns 404 it falls back to the accession's SGML header file.

Every fetched source is represented by URL, retrieval time, byte count and SHA-256. The manifest stores extracted metadata and match flags only; it does not store raw filing text, names/addresses, prices or returns.

## 5. Adjudication rules

- A blank SEC-HEADER ticker is UNKNOWN, not evidence that the ticker was not publicly disclosed.
- A body match requires both a ticker token and a target fund-name term within a bounded text distance.
- The 2014 ARK XBRL DocumentEffectiveDate is a document field, not automatically a ticker effective date.
- XLRE's 485APOS filing date, 75-day Rule 485(a)(2) language, later definitive filing and fund inception are separate clocks; no ticker effective date is backfilled from the annual snapshot.
- Acceptance datetime is retained as a submission clock only. It is not first-seen/public dissemination.
- The IEFA/IXUS correction is accepted only if the 2024 and 2025 primary filings support the distinct pairs C000119715 to S000038930 and C000119716 to S000038931.
- No annual snapshot is converted into a row-level effective-dated interval.
- No historical F80 membership is inferred from this fund-class registry.

## 6. Expected research value

The source may improve historical fund-class identity and explain why annual ticker fields can lag or remain blank even when a prospectus already names the ticker. That improves security-master quality but does not create a Smart Money signal.

If the bounded audit confirms the IEFA/IXUS mapping, the Phase 735 IEFA discrepancy is an internal expected-crosswalk misassignment, not an SEC identity inconsistency. The original Phase 735 artifact remains immutable; any correction must be a separately versioned overlay with primary-source provenance.

## 7. Strategy and data guardrails

No prices, returns, holdings, event-study outcomes or signal tests are accessed. No signal is promoted. No production, universe, exposure, costs, parameters or holding-period settings change. No paid data or vendor contact. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.
