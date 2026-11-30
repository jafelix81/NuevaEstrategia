# Phase 733 — SEC Form 4 historical stratified primary-source footnote adjudication

**Audit date:** 2026-11-30  
**Base main HEAD:** \`954fc41acab845d08ce7b899efa9485c971509db\`  
**Status:** implementation and live sample in progress; no return test or signal.

## 1. Preflight

Reviewed the latest 100 GitHub Actions runs, open PRs, branches, recent commits, Phase 732 jobs/artifacts, and the current Smart Money Research state before starting.

- Latest 100 Actions runs: 100 completed; 76 success, 16 failure and 8 cancelled. No queued or in-progress run was present.
- Latest main commit: \`954fc41acab845d08ce7b899efa9485c971509db\`, Phase 732 integration.
- PR #297 is closed and merged. Its latest Phase 732 workflow [46355050133](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46355050133) had one offline job, which passed. It did not make live SEC requests.
- The Phase 732 artifact [15347567503](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46355050133/artifacts/15347567503) is unexpired.
- The scheduled Form 144 run [46344136638](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46344136638) completed both offline and live jobs successfully; its first-seen and reconciliation artifacts are unexpired.
- There were 87 open PRs at preflight. PR #280 remains draft and is substantially behind main; it was not rebased or merged.
- No workflow was running, rerun, dispatched or duplicated.

## 2. Research question

Phase 717 found 11,333 row-level open-market keyword mentions across 83 SEC quarterly archives, but explicitly did not interpret those mentions as execution venue, polarity, intent or truth. Phase 732 then found one ACON issuer-date cluster whose two original Form 4 footnotes state that the shares were purchased on the public market; HOS and PRE remained venue-unresolved.

Phase 733 asks whether a deterministic, stratified sample of historical bulk-data classifications can be reconciled against the original SEC Form 4 XML. It is a source-semantics and identity audit, not a return study.

## 3. Frozen sample design

The audit uses 12 quarterly archives selected across the full 2006Q1–2026Q3 history:

\`2006Q1, 2007Q4, 2009Q3, 2011Q2, 2013Q1, 2014Q4, 2016Q3, 2018Q2, 2020Q1, 2021Q4, 2023Q3, 2026Q3\`.

Each selected archive must match its exact Phase 714 SHA-256 and pass the Phase 713 core-integrity gate. The source list itself must still contain all 83 expected quarters.

At most one accession per quarter is selected from each of nine predeclared transaction-footnote buckets: explicit buy/open-market wording, private purchase context, mixed/ambiguous wording, ambiguous market mention, buy wording without venue, sale/disposal context, other transaction footnote, no transaction-field footnote reference, and unresolved/ambiguous reference. Selection is deterministic by SHA-256 rank and avoids selecting the same issuer twice within a quarter. Maximum sample: 108 filings.

For each selected accession, the live job retrieves the original SEC complete submission and compares:
- accession and issuer CIK;
- original Form 4 P/A transaction-row count;
- transaction-field footnote ID set;
- normalized footnote-text SHA-256 by ID;
- semantic bucket derived independently from the bulk data and primary XML.

No raw XML, raw footnote text, reporting-owner names, or row-level personal details are persisted.

The offline implementation reuses the Phase 717 SEC date parser so bulk `DD-MON-YYYY` transaction dates and XML ISO dates are compared in the same normalized form. It also compares the exact transaction-field/footnote-ID pair set, not only the accession-level footnote-ID union.

## 4. Classification discipline

A Form 4 code P is not treated as proof of open-market execution; it can include private purchases. A high-specificity candidate requires a transaction-field footnote reference and explicit purchase/acquisition wording linked to an open/public-market phrase, without conflicting sale/private wording. Rule 10b5-1 context is retained as a separate flag, not treated as proof of discretion.

Weighted-average price disclosures alone remain \`BUY_WITHOUT_VENUE\`. Ownership-nature references are not treated as transaction-field footnotes. Conflicting, negated, missing or ambiguous evidence is quarantined.

## 5. Point-in-time and universe limits

The historical SEC archive provides filing dates, not a complete first-public-receipt history. This sample does not certify historical public availability. Acceptance, filing date, archive publication or current retrieval time will not be substituted for a historical first-seen timestamp.

The static 335-symbol comparison file is used only by the existing archive integrity routine; it is not historical F80 membership. Security-class identity, historical F80 membership and transaction-to-individual-owner attribution remain unverified.

## 6. Acceptance criteria

- All 12 selected archives match the immutable Phase 714 hash catalog.
- All selected archives pass the core archive-integrity gate.
- Every selected accession receives either a primary-source reconciliation status or an explicit retrieval/parse failure.
- Any row-count, issuer, reference-set, text-hash or semantic-bucket discrepancy is retained as a quarantine, not silently corrected.
- No raw footnote text or owner names are written to the artifact.
- Offline regression tests cover polarity, venue ambiguity, plan context, XML parsing, deterministic sampling and guardrails.

## 7. First live sample — preliminary result

The first live sample completed on [GitHub Actions run 46361910482](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46361910482). Its metadata-only artifact is [15350213945](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46361910482/artifacts/15350213945), ZIP SHA-256 `93fc7b39e0c8f8025404664ae39a6921809850da477ac0215b0c238776bf33ab`.

- All 12 selected archives matched Phase 714 SHA-256 and passed core archive integrity (with auxiliary warnings).
- The 12 archives contained 58,075 original Form 4 P/A accessions and 114,704 P/A rows in total.
- The deterministic stratified sample selected 75 filings across 70 issuer CIKs.
- All 75 original submissions were retrieved and parsed.
- 73/75 (97.3%) matched the bulk data exactly on issuer, accession, P/A row count, transaction-date set, transaction-field/footnote-ID pairs and normalized footnote-text hashes.
- The two remaining cases matched all source fields and text hashes but differed in semantic bucket only. Inspection of the audit logic showed that the bulk side classified and aggregated footnotes per transaction row, while the primary XML side initially classified all P/A-row footnotes together at accession level. This was an aggregation mismatch in our classifier, not evidence of a bulk/XML source discrepancy.
- Twelve sampled filings contained explicit buy/open-market wording and reconciled exactly; they represent 14 distinct issuer/transaction-date bucket events because some filings contain more than one P/A transaction date. This is a stratified sample, not a prevalence estimate.

The implementation has now been corrected to classify primary XML footnotes per P/A transaction row and compare the row-bucket counts as well as the filing-level bucket. A second live pass will verify whether the two semantic-only quarantines disappear. No return data was accessed.

## 8. Research disposition

No prices or forward returns are accessed. No event study, alpha, chronological OOS, bootstrap/LOO or holdout test is performed. No signal is promoted. No production, universe, exposure, cost, parameter, capital or holding-period change is permitted.

\`F80_TOP20_PARTIAL50_BASELINE_C20\` remains frozen. Data spend is USD 0.


**Pre-live validation:** [GitHub Actions run 46361852628](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46361852628) passed the complete offline regression suite after correcting the pinned Phase 714 census filename. The live job is now being launched against the same frozen inputs; no duplicate live job is active.


**Row-level classifier correction:** offline regression passed in [run 46362524049](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46362524049). The primary XML parser now classifies each P/A transaction row separately, aggregates row buckets using the same conservative rule as the bulk side, and compares row-bucket counts. The second live sample is being launched against the same 12 frozen archives and deterministic sample design; no earlier live job remains active.


## 9. Final live result — row-level primary-source reconciliation passed

**Integration:** [PR #298 — merged](https://github.com/jafelix81/NuevaEstrategia/pull/298) at 2026-11-30 05:58:50 UTC; squash merge commit 2c5b30ad0d52778e62ca4f415ad2694a138d9dbb. PR regression runs [46363122390](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46363122390), [46363122368](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46363122368) and [46363122350](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46363122350) all passed.

The corrected second live pass completed successfully:

- [GitHub Actions run 46362566153](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46362566153)
- [Metadata-only artifact 15351322192](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46362566153/artifacts/15351322192)
- Artifact ZIP SHA-256: \`d6c479573958c519024ded421f6829adc7834fa8584a9f69ecaa5416d68bcc7e\`
- Offline regression: 62/62 tests passed, including Phase 713, 714, 717 and the Phase 733 suite.

### Historical coverage and primary-source reconciliation

| Measure | Result |
|---|---:|
| Quarterly archives sampled | 12 / 83 |
| Date span | 2006Q1–2026Q3 |
| Compressed archive bytes | 136,802,670 |
| Archive hashes matching Phase 714 | 12 / 12 |
| Core archive integrity | 12 / 12 passed |
| Original Form 4 P/A accessions in sampled quarters | 58,075 |
| Original Form 4 P/A transaction rows | 114,704 |
| Stratified original filings selected | 75 |
| Distinct issuer CIKs in selected sample | 70 |
| Original submissions retrieved and parsed | 75 / 75 |
| Bulk/primary exact reconciliations | **75 / 75** |
| Source, reference, text-hash or row-bucket discrepancies | **0** |
| Fetch/parse failures | 0 |

Exact reconciliation now covers issuer CIK, accession header where present, P/A row count, normalized transaction-date set, transaction-field/footnote-ID pair set, normalized footnote-text SHA-256 by ID, per-transaction-row semantic bucket counts and filing-level aggregate bucket.

The first pass had 73/75 exact matches because the primary-XML side initially aggregated all P/A footnotes at accession level while the bulk side classified each transaction row before aggregation. Both residual cases matched on issuer, rows, dates, field/reference pairs and footnote text hashes. After aligning the primary parser to the same row-level aggregation, the second pass reconciled 75/75. This was a classifier aggregation defect, not a bulk-versus-XML source discrepancy.

### What the lexical buckets do and do not show

Across the 58,075 P/A accessions in the 12 selected quarters, the field-specific bulk classifier produced:

| Filing bucket | Count |
|---|---:|
| Explicit buy/open-market phrase candidate | 740 |
| Buy wording without venue | 9,397 |
| Private-purchase context | 183 |
| Mixed/ambiguous context | 884 |
| Market mention ambiguous | 2 |
| Sale/disposal context | 4 |
| Other transaction footnote | 3,965 |
| No transaction-field footnote reference | 42,900 |

These are deterministic text/context buckets, not adjudicated execution facts. The stratified sample selected 12 explicit buy/open-market phrase candidates, one per quarter; all 12 reconciled exactly to primary XML. They represent 11 distinct issuer CIKs and 14 issuer/transaction-date events. The sample is deliberately stratified, not random or representative; it cannot be used to estimate precision, prevalence or returns for all 740 candidates.

A transaction-field-linked footnote containing both purchase and open/public-market language is a higher-specificity candidate than code P or a generic footnote keyword. It still does **not** prove that the current reported transaction was an exchange execution, that the purchase was discretionary, that the reporting person was informed, or that the information was available to the market at a usable time. Sentence-level and surrounding-context adjudication remains the next semantic gate.

### Final disposition

- Primary-source data reconciliation: **PASS**.
- Semantic/venue truth: **not yet fully adjudicated**.
- Historical public availability: **not certified**.
- Effective-dated issuer/security/class identity: **not certified**.
- Historical F80 membership: **not certified**.
- Return or alpha test: **not run**.
- Chronological OOS, bootstrap/LOO and holdout: **not run**.
- Signal promotion or production change: **none**.
- Raw XML, raw footnote text and reporting-owner names persisted: **no**.
- Data spend: **USD 0**.

Next: manually/semantically adjudicate the 12 exact positive phrase candidates and expand a validation sample from the 740 bulk candidates; then build effective-dated security identity and historical F80 membership plus conservative availability clocks. Only after those gates pass should a cohort be tested against frozen LTM/F80 with identical exposure/costs and chronological OOS discipline.

\`F80_TOP20_PARTIAL50_BASELINE_C20\` remains frozen.
