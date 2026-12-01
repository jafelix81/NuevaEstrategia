# Phase 774 — SEC 13F cover/table value-mismatch source adjudication

Status: PASS_SIX_SOURCE_HASHES_AND_ROW_VINTAGES_REPRODUCED

## Result

- Six filings were independently re-fetched from SEC Archives.
- All six primary-document and Information Table SHA-256 hashes match Phase 765.
- All six ordered Information Table row sets match the immutable Phase 765 holdings rows.
- No value mismatch was silently corrected, scaled, or promoted.

| Manager | Rows / declared | Cover value (USD) | Table sum (USD) | Delta (USD) | Rounding sensitivity | Disposition |
|---|---:|---:|---:|---:|---|---|
| NORTH STAR ASSET MANAGEMENT INC | 483 / 483 | 2,672,522,886 | 2,677,302,289 | +4,779,403 | EXCEEDS_INDEPENDENT_ROUNDING_BOUND (bound 242.0) | Value-weight quarantine |
| Revere Asset Management, Inc | 42 / 42 | 331,079,388 | 331,579,638 | +500,250 | EXCEEDS_INDEPENDENT_ROUNDING_BOUND (bound 21.5) | Value-weight quarantine |
| Front Row Advisors LLC | 571 / 570 | 344,662,528 | 344,662,538 | +10 | WITHIN_INDEPENDENT_ROUNDING_BOUND_NOT_PROOF (bound 286.0) | Entry-count quarantine remains |
| VESTOR CAPITAL, LLC | 194 / 198 | 1,618,757 | 1,618,417 | -340 | EXCEEDS_INDEPENDENT_ROUNDING_BOUND (bound 97.5) | Entry-count and value quarantine |
| WELLINGTON MANAGEMENT GROUP LLP | 7,574 / 7,574 | 564,206,148,900 | 564,206,148,899 | -1 | WITHIN_INDEPENDENT_ROUNDING_BOUND_NOT_PROOF (bound 3787.5) | Duplicate-key quarantine remains |
| Core Capital Management & Research, inc. | 207 / 207 | 175,139,776 | 175,139,771 | -5 | WITHIN_INDEPENDENT_ROUNDING_BOUND_NOT_PROOF (bound 104.0) | Value-weight quarantine remains |

## Interpretation

SEC Form 13F Special Instruction 6(c) describes the Summary Page value total as the aggregate fair market value, i.e. the total for Column 4; Special Instruction 8 requires individual Information Table values to be rounded to the nearest dollar. The n/2 + 0.5 dollar bound is only a sensitivity diagnostic for independent rounding of rows and aggregate. It is not an SEC-approved tolerance and does not override the Summary Page total instruction.

- North Star, Revere and Vestor exceed the sensitivity bound; their source-level cause remains unresolved.
- Front Row, Wellington and Core Capital fall within the sensitivity bound, but none is promoted.
- Front Row and Vestor retain entry-count quarantines.
- Wellington retains four duplicate-key groups/eight excess keys; no exact duplicate full rows were found.
- North Star and Revere remain excluded from value-weight/portfolio-denominator features.
- Core Capital remains excluded from value-weight features until an exact-vs-tolerance policy is independently approved.

## Additional row-integrity checks

- North Star: no duplicate keys or exact duplicate rows; one zero-value MARYJANE GROUP row (CUSIP 57388Q104), 2,649,998 shares.
- Revere: no duplicate keys or exact duplicate rows.
- Front Row: 571 rows vs 570 declared; no duplicate keys or exact duplicate rows.
- Vestor: 194 rows vs 198 declared; no duplicate keys or exact duplicate rows.
- Wellington: four duplicate-key groups/eight excess keys, but zero exact duplicate full rows.
- Core Capital: no duplicate keys or exact duplicate rows.

## Reproducibility and controls

- Source hashes and ordered row fields are checked against the frozen Phase 765 manifest.
- No row deletion, deduplication, CUSIP repair, value scaling, value correction, or quarantine promotion occurs.
- Public availability remains uncertified; signal eligibility remains zero.
- No prices, returns, alpha, chronological OOS, bootstrap, LOO, or production tests are performed.
- Paid data spend: USD 0.

## Primary sources

- [SEC Form 13F](https://www.sec.gov/about/forms/form13f.pdf) — Special Instructions 6(c) and 8.
- [SEC Form 13F XML technical specifications](https://www.sec.gov/submit-filings/technical-specifications).
- [SEC Form 13F FAQ](https://www.sec.gov/rules-regulations/staff-guidance/frequently-asked-questions-about-form-13f).

## Filing-level source evidence

- [NORTH STAR ASSET MANAGEMENT INC — 0001056559-26-000004](https://www.sec.gov/Archives/edgar/data/1056559/000105655926000004/0001056559-26-000004-index.htm)
  - Primary SHA-256: a791ef7b29f1edec685040b16dc8b67b4e0643d7852112431c034bbe33e0de16
  - Information Table SHA-256: b713f1de34e77aedba01c8fce5c133e8f1c7a8960b765c208503d2168076b629
- [Revere Asset Management, Inc — 0001849529-26-000017](https://www.sec.gov/Archives/edgar/data/1849529/000184952926000017/0001849529-26-000017-index.htm)
  - Primary SHA-256: d08f28fd9d12381b7cc7fdbc348f958c3886e50a58809b85cc333549e0d7dfe9
  - Information Table SHA-256: 09fc4bb310d08bd9281cef6a43050d2d1865d108514c16bf682f212eb02a3bb1
- [Front Row Advisors LLC — 0001729254-26-000004](https://www.sec.gov/Archives/edgar/data/1729254/000172925426000004/0001729254-26-000004-index.htm)
  - Primary SHA-256: b404b75843c899f2a1e0c1ecbd11f0debb640d4ccd9bd38bf7e2d1d8ad17ffa7
  - Information Table SHA-256: ae38e78e93e0ee9206f8d854cbce0954ae8d3f507a61d9f3d1654bf8bb5541d6
- [VESTOR CAPITAL, LLC — 0001132699-26-000008](https://www.sec.gov/Archives/edgar/data/1132699/000113269926000008/0001132699-26-000008-index.htm)
  - Primary SHA-256: 299340f8a62fbe5ad88fb8b751317b923270b7e7e8bb8a347b185e4f4cf42e2c
  - Information Table SHA-256: d877188c156e41661c3e8d3a37a149723aee029bc958e191cce5a3570fb20b7d
- [WELLINGTON MANAGEMENT GROUP LLP — 0000902219-26-000399](https://www.sec.gov/Archives/edgar/data/902219/000090221926000399/0000902219-26-000399-index.htm)
  - Primary SHA-256: dd53d3b41557a7ff63b63d4e435395a0eee3247a55e7e6bc376741ea5007c3f2
  - Information Table SHA-256: 0144b2776b43bc838c621cdf49108ac716dfaf1da1cda666216cfc5479abfe62
- [Core Capital Management & Research, inc. — 0001781919-26-000007](https://www.sec.gov/Archives/edgar/data/1781919/000178191926000007/0001781919-26-000007-index.htm)
  - Primary SHA-256: 10abbdaaa18f3b38dc4dcc67b529990b5d3cc0b94f186c313fda3f0449e0cdf5
  - Information Table SHA-256: 0b8d56a365fed66ae8acb3d7ea700c6b90e18299192b5ae9c088537d7da4f312
