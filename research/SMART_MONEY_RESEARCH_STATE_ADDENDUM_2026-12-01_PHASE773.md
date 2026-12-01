# Smart Money Research — Phase 773 state addendum

Date: 2026-12-01  
Status: **LIVE PASS — 61/61 Summary Pages and cover totals parsed**

## Source-integrity defect and repair

Phase 765 searched for `tableEntryTotal` and `tableValueTotal` beneath `coverPage`. The SEC Form 13F places these on the separate Summary Page. Phase 773 parses the sibling `summaryPage`, preserves raw and parsed entry/value totals, preserves the parsed table-value sum, and distinguishes missing/non-integer cover totals from missing/non-integer table values. It does not scale or alter raw values.

Commit: `a50d6c56e809352a8d171744b326d2c5ec2fa659` on the existing Phase 765 draft branch / PR #332.

## Validation

- Offline regression: **7/7 passed**.
- Live SEC cohort: [run 46677719727](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46677719727) — both offline and live jobs passed.
- Artifact: [15504670751](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46677719727/artifacts/15504670751).
- Filings: 61/61; Summary Pages present: 61/61; entry totals present: 61/61; value totals present: 61/61.
- As-filed rows: **84,292**, unchanged. Amendment count 26; Official List snapshots 15; all prior parent-resolution, CUSIP/list, first-seen, next-XNYS-open and panel counts unchanged.
- Cover/table value checks: **55 MATCH_1X; 6 NO_EXACT_MATCH**.
- Cover entry-count mismatches: **2** (Front Row and Vestor).

## Six cover/table value exceptions

All amounts are dollars. Difference is table sum minus declared Summary Page total.

| Filer | Accession | Summary entries / parsed rows | Cover value | Table-value sum | Difference | Existing structural status |
|---|---|---:|---:|---:|---:|---|
| North Star Asset Management | `0001056559-26-000004` | 483 / 483 | 2,672,522,886 | 2,677,302,289 | +4,779,403 | Phase 768 clean group |
| Revere Asset Management | `0001849529-26-000017` | 42 / 42 | 331,079,388 | 331,579,638 | +500,250 | Phase 768 clean group |
| Front Row Advisors | `0001729254-26-000004` | 570 / 571 | 344,662,528 | 344,662,538 | +10 | Already entry-total quarantined |
| Vestor Capital | `0001132699-26-000008` | 198 / 194 | 1,618,757 | 1,618,417 | -340 | Already RESTATEMENT entry-total quarantined |
| Wellington Management | `0000902219-26-000399` | 7,574 / 7,574 | 564,206,148,900 | 564,206,148,899 | -1 | Already duplicate-key quarantined |
| Core Capital Management & Research | `0001781919-26-000007` | 207 / 207 | 175,139,776 | 175,139,771 | -5 | Phase 768 clean group |

The North Star and Revere differences are approximately 17.9 and 15.1 basis points of their declared cover totals, respectively. Core Capital and Wellington differ by only $5 and $1, but remain exact-check exceptions. No cause is assigned yet. The table sums were computed from the complete parsed Information Table XML files; the cover totals were read from the primary Summary Page XML. The live output preserves the raw values and table hashes.

The six exceptions are not evidence of an error in the parser after the Summary Page fix. They are source-level cover/table discrepancies pending row-level adjudication. Do not repair, deduplicate or scale any row.

## Research disposition

- Keep North Star, Revere and Core Capital out of value-weight/portfolio-denominator features until an independent value-reconciliation gate passes. Their structurally clean share-count/identity rows remain preserved; do not retroactively alter Phase 768 structural statuses.
- Front Row and Vestor remain in their existing entry-total quarantines; Wellington remains in its duplicate-key quarantine.
- Signal eligibility remains zero; public availability is uncertified; no prices, returns, alpha, OOS, bootstrap or LOO have been run; production unchanged; paid data spend USD 0.
- Global progress remains pending re-baseline.

## Primary sources

- [SEC Form 13F](https://www.sec.gov/about/forms/form13f.pdf) — Summary Page contains Information Table Entry Total and Value Total.
- [SEC Form 13F technical specifications](https://www.sec.gov/submit-filings/technical-specifications).
- [North Star EDGAR filing](https://www.sec.gov/Archives/edgar/data/1056559/000105655926000004/0001056559-26-000004-index.htm).
- [Revere EDGAR filing](https://www.sec.gov/Archives/edgar/data/1849529/000184952926000017/0001849529-26-000017-index.htm).
- [Front Row EDGAR filing](https://www.sec.gov/Archives/edgar/data/1729254/000172925426000004/0001729254-26-000004-index.htm).
- [Vestor EDGAR filing](https://www.sec.gov/Archives/edgar/data/1132699/000113269926000008/0001132699-26-000008-index.htm).
- [Wellington EDGAR filing](https://www.sec.gov/Archives/edgar/data/902219/000090221926000399/0000902219-26-000399-index.htm).
- [Core Capital EDGAR filing](https://www.sec.gov/Archives/edgar/data/1781919/000178191926000007/0001781919-26-000007-index.htm).
- [PR #332](https://github.com/jafelix81/NuevaEstrategia/pull/332).
