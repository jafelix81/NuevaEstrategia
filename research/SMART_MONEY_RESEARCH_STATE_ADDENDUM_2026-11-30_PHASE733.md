# Smart Money Research State Addendum — 2026-11-30 (Phase 733)

## SEC Form 4 historical primary-source footnote adjudication

Phase 733 sampled 12 immutable quarterly SEC Insider Transactions Data Set archives across 2006Q1–2026Q3 and reconciled a deterministic, issuer-stratified sample of 75 original Form 4 filings to their original EDGAR XML.

- Live run: [46362566153](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46362566153).
- Artifact: [15351322192](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46362566153/artifacts/15351322192); ZIP SHA-256 d6c479573958c519024ded421f6829adc7834fa8584a9f69ecaa5416d68bcc7e.
- Offline regression: 62/62 passed (Phase 713, 714, 717 and 733 suites).
- **Integration:** [PR #298 — merged](https://github.com/jafelix81/NuevaEstrategia/pull/298) at 2026-11-30 05:58:50 UTC; squash merge commit 2c5b30ad0d52778e62ca4f415ad2694a138d9dbb. PR regression runs [46363122390](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46363122390), [46363122368](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46363122368) and [46363122350](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46363122350) all passed.
- All 12 archive hashes match the Phase 714 immutable catalog; all 12 passed core integrity. The 12 selected archives total 136,802,670 compressed bytes.
- Coverage within the 12 selected quarters: 58,075 original Form 4 P/A accessions and 114,704 P/A transaction rows.
- Stratified sample: 75 filings, 70 distinct issuer CIKs; 75/75 original submissions retrieved and parsed; 75/75 exact bulk/primary reconciliations; zero source/reference/text-hash/row-bucket discrepancies; zero retrieval failures.
- Exact reconciliation covers issuer CIK, accession header where present, P/A row count, normalized transaction-date set, transaction-field/footnote-ID pair set, normalized footnote-text SHA-256 by ID, per-row semantic bucket counts and filing-level aggregate bucket.
- The first live pass was 73/75 because the primary parser aggregated footnotes at accession level while bulk classified each P/A transaction row before aggregation. Both residual cases matched on source fields and footnote hashes. The primary parser was corrected to classify row-by-row; the second pass achieved 75/75. This was a classifier aggregation defect, not a source discrepancy.

### Lexical candidate cohort in the 12 selected quarters

The field-specific bulk classifier found 740 accessions with explicit buy/open-market phrase candidates; 9,397 with buy wording but no venue; 183 private-purchase context; 884 mixed/ambiguous; 2 ambiguous market mentions; 4 sale/disposal contexts; 3,965 other transaction-footnote contexts; and 42,900 with no transaction-field footnote reference.

The 75-filing sample selected 12 explicit buy/open-market phrase candidates, one per quarter. All 12 reconciled exactly to primary XML. They represent 11 issuer CIKs and 14 issuer/transaction-date events. This is a stratified sample, not a random/representative sample; it does not estimate the precision or prevalence of all 740 candidates.

A transaction-field-linked footnote with both purchase and open/public-market wording is a higher-specificity candidate than code P or a generic footnote keyword. It is still not proof that the current reported transaction was an exchange execution, discretionary, informed, or actionable. Sentence-level/context adjudication remains open.

### Point-in-time, identity and strategy gates

- Historical public availability is not certified; filing/acceptance dates and current research retrieval timestamps are not substituted for first public receipt.
- Effective-dated CIK/CUSIP/security-class/ticker identity is not certified.
- Historical F80 membership is not certified; the static 335-symbol comparison file is not used as historical membership.
- No prices or forward returns accessed; no event study, alpha, chronological OOS, bootstrap/LOO or holdout test.
- No signal promoted; no production, universe, exposure, cost, capital, parameter or holding-period change.
- No raw XML, raw footnote text or reporting-owner names persisted.
- Data spend USD 0. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.

## Other Smart Money source status at this checkpoint

- SEC Form 144 remains a proposed-sale notice, not execution confirmation; zero signal-eligible matches.
- SEC FTD remains source/parser integrity only pending effective-dated CUSIP identity and PIT availability.
- SEC 13F/N-PORT PR #280 remains draft; unresolved Pacer identifiers are not converted to CUSIPs or securities by fuzzy matching.
- FINRA predictive use remains on rights hold.
- Cboe public historical options-volume archive remains no-go for automated storage/model use without written permission; paid options/microstructure feeds remain unauthorized for purchase.
- CFTC TFF remains a prospective macro/regime candidate, not a single-stock flow signal. The last observed position date at this checkpoint remains 2026-11-17; the CFTC schedule lists the next release for 2026-11-30 at 3:30 p.m. ET. Do not treat the report's historical Updated field as a certified PIT timestamp.

## Next gate

1. Sentence-level/context adjudication of the 12 exact positive phrase candidates and a larger, independently stratified validation sample from the 740 bulk candidates.
2. Effective-dated issuer/security/class identity and historical F80 membership.
3. Conservative historical availability clocks.
4. Only then test an insider feature against frozen LTM/F80 with identical exposure/costs, chronological OOS, bootstrap/LOO and no holdout leakage.

No economic edge has been demonstrated.
