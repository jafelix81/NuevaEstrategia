# Smart Money Research — Phase 774 addendum

Date: 2026-12-01  
Status: live SEC source reconciliation passed; no value-weight promotion.

## Verified source evidence

Phase 774 re-fetched the six filings identified in Phase 773. All six primary-document hashes and all six Information Table hashes exactly matched the frozen Phase 765 manifest. The six parsed Information Tables also matched every stored Phase 765 row field in original order. No source mutation, row deletion, deduplication, rescaling, or correction occurred.

| Manager | Rows / declared | Cover value (USD) | Table sum (USD) | Delta (USD) | Independent-rounding sensitivity | Disposition |
|---|---:|---:|---:|---:|---|---|
| North Star | 483 / 483 | 2,672,522,886 | 2,677,302,289 | +4,779,403 | Exceeds bound (242.0) | Value-weight quarantine |
| Revere | 42 / 42 | 331,079,388 | 331,579,638 | +500,250 | Exceeds bound (21.5) | Value-weight quarantine |
| Front Row | 571 / 570 | 344,662,528 | 344,662,538 | +10 | Within bound (286.0), not proof | Entry-count quarantine remains |
| Vestor | 194 / 198 | 1,618,757 | 1,618,417 | -340 | Exceeds bound (97.5) | Entry-count and value quarantine |
| Wellington | 7,574 / 7,574 | 564,206,148,900 | 564,206,148,899 | -1 | Within bound (3,787.5), not proof | Duplicate-key quarantine remains |
| Core Capital | 207 / 207 | 175,139,776 | 175,139,771 | -5 | Within bound (104.0), not proof | Value-weight quarantine remains |

## Rounding interpretation

SEC Form 13F Special Instruction 6(c) describes the Summary Page value total as the aggregate fair market value, i.e. the total for Column 4; Special Instruction 8 requires individual Information Table values to be rounded to the nearest dollar. The n/2 + 0.5 dollar bound is only a sensitivity diagnostic for independent rounding of rows and aggregate. It is not an SEC-approved tolerance and does not override the Summary Page total instruction. Therefore the three within-bound cases are not promoted.

## Additional row-integrity checks

- North Star: no duplicate position keys or exact duplicate rows; one zero-value row for MARYJANE GROUP (CUSIP 57388Q104), 2,649,998 shares.
- Revere: no duplicate position keys or exact duplicate rows.
- Front Row: no duplicate position keys or exact duplicate rows; one more table row than the Summary Page entry total.
- Vestor: no duplicate position keys or exact duplicate rows; four fewer table rows than the Summary Page entry total. The earlier parent/amendment comparison remains unchanged.
- Wellington: four duplicate-key groups/eight excess keys, but no exact duplicate full rows.
- Core Capital: no duplicate position keys or exact duplicate rows.

## Controls and limitations

- All six remain excluded from value-weight promotion; no signal eligibility is created.
- Public availability is not certified by this audit.
- No prices, returns, alpha, chronological OOS, bootstrap, LOO, or holdout tests were run.
- No production change; paid data spend USD 0.
- Global progress remains pending re-baseline; infrastructure/data integrity is not statistical/economic edge.

## Evidence

- [PR #338](https://github.com/jafelix81/NuevaEstrategia/pull/338)
- [Workflow run 46695237591](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46695237591)
- [Source evidence artifact 15513052526](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46695237591/artifacts/15513052526)
- [SEC Form 13F — Special Instructions 6(c) and 8](https://www.sec.gov/about/forms/form13f.pdf)
- [SEC Form 13F XML technical specifications](https://www.sec.gov/submit-filings/technical-specifications)


## Post-run stability check

The subsequent Phase 765 live rerun completed successfully in [run 46695394976](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46695394976). Its 61-filing manifest, 84,292-row holdings CSV, and filing CSV were byte-for-byte identical to the frozen Phase 765 inputs used by Phase 774. All six target primary/table hashes, row counts, cover totals, and table sums remained unchanged. The Phase 765 refresh artifact is [15511598672](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46695394976/artifacts/15511598672).

The Phase 774 report and concise manifest are now committed on the PR #338 branch:
- [Phase 774 report](https://github.com/jafelix81/NuevaEstrategia/blob/phase774-sec13f-cover-value-mismatch-adjudication/research/PHASE774_SEC13F_COVER_TABLE_VALUE_MISMATCH_ADJUDICATION_2026-12-01.md)
- [Phase 774 manifest](https://github.com/jafelix81/NuevaEstrategia/blob/phase774-sec13f-cover-value-mismatch-adjudication/research/phase774_sec13f_cover_table_value_mismatch_adjudication_2026-12-01.json)


The final Phase 774 validation run [46695947207](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46695947207) completed successfully across all jobs. It re-fetched all six SEC source pairs, reproduced all six frozen hashes and ordered row sets, uploaded final artifact [15512903449](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46695947207/artifacts/15512903449), and committed the report/manifest to the PR #338 branch. The earlier stale-ref race was resolved by this successful run.
