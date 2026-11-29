# Phase 705 — Pacer SEC 13F primary XML crosscheck

**Date:** 2026-11-29  
**Status:** primary-source verification passed for both Pacer filings  
**Workflow:** [run 46243222598](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46243222598)  
**Artifact:** [15303055962](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46243222598/artifacts/15303055962)

## Executive result

The 1,838 non-option-like CUSIP check-digit mismatch rows attributed to Pacer Advisors in Phase 704 are present in the two original SEC information-table XML files. Both raw XMLs match the SEC quarterly archive **exactly** on the full row multiset tested: CUSIP, issuer, title of class, value, share/principal amount and type, put/call, investment discretion, other-manager field and all three voting-authority fields.

This rules out the SEC quarterly-dataset ingestion/parser as the source of these specific CUSIP strings. The values are present in Pacer's as-filed primary documents. It does not identify why the filed CUSIPs fail the standard check-digit test, and it does not authorize any correction.

A second important result: the Q1 amendment is explicitly a **RESTATEMENT** (amendment number 1), not a NEW HOLDINGS supplement. Under SEC filing instructions, a restatement supersedes the original filing; a new-holdings amendment supplements it. The Q1 state must therefore replace the original Q1 filing in the holdings state machine.

## 1. Primary-source checks

| Field | Q1 amendment | Q2 original |
|---|---|---|
| Accession | 0000894189-26-017939 | 0000894189-26-022265 |
| Filer | Pacer Advisors, Inc. | Pacer Advisors, Inc. |
| Filer CIK | 0001616667 | 0001616667 |
| Form | 13F-HR/A | 13F-HR |
| Report period | 2026-03-31 | 2026-06-30 |
| SEC accepted (ET) | 2026-06-18 09:45:13 | 2026-08-13 13:46:55 |
| Amendment number/type | 1 / RESTATEMENT | Not an amendment |
| Raw information-table rows | 2,354 | 2,626 |
| Distinct as-filed CUSIPs | 2,354 | 2,614 |
| Non-option-like check-digit mismatches | **868** | **970** |
| Share of all rows | **36.87%** | **36.94%** |
| Raw-vs-bulk identity multiset | Exact | Exact |
| Raw-vs-bulk full-row multiset | **Exact** | **Exact** |

The exact full-row comparison preserves duplicate row multiplicity; it does not deduplicate positions.

## 2. CUSIP integrity breakdown

| Classification | Q1 amendment | Q2 original |
|---|---:|---:|
| CUSIP check digit matches | 1,397 | 1,553 |
| All numeric check-digit mismatches | 956 | 1,072 |
| — non-option-like mismatches | **868** | **970** |
| — explicitly option-marked mismatches | 24 | 36 |
| — unclassified 9X issue-segment mismatches | 64 | 66 |
| Non-digit check character | 1 | 1 |

The Phase 704 cohort is specifically the non-option-like mismatch subset. Option-marked and unclassified 9X rows remain separate and are not interpreted as ordinary equity identifiers.

The two filings contain 1,032 distinct non-option-like mismatch CUSIP strings in union; 806 appear in both filing-level sets (78.10% Jaccard overlap). Because both raw XML tables match the quarterly archive exactly, this repeated identifier pattern is present in the primary filings as well.

The non-option-like mismatch share is strikingly stable across the two periods: 36.87% in Q1 and 36.94% in Q2. This is consistent with a persistent filing/reference-data issue, but does not prove its root cause.

## 3. Amendment state-machine implication

The Q1 filing is explicitly `RESTATEMENT`, amendment number 1. It supersedes the original Q1 filing; it must not be added to the original portfolio as if it were a NEW HOLDINGS amendment.

The Q2 filing is an original 13F-HR. Its state is independent of the Q1 restatement and should become the next report-period state only after applying the normal public-availability clock.

The SEC EDGAR Filer Manual distinguishes these amendment semantics: restatements supersede the original, while NEW HOLDINGS amendments supplement it. See the [SEC EDGAR Filer Manual](https://www.sec.gov/files/edgar/filermanual/edgarfm-vol2-v77_30-day-draft.pdf).

## 4. Exact source documents and hashes

**Q1 amendment**
- [SEC filing index](https://www.sec.gov/Archives/edgar/data/1616667/000089418926017939/0000894189-26-017939-index.htm)
- [Primary document XML](https://www.sec.gov/Archives/edgar/data/1616667/000089418926017939/primary_doc.xml)
- [Information-table XML](https://www.sec.gov/Archives/edgar/data/1616667/000089418926017939/informationtable.xml)
- Primary XML SHA-256: `307991010320cb7377ce753dfda396334363ef6cb0f131476cf252d4629d252c`
- Information-table SHA-256: `ad9b398451461843b61e16b79b45a2310736ad60cb2c8cc717d6d8f23a8f690d`

**Q2 original**
- [SEC filing index](https://www.sec.gov/Archives/edgar/data/1616667/000089418926022265/0000894189-26-022265-index.htm)
- [Primary document XML](https://www.sec.gov/Archives/edgar/data/1616667/000089418926022265/primary_doc.xml)
- [Information-table XML](https://www.sec.gov/Archives/edgar/data/1616667/000089418926022265/information_table.xml)
- Primary XML SHA-256: `c3ac4a185fe2fd7c556be40989a3657d18afb9f600c8e533a6543c21bd0b9161`
- Information-table SHA-256: `b317edf0330766ae62cd8e2cc306fd87744f40212bb07c0f6d642c325940917e`

The 2026 Jun–Aug SEC quarterly archive used for the comparison is 100,719,015 bytes with SHA-256 `4db97d5652e262de51617971104e06313211de4d092e6bcb5d7bf34ee7efe054`.

## 5. Disposition

- Confirmed: these 1,838 non-option-like CUSIP mismatch rows are present in Pacer's primary SEC filings, not introduced by our quarterly archive parser.
- Confirmed: Q1 amendment is a RESTATEMENT and replaces the original Q1 filing.
- Not determined: why 1,032 distinct as-filed CUSIP strings fail the standard check-digit test, whether all have a correct alternative identifier, or whether any share a common upstream reference-data cause.
- No CUSIP was corrected. No row was dropped, deduplicated or reattributed.
- No historical F80 membership or PIT availability was certified.

## 6. Reproducibility and controls

- Run [46243222598](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46243222598): offline regression and bounded live primary-source crosscheck succeeded.
- Four offline tests passed.
- Artifact [15303055962](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46243222598/artifacts/15303055962), ZIP SHA-256 `d2a069560fcfe63641494e246b36ba234868010f7d385f53c69ecf1cdf4656c0`.
- Data spend USD 0; no vendor contact or quote.

No signal, return test, OOS, bootstrap, LOO or holdout result was produced. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.
