# Phase 737 — SEC SCUPDAT public submissions history audit

**Date:** 2026-11-30  
**Status:** COMPLETE — all available public Submissions API history files fetched for four target CIKs; no SCUPDAT record found.

## 1. Research question

Can the SEC's EDGAR Series/Class update transmission (SCUPDAT) be found in the public Submissions API history for the four CIKs associated with the seven Class-ID ticker-version observations from Phase 735?

The SEC says filers can update Series/Class names, tickers and statuses through the EDGAR Filing Website and that the update transmission form type is SCUPDAT. The SEC also says each notification summarizes the changes and is delivered to the filer / retrievable in the filer portal. This documentation does not itself establish that SCUPDAT is publicly disseminated.

## 2. Official source documentation

- SEC Series/Class maintenance guide: https://www.sec.gov/submit-filings/filer-support-resources/how-do-i-guides/obtain-update-investment-company-series-class-ids
  - Series/Class IDs are created through certain registration and pre-/post-effective amendment filings, including N-1A, N-3, N-4, N-6 and 485APOS.
  - Filers maintain names, tickers and statuses through the EDGAR Filing Website.
  - The update transmission form type is SCUPDAT; the guide describes filer notifications but does not say that SCUPDAT is public.
- SEC public Submissions API documentation: https://www.sec.gov/search-filings/edgar-application-programming-interfaces
  - CIK-specific history is available at data.sec.gov/submissions/CIK##########.json.
  - No API key is required.
  - Current history contains recent records and references older JSON history files where applicable.
  - The API is updated as filings are disseminated.

## 3. Bounded target cohort

| CIK | Class IDs / unresolved identity observations |
|---|---|
| 0001100663 | C000012084 (IGW in 2010, SOXX from 2011); C000119715 (IEFA Series-ID mismatch) |
| 0001579982 | C000133119–C000133122 (ARKG, ARKQ, ARKK, ARKW blank-to-ticker observations) |
| 0001064641 | C000161049 (XLRE blank-to-ticker observation) |
| 0001174610 | C000231184 (BITO [NULL]-to-ticker observation) |

The audit retrieves each current submissions JSON and every additional historical JSON file listed by the SEC API, subject to a 100-file safety limit per CIK. It verifies CIK identity, validates columnar-array lengths, deduplicates by accession number, and counts SCUPDAT and relevant registration/prospectus forms.

## 4. Output and interpretation

The live manifest will contain only:
- CIK and target Class IDs;
- request timestamps, URLs, byte counts and SHA-256 hashes;
- count and date coverage of public submissions;
- counts and date coverage for N-1A/N-2/N-3/N-4/N-6/N-14/S-6, 485APOS/485BPOS/485BXT and 497-family forms;
- SCUPDAT count and public accession/date/acceptance metadata if present;
- count of listed/fetched historical JSON files and any bounded retrieval failures.

No filer names, addresses, raw submission rows, filing bodies or source bytes will be persisted. The audit does not infer ticker effective dates from filing dates or acceptance timestamps.

Disposition rules:
- Any SCUPDAT record is positive evidence that SCUPDAT is discoverable in the public Submissions API for that CIK.
- Zero SCUPDAT with all API-listed history files fetched is a bounded NO-GO for this public endpoint and these four CIKs, not proof that no filer-side EDGAR maintenance occurred.
- Incomplete history or API errors produce INCONCLUSIVE, never a no-go.
- Prospectus/registration form counts establish only that public filing history exists; they do not prove a ticker/class change without document-level evidence.

## 5. Reproducibility and safety

- Offline tests cover columnar parsing, history-file parsing, inconsistent arrays, accession deduplication, SCUPDAT classification, incomplete-history handling, and exclusion of filer names/addresses.
- SEC requests use the repository's existing validated User-Agent resolver from Phase 616 / Phase 401.
- Requests are sequential with a 250 ms pause and bounded retries / response-size limits.
- The live job is disabled on pull requests and requires explicit workflow dispatch with run_live=true (or a push commit marked [run-live]).
- Final live run 46382017654 completed successfully. It made 21 sequential SEC requests: four current CIK submissions JSON files plus all 17 historical JSON files listed by the API. All 17/17 historical files passed schema, CIK/count validation. The four CIK histories contain 37,400 submissions from 1998–2026. No SCUPDAT record was found. The aggregate artifact contains only metadata and hashes. No filing bodies, prices or forward returns were downloaded; no event study, alpha, OOS, bootstrap/LOO or holdout test was performed. No signal or identifier was promoted/repaired. No production or strategy settings changed. Data spend USD 0. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.

## 6. Next gate

After the offline PR checks pass, merge the audit code and explicitly dispatch the bounded live job once. If SCUPDAT is absent from complete histories, archive the public-API hypothesis as no-go and prioritize public N-1A/485APOS/485BPOS/497 filings plus independent exchange/issuer evidence. Do not infer row-level effective dates from annual snapshots.



## 6. Final live result

**Complete**

The final run audited all available public Submissions API history for the four target CIKs.

| CIK | Public submissions | Filing-date coverage | Historical JSON files | SCUPDAT |
|---|---:|---|---:|---:|
| 0001064641 | 1,232 | 1998-06-26 to 2026-11-25 | 1/1 | 0 |
| 0001100663 | 26,796 | 1999-12-16 to 2026-11-27 | 12/12 | 0 |
| 0001174610 | 8,727 | 2002-06-05 to 2026-11-27 | 4/4 | 0 |
| 0001579982 | 645 | 2013-06-25 to 2026-11-25 | 0/0 | 0 |
| **Total** | **37,400** | **1998–2026** | **17/17** | **0** |

