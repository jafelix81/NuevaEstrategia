# Phase 724 — SEC Form 4/A correction lineage and later same-owner filing search

**Status:** completed — PASS_HISTORY_SEARCH_COMPLETE

**Live run:** [GitHub Actions 46325369769](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46325369769)  
**Artifact:** [15335806953 — metadata-only Phase 724 output](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46325369769/artifacts/15335806953)  
**Offline regression:** 136 tests passed in the same run.

## Scope and coverage

The audit started from the 15 original Form 4 filings and 25 P/A rows with transactionDate later than filing_date confirmed in Phase 722/723.

- Re-fetched and revalidated original XML: **15/15** hashes matched Phase 722.
- Queried SEC submissions histories for **30 unique issuer/reporting-owner CIK subjects**, covering 2006-03-21 through 2026-11-29.
- All **15/15** target accessions appeared in the queried histories.
- 30 submissions JSON files were downloaded; no additional historical chunk files were required and no history/archive request failed.
- **176** Form 4 / 4/A candidates were inspected: 115 Form 4/A and 61 Form 4.
- **142/142** candidates resolved to the target issuer archive and passed the Form 4/4/A-aware accession, filing-date and acceptance-header checks. No issuer-history candidate fetch failed and no target hit the 250-candidate cap.
- Among candidates with the same reporting owner(s), 18 were Form 4/A and 12 were Form 4.

The first Phase 724 parser reused Phase 715's intentionally Form-4-only header gate, so it mislabeled 4/A headers. Phase 724 now explicitly permits both 4 and 4/A while retaining accession, filed-date and acceptance-date checks. The final live run used that corrected parser.

## Findings

Seven same-owner Form 4/A filings share the target issuer and periodOfReport with an anomalous original filing. Six have a match on all compared non-date P/A row fields; one has no matching economic row.

| Original Form 4 | Candidate Form 4/A | Candidate filed | Future-row economic matches | Assessment |
|---|---|---:|---:|---|
| 0001209191-06-019251 | 0001209191-06-019784 | 2006-03-24 | 1/1 | Possible date correction |
| 0001209191-10-009848 | 0001209191-10-031358 | 2010-06-01 | 5/5 | Possible date correction |
| 0001179110-12-003356 | 0001179110-12-003444 | 2012-02-24 | 1/1 | Possible date correction |
| 0001140361-18-012288 | 0001567619-18-003276 | 2018-09-28 | 1/1 | Possible date correction |
| 0001179110-20-004028 | 0001179110-20-005097 | 2020-04-24 | 0/1 | Same-period amendment unresolved |
| 0000024240-08-000030 | 0000024240-08-000033 | 2008-03-13 | 7/7 | Possible date correction |
| 0001140361-10-009923 | 0001140361-10-011929 | 2010-03-15 | 1/1 | Possible date correction |

All seven candidates passed the 4/A-aware header check, have the same periodOfReport as their target and an exact reporting-owner set match. The six possible date-correction candidates account for **16 of the 25** future-dated rows.

For those 16 row matches, the strict fingerprint including transactionDate did not match, while the fingerprint excluding only transactionDate did. This is consistent with a date change while the other compared transaction fields remain the same. It is not yet proof that the 4/A is formally linked to that exact accession, nor that the replacement date resolves the anomaly. Form 4/A does not provide an explicit prior-accession pointer in the fields used here.

The 2020 candidate is same-owner/same-period but has no economic-row overlap. It is not treated as a correction to the anomalous row.

The 12 later same-owner Form 4 candidates around the reported future dates produced **zero** exact or date-agnostic matches to the anomalous economic row signatures. They do not independently confirm those reported future transactions.

## Interpretation and controls

- The 7 amendment candidates are **leads for primary-document adjudication**, not authoritative accession lineage.
- No candidate transaction dates, share counts, prices, raw XML, reporting-owner CIKs/names, footnote IDs or footnote text were persisted.
- No future-dated row is reclassified as an executed trade or as information available on its reported transaction date.
- All **25** original rows remain quarantined from insider-signal construction.
- No returns, alpha, chronological OOS, bootstrap/LOO or holdout test was run. No signal was promoted.
- No data was purchased; incremental spend remains **USD 0**.
- F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.

## Next gate — Phase 725

Adjudicate the seven target/candidate pairs at the XML row level:

1. Compare the complete original and 4/A P/A row sets, not only the future-dated subset.
2. Determine whether the 16 non-date matches are true one-to-one date-only amendments, partial amendments or coincidental economic matches.
3. For each matched row, test whether the 4/A date is on/before the original filing date or remains later; do not persist raw transaction dates.
4. Inspect amendment remarks and footnote context for explicit correction/error language, storing only conservative boolean flags.
5. Keep any unresolved row quarantined. Do not infer legal compliance or violation from this sample.

Only after this adjudication should the project proceed to effective-dated issuer/security/class/listing identity and historical F80 membership. The SEC Form 4 source is now sufficiently searchable for this correction-lineage pilot, but it is still not a predictive signal.
