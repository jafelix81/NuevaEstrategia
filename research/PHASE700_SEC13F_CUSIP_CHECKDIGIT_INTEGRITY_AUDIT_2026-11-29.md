# Phase 700 — SEC 13F CUSIP check-digit integrity audit

**Date:** 2026-11-29  
**Disposition:** completed with identifier exceptions; no signal eligible  
**PR:** [#273](https://github.com/jafelix81/NuevaEstrategia/pull/273)

## Executive result

Phase 699 established that every sampled INFOTABLE row had a nonblank nine-character CUSIP-shaped value. That did not prove that the ninth character was a valid CUSIP check digit. Phase 700 applied the ANSI X9.6 modulus-10 double-add-double check-digit calculation to **5,710,005 rows** from two official SEC quarterly archives.

The audit found:

- **5,665,222** check-digit matches (99.2157% of all rows; 99.2240% of rows with a numeric check character).
- **44,307** check-digit mismatches.
- **476** non-digit check characters.
- **23,134** noncanonical case/whitespace rows.
- Zero missing CUSIPs, invalid lengths, invalid body-alphabet characters, or unjoined accession rows in these two samples.
- **931 filings** contained at least one check-digit mismatch.

No CUSIP was corrected, no row was dropped, and no mismatch was promoted to a trading feature.

## 1. Method and standard

A CUSIP is a nine-character identifier; the final character is the check digit. The audit uses the standard modulus-10 double-add-double procedure: map the first eight characters to numeric values, apply alternating 1/2 weights, sum the decimal digits of weighted products, and calculate the complement to the next multiple of ten.

The standard character mapping includes digits, A–Z and the PPN characters `*`, `@`, `#`. Input case and surrounding whitespace are normalized only for the calculation; the exact as-filed value is retained in the result and source data is never overwritten.

The audit also tracks issue-segment values 90–99 or 9A–9Y as an unclassified diagnostic pattern. We have not established the economic meaning of this pattern from an authoritative mapping and do not label it private-placement or option exposure. The audit therefore separates:
1. Explicit option-marked rows (PUTCALL populated or title class CALL/PUT/OPTION).
2. Unclassified issue-code-pattern rows (issue code 90–99 or 9A–9Y, absent an explicit option marker).
3. Other rows not explicitly option-marked and not in the unclassified issue-code-pattern bucket.

The second bucket is **not** assumed to be an option bucket. It is only a diagnostic grouping by the two-character issue segment; no standard semantics are asserted for that pattern.

References:
- CUSIP Global Services: https://www.cusip.com/
- CUSIP Global Services educational module (check digit): https://www.cusip.com/pdf/resource/CGS-Online-Learning-Module_ProcessesandProcedures.pdf
- ANSI X9.6-oriented implementation notes: https://docs.rs/cusip/latest/cusip/
- SEC Form 13F 2018 Q1 archive: https://www.sec.gov/files/structureddata/data/form-13f-data-sets/2018q1_form13f.zip
- SEC Form 13F 2026 Jun–Aug archive: https://www.sec.gov/files/datastandardsinnovation/data/form-13f-data-sets/01jun2026-31aug2026_form13f.zip

## 2. Full archive results

| Metric | 2018 Q1 | 2026 Jun–Aug |
|---|---:|---:|
| INFOTABLE rows | 1,879,731 | 3,830,274 |
| Check-digit matches | 1,864,250 | 3,800,972 |
| Check-digit mismatches | 15,224 | 29,083 |
| Non-digit check character | 257 | 219 |
| Match fraction, all rows | 99.1764% | 99.2350% |
| Match fraction, numeric check characters | 99.1900% | 99.2407% |
| Filings with one or more mismatches | 437 | 494 |
| Noncanonical case/whitespace | 16,113 | 7,021 |
| Missing / invalid length / invalid alphabet | 0 / 0 / 0 | 0 / 0 / 0 |
| Unjoined accession rows | 0 | 0 |

Combined: 5,710,005 rows, 44,307 check-digit mismatches, 476 non-digit check characters, and 23,134 noncanonical formatting rows.

## 3. Mismatches are heavily concentrated in option-marked rows

| Bucket | 2018 Q1 mismatches | 2026 Jun–Aug mismatches | Combined |
|---|---:|---:|---:|
| Explicit option marker | 13,802 | 26,190 | 39,992 |
| Unclassified issue-code pattern | 152 | 193 | 345 |
| Other / non-option-like | 1,270 | 2,700 | 3,970 |
| **Total** | **15,224** | **29,083** | **44,307** |

Explicitly option-marked rows account for **90.26%** of all check-digit mismatches. Their check-digit match rates are materially lower than the other/non-option-like bucket:

| Bucket | 2018 Q1 match rate among numeric check characters | 2026 Jun–Aug |
|---|---:|---:|
| Explicit option-marked | 84.42% | 78.95% |
| Other / non-option-like | 99.93% | 99.93% |
| Unclassified issue-code pattern | 77.61% | 58.41% |

This is a data-classification result, not evidence that every option-marked row is invalid. SEC 13F source XML itself contains option-marked records such as CUSIP 74251V902 with title class CALL and CUSIP 48019R908 in a PUTCALL Call row. These are retained in the option/unclassified issue-code-pattern buckets rather than treated as ordinary common-equity identifiers:
- https://www.sec.gov/Archives/edgar/data/1297376/000199937126018931/infotable.xml
- https://www.sec.gov/Archives/edgar/data/1571902/000114420416133706/infotable.xml

The **3,970** mismatches outside the explicit-option and unclassified issue-code-pattern buckets remain unresolved and require filing-level primary-source adjudication before they can enter a common-equity security master. Examples include 28176E109 in a row labelled Common; this is not auto-replaced with another CUSIP.

## 4. Interpretation and research disposition

The Phase 699 statement “100% CUSIP present and nine characters” remains correct as a shape/presence statistic, but it must not be described as 100% identifier validity.

For the eventual F80 holdings panel:
- Keep option-marked and unclassified issue-code-pattern rows separate from ordinary common-equity holdings.
- Do not use the check digit alone to infer the underlying issuer, share class, ticker, or option contract.
- Quarantine the 3,970 non-option-like mismatches pending raw XML and independent identifier-source adjudication.
- Preserve noncanonical source strings; any normalized lookup key must be a separate derived field with provenance.
- Require effective-dated CUSIP-to-security-class/ticker mapping and historical F80 membership before feature construction.

A valid check digit is a syntax/integrity check, not proof of the correct issuer, class, economic exposure, or PIT availability. 13F remains a delayed quarterly long-side holdings hypothesis, not institutional order flow or net exposure.

## 5. Reproducibility

- Workflow: [run 46231689110](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46231689110)
- Offline tests: **8/8 passed**.
- Live SEC archive audit: successful.
- Artifact: [phase700-sec13f-cusip-checkdigit-audit](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46231689110/artifacts/15298067791)
- Artifact ZIP SHA-256: `c4a7a5fc71b332fbb07c70ca46677e9d0b5203ef0b874c48ff0d445ee83874a0`
- 2018 ZIP SHA-256: `a233fd802ed028f47743af5a82974adea2e44223ac02978bb6db4ef6e2af6cff`
- 2026 ZIP SHA-256: `4db97d5652e262de51617971104e06313211de4d092e6bcb5d7bf34ee7efe054`
- Data spend: USD 0.

## 6. Controls

- No source CUSIP changed or repaired.
- No rows dropped.
- No strategy or production code changed.
- No signal, return/OOS, bootstrap, LOO or holdout test.
- `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.
