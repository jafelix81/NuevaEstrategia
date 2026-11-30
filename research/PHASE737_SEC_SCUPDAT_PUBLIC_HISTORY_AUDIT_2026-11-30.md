# Phase 737 — SEC SCUPDAT public submissions history audit

**Date:** 2026-11-30  
**Status:** CODE AND OFFLINE TESTS PREPARED; live public-history audit pending explicit workflow dispatch.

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
- No SEC API request has been made in Phase 737 yet. No prices or forward returns were accessed; no event study, alpha, OOS, bootstrap/LOO or holdout test was performed. No signal or identifier was promoted/repaired. No production or strategy settings changed. Data spend USD 0. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.

## 6. Next gate

After the offline PR checks pass, merge the audit code and explicitly dispatch the bounded live job once. If SCUPDAT is absent from complete histories, archive the public-API hypothesis as no-go and prioritize public N-1A/485APOS/485BPOS/497 filings plus independent exchange/issuer evidence. Do not infer row-level effective dates from annual snapshots.


## Live execution

The bounded public Submissions API audit was explicitly dispatched from MAIN on 2026-11-30 after offline validation. The run ID and artifact digest will be recorded in a follow-up audit entry after inspection.


The first live dispatch (run 46381439320) failed at preflight because the workflow referenced the Phase 736 correction JSON under an incorrect filename. The job stopped before making any SEC API request. The workflow path was corrected and offline validation passed in run 46381551691; this commit deliberately re-dispatches the live audit.


The first successful live execution (run 46381618386) reached the SEC API and uploaded an artifact, but three CIK histories were incomplete because every listed historical JSON file failed strict validation. No SCUPDAT was found in the current recent-history windows; this is inconclusive for those CIKs. A diagnostic rerun will record bounded validation details to identify whether the issue is the SEC file schema or filingCount metadata. The fourth CIK (0001579982) had no additional history files and no SCUPDAT in its complete API-listed history.


The diagnostic rerun (46381835526) confirmed the schema issue: SEC historical submissions JSON files expose top-level parallel arrays and do not wrap them in a filings object. The parser now accepts both current and historical shapes, and a regression test covers the top-level form. The prior zero-SCUPDAT counts for the three incomplete CIKs are not treated as evidence; a corrected full-history rerun follows.
