# Phase 704 — SEC 13F CUSIP mismatch concentration by actual filer CIK

**Date:** 2026-11-29  
**Status:** completed two-snapshot filer attribution; Pacer primary-XML verification remains the next gate  
**Workflow:** [run 46242881276](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46242881276)  
**Artifact:** [15302269242](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46242881276/artifacts/15302269242)  
**Branch:** `phase704-sec13f-filer-cik-error-concentration`

## Executive result

Phase 703 grouped non-option-like CUSIP check-digit mismatches by as-filed CUSIP, issuer and class, but did not attribute them to the actual reporting manager. Phase 704 joins each INFOTABLE row to the SEC `SUBMISSION.CIK` field and deliberately does **not** treat the accession-number prefix as the filer CIK.

The concentration profile changes the interpretation of the 2026 anomaly census:

- 2018 Q1: 1,270 non-option-like mismatch rows across 253 filer CIKs.
- 2026 Jun–Aug: 2,700 rows across 167 filer CIKs.
- One filer, **Pacer Advisors, Inc. (CIK 1616667)**, accounts for **1,838 / 2,700 (68.07%)** of 2026 non-option-like mismatch rows.
- Those Pacer rows span two accessions, 1,032 distinct as-filed CUSIPs and 1,038 issuer/class clusters.
- The 2026 top-five filer share is 79.07%; HHI is 0.467855 and the effective number of filers is only 2.137.

This is a material concentration, not evidence that the CUSIP values should be repaired. The accession-level rerun identifies the two filings exactly: the Q1 amendment contains 868 mismatch rows across 868 distinct CUSIPs; the Q2 original contains 970 rows across 970 distinct CUSIPs. The union is 1,032 distinct CUSIPs, implying 806 CUSIP strings appear in both filings (78.10% Jaccard overlap). The raw information-table XMLs have **not yet been compared row-for-row** with the quarterly bulk archive, and the Q1 amendment type has not yet been inspected.

## 1. Method

- Parsed the official SEC 13F `SUBMISSION` table and required its `CIK`, `ACCESSION_NUMBER`, `SUBMISSIONTYPE`, `FILING_DATE` and `PERIODOFREPORT` fields.
- Joined each INFOTABLE row to its accession and actual filer CIK.
- Preserved the accession prefix as a separate diagnostic field. It was never substituted for the filer CIK.
- Counted only `CHECK_DIGIT_MISMATCH` rows classified by Phase 703 as `NON_OPTION_LIKE`; explicit option-marked and unclassified 9X issue-segment rows remain outside this cohort.
- Computed filer-level HHI, effective number of filers, top-1/top-5/top-10 shares, cross-filer cluster counts and accession-prefix/Cik differences.
- Source CUSIPs were not changed; no rows were dropped or deduplicated.

## 2. Two-snapshot results

| Metric | 2018 Q1 | 2026 Jun–Aug |
|---|---:|---:|
| INFOTABLE rows | 1,879,731 | 3,830,274 |
| SUBMISSION accessions | 6,570 | 11,852 |
| Non-option-like mismatch rows | 1,270 | 2,700 |
| Actual filer CIKs with mismatches | 253 | 167 |
| Top-1 filer share | 19.13% | **68.07%** |
| Top-5 filer share | 41.73% | 79.07% |
| Top-10 filer share | 55.35% | 84.07% |
| HHI | 0.055782 | **0.467855** |
| Effective number of filers | 17.927 | **2.137** |
| Clusters spanning multiple filer CIKs | 7 | 31 |
| Rows in cross-filer clusters | 16 (1.26%) | 131 (4.85%) |
| Unjoined accession rows | 0 | 0 |
| Missing SUBMISSION.CIK rows | 0 | 0 |

The 2026 archive contains two report periods (2026-03-31 and 2026-06-30), so it is not a continuous quarterly panel. The HHI and effective-filer figures describe only this bounded archive snapshot.

## 3. Dominant 2026 filer: Pacer Advisors, Inc.

| Field | Result |
|---|---:|
| SEC filer CIK | 0001616667 |
| Non-option-like mismatch rows | **1,838** |
| Share of 2026 cohort | **68.07%** |
| Distinct accessions | 2 |
| Q1 amendment mismatch rows / distinct CUSIPs | 868 / 868 |
| Q2 original mismatch rows / distinct CUSIPs | 970 / 970 |
| As-filed CUSIP strings shared across both filings | 806 / 1,032 (78.10%) |
| Distinct as-filed CUSIPs | 1,032 |
| Issuer/class clusters | 1,038 |
| Filing-date range | 2026-06-18 to 2026-08-13 |
| Report periods | 2026-03-31; 2026-06-30 |

