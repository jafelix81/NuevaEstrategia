# Phase 708 — SEC N-PORT non-US ISIN/NSIN crosswalk adjudication for Pacer 13F

**Date:** 2026-11-29  
**Status:** 62 unique as-filed identifiers receive strong cross-source NSIN/ISIN corroboration; no source values changed  
**Parent work:** Phase 707, PR #280 (still draft)  
**Phase 707 live run:** [46250607047](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46250607047)  
**Phase 707 artifact:** [15305791684](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46250607047/artifacts/15305791684)

## Executive result

A deterministic offline re-analysis of the full Phase 707 artifact found **62 distinct Pacer 13F column-3 values** that exactly equal the nine-character NSIN component ('ISIN[2:11]') of a valid, non-US ISIN observed in an SEC N-PORT holding with an exact normalized issuer-name match.

Those 62 unique identifiers appear in **64 issuer/class clusters** and account for **114 Pacer 13F rows** in the 2026Q3 N-PORT snapshot (report date 2026-06-30). All 62 observed ISINs pass the ISO 6166/Luhn check digit. The 62 identifiers map one-to-one to 62 ISINs across the tested snapshots; no conflicting ISIN mapping was found.

This is a materially different explanation from a bad CUSIP check digit. For these cases, the 13F field value appears to be the NSIN portion of a non-US ISIN, not a CUSIP whose final digit should be repaired. The values remain exactly as filed; the crosswalk is a candidate identity link, not an authorized CUSIP correction.

## 1. Results

| Measure | Result |
|---|---:|
| Pacer non-option-like mismatch cohort | 1,838 rows |
| Distinct as-filed identifiers | 1,032 |
| Issuer/class clusters | 1,038 |
| Exact non-US ISIN/NSIN matches | **62 unique identifiers** |
| Matched issuer/class clusters | **64** |
| Pacer rows represented in 2026Q3 snapshot | **114** |
| Remaining unexplained identifiers | 970 |
| Remaining issuer/class clusters (2026Q3) | 974 |
| Remaining Pacer rows (2026Q3) | 1,724 |

### Snapshot persistence

| N-PORT archive label | Actual report date | Unique identifiers | Issuer/class clusters | Pacer rows represented |
|---|---|---:|---:|---:|
| 2019Q4 | 2019-09-30 | 51 | 53 | 92 |
| 2023Q4 | 2023-09-30 | 56 | 58 | 102 |
| 2026Q3 | 2026-06-30 | 62 | 64 | 114 |

Of the 62 unique identifiers, 51 were observed in all three snapshots, 5 in two snapshots, and 6 in one snapshot only.

### ISIN country prefixes

| Prefix | Unique identifiers |
|---|---:|
| GB | 56 |
| IE | 3 |
| JE | 2 |
| IM | 1 |

Two identifiers have two distinct 13F title-of-class labels but the same ISIN: Compass Group ('00BD6K457') and InterContinental Hotels Group ('00BHJYC05'). Both label variants are preserved as separate issuer/class clusters; neither is deduplicated.

## 2. Why the check-digit interpretation changes

ISO 6166 defines an ISIN as a two-character country prefix, a nine-character NSIN, and a final check digit. ANNA explains that the nine-character national identifier may be zero-padded when the national number is shorter. For example:

- 13F column-3 value: '000182663'
- N-PORT ISIN: 'GB0001826634'
- ISIN country prefix: 'GB'
- NSIN component ('ISIN[2:11]'): '000182663'
- ISIN check digit: '4' (valid)

The same exact relationship was found for all 62 identifiers.

