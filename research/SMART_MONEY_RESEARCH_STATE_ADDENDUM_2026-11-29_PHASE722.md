# Smart Money Research state addendum — Phase 722 (2026-11-29)

## Result

Re-fetched the 15 Phase 721-confirmed Form 4 accessions containing 25 P/A rows with `transactionDate > filing_date`. All 15 original XML hashes exactly matched Phase 721; EDGAR headers, Form type 4, issuer CIK/symbol, owner counts, P/A row counts and future-row counts passed 15/15.

- 25/25 future-dated P/A rows are present in original XML, not bulk-only artifacts.
- Gap distribution: 1–365 calendar days; median 9; p90 298; maximum 365.
- `periodOfReport`: before filing in 10/15, on filing date in 4/15, after filing in 1/15. Twenty-four future-dated rows are after `periodOfReport`; one equals it.
- Zero footnotes are attached directly to the `transactionDate` field. Future-dated rows carry 15 references on other fields.
- Keyword flags: 2 filings mention plan/10b5 context, 1 agreement/contract, 1 grant/award/exercise. No relevant remarks flags.
- `AFF10B5ONE`: absent schema in 13 filings, FALSE in 2, TRUE in 0.

Under the standard SEC Form 4 instructions and Rule 16a-3(g)(1), filings are generally due before the end of the second business day after execution. The special deemed-execution notification rule for certain plan-administered trades has a three-business-day limit relative to trade date. These rules do not, by themselves, explain 298–365 day gaps if the XML transactionDate is the execution date. We do not infer a violation or assume a future purchase; all 25 rows are quarantined from signal use pending document-level adjudication.

## Evidence

- Live run [46318921610](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46318921610), artifact [15332957070](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46318921610/artifacts/15332957070).
- Artifact ZIP SHA-256: `7b1d14e14ade3c916dcc9668c566d1f9f1f0011cd9617d4d3ef64c70c90b15a5`.
- Extracted JSON SHA-256: `6df18980e49b18749b2162470d83dd9ea270e641d18d1774918baeacfe153748`.
- Corrected offline regression [46318958777](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46318958777): 114 tests passed; live job skipped to avoid duplicate SEC requests.
- Report: [Phase 722](PHASE722_SEC_FORM4_AFTER_FILING_DATE_PRIMARY_SOURCE_SEMANTIC_ADJUDICATION_2026-11-29.md).

## Next gate

Keep the 25 rows excluded until original transaction coding, filing context and footnote/remarks semantics are adjudicated. Resolve effective-dated issuer/security/class/listing identity and historical F80 membership before constructing insider features.

No returns/alpha/OOS/bootstrap/LOO, no holdout, no signal promotion, no production change, no paid data. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen; spend USD 0.
