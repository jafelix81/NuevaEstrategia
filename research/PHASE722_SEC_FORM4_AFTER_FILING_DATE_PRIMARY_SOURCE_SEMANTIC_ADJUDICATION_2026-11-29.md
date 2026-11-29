# Phase 722 — SEC Form 4 after-filing-date primary-source semantic adjudication

Date: 2026-11-29

## Disposition

**PASS — all 15 Phase 721-confirmed accessions were re-fetched, their original XML hashes reproduced, and all 25 P/A rows with transaction dates later than the filing date were re-confirmed in primary XML.** These 25 rows are quarantined from any insider signal until their date semantics and transaction circumstances are independently resolved.

This is a data-quality and event-semantics result, not evidence of illegal conduct, open-market execution, informed intent or alpha.

## Live evidence and reproducibility

- Targeted live run: [46318921610](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46318921610)
- Artifact: [15332957070](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46318921610/artifacts/15332957070)
- Artifact ZIP SHA-256: `7b1d14e14ade3c916dcc9668c566d1f9f1f0011cd9617d4d3ef64c70c90b15a5`
- Extracted JSON SHA-256: `6df18980e49b18749b2162470d83dd9ea270e641d18d1774918baeacfe153748`
- Fifteen complete submissions were re-fetched; all 15 XML hashes exactly matched Phase 721.
- All 15 EDGAR headers passed: Form type 4, accession, filed date and acceptance header checks.
- Issuer CIK, symbol, reporting-owner count, P/A row count and after-filing row count matched 15/15.
- Offline regression after removing an unused test-summary placeholder: [run 46318958777](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46318958777), 114 tests passed. The first run's offline job had one synthetic-test error (missing an unused gap-summary field); its independent live job succeeded. The corrected offline-only run passed without repeating SEC downloads.

## Results

<box/>

| Metric | Result |
|---|---:|
| Filings re-fetched and parsed | 15/15 |
| P/A rows in those filings | 41 |
| Rows with transaction date after filing date | 25/25 |
| Original XML SHA-256 matches | 15/15 |
| Form 4 headers passed | 15/15 |
| Issuer / symbol / owner-count matches | 15/15 |
| P/A and after-filing row counts matched | 15/15 |
| Footnotes attached directly to transactionDate | 0 |
| Footnote references on future-dated rows (other fields) | 15 |
| Relevant remarks keyword flags | 0 |

The 25 after-filing row gaps (transaction date minus filing date) range from **1 to 365 calendar days**: median **9 days**, p90 **298 days**, maximum **365 days**. This is not a timezone artifact: the EDGAR acceptance header was independently validated in Eastern Time for every filing.

### Period of report

- In 10/15 filings, `periodOfReport` precedes the filing date.
- In 4/15, it equals the filing date.
- In 1/15, it follows the filing date.
- Of the 25 after-filing P/A rows, 24 have transaction dates after `periodOfReport`; one equals it.

Thus `periodOfReport` does not resolve the future-dated transaction rows.

### Footnotes and 10b5-1 context

- No footnote is attached directly to the `transactionDate` field in these 25 rows.
- Other fields on future-dated rows carry 15 footnote references.
- Keyword flags across the 15 filings: two mention a plan/10b5 context, one an agreement/contract, and one a grant/award/exercise context. These categories can overlap and are not legal or economic adjudications.
- `AFF10B5ONE`: schema absent in 13 filings and explicitly FALSE in two; none is TRUE.
- No relevant remarks keyword flags were found.

These observations do not establish that the transactions were discretionary, executed on the reported future date, or exchange-traded. P-code remains open-market or private purchase, not venue proof.

## Regulatory interpretation and quarantine

The SEC Form 4 instructions and Rule 16a-3(g)(1) state the standard requirement to file before the end of the second business day following execution. Rule 16a-3(g)(2)–(4) provides a deemed-execution rule for certain plan-administered transactions based on notification, with a three-business-day limit relative to trade date. Those provisions do not, by themselves, explain gaps of 298–365 calendar days if the XML transactionDate is interpreted as the execution date.

Official references:
- [SEC Form 4 and General Instructions](https://www.sec.gov/about/forms/form4.pdf)
- [17 CFR § 240.16a-3](https://www.ecfr.gov/current/title-17/chapter-II/part-240/section-240.16a-3)
- [SEC Section 16 interpretations, including Form 4 Item 3 / transaction-date guidance](https://www.sec.gov/rules-regulations/staff-guidance/corporation-finance-interpretations/exchange-act-section-16-related-rules-forms)

We do not infer a violation. Potential explanations (future contractual/private purchase, delayed/voluntary reporting, unusual reporting mechanics, or data-field semantics) remain hypotheses. The evidence is insufficient to classify these 25 rows as executed purchases. **All 25 rows remain excluded from any signal candidate pending document-level adjudication.**

## Guardrails

- No transaction dates are used as public-availability timestamps.
- EDGAR acceptance is not treated as exact first-public receipt.
- Footnote/remarks keyword flags are not treated as truth, intent or transaction venue.
- No owner names, raw XML, footnote IDs/text, transaction values, shares or prices are persisted.
- No returns, alpha, chronological OOS, bootstrap/LOO or holdout test was run.
- No signal promoted, no production change, no paid data; spend USD 0.
- `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.

## Next gate

Do not expand these cases into the insider panel yet. Inspect the 15 primary documents and associated transaction coding/remarks/filing context with a more specific adjudication rubric, then resolve effective-dated issuer/security/class/listing identity and historical F80 membership. Only fully classified, point-in-time-available events may enter a later feature test against frozen LTM/F80.