The live accession-level artifact identifies the exact per-filing counts, and the SEC filing index independently identifies both accessions as Pacer Advisors, Inc. (CIK 0001616667):

1. [Pacer 13F-HR/A, accession 0000894189-26-017939](https://www.sec.gov/Archives/edgar/data/1616667/000089418926017939/0000894189-26-017939-index.htm) — filed 2026-06-18, accepted 09:45:13 ET, report period 2026-03-31.
2. [Pacer 13F-HR, accession 0000894189-26-022265](https://www.sec.gov/Archives/edgar/data/1616667/000089418926022265/0000894189-26-022265-index.htm) — filed 2026-08-13, accepted 13:46:55 ET, report period 2026-06-30.

The accession prefix in both accessions is `0000894189`, while the actual reporting manager CIK is `0001616667`. The SEC filing index confirms the manager identity. This is why the accession prefix cannot be used as the manager identifier.

Other 2026 filers with the next-largest mismatch counts were CIK 0001034549 (120), 0001555170 (80), 0001086619 (59) and 0002056447 (38). The full top-100 filer table and top cluster tables are preserved in the artifact.

## 4. Accession prefix is not a reliable filer key

| Metric | 2018 Q1 | 2026 Jun–Aug |
|---|---:|---:|
| Mismatch rows where accession prefix equals filer CIK | 799 | 511 |
| Mismatch rows where prefix differs | 471 | 2,189 |
| Prefix-difference share | 37.09% | **81.07%** |

In particular, every one of Pacer's 1,838 mismatch rows has an accession prefix different from its actual filer CIK. The correct join is the SEC `SUBMISSION.CIK` field, corroborated for Pacer by the SEC filing index.

## 5. Interpretation and disposition

1. The 2026 mismatch cohort is highly concentrated in one actual filer, not evenly distributed across managers.
2. Cross-filer recurrence exists, but only 131 of 2,700 rows (4.85%) sit in issuer/class/CUSIP clusters that span multiple filer CIKs in this snapshot.
3. Pacer's concentration may reflect a filer-specific source, reference-data, formatting or reporting issue. This audit does not identify which mechanism caused it.
4. A check-digit-only candidate is not proof of security identity. No CUSIP is corrected, and the 1,838 Pacer rows remain quarantined.
5. The 2018 and 2026 archives are two bounded snapshots, not a complete longitudinal sample. The change in concentration must not be interpreted as a trend without more periods.

**Next gate:** retrieve the two Pacer primary information-table XMLs and compare their row counts, CUSIP mismatch counts and normalized row multisets against the corresponding SEC quarterly-dataset accessions. Inspect the amendment type for the Q1 filing. Only after that should the same attribution audit be extended to the next-largest filer clusters and the effective-dated security master.

## 6. Reproducibility and validation

- 2018 archive: 45,338,425 bytes; SHA-256 `a233fd802ed028f47743af5a82974adea2e44223ac02978bb6db4ef6e2af6cff`.
- 2026 archive: 100,719,015 bytes; SHA-256 `4db97d5652e262de51617971104e06313211de4d092e6bcb5d7bf34ee7efe054`.
- Live run [46242881276](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46242881276): both jobs succeeded; six offline tests passed; both official SEC archives downloaded and joined with zero unjoined rows and zero non-option mismatch rows with missing filer CIK.
- Artifact [15302269242](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46242881276/artifacts/15302269242), ZIP SHA-256 `0c04a89e718c9fb3faf4428b0dcf6b15959457c72ca63f1ab1a25a9811eb8295`.
- No paid data, vendor contact or quote. Data spend USD 0.

## 7. Research controls

- No candidate CUSIP applied.
- No source values changed; no rows dropped or deduplicated.
- No security master or historical F80 membership certified.
- No public-availability/PIT clock certified by this phase.
- No trading signal, return test, OOS, bootstrap or LOO result.
- Holdout untouched.
- `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.


## Phase 705 follow-up — primary XML verification completed

The next-phase check in this report is now resolved. Phase 705 downloaded both Pacer primary information-table XMLs and matched them exactly to the SEC quarterly archive on identity and full-row multisets. The Q1 amendment is confirmed as RESTATEMENT; the Q2 filing is an original. The 868 Q1 and 970 Q2 non-option-like check-digit mismatches are therefore present in the original SEC filing XMLs, not introduced by the quarterly archive parser. See [Phase 705 report](PHASE705_PACER_13F_PRIMARY_XML_CROSSCHECK_2026-11-29.md), [manifest](phase705_pacer_13f_primary_xml_crosscheck_2026-11-29.json), and [live artifact](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46243222598/artifacts/15303055962). No CUSIP correction is authorized.
