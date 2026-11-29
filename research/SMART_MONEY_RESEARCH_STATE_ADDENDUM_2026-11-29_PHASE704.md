# Smart Money Research State Addendum — 2026-11-29 (Phase 704)

## Phase 704 — SEC 13F mismatch concentration by actual filer CIK

- PASS: the two official SEC archives were re-downloaded and every INFOTABLE row joined to a unique SUBMISSION accession; zero unjoined rows, zero non-option mismatch rows with missing filer CIK and zero duplicate SUBMISSION accessions.
- Identity is taken from `SUBMISSION.CIK`; the accession prefix is retained only as a separate diagnostic. Prefix and actual filer CIK differ for 471/1,270 (37.09%) 2018 mismatch rows and 2,189/2,700 (81.07%) 2026 mismatch rows.
- 2018 Q1: 1,270 non-option-like check-digit mismatch rows across 253 filer CIKs; top-1/top-5/top-10 shares 19.13% / 41.73% / 55.35%; HHI 0.055782; effective filer count 17.927.
- 2026 Jun–Aug: 2,700 rows across 167 filer CIKs; top-1/top-5/top-10 shares 68.07% / 79.07% / 84.07%; HHI 0.467855; effective filer count 2.137.
- Dominant filer: Pacer Advisors, Inc. (CIK 0001616667), 1,838 rows (68.07%), two accessions, 1,032 distinct as-filed CUSIPs and 1,038 issuer/class clusters. The Q1 amendment (0000894189-26-017939) has 868 mismatch rows / 868 distinct CUSIPs; the Q2 original (0000894189-26-022265) has 970 / 970. 806 CUSIP strings appear in both filings (78.10% Jaccard overlap). SEC index pages identify its Q1 amendment accession 0000894189-26-017939 (filed 2026-06-18) and Q2 original 0000894189-26-022265 (filed 2026-08-13).
- Cross-filer recurrence remains a minority of rows: 16/1,270 (1.26%) in 2018 and 131/2,700 (4.85%) in 2026. The 2026 archive includes two report periods and is not a continuous panel.
- Live run [46242881276](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46242881276) succeeded; six offline tests passed; accession-level rerun captured exact Pacer filing breakdowns; artifact [15302269242](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46242881276/artifacts/15302269242).
- Next gate: compare Pacer's two primary information-table XMLs row-for-row with the quarterly archive, inspect the Q1 amendment's amendmentType, then extend filer-level analysis to the next-largest CIKs.
- No CUSIP corrections, signal, alpha, return/OOS, bootstrap/LOO or holdout result. No data spend. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.

Full report: `research/PHASE704_SEC13F_FILER_CIK_MISMATCH_CONCENTRATION_2026-11-29.md`. Reproducible manifest: `research/phase704_sec13f_filer_cik_mismatch_concentration_2026-11-29.json`.


### Phase 705 closure

Phase 705 [run 46243222598](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46243222598) verified both Pacer raw information-table XMLs against the quarterly archive with exact identity and full-row multiset matches. The Q1 amendment type is RESTATEMENT. The 868 Q1 and 970 Q2 non-option-like mismatch rows are present in the primary filings; the bulk parser did not introduce them. See the [Phase 705 report](PHASE705_PACER_13F_PRIMARY_XML_CROSSCHECK_2026-11-29.md). Root cause and alternative identifiers remain unresolved; no CUSIP repair is authorized.