The four histories contain 16,133 relevant registration/prospectus forms:

| Form | Count |
|---|---:|
| 485APOS | 807 |
| 485BPOS | 978 |
| 485BXT | 1,863 |
| 497 | 2,123 |
| 497J | 515 |
| 497K | 9,840 |
| N-14 | 3 |
| N-1A | 4 |

**Conclusion:** SCUPDAT is not discoverable in the complete available public Submissions API histories for these four CIKs. This is a bounded **NO-GO for SCUPDAT as a public historical source through this endpoint**. It is not proof that filers did not update their Series/Class records; the SEC guide describes filer notifications and does not state that the update transmission itself is publicly disseminated.

The public prospectus/registration history is substantial and remains a feasible fallback. The next phase should inspect only documents in the relevant ticker-transition windows (IGW/SOXX 2010–2011; ARK classes 2014–2015; XLRE 2015–2016; BITO 2022–2023) and the IEFA Series-ID discrepancy. A filing counts as evidence only if its own text explicitly identifies the relevant class/ticker change and an effective or public-availability date. Filing counts alone are not evidence of a change.

## 7. Reproducibility

- Final live run: https://github.com/jafelix81/NuevaEstrategia/actions/runs/46382017654
- Offline regression: 38/38 tests passed in the same run.
- Aggregate artifact: https://github.com/jafelix81/NuevaEstrategia/actions/runs/46382017654/artifacts/15359665127
- Artifact ZIP SHA-256: d28362d7705c006e5a54ec51fa43587e0447acaa49b6c624fb7b939246536
- Extracted manifest SHA-256: 51c3317e7be12607819b7fd385c9353c81579a2c0c9d4229050e1c932a590bd6

Earlier execution attempts are retained for audit transparency:
- Run 46381439320 stopped at preflight due an incorrect Phase 736 JSON path; it made no SEC requests.
- Run 46381618386 reached the API but the parser incorrectly assumed historical JSON files wrapped columns in a filings object; three CIK histories were therefore incomplete and no no-go conclusion was drawn.
- Run 46381835526 diagnosed the top-level parallel-array schema.
- The parser was corrected to support both current and historical formats; the final run above fetched and validated all 17 historical files.

## 8. Guardrails and disposition

- SCUPDAT public Submissions API hypothesis: **NO-GO** for these four CIKs after complete API-listed history review.
- Public 485/497 prospectus filings: **GO for document-level evidence audit**, not yet for signal construction.
- No ticker effective dates inferred from annual snapshots or filing counts.
- No CUSIP/ISIN repairs, historical F80 membership claims, prices/returns, event study, OOS, bootstrap/LOO or holdout.
- No signal promoted; no production or strategy settings changed; no paid data or vendor contact. Data spend USD 0.
- F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.


## 9. Adjacent public source discovered: filing-specific SEC-HEADER

The SEC accession directory exposes an immutable `-index-headers.html` document. Its SEC-HEADER can contain an `ACCEPTANCE-DATETIME` and a `SERIES-AND-CLASSES-CONTRACTS-DATA` block with CIK, Series ID, Class ID, class name and (when populated) ticker. This is an as-submitted filing-header observation, not a guaranteed complete or effective-dated master.

Three primary-source examples were inspected:

1. **BITO, 2022-06-22:** accession 0001683863-22-005107, Form 497K, accepted 2022-06-22 17:21:36. Its header contains Series S000073908 and Class C000231184 but no ticker tag. The associated prospectus document identifies BITO and says it is listed on NYSE Arca. This is five days before the 2022 annual snapshot page date (2022-06-27), showing that a blank header/annual-snapshot ticker field does not prove the ticker was not already publicly disclosed. Header: https://www.sec.gov/Archives/edgar/data/1174610/000168386322005107/0001683863-22-005107-index-headers.html; prospectus: https://www.sec.gov/Archives/edgar/data/1174610/000168386322005107/f12515d1.htm.
2. **XLRE, 2015-10-07:** accession 0001193125-15-339047. Its SEC-HEADER includes Class C000161049 with ticker XLRE, shortly after the 2015 annual snapshot date (2015-09-25). Header: https://www.sec.gov/Archives/edgar/data/1064641/000119312515339047/0001193125-15-339047-index-headers.html.
3. **ARK funds, 2025-12-02:** accession 0001213900-25-117113, Form 497J. Its SEC-HEADER includes Classes C000133119–C000133122 with ARKG, ARKQ, ARKK and ARKW. Header: https://www.sec.gov/Archives/edgar/data/1579982/000121390025117113/0001213900-25-117113-index-headers.html.

This is a promising complementary source for point-in-time class identity. However, the BITO example demonstrates that the ticker field can be absent even when the filing body explicitly names the ticker. Phase 738 should therefore parse both the filing-specific SEC-HEADER and the relevant prospectus/registration body, keep each evidence type separate, and treat a missing ticker tag as UNKNOWN. Use acceptance time as the header's submission clock; do not assume it is an independently measured first-seen timestamp.

The SCUPDAT result remains a bounded NO-GO for the public Submissions API. Public filing headers and bodies are a distinct, feasible fallback that merits a controlled sample audit.
