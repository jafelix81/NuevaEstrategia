# Phase 713 — SEC Form 4 six-quarter bulk-history feasibility and integrity audit

**Date:** 2026-11-29  
**Status:** <badge>Core cohort integrity passed; auxiliary signer table quarantined</badge>  
**Live run:** [46262970650](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46262970650)  
**PR regression:** [46262976068](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46262976068)  
**Artifact:** [15310738607](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46262970650/artifacts/15310738607)

## Executive result

Downloaded six official SEC quarterly ZIPs totaling **72,767,570 bytes**. All six passed ZIP integrity and the core Form 4 cohort's schema, primary-key and accession-join checks.

The sample contains **42,944 original Form 4 Table-I P/A transaction rows across 22,943 accessions**. The 2012Q1 and 2026Q3 broad-cohort counts exactly reproduce Phase 271's prior anchors (6,702 and 5,007), providing an independent source/parser reconciliation.

This is a meaningful source-feasibility pass, not evidence of alpha. The SEC bulk archive is suitable for expanding a historical candidate census, but it is not itself a point-in-time feed.

## Stratified sample

| Quarter | ZIP MB | Original Form 4 P/A rows | Accessions | Static F80 exact-symbol rows | Multi-owner candidate accessions | AFF10B5ONE candidate accessions | OWNER_SIGNATURE duplicate-key rows |
|---|---:|---:|---:|---:|---:|---|---:|
| 2006Q1 | 17.31 | 12,786 | 5,292 | 194 | 381 | Schema absent: 5,292 unknown | 499 |
| 2012Q1 | 14.22 | 6,702 | 3,830 | 63 | 373 | Schema absent: 3,830 unknown | 204 |
| 2023Q1 | 13.88 | 5,989 | 3,416 | 179 | 373 | 2,803 blank; 608 false; 5 true | 111 |
| 2023Q2 | 10.74 | 7,980 | 4,582 | 201 | 449 | 4,460 false; 122 true | 97 |
| 2025Q3 | 7.96 | 4,480 | 2,725 | 102 | 250 | 2,618 false; 107 true | 187 |
| 2026Q3 | 8.66 | 5,007 | 3,098 | 339 | 221 | 3,016 false; 82 true | 9 |
| **Total** | **72.77** | **42,944** | **22,943** | **1,078** | **2,047** | — | **1,107** |

The exact-symbol intersection with the immutable 335-ticker snapshot is 1,078/42,944 rows (**2.51%**). This is only a static coverage diagnostic. It is not historical F80 membership and must not be used as a historical-universe backtest.

There are 2,047 multi-owner accessions among 22,943 candidate accessions (**8.92%**). All candidate accessions have at least one reporting-owner row, but the flattened NONDERIV_TRANS table has no RPTOWNERCIK transaction-level key. An accession-only join would create a many-to-many attribution error. Multi-owner transactions therefore remain unassigned until original filing evidence supports a defensible mapping.

## Cohort definition and interpretation

The measured cohort is:

- SUBMISSION.DOCUMENT_TYPE = `4` (original Form 4 only; `4/A` excluded);
- NONDERIV_TRANS.TRANS_FORM_TYPE = `4`;
- TRANS_CODE = `P`;
- TRANS_ACQUIRED_DISP_CD = `A`.

SEC transaction code **P means open-market OR private purchase**. It does not identify the execution venue and does not prove discretionary intent. The broad P/A cohort is therefore not an open-market-insider signal. Footnotes must be parsed and adjudicated before a higher-specificity screen is promoted.

## Integrity findings

**Core cohort tables passed in all six archives:**

- SUBMISSION: no duplicate accession keys, missing primary-key fields or child-accession orphans.
- REPORTINGOWNER: no duplicate accession/owner keys, missing primary-key fields or orphan accessions.
- NONDERIV_TRANS: no duplicate accession/transaction keys, missing primary-key fields or orphan accessions.
- All child-table accessions joined to SUBMISSION.
- **21,893 distinct candidate transaction-footnote references; zero unresolved references.**

**Auxiliary exception — OWNER_SIGNATURE:**