Official references:
- [ISO TC68 — What is ISIN?](https://committee.iso.org/sites/tc68/home/articles/content-left-area/articles/what-is-isin.html)
- [ANNA — Identifiers and ISIN structure](https://anna-web.org/identifiers/)

This does **not** establish that the 13F column-3 value is a valid CUSIP. The SEC Form 13F instructions specify a nine-digit CUSIP in Column 3. The correct disposition is therefore 'NON_US_ISIN_NSIN_CANDIDATE', not 'CUSIP_REPAIRED'.

- [SEC Form 13F](https://www.sec.gov/pdf/form13f.pdf)

Form N-PORT asks for CUSIP 'if any' and requires at least one of ISIN, ticker, or another identifier. Thus an ISIN may be present even when the N-PORT CUSIP field is blank or unavailable.

- [SEC Form N-PORT](https://www.sec.gov/about/forms/formn-port.pdf)

The Phase 707 exact-title comparison is not an appropriate rejection criterion: Form 13F 'TITLEOFCLASS' and Form N-PORT 'ISSUER_TITLE' are different fields. N-PORT defines the latter as the title of the issue or description of the investment. This phase therefore requires exact normalized issuer-name agreement plus the exact NSIN-to-ISIN component match; it does not require the two title fields to be text-identical.

## 3. Source and reproducibility

The Phase 707 artifact is the input to this offline transformation.

- Artifact ID: '15305791684'
- Artifact ZIP SHA-256: 'b717566a1100e5de176463761cd7460487eed0acc843c1e9781baab3cb687d2a'
- 'summary.json' SHA-256: '1854cab97a9864a856e768149af05584450575f2b4161870b859d5b4028c31ca'
- Pacer 13F archive SHA-256: '4db97d5652e262de51617971104e06313211de4d092e6bcb5d7bf34ee7efe054'
- N-PORT 2019Q4 archive SHA-256: 'f8e10bce83ac2251bcdb80111faa362b7c2b1ffb6581513e11559af0eac31390'
- N-PORT 2023Q4 archive SHA-256: '238ca64537a7b6febcb7adbc444645db7a847cdf1bd7579eb8372f2ae29f1c55'
- N-PORT 2026Q3 archive SHA-256: '2f5ee059234d2e28f16d0451d9fcb405aab3dad5d92cded74c8ea9ffc4b66c38'

Reproducible files:
- [Phase 708 script](phase708_nport_isin_nsin_crosswalk.py)
- [17 offline tests](test_phase708_nport_isin_nsin_crosswalk.py)
- [64-row issuer/class crosswalk CSV](phase708_pacer_isin_nsin_crosswalk_2026-11-29.csv)
- [Phase 708 summary manifest](phase708_nport_isin_nsin_pacer_crosswalk_2026-11-29.json)

The script consumes the Phase 707 'summary.json' artifact and can enforce its expected SHA-256. It does not redownload SEC data or infer any ticker.

## 4. Limitations and disposition

- The 62 matches are strong identity candidates because the as-filed value equals a valid non-US ISIN's NSIN and the N-PORT issuer name matches exactly. They are not a blanket authorization to rewrite 13F values or to treat NSIN as CUSIP.
- The other 970 distinct values remain unexplained by this specific NSIN test. Do not assume they are all errors or all foreign identifiers.
- N-PORT data sets are updated quarterly and include only filings disseminated by the Commission. They are not a continuous monthly public tape. Filing date alone is not the complete first-public-availability clock.
- The three snapshots are sparse identity checks, not a continuous panel. The 2026Q3 snapshot's report date is 2026-06-30; it must not be backdated to earlier Pacer filing dates.
- No effective-dated ticker/listing mapping, corporate-action history, historical F80 membership, or PIT availability was certified.
- No holdings signal, return test, alpha, OOS, bootstrap, LOO, or holdout test was run.

Official N-PORT data-set scope and dissemination caveat: [SEC Form N-PORT Data Sets](https://www.sec.gov/data-research/sec-markets-data/form-n-port-data-sets).

## 5. Research decision and next gates

**Promote to a high-confidence alternative-identifier candidate queue:** the 62 exact NSIN/ISIN matches.

**Do not promote:** any check-digit-only correction, ticker mapping, security-master row, or trading signal.

Next:
1. Extend the same NSIN/ISIN test to the full Pacer cohort and then other filer cohorts with repeated non-option-like mismatches.
2. Validate issuer, issue/class, ISIN, LEI and listing context independently for each candidate; preserve the raw 13F value.
3. Establish effective dates and public-availability timestamps for each crosswalk observation.
4. Resolve the remaining 970 identifiers before reconstructing Pacer holdings or joining to historical F80 membership.
5. Keep the previously killed N-PORT share-balance-growth and amendment-delta hypotheses killed; this is an identity-data improvement, not a reason to reopen them.

No source value changed. No CUSIP correction applied. No data spend. 'F80_TOP20_PARTIAL50_BASELINE_C20' remains frozen.


## Superseding eligibility result — Phase 709

Phase 709 screened all 62 unique NSIN/ISIN crosswalk identifiers against the SEC 2026Q1, 2026Q2 and 2026Q3 Official Lists. All 62 were absent from each list (0/62 present). Under the SEC Form 13F FAQ, securities not on the Official List should not be reported. The Phase 708 matches therefore remain useful for identifying the likely foreign security represented by the raw value, but they are **not eligible Section 13(f) securities as filed**. Quarantine the 62 identifiers / 64 issuer-class clusters / 114 Pacer rows from Section 13(f) institutional-position features. See [Phase 709 report](PHASE709_SEC_13F_OFFICIAL_LIST_ELIGIBILITY_AUDIT_2026-11-29.md) and its reproducible manifest.
