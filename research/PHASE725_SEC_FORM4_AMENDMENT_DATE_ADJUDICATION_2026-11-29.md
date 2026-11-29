# Phase 725 — SEC Form 4/A XML-level date correction adjudication

**Status:** completed — PASS_XML_PAIR_ADJUDICATION_COMPLETE

**Live run:** [GitHub Actions 46326086038](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46326086038)  
**Artifact:** [15335572298 — metadata-only Phase 725 output](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46326086038/artifacts/15335572298)  
**Offline regression:** 148 tests passed.

## Main result

We re-fetched and compared the original Form 4 and candidate Form 4/A XMLs for all seven pairs identified in Phase 724: **14 original/candidate documents**, all original XML hashes matched Phase 722, all seven original Form 4 headers and candidate Form 4/A headers validated, and all seven issuer, exact reporting-owner-set and period-of-report checks passed.

The row-level adjudication found:

- **17** future-dated P/A rows across the seven selected original filings.
- **16/17** have a unique one-to-one match in the candidate Form 4/A on every compared non-date transaction field.
- For all 16 matches, the candidate Form 4/A transaction date is on or before the original Form 4 filing date. None remains later than the original filing date.
- Five pairs have complete P/A row-set equality when transactionDate alone is excluded; the 2006 pair is a partial amendment match; the 2020 pair has no economic-row match.
- Four of seven candidate filings have correction language explicitly mentioning transaction date in remarks/referenced footnotes. All seven have some correction/error/amendment language flags. These are deterministic text flags, not a human legal interpretation.

This is strong evidence that **16 reported future dates were likely corrected by subsequent Form 4/A filings**. It is not an explicit accession-to-accession link: the inference rests on same issuer, exact reporting-owner set, same period of report and one-to-one transaction-row fingerprints. We therefore call these high-confidence correction candidates, not authoritative lineage.

## Pair-level results

| Original Form 4 | Candidate Form 4/A | Delay from original filing | Future rows matched | Candidate date on/before original filing | Explicit transaction-date correction flag | Result |
|---|---|---:|---:|---:|---|---|
| 0001209191-06-019251 | 0001209191-06-019784 | 3 days | 1/1 | 1 | Yes | Partial date-correction match |
| 0001209191-10-009848 | 0001209191-10-031358 | 104 days | 5/5 | 5 | Yes | Full date-only row-set match |
| 0001179110-12-003356 | 0001179110-12-003444 | 1 day | 1/1 | 1 | No | Full date-only row-set match |
| 0001140361-18-012288 | 0001567619-18-003276 | 206 days | 1/1 | 1 | No | Full date-only row-set match |
| 0001179110-20-004028 | 0001179110-20-005097 | 35 days | 0/1 | 0 | No | No economic-row match |
| 0000024240-08-000030 | 0000024240-08-000033 | 9 days | 7/7 | 7 | Yes | Full date-only row-set match |
| 0001140361-10-009923 | 0001140361-10-011929 | 11 days | 1/1 | 1 | Yes | Full date-only row-set match |

The candidate Form 4/A acceptance timestamps (ET), which are the first verified filing-level knowledge times for these corrections, were:

| Candidate Form 4/A | EDGAR acceptance datetime ET |
|---|---|
| 0001209191-06-019784 | 2006-03-24 15:48:50 -05:00 |
| 0001209191-10-031358 | 2010-06-01 17:40:14 -04:00 |
| 0001179110-12-003444 | 2012-02-24 15:09:15 -05:00 |
| 0001567619-18-003276 | 2018-09-28 16:36:58 -04:00 |
| 0001179110-20-005097 | 2020-04-24 17:07:16 -04:00 |
| 0000024240-08-000033 | 2008-03-13 17:02:38 -04:00 |
| 0001140361-10-011929 | 2010-03-15 16:33:53 -04:00 |

The correction was disclosed 1–206 calendar days after the original Form 4 filing. Any future model or event ledger must use the amendment's acceptance/first-public-availability clock for the corrected information, not backdate knowledge to the amended transaction date or original filing date. For daily-bar execution, the existing conservative next-session rule remains applicable.

## What remains unresolved

The seven pairs cover 17 of the 25 future-dated rows identified in Phase 717/722. Sixteen have high-confidence date-correction candidates; one 2020 row has no economic match. The other **8 rows** are in target filings without a relevant same-owner/same-period 4/A candidate in this search.

Therefore **9 of the original 25 rows remain unresolved** (the unmatched 2020 row plus eight rows outside the seven pairs). The raw observations remain preserved and quarantined; no row is silently overwritten or deleted.

## Controls and disposition

- No reporting-owner CIKs/names, transaction dates, shares, prices, footnote IDs/text, raw remarks or XML were persisted.
- The 4/A accession relationship remains inferred, not authoritative.
- No legal violation/compliance conclusion is drawn.
- No returns, alpha, OOS, bootstrap/LOO or holdout test was run. No signal was promoted.
- No data was purchased; incremental spend remains **USD 0**.
- F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.

## Next gate — Phase 726

1. Investigate the remaining eight rows without a candidate 4/A and the unmatched 2020 row.
2. Verify whether any further amendments, correction notices or subsequent filings exist; keep the search bounded to the original owner/issuer histories.
3. Preserve the 16 likely corrected rows as a separate, versioned adjudication layer with original and amendment filing clocks; do not mutate the SEC source record.
4. Resolve effective-dated issuer/security/class/listing identity and historical F80 membership before any feature construction.
5. Only after data identity and point-in-time availability are complete should we test whether insider events add information beyond frozen LTM/F80.