The documented `(ACCESSION_NUMBER, OWNERSIGNATURENAME)` key repeats in all six archives: **1,107 duplicate-key rows across 395 accessions**. Of the repeated key groups, 31 contain multiple signature dates and 386 contain a single observed signature date. The current audit does not infer whether those rows are duplicate signatures, repeated signer records or a source-flattening artifact. OWNER_SIGNATURE is quarantined for signer-level research until separately adjudicated; its issue does not invalidate the core SUBMISSION/REPORTINGOWNER/NONDERIV_TRANS candidate census.

No other table-key warnings were found in the six samples. Auxiliary key warnings are retained rather than hidden.

## AFF10B5ONE and the 2023 boundary

The AFF10B5ONE field is absent from the 2006Q1 and 2012Q1 archive schemas; all those observations are **unknown**, not false.

The field is present in the 2023Q1, 2023Q2, 2025Q3 and 2026Q3 extracts. In 2023Q1, 2,803 candidate accessions are blank and remain unknown. From 2023Q2 onward in this sample, values are populated as true/false.

The SEC required Section 16 filers to comply with the amended Forms 4/5 checkbox for beneficial-ownership reports filed on or after **2023-04-01**. SEC's July 2025 update to the 2023–2025 bulk archives added the AFF10B5ONE field. The field is a filing-level disclosure; a blank is not false, and a false checkbox does not prove that trading was discretionary or outside every other written arrangement.

## Point-in-time and identity limits

The flattened SUBMISSION table supplies a filing date but not the exact EDGAR ACCEPTANCE-DATETIME. The archive publication/update date is not the event's knowledge time. For PIT work, accession-level acceptance must be recovered from the original EDGAR submission header/index and a conservative first-public-receipt clock must be established.

The bulk tables do not provide a complete effective-dated security-class identifier for each transaction. ISSUERTRADINGSYMBOL and SECURITY_TITLE are not a permanent, historical security master. The static 335-symbol overlap does not prove historical F80 membership.

No original XML was downloaded in this phase, no owner-to-transaction mapping was certified, and no returns or signal tests were run.

## Decision

**Promote the SEC Form 3/4/5 quarterly bulk archives to a historical candidate-census source, not to a PIT signal source.** The core P/A cohort is structurally usable across the six samples. OWNER_SIGNATURE remains quarantined for signer-level attribution.

Next steps:
1. Expand the same metadata-only audit from six stratified quarters to all SEC-listed quarters (2006Q1–2026Q3) before committing to a full backfill.
2. Build an effective-dated issuer/security-class master and distinguish common stock, ADRs, preferreds, derivatives and other titles.
3. Retrieve original filing headers for acceptance timestamps and certify first-public availability.
4. Resolve single-owner versus multi-owner accessions and parse transaction footnotes for open-market/private, compensation, tax, gifts and plan language.
5. Only then build a high-specificity insider-purchase event panel and compare it with frozen LTM/F80 under identical costs, chronological OOS, bootstrap/LOO and untouched holdout discipline.

No minimum or maximum holding period is imposed. No signal was promoted, no production code changed, no paid data was purchased, and data spend remains USD 0.

## Sources

- [SEC Insider Transactions Data Sets](https://www.sec.gov/data-research/sec-markets-data/insider-transactions-data-sets)
- [SEC Insider Transactions Data Sets readme](https://www.sec.gov/files/insider_transactions_readme.pdf)
- [SEC: Modernizing Rule 10b5-1 Insider Trading Plans](https://www.sec.gov/newsroom/modernizing-rule-10b5-1-insider-trading-plans)
- [SEC: Insider Trading Arrangements and Related Disclosures — compliance guide](https://www.sec.gov/resources-small-businesses/small-business-compliance-guides/insider-trading-arrangements-and-related-disclosures)

The machine-readable aggregate manifest is `research/phase713_sec_form4_bulk_six_quarter_audit_2026-11-29.json`. The GitHub Actions artifact contains the exact archive hashes and aggregate audit output; no raw ZIP or transaction rows are committed.
