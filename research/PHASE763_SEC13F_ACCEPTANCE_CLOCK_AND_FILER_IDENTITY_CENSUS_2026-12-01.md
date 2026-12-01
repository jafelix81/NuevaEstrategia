# Phase 763 — SEC 13F acceptance-clock and filer-identity census

**Audit date:** 2026-12-01  
**Status:** **PASS_ALL_EVENTS_RECONCILED**  
**Source events:** 63 unique accessions from the append-only Phase 614 ledger

## Executive result

- 63 accession events: 35 originals, 26 amendments, and 2 notices.
- 42 unique CIK candidates queried from the SEC submissions API.
- 63/63 filer identities verified against the SEC submissions record.
- 63/63 acceptance timestamps verified against form and filing date.
- 63/63 events now have a conservative acceptance-to-first-seen or prior-poll/acceptance-to-first-seen interval.
- Acceptance timestamps verified: 63/63; filingDate/acceptance calendar relation: {'UTC_AND_ET_DATES_MATCH': 60, 'UTC_MATCH_ET_PREVIOUS_DATE': 2, 'NEITHER_DATE_MATCHES_REVIEW': 1}; relation-review flags: 1.
- 63/63 are metadata-observation eligible; **0 are research-observation or signal eligible**.

SEC submissions filingDate and acceptanceDateTime are separate official fields; their calendar dates are not required to match. UTC and ET date relationships are reported separately, and the ET clock is retained for market-session mapping.
Acceptance is a legal lower bound, not exact public receipt. The first Atom page receipt is a conservative knowledge upper bound, not exact first-public availability.

## CIK path reconciliation

The feed ledger contains 8 rows where the SEC archive path CIK differs from the first ten digits of the accession. 8 of those were uniquely resolved by the SEC submissions index.

| Accession | Atom path CIK | Accession prefix | SEC-verified filer CIK | Manager | Status |
|---|---|---|---|---|---|
| 0001062993-26-006287 | 0001318055 | 0001062993 | 0001318055 | FARMERS TRUST CO | VERIFIED_PATH_CIK_PREFIX_DIFFERS |
| 0001062993-26-006286 | 0001318055 | 0001062993 | 0001318055 | FARMERS TRUST CO | VERIFIED_PATH_CIK_PREFIX_DIFFERS |
| 0001213900-26-123876 | 0001542629 | 0001213900 | 0001542629 | Baader Bank Aktiengesellschaft | VERIFIED_PATH_CIK_PREFIX_DIFFERS |
| 0001062993-26-006245 | 0001632932 | 0001062993 | 0001632932 | Sunbelt Securities, Inc. | VERIFIED_PATH_CIK_PREFIX_DIFFERS |
| 0001172661-26-005478 | 0001810558 | 0001172661 | 0001810558 | Inspire Advisors, LLC | VERIFIED_PATH_CIK_PREFIX_DIFFERS |
| 0001085146-26-000955 | 0001274173 | 0001085146 | 0001274173 | Janus Henderson Group Ltd. | VERIFIED_PATH_CIK_PREFIX_DIFFERS |
| 0000905148-26-005157 | 0002166695 | 0000905148 | 0002166695 | Brevan Howard Private Ltd | VERIFIED_PATH_CIK_PREFIX_DIFFERS |
| 0001580642-26-007949 | 0001861796 | 0001580642 | 0001861796 | NewEdge Wealth, LLC | VERIFIED_PATH_CIK_PREFIX_DIFFERS |

## First-seen interval construction

- 34 events already had a previous-successful-poll lower bound; Phase 763 takes the later of that bound and verified SEC acceptance.
- 29 initial-baseline events had no prior poll. Their interval lower bound is verified acceptance; the upper bound remains the first recorded Atom page receipt.
- Acceptance-to-first-seen upper-bound lag: n=63, min 0.42 h (1,527 s), median 6.71 h (24,142 s), p90 44.17 h (159,022 s), max 48.26 h (173,721 s).
- Conservative knowledge-interval width: n=63, min 0.42 h (1,527 s), median 6.71 h (24,142 s), p90 44.17 h (159,022 s), max 48.26 h (173,721 s).

## Why this is not yet a trading dataset

- Manager CIK/name and EDGAR acceptance metadata are verified; no 13F information-table security identity or Official List reportability is adjudicated here.
- The Form 13F-HR/A events remain amendment-semantic unresolved; they are not assumed to be restatements or new-holdings amendments.
- The two 13F-NT events are notices, not holdings reports.
- Historical F80 membership is not required by the research design and was not tested.
- Exact first-public receipt remains uncertified; first_seen_at_utc is a conservative observation upper bound.
- No holdings feature, security master, return, alpha, OOS, bootstrap/LOO, or production change was created.

## Reproducibility

- Events CSV SHA-256: d93623daa1aee5cd40c419c8222096472e7d38bc253791f53b3060a643a1e8aa.
- Accession-observations CSV SHA-256: 60535a3c54b12d5c441fab26e3b1b0b535567c5e5e47c7831c90a3d05ed50bce.
- SEC submissions CIK requests: 42; non-404 request errors: 0; expected candidate CIK 404s: 3.
- First-seen page provenance checks passed: 63/63.

## Controls

- Raw append-only Phase 614 ledger was not edited.
- No feed updated timestamp was treated as verified public time.
- No CIK was inferred solely from accession prefix or archive path; unique SEC submissions matches control identity.
- No holdings/security identity or Official List eligibility was inferred.
- Research-observation eligible: 0; signal eligible: 0.
- No production/strategy/F80 change; data/vendor spend USD 0.

## Next gate

Parse the 61 13F-HR/13F-HR/A filings' cover pages and information tables; adjudicate amendment number/type and original/restatement/new-holdings relationships; check every raw CUSIP against the correct report-period Official List; and keep the acceptance-to-first-seen interval as a conservative knowledge clock. Only after those gates may any holdings observation enter research.
