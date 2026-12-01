# Current research snapshot — Phase 756 (2026-12-01)

**Latest completed 13F feasibility/PIT phases:** [Phase 755 — primary-document identity and amendment chains](research/PHASE755_SEC13F_PRIMARY_DOCUMENT_IDENTITY_CENSUS_2026-11-30.md) · [Phase 756 — EDGAR acceptance header and conservative PIT clock](research/PHASE756_SEC13F_ACCEPTANCE_CLOCK_PIT_AUDIT_2026-11-30.md)  
**Phase 756 state addendum:** [Smart Money Research Phase 756 addendum](research/SMART_MONEY_RESEARCH_STATE_ADDENDUM_2026-12-01_PHASE756.md)  
**Machine-readable result:** [Phase 756 JSON](research/phase756_sec13f_acceptance_clock_pit_audit_2026-11-30.json)  
**Live validation:** [Run 46544818293](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46544818293) — 18/18 SEC acceptance headers and PIT clocks passed; artifact [15439205025](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46544818293/artifacts/15439205025).  
**Implementation:** [PR #323 — draft, stacked on Phase 755](https://github.com/jafelix81/NuevaEstrategia/pull/323)

## Phase 756 result

- 18/18 complete-submission headers passed: 15 canonical feed observations plus 3 linked amendment-chain documents.
- 15/15 feed observations were first seen at or after EDGAR acceptance. The page-level collector receipt was 2026-11-30 22:54:21 UTC (17:54:21 ET).
- Collector latency: min 56m06s; median 1h35m20s; p90 7h53m51s; max 9h22m27s.
- 8 of 15 acceptances were after-hours, 6 during regular hours, and 1 premarket.
- The conservative daily PIT rule is next XNYS open strictly after max(EDGAR acceptance, Phase 614 page-received upper bound). It was computed for all 18 documents; all 15 feed observations become eligible at 2026-12-01 9:30 a.m. ET.
- Filing lag from report period to filing date across the 15 observations: min 61 days; median 153; p90 609; max 699. White Sand's seven quarter snapshots span 153–699 days and were accepted within a 78-second window on 2026-11-30. They are one filer-level disclosure batch, not seven independent manager events.
- Exact first-public web receipt is not certified. Quarter-end is never substituted for availability time.

**Disposition:** SEC 13F is technically feasible for primary filer identity, amendment chains and a conservative daily PIT clock. It remains a delayed quarterly holdings/ownership hypothesis, not flow. No holdings rows, CUSIP/class mapping, Official List eligibility, historical F80 membership, universe coverage, return test, OOS, bootstrap/LOO or holdout test has been run. No signal is eligible.

## Next research gate

Phase 757: information-table availability and coverage; effective-dated CUSIP/issuer/class mapping; filing-date Official List eligibility; historical F80 membership; universe coverage and survivorship/mapping failures. Only after those audits should a point-in-time manager-quarter panel be built and tested for incremental information versus frozen LTM/F80.

No signal promoted; no incremental alpha; no OOS/bootstrap/LOO result; holdout untouched. No production or strategy changes; paid data spend USD 0. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.

---

# Historical research snapshot — Phase 755 (2026-11-30)

**Latest completed 13F integrity phase:** [Phase 755 — SEC 13F primary-document identity and amendment-parent census](research/PHASE755_SEC13F_PRIMARY_DOCUMENT_IDENTITY_CENSUS_2026-11-30.md)  
**State addendum:** [Phase 755 Smart Money Research addendum](research/SMART_MONEY_RESEARCH_STATE_ADDENDUM_2026-11-30_PHASE755.md)  
**Machine-readable result:** [Phase 755 JSON](research/phase755_sec13f_primary_document_identity_census_2026-11-30.json)  
**Live validation:** [Run 46544103891](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46544103891) — 11/11 offline tests and all live retrievals passed; artifact [15436579861](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46544103891/artifacts/15436579861).  
**Implementation:** [PR #322 — draft, stacked on Phase 754](https://github.com/jafelix81/NuevaEstrategia/pull/322)

## Phase 755 result

- 15/15 canonical Phase 614 filings retrieved from SEC primary_doc.xml; 15/15 form matches and 15/15 archive-path CIK matches. No primary-document retrieval failures.
- Accession prefix matched archive-path CIK in only 14/15. NewEdge accession 0001580642-26-007949 has accession prefix 0001580642 but archive-path and primary filer CIK 0001861796. Do not use accession prefix as filer identity.
- Seven 13F-HR filings on 2026-11-30 share filer CIK 0002164859, White Sand Wealth Management LLC, and file number 028-27294, but cover seven distinct quarters from 2024-12-31 through 2026-06-30. Treat them as one same-day filer-level disclosure batch containing seven quarter snapshots, not seven independent manager events or duplicates.
- The manager's 2026-09-30 filing (accession 0002164859-26-000001) was signed 2026-11-13; the seven older-quarter snapshots were signed/filed 2026-11-30. Quarter-end dates are not availability dates.
- Both amendment chains resolved to unique original filings and prior amendment status: Vestor Capital #2 -> #1 -> original; BI Asset Management #1 -> original. No position change is inferred from amendment presence.
- 11/11 offline tests passed. Live audit retrieved all 15 canonical primary documents, the two original parent documents and one prior amendment document. No raw filing payloads were committed.

**Disposition:** SEC 13F is technically feasible for primary filer identity and amendment-chain resolution, but remains a delayed quarterly holdings/ownership hypothesis. Acceptance timestamps, exact first-public availability, information-table security/class identity, filing-date Official List eligibility, historical F80 membership, and universe coverage remain open. No holdings rows or return tests were run; no signal is eligible.

## Next research gate

Phase 756: recover EDGAR ACCEPTANCE-DATETIME from the complete submission text for the 15 canonical filings and three linked chain documents; compare acceptance with the Phase 614 feed first-seen upper bound; compute a conservative next-XNYS-session-open eligibility timestamp. Then resolve security/class identity and filing-date Official List membership before any historical F80 join or incremental test.

No signal promoted; no incremental alpha; no OOS/bootstrap/LOO result; holdout untouched. No production or strategy changes; paid data spend USD 0. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.

---


# Historical snapshot — Phase 754 (2026-11-30)

**Latest completed data-integrity phase:** [Phase 754 — SEC 13F filer-identity anomaly audit](research/PHASE754_SEC13F_FILER_IDENTITY_ANOMALY_AUDIT_2026-11-30.md)  
**Machine-readable result:** [Phase 754 summary](research/phase754_sec13f_filer_identity_anomaly_audit_2026-11-30.json)  
**Base MAIN:** `acc8db8ca1cde2afd01fbcdb56f6ec9bd5fc1c64`

## Phase 754 result

- Audited the 15 canonical observations from Phase 614 run 46531580233: 13 13F-HR and 2 13F-HR/A.
- 14/15 filing-path CIKs matched accession prefixes; one did not.
- SEC primary_doc.xml for accession 0001580642-26-007949 confirms filer CIK 0001861796 and NewEdge Wealth, LLC, while the accession prefix is 0001580642. Therefore accession prefix is not a safe filer-identity key.
- Seven 13F-HR accessions share filing-path CIK 0002164859 on the same date. They remain unresolved as to distinct reports/portfolios; no deduplication or independent-manager count is inferred.
- Nine distinct filing-path CIK values across the 15 metadata observations; this is not a verified independent-manager count.
- The other 14 filings remain unverified against primary-document filer fields. Amendments are not yet linked to parents.

**Disposition:** metadata identity audit only. No holdings rows, securities, manager-quarter panel, PIT holdings, F80 membership, prices/returns, OOS, bootstrap/LOO or signal eligibility. No data purchase or production change. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.

---


**Latest completed Form 4 owner-attribution phase:** [Phase 753 — SEC Form 4 primary-source owner adjudication](research/PHASE753_FORM4_PRIMARY_SOURCE_OWNER_ADJUDICATION_2026-11-30.md)  
**Machine-readable result:** [Phase 753 adjudication summary](research/phase753_form4_primary_source_owner_adjudication_2026-11-30.json)  
**Base MAIN:** `05f83a7a547e1f4ee8f393c37ec17ec233331d8c`  
**Phase 752 integration:** [PR #319](https://github.com/jafelix81/NuevaEstrategia/pull/319), merged; structured-only packet and 9/9 offline tests passed.

## Phase 753 result

- Independently reviewed the two original SEC Form 4 submissions behind Phase 752D's four strict actor-slot candidates (CASE_006 and CASE_007).
- Both filings contain two reporting owners: a corporate reporting owner and an individual reporting owner. All four transaction rows are code P / acquired A.
- The transaction-shares footnote in each filing expressly identifies the corporate reporting owner as purchaser in an open-market transaction. Separate post-transaction footnotes describe the individual as a deemed beneficial owner of shares held by the corporation.
- The corporate reporting owner is the transaction actor; the individual is not the purchaser. Four rows and two filings collapse to one issuer-level cluster, not four independent insider observations.
- The as-filed symbol does not exactly match the static 335-symbol comparison list. That list is not a point-in-time historical F80 security master, so historical F80 membership remains unresolved.
- Acceptance headers are present, but first public availability is not certified. Phase 747's conservative availability gate remains open.
- Decision: keep the event signal-ineligible. The result corrects an attribution hypothesis; it does not establish informed trading or predictive value.

## Latest natural captures inspected

- [Phase 476 Form 4 capture, Run 46529394489](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46529394489): 402 new Form 4 accessions, 417 canonical issuer events and 847 accession/entity observations; 0 research-eligible and 0 signal-eligible rows. The bounded structured backfill processed 10 accessions, appended 20 transaction-detail rows and 74 footnote-reference rows; 0 eligible.
- [Phase 614 13F capture, Run 46531580233](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46531580233): all four SEC feeds complete; 15 new 13F-HR/13F-HR/A accessions; 48 accession observations; no filing XML or holdings rows downloaded; 0 research-eligible and 0 signal-eligible observations.
- No Actions run was active or queued at the preflight cutoff. The latest Phase 752 PR check [46533962786](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46533962786) passed all 9 offline tests; its live job was correctly skipped for the pull-request event. The last Phase 752 live artifact remains [15433208134](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46533684510/artifacts/15433208134).

## Strategy discipline

No prices/forward returns, event study, incremental alpha, chronological OOS, bootstrap, LOO or holdout test was run in Phase 753. No signal was promoted; no production/portfolio change; no paid data spend. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.

---

# Current research snapshot — Phase 745 (2026-11-30)

**Latest completed full-history Form 4 phase:** [Phase 745 — SEC Form 4 full-history primary-source context validation](research/PHASE745_FORM4_FULL_HISTORY_PRIMARY_CONTEXT_VALIDATION_2026-11-30.md)  
**State addendum:** [Phase 745 Smart Money Research addendum](research/SMART_MONEY_RESEARCH_STATE_ADDENDUM_2026-11-30_PHASE745.md)  
**Compact result:** [Phase 745 summary JSON](research/phase745_form4_full_history_primary_context_validation_summary_2026-11-30.json)  
**Live validation:** [Run 46420344836](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46420344836) — both jobs succeeded; 88 offline tests; artifact [15378444362](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46420344836/artifacts/15378444362).

## Phase 745 result

- All 83 quarterly SEC Form 4 archives (2006Q1–2026Q3) matched Phase 714 hashes; 930,565,342 bytes; 809,273 original P/A transaction rows across 393,127 accession groups.
- Full-history lexical buckets: 4,458 explicit open-market purchase mentions; 68,404 buys without venue; 6,073 mixed/ambiguous; 1,199 private-purchase context; remaining buckets are detailed in the report/JSON.
- Deterministic sample: 249 original filings (83 positive lexical, 83 buy-without-venue, 83 private/mixed), 216 distinct issuer CIKs and 33 cross-quarter repeats; not a probability sample.
- 248/249 primary documents reconciled exactly; zero mismatches/quarantines. One buy-without-venue control retrieval/parse failure (2024Q1 accession 0001209191-24-001957) remains unresolved.
- 79/83 retrieved positive lexical filings contained a transaction-field-linked same-sentence purchase/open-market statement; 2 were conditional/future and 2 other transaction-footnote context. No same-sentence positives among 165 successfully retrieved controls. This is a sample result, not population precision or proof of actual exchange execution/discretion.
- No public-availability clock, owner-to-transaction mapping, effective-dated security identity or historical F80 membership certified.
- No prices/returns, event study, alpha, OOS, bootstrap/LOO or holdout; no signal promoted; spend USD 0; no production change.

**Disposition:** continue source-semantic work only. Next gate is a true probability sample or broader/census adjudication, then transaction-owner attribution, effective-dated security identity/historical F80 membership, and conservative public-availability clocks. No return test until all gates pass.

---

# Current research snapshot — Phase 744 (2026-11-30)

**Latest source-feasibility phase:** [Phase 744 — CFTC TFF release-exception and revision ledger](research/PHASE744_CFTC_TFF_RELEASE_EXCEPTION_AND_REVISION_LEDGER_2026-11-30.md)  
**State addendum:** [Phase 744 Smart Money Research addendum](research/SMART_MONEY_RESEARCH_STATE_ADDENDUM_2026-11-30_PHASE744.md)  
**Machine-readable ledger:** [29-event manifest](research/phase744_cftc_tff_release_exception_ledger_2026-11-30.json)  
**Validation run:** [46412597834](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46412597834) — success; 15 offline tests; artifact [15374217942](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46412597834/artifacts/15374217942).

## Phase 744 result

- Built a 29-event CFTC exception/revision register from official CFTC release schedules, historical special announcements and dated press releases.
- Scope counts: 3 TFF-explicit, 15 generic COT/TFF-unconfirmed, 7 market-specific TFF candidates with report-family applicability unverified, 1 explicitly non-TFF correction, 1 explicitly TFF-unaffected correction, and 2 metadata-only events.
- Confirmed TFF-specific facts: 2006–2010 historical backfill was published on 2010-12-03; the 2014-04-22 TFF Combined report was announced available 2014-04-28; Bitcoin futures were added to TFF in December 2017.
- Preserved seven 2023 ION catch-up vintages and all 13 rows of the 2025 revised shutdown schedule. The 2025 replacement dates are labeled announced schedule, not independently observed first-seen timestamps.
- Explicitly excluded the March 2014 soybean options correction from TFF and preserved CFTC's statement that the September 2018 Legacy concentration-ratio error did not affect TFF.
- Normal Friday 15:30 ET is a tentative schedule, not a historical actual-publication clock. General COT notices are not automatically treated as TFF evidence.
- The October 27, 2026 semiweekly COT plan remains watch-only; TFF-specific implementation/effective date is unverified.
- The November 30, 2026 scheduled delayed release was not yet due at the 11:41:05 UTC audit cutoff. No manual dispatch or duplicate prospective poll was made.

## Phase 744 disposition

- Historical TFF PIT: **NO-GO**. The public exception log is not a complete weekly actual-release calendar or row-level as-published revision archive.
- Prospective TFF first-seen capture: **CONTINUE**. Use the collector's UTC first-seen upper bound and next eligible XNYS session.
- No historical PIT panel, backtest, OOS, bootstrap, LOO or holdout test.
- Signals promoted: 0. Paid data spend: USD 0.
- No production, universe, capital, exposure, costs, parameters or holding-period changes.
- `F80_TOP20_PARTIAL50_BASELINE_C20` remains **FROZEN**.

**Integrated:** [PR #311](https://github.com/jafelix81/NuevaEstrategia/pull/311), merge commit `aa9157fcc7c9d35c157cf51067bd03d4bf57275f`. Final PR checks: Phase 744 run [46412723855](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46412723855) passed; Phase 460 [46412723837](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46412723837) and Phase 461 [46412723888](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46412723888) also passed. Preflight before Phase 744: latest 100 Actions runs inspected (9,023 total at 11:41:05 UTC), no active/queued jobs; latest main run 46403329324 succeeded; Phase 742 run 46407303986 and Phase 743 regressions 46408110521 / 46408110409 succeeded; only open PR #280 remains draft and untouched.

---

# Current research snapshot — Phase 743 (2026-11-30)

**Latest source-feasibility phase:** [Phase 743 — CFTC TFF DataHub metadata/PIT audit](research/PHASE743_CFTC_TFF_DATAHUB_METADATA_PIT_FEASIBILITY_2026-11-30.md)  
**State addendum:** [Phase 743 Smart Money Research addendum](research/SMART_MONEY_RESEARCH_STATE_ADDENDUM_2026-11-30_PHASE743.md)

## Phase 743 result

- CFTC TFF Futures-Only and Combined DataHub views were created 2022-09-12 and last updated 2026-11-20; TFF_All was created 2020-12-16 and last updated 2026-11-20.
- TFF_All combines both report types and has no archived dataset changelog. The listed schema contains report date/week and positions, but no per-row first-publication timestamp or as-published revision history.
- DataHub is a current retrieval/reconciliation interface, not PIT timestamp evidence. Dataset creation/update metadata must not be treated as historical availability.
- GO for filtered current retrieval; NO-GO for historical PIT timestamps or revision-vintage proof from DataHub metadata.
- Phase 744 will reconstruct actual publication dates and revision events from official schedules and special announcements. No model tests or signals; F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.

## Phase 743 integration

- Docs-only metadata audit and manifest; no production or data changes.
- Source evidence: CFTC DataHub TFF Futures-Only, Combined, TFF_All and Public Reporting User Guide.

---

# Current research snapshot — Phase 742 (2026-11-30)

**Latest source-feasibility phase:** [Phase 742 — CFTC TFF full archive integrity and PIT constraints](research/PHASE742_CFTC_TFF_ARCHIVE_INTEGRITY_AND_PIT_CONSTRAINTS_2026-11-30.md)  
**State addendum:** [Phase 742 Smart Money Research addendum](research/SMART_MONEY_RESEARCH_STATE_ADDENDUM_2026-11-30_PHASE742.md)

## Phase 742 result

- Audited all 36 public TFF archives: 18 Futures-Only and 18 Futures-and-Options-Combined. The non-overlapping historical source span is 2006-06-13 through 2026-11-17.
- 119,342 row-level report-date/as-of-date checks matched; zero invalid dates, missing market codes or duplicate report-date/market-code keys. All 36 ZIP hashes matched the downloaded artifact.
- Fourteen 2010–2016 aggregate-versus-annual comparisons: raw positions and change fields matched exactly. Forty-four differences were limited to derived percentage/concentration fields in 2015–2016.
- Critical PIT discovery: TFF began publishing in July 2010, while historical data back to June 2006 was published on 2010-12-03. Pre-launch observations must be treated as backfill first known on 2010-12-03, not available on their report dates.
- Regular Friday 15:30 ET release timing is subject to documented holidays, corrections and operational delays. Phase 743 will reconstruct actual publication dates and revision vintages before a PIT panel or model test.
- No backtest/OOS/holdout, bootstrap or LOO. No signal promoted. No paid data. Production unchanged; F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.

## Phase 742 integration

- PR [#309](https://github.com/jafelix81/NuevaEstrategia/pull/309) contains the full archive catalog, parser/schema tests, report, compact manifest and this state update.
- [Run 46407303986](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46407303986): successful; 13 offline tests and 36 live archive audits.
- [Artifact 15373900703](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46407303986/artifacts/15373900703): 36 ZIP files plus summary; 36/36 hashes independently verified.

---

# Current research snapshot — Phase 741 (2026-11-30)

**Latest source-feasibility phase:** [Phase 741 — CFTC TFF historical archive and PIT feasibility](research/PHASE741_CFTC_TFF_ARCHIVE_PIT_FEASIBILITY_2026-11-30.md)  
**State addendum:** [Phase 741 Smart Money Research addendum](research/SMART_MONEY_RESEARCH_STATE_ADDENDUM_2026-11-30_PHASE741.md)

## Phase 741 integration

- PR [#308](https://github.com/jafelix81/NuevaEstrategia/pull/308) merged on 2026-11-30 10:51:31 UTC; merge commit c249235cf53bd7c0e376c51c6df124ed386ae804.
- Phase 460 [Run 46403870408](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46403870408) and Phase 461 [Run 46403870348](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46403870348) both succeeded. No active or queued Actions runs after integration.

## Phase 741 result

- CFTC FAQ states TFF historical data back to 2006-06-13; the official archive index lists annual Futures-Only and Futures-and-Options-Combined files from 2009 onward and a 2006–2016 historical file.
- TFF has enough historical depth to justify a bounded archive and publication-calendar audit. It is not yet eligible for a historical backtest.
- Tuesday position date is not public availability. Ordinary release is Friday 3:30 p.m. ET, but holiday and operational delays require actual release-date reconstruction. The 2025 appropriations lapse is a documented counterexample to a naive Friday clock.
- The current TFF report remains positions as of 2026-11-17; Data Hub Futures-Only was last updated 2026-11-20. The CFTC schedule lists a delayed release on 2026-11-30, which had not occurred at the audit time.
- The 2026-10-27 semiweekly COT announcement focuses on agricultural markets; TFF applicability is unconfirmed. No collector cadence change.
- TFF trader categories are broad business-purpose classifications, not named beneficial owners or proof of informed trades. Potential use is a broad risk-regime feature, not single-stock flow.

**Disposition:** conditional GO for free archive/hash/schema/revision and actual publication-calendar audit; NO-GO for historical model use until vintage and PIT controls pass. No files downloaded in Phase 741, no row counts/hashes claimed, no return/OOS/holdout test, no signal promoted, data spend USD 0. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.

---

# Current research snapshot — Phase 740 (2026-11-30)

**Latest completed major phase:** [Phase 740 — SEC Series/Class IEFA/IXUS correction overlay application](research/PHASE740_SEC_SERIES_CLASS_OVERLAY_APPLICATION_2026-11-30.md)  
**State addendum:** [Phase 740 Smart Money Research addendum](research/SMART_MONEY_RESEARCH_STATE_ADDENDUM_2026-11-30_PHASE740.md)  
**Aggregate input:** [Phase 735 evidence input, hash-pinned](research/phase740_phase735_aggregate_evidence_input_2026-11-30.json)  
**Correction source:** [Phase 739 IEFA/IXUS overlay](research/phase739_sec_series_class_crosswalk_correction_overlay_2026-11-30.json)

## Phase 740 result

- Applied the Phase 739 primary-source correction: IEFA CIK 0001100663 / Class C000119715 uses Series S000038930; S000038931 belongs to companion IXUS Class C000119716. IXUS is not in the frozen 335-symbol universe and was not added to the target crosswalk.
- The Phase 685/686 role crosswalk remains 28 fund classes + 7 corporate issuers = 35 targets. The frozen 335-symbol Git blob is verified by the Phase 735 loader.
- IEFA appears in 14 annual SEC Series/Class snapshots (2013–2026); corrected tuple matches 14/14. In 2026, all 28 expected Class IDs are present and all 28 exact tuples match, versus 27/28 before.
- Across the 17 annual snapshots, exact tuple matches rise from 385 to 399 (+14), solely from the same IEFA correction. 2010–2012 absence remains unknown, not inactive.
- Phase 735 source artifact remains immutable. Phase 740 uses a compact aggregate-only input pinned to manifest SHA-256 b7b015710227c9cb9970ed7a468dd1451f816197dc49e178ee35de49207709b2 and artifact ZIP SHA-256 579d83c9ca85926b0118e39ce8101cf6618695e2bb5959fd6a09abf28f91355f. Phase 736's 2022 page-date correction (2022-06-27) is retained.
- The Phase 740 offline script applies the overlay only when the prior tuple matches exactly and fails closed on altered hashes, tuple mismatches or missing snapshot years. Thirteen offline tests are included; the workflow performs no network requests.

## Validation and integration

- PR [#307](https://github.com/jafelix81/NuevaEstrategia/pull/307) merged at 2026-11-30 10:47:48 UTC; merge commit e4fabb12b367decf2126edf783f5c26e0eb7c6f2.
- Phase 740 branch [Run 46403214837](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46403214837), PR [Run 46403237200](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46403237200), Phase 460 [Run 46403237177](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46403237177), Phase 461 [Run 46403237179](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46403237179), and post-merge MAIN [Run 46403329324](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46403329324) all succeeded. Phase 740 passed 13/13 offline tests.
- MAIN artifact [15370602461](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46403329324/artifacts/15370602461); summary JSON SHA-256 493c45fd0d046da30dce7c30f9a2a2f369970935c7c8697ecdb1b6e6435ac1bb; artifact ZIP SHA-256 5fe5715b64aa657c57ec03615d6c4a0f40760860bbca1be95912e83625410ea9.

## Concurrent source status

- Form 4 first-seen [Run 46382919343](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46382919343): two feeds successful; zero candidates and zero new events.
- SEC 13F first-seen [Run 46386478706](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46386478706): four feeds successful; 33 accession observations, 31 already-known candidates, zero new accessions, zero holdings downloads and zero signal-eligible rows.
- Official SEC 13F bulk page still lists June–August 2026 as its latest period; Q3 2026 bulk is not yet listed. CFTC TFF latest available report remains as of 2026-11-17.
- PR #280 remains draft; no rebase or merge attempted.

## Disposition

Identity-only correction. No effective-dated intervals, ticker-effective dates, first-public availability, CUSIP/ISIN continuity or historical F80 membership certified. No prices/returns, event study, OOS, bootstrap, LOO or holdout test. No signal promoted; no production or portfolio changes; paid data spend USD 0. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.

Next gate: independently establish effective-dated issuer/security/class identity, listing and first-public-availability clocks, CUSIP/ISIN continuity and actual historical F80 membership before any Form 4/13F/FTD return test.

---

# Current research snapshot — Phase 734 (2026-11-30)

**Latest completed major phase:** [Phase 734 — SEC Form 4 sentence-level purchase/open-market footnote context validation](research/PHASE734_FORM4_SENTENCE_CONTEXT_VALIDATION_2026-11-30.md)  
**State addendum:** [Phase 734 Smart Money Research addendum](research/SMART_MONEY_RESEARCH_STATE_ADDENDUM_2026-11-30_PHASE734.md)  
**Machine-readable summary:** [Phase 734 summary JSON](research/phase734_form4_sentence_context_validation_summary_2026-11-30.json)  
**Final live run:** [46366228651](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46366228651) · [artifact 15353110153](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46366228651/artifacts/15353110153)  
**Offline regression:** 79/79 passed.  
**Integration:** [PR #299](https://github.com/jafelix81/NuevaEstrategia/pull/299) merged 2026-11-30 06:30:48 UTC; squash merge commit `5ff4a84c0ae08942c1cb22f9891ca35ca79c0e36`.

## Phase 734 result

- Twelve SEC quarterly archives spanning 2006Q1–2026Q3 matched the immutable Phase 714 archive hashes. The selected quarters contain 58,075 Form 4 P/A accessions and 740 lexical BUY_OPEN_MARKET_EXPLICIT candidates.
- The 60-document primary-source sample comprised 12 prior Phase 733 positives, 24 additional positive-phrase filings (two per quarter), and 24 contrast controls.
- All 60 original EDGAR submissions were retrieved and parsed. Bulk/primary reconciliation was exact for 60/60; there were zero fetch/parse failures, quarantines or unresolved transaction-footnote references.
- All 36 positive-phrase filings had at least one transaction-row-linked footnote sentence containing both purchase/acquisition and open/public-market wording. None of the 24 contrast controls did. This is a deterministic quarter-stratified semantic validation sample, not a random population sample; it does not establish population precision/recall, actual exchange execution, discretion, informed status or alpha.
- The prior 12 positive examples include one repeated issuer CIK across two quarters (11 distinct CIKs). The 48 incremental positive/control observations are issuer-distinct and disjoint from the prior cohort; 59 distinct CIKs appear across all 60 documents.
- Three documents mention a 10b5-1/trading plan; zero carry the compensation-context flag. Plan mention is not proof of automatic execution.
- Raw XML, footnote text and reporting-owner names were not persisted. No prices or forward returns were accessed.

## Current research decision

No signal promoted. No event study, chronological OOS, bootstrap/LOO or holdout test performed. Historical security-class identity, historical F80 membership and conservative first-public-availability clocks remain unresolved. SEC Form 4 is a source-semantic candidate only, not an approved model feature.

Data spend USD 0. No production, universe, exposure, costs, capital, parameters or holding-period changes. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.

---

# Current research snapshot — Phase 733 (2026-11-30)

**Latest completed major phase:** [Phase 733 — SEC Form 4 historical stratified primary-source footnote adjudication](research/PHASE733_FORM4_HISTORICAL_PRIMARY_SOURCE_STRATIFIED_COHORT_2026-11-30.md)  
**State addendum:** [Phase 733 Smart Money Research addendum](research/SMART_MONEY_RESEARCH_STATE_ADDENDUM_2026-11-30_PHASE733.md)  
**Live run:** [46362566153](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46362566153) · [artifact 15351322192](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46362566153/artifacts/15351322192)  
**Offline regression:** 62/62 passed.
**Integration:** [PR #298 — merged](https://github.com/jafelix81/NuevaEstrategia/pull/298) at 2026-11-30 05:58:50 UTC; squash merge commit 2c5b30ad0d52778e62ca4f415ad2694a138d9dbb. PR regression runs [46363122390](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46363122390), [46363122368](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46363122368) and [46363122350](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46363122350) all passed.

## Phase 733 result

- Twelve SEC quarterly archives spanning 2006Q1–2026Q3 were selected from the Phase 714 immutable 83-quarter catalog. All 12 archive SHA-256 hashes matched and all passed core integrity; 136,802,670 compressed bytes were processed.
- The sampled quarters contain 58,075 original Form 4 P/A accessions and 114,704 P/A rows. A deterministic stratified sample selected 75 original filings across 70 issuer CIKs. All 75 original submissions were retrieved and parsed.
- Bulk and primary XML matched 75/75 on issuer CIK, accession header where present, P/A row count, normalized transaction-date set, transaction-field/footnote-ID pairs, normalized footnote-text hashes, row-level semantic bucket counts and filing-level bucket.
- The first pass had 73/75 exact matches because our primary parser aggregated footnotes at accession level while the bulk classifier aggregated transaction-row buckets. Both residual cases matched on source fields and text hashes. Row-level aggregation was corrected and the second pass achieved 75/75; this was a classifier defect, not a source discrepancy.
- In the 12 sampled quarters, the field-specific lexical classifier found 740 explicit buy/open-market phrase candidate accessions, 9,397 buy-without-venue, 183 private-purchase context, 884 mixed/ambiguous, 2 ambiguous market mentions, 4 sale/disposal contexts, 3,965 other transaction-footnote contexts and 42,900 with no transaction-field footnote reference.
- The stratified sample included 12 explicit buy/open-market phrase candidates; all 12 reconciled to primary XML. They represent 11 issuer CIKs and 14 issuer/transaction-date events. This is not a random sample and does not estimate precision, prevalence or returns for all 740 candidates. The phrase classifier is not proof of execution venue, discretion, informed status or actionable public availability.
- No raw XML, raw footnote text or reporting-owner names were persisted. No prices/forward returns were accessed. No alpha, event study, chronological OOS, bootstrap/LOO or holdout test was performed. No signal was promoted.

## Other source status

- SEC Form 144 remains a proposed-sale notice, not execution confirmation; zero signal-eligible matches.
- SEC FTD remains source/parser-integrity only pending effective-dated CUSIP identity and PIT availability.
- SEC 13F/N-PORT PR #280 remains draft; unresolved Pacer identifiers are not converted by fuzzy matching.
- FINRA predictive use remains on rights hold.
- Cboe public historical options-volume archive remains no-go for automated storage/model use without written permission; paid options/microstructure feeds remain unauthorized for purchase.
- CFTC TFF remains a prospective macro/regime candidate, not a single-stock flow signal. Latest observed position date at this checkpoint: 2026-11-17; next scheduled release: 2026-11-30 3:30 p.m. ET. The historical Updated field is not a certified PIT timestamp.

## Next gate

Sentence-level/context adjudication of the 12 exact positive phrase candidates and a larger independent validation sample from the 740 candidates; then effective-dated issuer/security/class identity, historical F80 membership and conservative public-availability clocks. Only after those gates pass should any insider feature be tested against frozen LTM/F80 with identical exposure/costs and chronological OOS, bootstrap/LOO discipline.

No economic edge has been demonstrated. Data spend USD 0. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen. No production, universe, exposure, cost, capital, parameter or holding-period change.

---

# Current research snapshot — Phase 730 (2026-11-30)

**Latest completed research audit:** [Phase 730 — Cboe public historical options-volume archive and rights feasibility](research/PHASE730_CBOE_PUBLIC_OPTIONS_VOLUME_RIGHTS_FEASIBILITY_AUDIT_2026-11-30.md)  
**Machine-readable disposition:** [Phase 730 manifest](research/phase730_cboe_public_options_volume_rights_audit_2026-11-30.json)

## Phase 730 decision

- Cboe's public historical options-volume / put-call materials are **NO-GO for automated ingestion, electronic persistence, feature construction, or model use without prior written consent**. The public page advertises aggregate volume/put-call history from 2006-11-01 to 2019-10-04 and a separate post-2019 interactive volume-download path, but its schema, correction vintages, exact first-publication/receipt clock, and continuous post-2019 coverage are not certified.
- The Cboe website terms materially restrict copying, electronic storage, derivative works, and other uses absent prior written consent (subject to stated exceptions). The public data page also disclaims accuracy. No files were downloaded.
- DataShop Open-Close, Option Quotes, and PITCH remain conditional/proprietary candidates only. No price, entitlement, first-receipt vintage, or strategy/model-development permission was established; no vendor contact, quote, account, purchase, or license acceptance occurred.
- Open-Close capacity and buy/sell/open/close fields would be hypotheses about order-flow composition, not beneficial-owner or institutional identity. Cboe-venue scope and historical convention breaks require separate treatment.
- No feature, signal, event study, backtest, OOS, bootstrap, LOO, or holdout test. Data spend USD 0.

## Next gate

Do not pursue the public Cboe archive further without written permission or a license that expressly permits automated storage and model research. Keep DataShop products in the conditional queue only. Continue the existing SEC 13F/N-PORT identity adjudication and historical security/F80 identity work; keep CFTC TFF on actual prospective receipts because its historical archive Updated field is not a globally certified PIT clock. SEC FTD remains parser/source-integrity only.

`F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen. No production, universe, exposure, cost, capital, parameter, or holding-period change.

---

# Current research snapshot — Phase 729 (2026-11-30)

**Latest completed phase:** [Phase 729 — SEC FTD trailer and missing-price semantics correction](research/PHASE729_SEC_FTD_TRAILER_AND_MISSING_PRICE_SEMANTICS_2026-11-30.md)  
**Phase 728 source audit:** [SEC FTD current-file actual audit](research/PHASE728_SEC_FTD_CURRENT_FILE_ACTUAL_AUDIT_2026-11-30.md)  
**Phase 727 Form 144 reconciliation:** [Report](research/PHASE727_FORM144_ACCEPTANCE_RECONCILIATION_GAP_AUDIT_2026-11-30.md)  
**Live FTD result:** [Run 46338820516](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46338820516) · [Raw ZIPs + summary artifact 15340808939](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46338820516/artifacts/15340808939)  
**Offline validation:** [Run 46338769806](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46338769806), 38 tests passed.  
**Integrations:** [PR #294](https://github.com/jafelix81/NuevaEstrategia/pull/294) and [PR #295](https://github.com/jafelix81/NuevaEstrategia/pull/295) merged.

## SEC FTD actual-file result

The bounded two-file sample now passes the actual-file parser, type, duplicate-grain and trailer-reconciliation gate:

- 2018A: 43,567 rows; 9,820 unique CUSIPs; 9,824 symbols; 650 `PRICE='.'` missing markers; zero invalid non-placeholder prices, malformed rows, missing CUSIPs, missing tickers, exact duplicates or duplicate settlement-date/CUSIP keys.
- 2026-10B: 63,157 rows; 13,097 unique CUSIPs; 13,089 symbols; 412 missing-price markers; zero invalid non-placeholder prices, malformed rows, missing CUSIPs, exact duplicates or duplicate settlement-date/CUSIP keys; one missing ticker.
- Both files have two official trailer records. Trailer row counts and total quantity sums match exactly. All nonblank CUSIPs are nine characters; settlement dates are ordered ascending.
- The SEC dot marker is missing, never zero. No raw rows were deduplicated.

This is **only a parser/source-integrity pass**. FTD is an aggregate unsettled balance, not daily short-sale flow or participant-level positioning. The source's approximate twice-monthly release cadence does not supply exact historical public-availability timestamps. Effective-dated CUSIP identity, historical active-universe coverage and historical F80 membership remain unverified.

## Other source status

- SEC Form 144 acceptance reconciliation (Phase 727): 1,104 event/reconciliation accessions; 350 missing event-ledger acceptance values recovered from the sidecar; 754 populated values matched; zero clock conflicts. Phase 525 crosswalk has 18 proposed-sale matches and zero unresolved acceptance clocks. Form 144 remains a proposed-sale notice, not execution confirmation; zero signal-eligible matches.
- CFTC TFF latest prospective capture [Run 46105422375](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46105422375): no new report or revision; latest as-of date remained 2026-11-17. Archive coverage remains 3,043 rows; no new prospective outcome observation.
- FINRA rights hold remains unchanged. Options/OPRA and other paid feeds remain blocked pending explicit data-rights and cost approval. SEC 13F/N-PORT identity adjudication and historical security master remain separate open lines.

## Next gate

Build an effective-dated CUSIP / issuer / security-class master and historical active-universe map before treating FTD as a model feature. Keep inactive, active-with-zero, active-with-observed-FTD and identity-unresolved distinct. Only after point-in-time availability and historical universe coverage pass should FTD be tested incrementally against frozen LTM/F80 under identical exposure, costs and chronological OOS discipline.

No returns or price data inspected; no alpha, OOS, bootstrap, LOO or holdout result. No signal promoted; no production, universe, parameter, exposure, cost, capital or holding-period changes. No vendor contact or data purchase; spend USD 0. **F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.**

---

# Current research snapshot — Phase 727 (2026-11-30)

**Latest completed major phase:** [Phase 727 — Form 144 acceptance-clock reconciliation sidecar audit](research/PHASE727_FORM144_ACCEPTANCE_RECONCILIATION_GAP_AUDIT_2026-11-30.md)  
**State addendum:** [Phase 727 Smart Money Research addendum](research/SMART_MONEY_RESEARCH_STATE_ADDENDUM_2026-11-30_PHASE727.md)  
**Reproducible audit:** [Actions run 46337752524](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46337752524) · [Phase 727 artifact 15341136534](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46337752524/artifacts/15341136534)  
**Crosswalk:** [Phase 525 artifact 15340513294](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46337752524/artifacts/15340513294)  
**Integration:** [PR #293 — merged](https://github.com/jafelix81/NuevaEstrategia/pull/293) · merge commit `4c8f4b5cae3d7beb0b453af90f7e9fc10c93761e`.

## Current findings

- The Form 144 append-only event ledger and its separate acceptance-reconciliation sidecar each contain 1,104 unique accessions. The event ledger has 350 blank `submission_acceptance_utc` values; all 350 are recovered from the sidecar. The other 754 populated event values match exactly.
- No acceptance, feed-updated, first-seen upper-bound, stored-lag, or acceptance-after-first-seen conflicts. All 1,104 acceptance clocks are sourced from SEC filing-detail indexes. Neither source ledger was modified.
- Phase 525 now consumes the sidecar without mutating source data. Its current-ledger crosswalk has 18 proposed-sale matches, zero missing Form 144 acceptance clocks, zero missing Form 4 acceptance clocks, and zero unresolved acceptance-clock rows. A total of 1,031 Form 144 sale-detail rows recovered acceptance from the sidecar (detail rows, not unique accessions); two of the 18 matched proposed-sale rows were recovered.
- Seven Form 4 sale accessions still lack a verified single-owner sidecar; three transaction-reuse groups remain quarantined. Signal-eligible matches: zero.
- Acceptance-to-first-seen upper-bound median is 4.79 hours across 1,104 rows. The 912 bounded-poll rows have a 4.69-hour median and 28.15-hour maximum; 142 initial-baseline rows have no lower bound and include the 45.18-hour maximum; 50 possible feed-window-gap rows have a 0.32-hour median. These are collector receipt upper bounds, **not SEC public-dissemination latency**.
- Public availability certified: zero. Signal eligible: zero. First-seen upper bounds remain conservative availability constraints, not exact publication timestamps.

## Research disposition and next gate

Phase 727 is a completed data-integrity repair, not an economic signal test. Form 144 remains a proposed-sale notice, not execution confirmation. Do not infer discretionary or informed selling from a Form 144/Form 4 match; compensation/vesting, 10b5-1, owner identity, execution time, and historical universe gates remain.

Next: return to the broader source program—effective-dated issuer/security/class identity and historical F80 membership; continue the SEC 13F/N-PORT identity adjudication; preserve the 13D/G manual-dispatch gate; and continue public-source feasibility for CFTC/SEC FTD and options/microstructure alternatives. Do not purchase data or request vendor quotes without new authorization.

Offline validation: **125 tests passed** in Phase 403; Phase 476 PR regression passed. The live-capture job was skipped on the PR event. No returns/alpha/OOS/bootstrap/LOO result; holdout untouched. No signal promoted; no production, universe, parameter, exposure, cost, capital or holding-period changes. Data spend USD 0. **F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.**

---

# Current research snapshot — Phase 726 (2026-11-30)

**Latest completed major phase:** [Phase 726 — SEC Form 4/A residual anomaly cross-code and footnote-context audit](research/PHASE726_FORM4_RESIDUAL_CORRECTION_AUDIT_2026-11-30.md)  
**Compact manifest:** [Phase 726 candidate manifest](research/phase726_form4_residual_correction_candidate_manifest_2026-11-30.json)  
**State addendum:** [Phase 726 Smart Money Research addendum](research/SMART_MONEY_RESEARCH_STATE_ADDENDUM_2026-11-30_PHASE726.md)  
**Live evidence:** [Actions run 46328307471](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46328307471) · [artifact 15337510862](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46328307471/artifacts/15337510862)  
**Integration:** [PR #292 — merged](https://github.com/jafelix81/NuevaEstrategia/pull/292) · merge commit 7a641e7e55df67253b29979e29619cdceaeafa71.

## Current findings

- Phase 726 re-fetched and SHA-256 validated all nine original Form 4 XML submissions containing the nine residual future-dated P/A rows left after Phase 725.
- All 38 deterministic later Form 4/A candidates from the Phase 724 reporting-owner history census were retrieved and adjudicated. Thirty-seven were confirmed as same-issuer candidates; one owner-history candidate was cross-issuer and excluded.
- The excluded accession 0001415889-23-004868 belongs to issuer CIK 0001380936, not target issuer CIK 0001864208. The official SEC filing index is preserved in the candidate manifest; the collector fetched the document using its actual issuer CIK and recorded the exclusion explicitly.
- Among the 37 same-issuer candidates: zero strict non-date transaction-row matches, zero relaxed security/shares/price matches, zero unique economic matches and zero row-linked transaction-date correction text.
- One target had no later candidate in the frozen owner-history census. Therefore all nine residual future-dated P/A rows remain unresolved and quarantined. The negative result is bounded by the frozen candidate census; it does not prove that no other amendment exists or that the reported dates are wrong.
- The SEC User-Agent transport issue was corrected by reusing the shared Phase 616/635/662 resolver: valid Actions secret first, established Phase 401 project-contact fallback second, fail closed if both are invalid. The secret was empty during live capture, but the validated fallback worked without logging or persisting the contact.

## Research disposition and next gate

Phase 726 is a completed negative data-adjudication phase, not an economic signal test. Preserve the 16 Phase 725 candidate corrections as a separate versioned layer and keep the nine residual observations excluded from any insider-buying feature. Next, complete effective-dated issuer/security/class/listing identity and historical F80 membership before constructing an event panel or testing returns.

SEC Form 4 remains a viable historical event source but not a validated predictive signal. FINRA rights hold remains. SEC 13D/G's 44-header sample remains manual-dispatch-only. CFTC history remains prospectively under-sampled for an outcome test. OCC automated ingestion is no-go under published website terms; Cboe volatility surfaces remain license/PIT/universe gated. No historical options vendor has been approved or purchased.

Offline regression: **169 tests passed**. Live run and PR check passed. No returns/alpha/OOS/bootstrap/LOO result; holdout untouched. No signal promoted; no production, universe, parameter, exposure, cost, capital or holding-period changes. Data spend USD 0. **F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.**

---


**Latest completed major phase:** [Phase 725 — SEC Form 4/A XML-level date correction adjudication](research/PHASE725_SEC_FORM4_AMENDMENT_DATE_ADJUDICATION_2026-11-29.md)  
**Compact manifest:** [Phase 725 JSON](research/phase725_form4_amendment_date_adjudication_2026-11-29.json)  
**State addendum:** [Phase 725 Smart Money Research addendum](research/SMART_MONEY_RESEARCH_STATE_ADDENDUM_2026-11-29_PHASE725.md)  
**Live evidence:** [Actions run 46326086038](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46326086038) · [artifact 15335572298](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46326086038/artifacts/15335572298)  
**Integration:** [PR #291 — merged](https://github.com/jafelix81/NuevaEstrategia/pull/291) · merge commit 934d9402d4a4a851990fc474d922fd2670556877.

## Current findings

- Phase 725 re-fetched and validated 14 original/candidate XML documents across seven same-owner/same-period Form 4/Form 4/A pairs. All original hashes matched Phase 722; all original Form 4 and candidate Form 4/A acceptance headers passed.
- The seven pairs contain 17 future-dated P/A rows. Sixteen have unique one-to-one matches on all compared non-date fields in a later Form 4/A; every candidate replacement date is on or before the original filing date. Zero of the 16 matched candidate dates remain after the original filing date.
- Five pairs have complete non-date P/A row-set equality with transactionDate as the only changed field; one 2006 pair is a partial match; one 2020 pair has no economic-row match.
- Four of seven candidate filings have explicit transaction-date correction language in remarks/referenced footnotes; all seven have some correction/error/amendment language flags. These are deterministic text flags, not legal conclusions.
- Candidate Form 4/A acceptance occurred 1–206 calendar days after the original Form 4 filing. The correction's point-in-time availability must use the amendment acceptance clock; do not backdate it to the transaction date or original filing.
- The seven pairs cover 17 of the 25 Phase 722 anomalies. Sixteen are high-confidence correction candidates; nine remain unresolved (one unmatched in the seven pairs plus eight rows outside them). No explicit prior-accession pointer was established, so lineage remains inferred rather than authoritative.

## Research disposition and next gate

Phase 726: investigate the remaining nine rows, preserve the original and amendment knowledge clocks, and then complete effective-dated issuer/security/class/listing identity and historical F80 membership. Do not create an insider feature until the remaining anomalies and historical universe mapping are adequately resolved.

The 16 candidate corrections are a separate, versioned adjudication layer; raw SEC observations remain preserved. SEC Form 4 is a viable historical event source but not a validated predictive signal. FINRA rights hold remains; SEC 13D/G's 44-header sample still requires manual dispatch; CFTC history remains insufficient for an outcome test; no historical options vendor has been approved or purchased.

Offline regression: 148 tests passed. No returns/alpha/OOS/bootstrap/LOO result; holdout untouched. No signal promoted; no production, universe, parameter, exposure, cost, capital or holding-period changes. Data spend USD 0. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.

---

# Current research snapshot — Phase 724 (2026-11-29)

**Latest completed major phase:** [Phase 724 — SEC Form 4/A correction lineage and later same-owner filing search](research/PHASE724_SEC_FORM4_CORRECTION_LINEAGE_AND_LATER_OWNER_FILING_SEARCH_2026-11-29.md)  
**Compact manifest:** [Phase 724 JSON](research/phase724_sec_form4_correction_lineage_audit_2026-11-29.json)  
**State addendum:** [Phase 724 Smart Money Research addendum](research/SMART_MONEY_RESEARCH_STATE_ADDENDUM_2026-11-29_PHASE724.md)  
**Live evidence:** [Actions run 46325369769](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46325369769) · [artifact 15335806953](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46325369769/artifacts/15335806953)  
**Integration:** [PR #290 — merged](https://github.com/jafelix81/NuevaEstrategia/pull/290) · merge commit 1654f903e665bf99e23a2dd47863223fca641c17.

## Current findings

- Phase 724 revalidated the 15 original Form 4 XML files and queried 30 issuer/reporting-owner SEC submissions histories from 2006-03-21 through 2026-11-29. All 15/15 target accessions were present; 30 submissions JSON files were sufficient, with no archive chunks required.
- 176 candidate Form 4/4A filings were inspected: 115 Form 4/A and 61 Form 4. Of these, 142 same-issuer filings passed the 4/A-aware accession, filing-date and acceptance-header checks. No issuer-history fetch failures or candidate caps.
- There were 30 same-owner candidates: 18 Form 4/A and 12 later Form 4. Seven same-owner/same-period Form 4/A candidates had relevant row overlap: six possible date-correction candidates and one unresolved same-period amendment.
- The six possible date-correction candidates match 16 of the 25 anomalous P/A rows on all compared non-date transaction fields; the date-inclusive fingerprints do not match. This suggests the reported transaction date changed in those amendments, but the corrected dates have not yet been adjudicated relative to the original filing date. Candidate linkage is inferred from issuer, exact owner set, period and row economics; it is not an explicit prior-accession link.
- The 2020 same-owner/same-period 4/A candidate has no economic-row overlap. Twelve later same-owner Form 4 candidates around the reported future dates yielded zero exact or date-agnostic row matches.
- All 25 original rows remain quarantined. No P-code is treated as proof of open-market execution or of informed intent.

## Research disposition and next gate

Phase 725: compare the complete P/A row sets in each of the seven original/4/A pairs; test whether the 16 date-agnostic matches are true one-to-one date-only amendments and whether replacement dates fall on/before the original filing date; inspect remarks/footnotes for correction language using flags only. Keep unresolved observations quarantined.

After that, resolve effective-dated issuer/security/class/listing identity and historical F80 membership before constructing high-specificity insider features. SEC Form 4 is a viable historical event source, not a validated predictive signal. FINRA rights hold remains; SEC 13D/G's 44-header sample still requires manual dispatch; CFTC history remains insufficient for an outcome test; no historical options vendor has been approved or purchased.

Offline regression: 136 tests passed. No returns/alpha/OOS/bootstrap/LOO result; holdout untouched. No signal promoted; no production, universe, parameter, exposure, cost, capital or holding-period changes. Data spend USD 0. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.

---

# Current research snapshot — Phase 723 (2026-11-29)

**Latest completed major phase:** [Phase 723 — SEC Form 4 deemed-execution and transaction-timeliness audit](research/PHASE723_SEC_FORM4_DEEMED_EXECUTION_TIMELINESS_FIELD_AUDIT_2026-11-29.md)  
**Compact manifest:** [Phase 723 JSON](research/phase723_sec_form4_deemed_execution_timeliness_field_audit_2026-11-29.json)  
**State addendum:** [Phase 723 Smart Money Research addendum](research/SMART_MONEY_RESEARCH_STATE_ADDENDUM_2026-11-29_PHASE723.md)  
**Live evidence:** [Actions run 46319401573](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46319401573) · [artifact 15333092430](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46319401573/artifacts/15333092430)  
**Integration:** [PR #289 — squash-merged](https://github.com/jafelix81/NuevaEstrategia/pull/289), merge commit `5292c5b3e27ef3de286de9b24a5c8c2a0aac804f`.

## Current findings

- Phase 721 reconciled the deterministic 170-accession Form 4 sample against original XML using explicit two-decimal numeric normalization and stable-key footnote mapping.
- Phase 722 confirmed 25 P/A rows with transactionDate later than filing_date in 15 original filings; all 15 XML hashes matched. Gaps were 1–365 calendar days (median 9, p90 298, max 365); no footnote was attached directly to transactionDate.
- Phase 723 re-fetched the same 15 filings and audited the 25 rows for Column 2A `deemedExecutionDate` and `transactionTimeliness`. Both fields have **zero nonblank values**: deemedExecutionDate absent 15 / empty 10; transactionTimeliness absent 16 / empty 9. All 25 rows are Form type 4, common stock, P/A, equitySwapInvolved=0; 22 direct and 3 indirect. All 15 original XML hashes and metadata checks match.
- The special Rule 16a-3(g)(2)–(3) deemed-execution notification mechanism is not documented in these XML rows. This does not prove no plan existed or establish a violation. Representative SEC documents include a one-year future date in a 2018 filing and several future dates of 10–204 days; these may be typographical, advance/contractual or other unusual reports, still unresolved.
- All 25 rows remain quarantined from insider-signal candidates. Do not infer open-market execution from P-code or use transaction date as public availability.
- Phase 723 live run 46319401573, artifact 15333092430; offline regression 121 tests passed. PR #289's offline validation passed; live downloads were skipped on PR validation to avoid duplicate SEC requests.

## Research disposition and next gate

Next: inspect later Form 4/A corrections and subsequent filings by the same reporting owners around the future dates, using original filing history to distinguish typo, advance/contractual report and other exceptions. Then resolve effective-dated issuer/security/class/listing identity and historical F80 membership before constructing high-specificity insider features and testing incremental value against frozen LTM/F80.

SEC Form 4 remains a viable historical source for event-panel construction, not a validated predictive signal. FINRA rights hold remains; SEC 13D/G's 44-header sample still requires manual dispatch; CFTC history remains insufficient for an outcome test; no historical options vendor has been approved or purchased.

No returns/alpha/OOS/bootstrap/LOO result; holdout untouched. No signal promoted; no production, universe, parameter, exposure, cost, capital or holding-period changes. Data spend USD 0. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.

---

# Current research snapshot — Phase 722 (2026-11-29)

**Latest completed major phase:** [Phase 722 — SEC Form 4 after-filing-date primary-source semantic adjudication](research/PHASE722_SEC_FORM4_AFTER_FILING_DATE_PRIMARY_SOURCE_SEMANTIC_ADJUDICATION_2026-11-29.md)  
**Compact manifest:** [Phase 722 JSON](research/phase722_sec_form4_after_filing_date_primary_source_semantic_adjudication_2026-11-29.json)  
**State addendum:** [Phase 722 Smart Money Research addendum](research/SMART_MONEY_RESEARCH_STATE_ADDENDUM_2026-11-29_PHASE722.md)  
**Live evidence:** [Actions run 46318921610](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46318921610) · [artifact 15332957070](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46318921610/artifacts/15332957070)  
**Integration:** [PR #288 — squash-merged](https://github.com/jafelix81/NuevaEstrategia/pull/288), merge commit `d3fdd5268234877ddf519f3437f7375e530ef6d1`.

## Current findings

- Phase 721 reconciled the full deterministic 170-accession Form 4 sample against original XML using explicit two-decimal numeric normalization and stable-key footnote mapping.
- Phase 722 re-fetched the 15 accessions containing 25 P/A rows where `transactionDate > filing_date`. All 15 original XML hashes matched Phase 721; headers, Form type 4, issuer CIK/symbol, owner counts, P/A row counts and future-row counts matched 15/15.
- The 25 future-dated rows have gaps of 1–365 calendar days (median 9, p90 298, maximum 365). `periodOfReport` is before filing in 10/15, on filing date in 4/15 and after filing in 1/15; 24/25 future rows are after `periodOfReport`.
- No footnote is attached directly to `transactionDate`; 15 footnote references occur on other fields. Two filings contain plan/10b5 keyword context, one agreement/contract, one grant/award/exercise; no remarks keyword flags. `AFF10B5ONE` is absent in 13 and FALSE in two; no TRUE.
- These rows are confirmed in primary XML but their economic/legal meaning is unresolved. All 25 are quarantined from any signal candidate. The standard Form 4 two-business-day rule and its limited plan-notification deemed-execution exception do not, by themselves, explain multi-month gaps if transactionDate is the execution date. No violation is inferred.
- Phase 722 live run 46318921610 produced artifact 15332957070. Its live job succeeded; the first run's independent offline job had a synthetic-test error in an unused gap-summary placeholder. The placeholder was removed; offline regression passed 114 tests in run 46318958777 and again in PR run 46319109684. PR live downloads were skipped to avoid duplicate SEC requests.

## Research disposition and next gate

Do not use the 25 rows as executed insider purchases until primary-document transaction coding, filing context and date semantics are adjudicated. Some sampled filings show apparent one-off future dates and possible typo/scheduled-purchase hypotheses; these remain hypotheses. Next: classify the 15 documents at transaction-row level, then resolve effective-dated issuer/security/class/listing identity and historical F80 membership before constructing high-specificity insider features and testing incremental value against frozen LTM/F80.

SEC Form 4 remains a viable historical source for event-panel construction, not a validated predictive signal. FINRA rights hold remains; SEC 13D/G's 44-header sample still requires manual dispatch; CFTC history remains insufficient for an outcome test; no historical options vendor has been approved or purchased.

No returns/alpha/OOS/bootstrap/LOO result; holdout untouched. No signal promoted; no production, universe, parameter, exposure, cost, capital or holding-period changes. Data spend USD 0. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.

---

# Current research snapshot — Phase 721 (2026-11-29)

**Latest completed major phase:** [Phase 721 — SEC Form 4 precision-aware primary-source reconciliation](research/PHASE721_SEC_FORM4_PRECISION_AWARE_PRIMARY_RECONCILIATION_2026-11-29.md)  
**Compact manifest:** [Phase 721 JSON](research/phase721_sec_form4_precision_aware_primary_reconciliation_2026-11-29.json)  
**State addendum:** [Phase 721 Smart Money Research addendum](research/SMART_MONEY_RESEARCH_STATE_ADDENDUM_2026-11-29_PHASE721.md)  
**Live evidence:** [Actions run 46316078498](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46316078498) · [artifact 15330979582](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46316078498/artifacts/15330979582)  
**Integration:** [PR #287 — squash-merged](https://github.com/jafelix81/NuevaEstrategia/pull/287), merge commit `ad3818cee56c170e17af85ec4cd64a229d60503e`.

## Current findings

- Phase 718 retrieved and parsed 170/170 deterministic Form 4 primary filings across 12 stratified quarters. Initial exact row and footnote-reference fingerprints matched 116/170 and 114/170.
- Phase 719 rechecked the 67-accession union of residuals. Remaining numeric differences were concentrated in price (50 accessions) and shares (8); maximum sorted absolute difference was 0.005. At two decimals, price and shares distributions matched across 131 non-numeric-key groups.
- Phase 720 corrected transaction-code footnote field mapping.
- Phase 721 rechecked 74 accessions (67 residuals + 7 controls). Issuer CIK, reporting-owner counts, stable non-numeric row keys, explicit two-decimal row multisets, stable-key footnote references and mapped footnote field/ID multisets all matched 74/74. Twenty retained exact full fingerprints; the 54 numeric residuals reconciled at the documented two-decimal representation level. Combined with the 96 accessions outside the residual/control union that were already exact matches, the 170-accession sample is reconciled under these comparator rules.
- All 15 after-filing-date targets (25 P/A rows) match the original XML on date counts and precision-aware row multisets. This confirms the dates are present in the primary source, not their legal/economic meaning or actual execution timing.
- Twelve sample archive hashes match the Phase 714 catalog; zero unmapped/XML-only footnote fields; zero accession bucket changes.
- The 74 primary filings contain sparse open-market/private keyword mentions. These remain text observations, not proof of venue, execution, discretion or informed intent.
- Phase 721 offline regression passed 105 tests; both live and offline jobs succeeded. PR #287's four offline PR checks passed; live downloads were skipped on PR validation to avoid duplicate SEC requests.

## Research disposition and next gate

SEC Form 4 remains a viable historical source for event-panel construction, **not a validated predictive signal**. Next: adjudicate the 15 after-filing-date cases and 25 rows from original XML context; build effective-dated issuer/security/class/listing identity and historical F80 membership; only then construct high-specificity insider features and test incremental value against frozen LTM/F80 using chronological OOS, identical exposure/costs, bootstrap/LOO and untouched holdout.

FINRA rights hold remains. SEC 13D/G's 44-header sample still requires manual workflow dispatch. CFTC history remains insufficient for an outcome test. No historical options vendor has been approved or purchased.

No signal promoted; no incremental alpha; no new OOS/bootstrap/LOO result; holdout untouched. No production, universe, parameter, exposure, cost, capital or holding-period changes. Data spend USD 0. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.

---

# Current research snapshot — Phase 715 (2026-11-29)

**Latest completed major phase:** [Phase 715 — SEC Form 4 EDGAR acceptance-header PIT audit](research/PHASE715_SEC_FORM4_EDGAR_ACCEPTANCE_HEADER_PIT_AUDIT_2026-11-29.md)  
**Reproducible manifest:** [Phase 715 JSON](research/phase715_sec_form4_edgar_acceptance_header_pit_audit_2026-11-29.json)  
**Corrected live evidence:** [Actions run 46268227076](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46268227076) · [artifact 15312882281](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46268227076/artifacts/15312882281)  
**Integration:** [PR #284 — squash-merged](https://github.com/jafelix81/NuevaEstrategia/pull/284)

## Current findings

- Phase 714 established full SEC Form 3/4/5 archive coverage: 83/83 quarterly archives from 2006Q1 through 2026Q3, 930,565,342 bytes, zero core-cohort quarantines, and 355,718/355,718 footnote references resolved. See [Phase 714 report](research/PHASE714_SEC_FORM4_FULL_QUARTER_ARCHIVE_CENSUS_2026-11-29.md).
- Phase 715 recovered original EDGAR acceptance timestamps in **60/60** deterministic Form 4 P/A accessions from six stratified quarters, with 47 unique symbols. Header accession, form type, filed date and acceptance date matched in every sample; zero HTTP/network errors or header mismatches.
- Sample clock distribution: 40 accepted after 16:00 ET, 18 between 09:30–16:00, and 2 before 09:30. These are time-of-day buckets, not exchange-session classifications.
- Latest transaction date to filing date: median 1 calendar day, p90 4, maximum 188 days in one older CAT accession. Keep transaction date separate from filing/acceptance availability.
- A first parser attempt missed all 60 acceptance timestamps because it expected a colon-delimited field; SEC text uses the SGML `<ACCEPTANCE-DATETIME>` tag. Parser and regression tests were corrected, and the corrected live sample passed 60/60. This was a parser-format false negative, not a source-coverage failure.
- SEC PDS documentation describes immediate dissemination of accepted public submissions to subscribers and an acceptance/dissemination process usually no longer than two minutes. Acceptance time is still not treated as exact first-public web receipt. For conservative backtests, compute the next XNYS session open after acceptance; this calendar is not yet implemented.
- P means open-market **or private** purchase. It is not proof of exchange execution or informed intent.
- Full-archive multi-owner accessions, footnote-based trade-type classification, effective-dated security identity and historical F80 membership remain unresolved. Static symbol overlap is not historical F80 membership.
- Phase 714/715 did not test returns, alpha, OOS, bootstrap/LOO or holdout. No signal was promoted; no production or strategy change; data spend USD 0.

## Actions and integration state

- Phase 715 live [46268227076](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46268227076): offline regression 21/21 and live sample both succeeded.
- Phase 715 PR #284 was squash-merged at `f69dcabdb182a4f4bbf767f65dc4a379d8eb5c1b`.
- Phase 714 PR #283 was squash-merged at `299a3fa76e1a16ae93f6236b1da6d04f53d2a1e3`.
- `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.

## Next research gate

Build a reproducible XNYS next-session-open timestamp from EDGAR acceptance time, including holidays and early closes; compare recent acceptance times with live first-seen captures; adjudicate multi-owner Form 4 filings; classify P-code footnotes as market-open/private/other/unknown; map securities and historical F80 membership. Only after these gates should insider features be tested against frozen LTM/F80 with chronological validation, identical exposure/costs, bootstrap/LOO and untouched holdout.

FINRA rights hold remains. SEC 13D/G's 44-header sample still requires manual workflow dispatch. CFTC history remains insufficient for an outcome test. No historical options vendor has been approved or purchased.

---

# Current research snapshot — Phase 714 (2026-11-29)

**Latest completed major phase:** [Phase 714 — full SEC Form 3/4/5 quarterly archive coverage census](research/PHASE714_SEC_FORM4_FULL_QUARTER_ARCHIVE_CENSUS_2026-11-29.md)  
**Reproducible compact manifest:** [Phase 714 JSON](research/phase714_sec_form4_full_quarter_archive_census_2026-11-29.json)  
**Detailed per-quarter evidence:** [Actions artifact 15311595254](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46263548782/artifacts/15311595254)  
**Implementation:** [PR #283 — squash-merged](https://github.com/jafelix81/NuevaEstrategia/pull/283)

## Current findings

- The full SEC Insider Transactions archive listing contained 83 unique quarterly archives from 2006Q1 through 2026Q3. All 83 were downloaded once and ZIP-verified: 930,565,342 bytes total, zero download failures.
- Core SUBMISSION / REPORTINGOWNER / NONDERIV_TRANS integrity passed in 83/83 quarters; zero core quarantines.
- The archive census contains 809,273 original Form 4 Table-I P/A candidate rows across 393,127 quarterly-summed accessions. These are not 809,273 confirmed open-market trades: code P includes open-market or private purchases.
- All 355,718 candidate footnote references resolved. 37,982 accessions (9.6615%) have multiple reporting owners; transaction-to-owner attribution is not certified.
- 13,709 rows match the immutable 335-symbol snapshot by exact symbol (1.6940%). This is static overlap only, not historical F80 membership.
- Phase 271 anchor counts reproduced exactly: 2012Q1 = 6,702 and 2026Q3 = 5,007.
- AFF10B5ONE is absent in 68 quarters and present in 15 (2023Q1–2026Q3); absent/blank is never interpreted as FALSE.
- All 83 quarters carry auxiliary OWNER_SIGNATURE duplicate-key warnings (15,834 duplicate-key rows; 5,515 affected accessions, quarterly sums). Core transaction cohort integrity passes independently; no auxiliary records were silently deduplicated or repaired.
- Exact per-quarter ZIP hashes, table counts and diagnostics are preserved in the Actions artifact. The compact manifest records the listing hash, aggregate counts and artifact digest. Raw archives, transaction rows and owner details were not committed.

## Actions and integration state

- Live census [46263548782](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46263548782): both jobs succeeded.
- PR regression [46263585364](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46263585364): offline regression succeeded; live census was skipped to avoid duplicate downloads.
- PR #283 was squash-merged at `299a3fa76e1a16ae93f6236b1da6d04f53d2a1e3`. Main HEAD at integration: `299a3fa76e1a16ae93f6236b1da6d04f53d2a1e3`.
- Follow-up PR checks after final report/manifest updates [46267593741](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46267593741), [46267596410](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46267596410), and [46267629525](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46267629525) all completed successfully.
- Phase 714 branch and workflow are integrated; no live SEC download remains active or queued.

## Research disposition

SEC Form 4 is admitted as a **historically viable source for further event-panel construction**, not yet as a predictive signal. Required next gates: recover original EDGAR acceptance headers and conservative first-public availability; distinguish market-open from private P-code transactions using footnotes and primary filings; resolve multi-owner transaction attribution; build an effective-dated security master and historical F80 membership. Only after these gates should Form 4 features be tested against frozen LTM/F80 with chronological validation and identical costs/exposure.

FINRA rights hold remains. SEC 13D/G's 44-header sample still requires manual workflow dispatch. CFTC history remains insufficient for an outcome test. No historical options vendor has been approved or purchased.

No signal promoted, no incremental alpha demonstrated, no new OOS/bootstrap/LOO result, and holdout untouched. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen. No production, universe, parameter, exposure, cost, capital or holding-period changes. Data spend USD 0.

---

# Current research snapshot — Phase 712 (2026-11-29)

**Latest audit:** [Phase 712 — SEC 13F Official List membership as of filing date](research/PHASE712_SEC13F_ASOF_FILING_DATE_OFFICIAL_LIST_AUDIT_2026-11-29.md)  
**Reproducible manifest:** [Phase 712 JSON](research/phase712_sec13f_asof_filing_date_official_list_audit_2026-11-29.json)  
**Addendum:** [Phase 712 Smart Money Research state addendum](research/SMART_MONEY_RESEARCH_STATE_ADDENDUM_2026-11-29_PHASE712.md)  
**Implementation:** [PR #281 — squash-merged](https://github.com/jafelix81/NuevaEstrategia/pull/281)

## Current findings

- SEC Rule 13f-1(c) allows reliance on the most recent Official List published by the Commission. A late amendment must therefore be evaluated against the latest list available on its filing date, not solely against the list edition named by its historical report period.
- Phase 712 reprocessed 3,830,274 INFOTABLE rows from the 2026 Jun–Aug SEC 13F archive. It found 2,700 non-option-like CUSIP check-digit-mismatch rows across 1,588 distinct as-filed CUSIPs, 2,652 accession/security clusters, 179 accessions and 167 filers.
- **All 2,700/2,700 as-filed identifiers were absent from the latest Official List selected by filing date**: 895 rows against 2026Q1 and 1,805 against 2026Q2. No CUSIP repair, fuzzy matching or ADR substitution was applied.
- The 22 older-report-quarter rows from Phase 711 are included in the 2,700: 13 (2019Q2), 1 (2021Q3), 2 (2024Q4) and 6 (2025Q3). All 22 are also absent from the list available on their 2026 filing dates.
- Among the 2,678 rows with a report-period list comparison, 12 used a different list version under the filing-date rule (7: 2025Q4→2026Q2; 5: 2026Q1→2026Q2). No membership outcome changed: zero rows were reclassified as listed or not listed.
- Phase 711's historical-quarter PDF comparison remains useful descriptively, but Phase 712 is the controlling filing-date eligibility screen for these 2026 amendments.
- This is a reportability/data-quality quarantine, not evidence of informed trading, filer intent, or alpha. No effective-dated security master, historical F80 membership, or first-public-availability ledger was created.

## Actions and integration state

- Live run [46261206699](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46261206699) passed both jobs: 8/8 offline tests and the full SEC live audit. Artifact [15310491018](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46261206699/artifacts/15310491018), ZIP SHA-256 `a3170edb43e73ad6407856f36d1280554f9b023999c0030416dabc19d976afb8`.
- PR #281 was squash-merged into main at `dee9696c84b448ecd39b7199173e360b78b61340`; main HEAD at merge is the same SHA. Phase 712 was developed on a clean branch from main and does not depend on the unmerged Phase 707–711 branch.
- PR #280 remains a draft and was 43 commits ahead / 4 behind main at preflight; do not merge it until its branch is rebased and its stacked dependency chain is reviewed. Phase 712 is a separate, main-based integration.
- The run did not alter production or strategy code. Data spend USD 0.

## Research disposition

Quarantine all 2,700 as-filed identifiers from 13F signal features pending independent identity adjudication. Next: apply filing-date list selection to additional historical cohorts, resolve intended security/class identity with primary sources, and build a first-public-availability ledger before any F80 join. Keep 13F as a delayed quarterly snapshot hypothesis, not trade flow.

FINRA rights hold remains; the SEC 13D/G 44-header live sample still requires manual dispatch; the CFTC sample remains insufficient for an outcome test; no historical options vendor has been approved or purchased.

Signals promoted 0; incremental alpha none; no new OOS/bootstrap/LOO; holdout untouched. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen. No strategy, universe, parameter, exposure, cost, capital or holding-period changes.

---

# Current research snapshot — Phase 706 (2026-11-29)

**Latest audit:** [Phase 706 — Pacer 13F CUSIP cross-filer corroboration census](research/PHASE706_PACER_13F_CUSIP_CROSSFILER_CORROBORATION_2026-11-29.md)  
**Reproducible summary:** [Phase 706 compact JSON manifest](research/phase706_pacer_cusip_crossfiler_corroboration_2026-11-29.json)  
**Addendum:** [Phase 706 Smart Money Research state addendum](research/SMART_MONEY_RESEARCH_STATE_ADDENDUM_2026-11-29_PHASE706.md)  
**Implementation PR:** [#279 — squash-merged](https://github.com/jafelix81/NuevaEstrategia/pull/279)

## Current findings

- Phase 706 tested all 1,032 distinct Pacer non-option-like check-digit mismatch CUSIPs / 1,038 issuer-class clusters against other filers in the official 2018 Q1 and 2026 Jun–Aug SEC 13F archives.
- The 1,032 check-digit-only candidates had zero cross-filer matches in either archive and zero exact issuer/class/report-period matches. The blind check-digit-only crosswalk hypothesis is killed for this Pacer cohort.
- Original as-filed CUSIPs did recur, but without exact issuer/class matches: 118 unique values / 119 clusters in the 2026 archive and 77 / 78 in 2018. Occurrences were under same-issuer/different-class or different-issuer labels; these are unresolved, not identity confirmations.
- The scan covered 5,710,005 rows in total, with zero unjoined accession rows and zero missing filer CIK rows. SUBMISSION.CIK is the filer identity; accession prefixes are not used.
- No source CUSIP was changed, no row was dropped/deduplicated, and no security master or historical F80 membership was created.

## Mainline and Actions state

- PR #279 was squash-merged at 2026-11-29 10:00:43 UTC; merge commit and main HEAD at merge: 5c84c2521d80cf3723b0c5edd1b1d93af8f7c133.
- Push run [46249799008](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46249799008): offline 5/5 and bounded live scan passed. Artifact [15305980466](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46249799008/artifacts/15305980466), SHA-256 39a979ba4f8124a95a59a920f28b05444ce21ea9b237c317a04ab24937be3f12.
- PR validation [46249816393](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46249816393) passed 5/5; after documentation was added, Phase 706 PR run [46250124119](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46250124119), Phase 460 [46250124123](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46250124123) and Phase 461 [46250124179](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46250124179) all completed successfully. Live jobs were not duplicated.
- Repository inventory after merge: 8,532 Actions runs; latest 100 = 84 success / 16 failure / 0 cancelled / 0 active / 0 queued; 440 branches; 86 open PRs; 114 workflow files.
- No workflow remains active or queued. The latest observed runs are all completed; no duplicate live workflow was launched.

## Research disposition

Next: use independent SEC N-PORT, 13D/G and issuer filings to test whether any as-filed values can be mapped to a unique security and class on an effective-dated basis. Keep all ambiguous identifiers quarantined. Do not substitute check-digit-only candidates or current ticker mappings.

FINRA rights hold remains; SEC 13D/G live sample still requires manual dispatch; CFTC sample remains insufficient for predictive validation; no historical options vendor approved or purchased.

F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen. No signal promoted, no incremental alpha demonstrated, no new OOS/bootstrap/LOO result, and holdout untouched. Data spend USD 0.

---

## Historical snapshot — Phase 699 (2026-11-29)

**Latest audit:** [Phase 699 — SEC 13F filing-date value regime and holdings integrity](research/PHASE699_SEC13F_VALUE_REGIME_AND_HOLDINGS_INTEGRITY_2026-11-29.md)  
**Reproducible summary:** [Phase 699 JSON](research/phase699_sec13f_value_regime_and_holdings_integrity_2026-11-29.json)  
**Addendum:** [Phase 699 state addendum](research/SMART_MONEY_RESEARCH_STATE_ADDENDUM_2026-11-29_PHASE699.md)  
**Implementation PR:** [#272](https://github.com/jafelix81/NuevaEstrategia/pull/272)

- Preflight before Phase 699: main HEAD 9f6735aabbdb6cc2b59d57f55e985753effada4f; 8,458 Actions runs; latest 100 = 81 success / 15 failure / 4 cancelled / 0 active; 86 open PRs before PR #272. First 100 branches were inspected; no active/queued workflow was duplicated. PR #272 was squash-merged after Phase 699 offline 15/15 and Phase 460/461 regressions passed; merge commit f4798106d34f9bc4695c29c6821604638f4b355a. Post-merge inventory: 8,462 Actions runs; latest 100 = 81 success / 15 failure / 4 cancelled / 0 active; 86 open PRs. Main HEAD at merge: f4798106d34f9bc4695c29c6821604638f4b355a.
- Final live run [46230057469](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46230057469) succeeded; offline regression 15/15. Artifact [15297374281](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46230057469/artifacts/15297374281), ZIP SHA-256 256136e741ca05ce3b4040afaab86c660e0e4d3d3c857b72f3a23bcb791a61e2.
- **Actual holdings data:** 18,422 filings and 5,710,005 INFOTABLE rows across 2018 Q1 and 2026 Jun–Aug. CUSIP is 100% present/9 characters; zero duplicate line keys, orphan rows or missing line keys. FIGI is 0/1,879,731 in 2018 and 447,779/3,830,274 (11.69%) in 2026.
- **Filing-date unit regime:** nearest thousand before 2023-01-03; nearest dollar from 2023-01-03. Values remain as filed; no automatic rescaling. The AMS Q3 2026 raw XML case has a retrospective 1,000x price-ratio candidate despite the post-2023 dollar rule; quarantined.
- **Amendment/confidentiality-aware comparison:** 4,758 full-table comparable filings in 2018 (entry matches 4,513; 245 mismatches; large value mismatches 229) and 9,674 in 2026 (entry matches 9,525; 149 mismatches; large value mismatches 130). 767/147 additional value totals are within a conservative per-row rounding bound. Confidential omissions and additive NEW HOLDINGS amendments are excluded from full-table comparison.
- **Primary XML exceptions:** Ascentis Q2 2026 original/restatement share the same 1,917-row information-table hash and 37,141,506 row sum, while both cover pages state 67,453 entries / 1,714,726,809; quarantine. BSN Q1 2026 is a 14-row NEW HOLDINGS amendment and must be applied additively. AMS Q3 2026's 15 rows sum to cover total 289,276 but the prior price screen suggests a 1,000x candidate; no normalization.
- Phase 698's earlier SummaryPage checks were manager-group cardinality checks, not row-level entry/value reconciliation. Phase 699 is the first actual holdings row/value reconciliation.
- 13F is a delayed quarterly snapshot (generally due within 45 days after quarter-end), not real-time flow. It omits short positions and written options. Exact acceptance timestamps were recovered for four sample SEC index pages only; the index does not label timezone and these are not a universe-wide first-seen/public-availability clock.
- FINRA rights hold remains. SEC 13D/G's 44-header live sample still requires manual workflow dispatch. CFTC has no new outcome evidence. No historical options vendor has been approved or purchased.
- **Disposition:** source feasibility continues, but 13F is not signal-ready. Signals promoted 0; incremental alpha none; no new OOS/bootstrap/LOO; holdout untouched. Data spend USD 0. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen; no strategy, universe, parameter, exposure, cost, capital or holding-period change.

---

# Current research snapshot — Phase 698 (2026-11-29)

**Latest audit:** [Phase 698 — SEC 13F actual full-quarter dataset revalidation](research/PHASE698_SEC_13F_ACTUAL_DATASET_REVALIDATION_2026-11-29.md)  
**Reproducible summary:** [Phase 698 JSON](research/phase698_sec_13f_actual_dataset_revalidation_2026-11-29.json)  
**Addendum:** [Phase 698 state addendum](research/SMART_MONEY_RESEARCH_STATE_ADDENDUM_2026-11-29_PHASE698.md)

- Preflight inventory before Phase 698 PR validation: 8,450 Actions runs; latest 100 = 82 success / 14 failure / 4 cancelled / 0 active; 431 branches; 86 open PRs. Main was `ac16d9eaa7d0c6fdc7d9339e7ef7eafe8d475e07` during the live data audit. [PR #271](https://github.com/jafelix81/NuevaEstrategia/pull/271) subsequently passed Phase 696, Phase 698 offline, Phase 460 and Phase 461 PR workflows and was squash-merged (15 commits / 9 files). Merge commit: `9be0a07fd9ccf970fc6970d190bdfceea656a214`; documentation-only follow-ups then updated the report and research state on main. Final inventory: 8,454 Actions runs; latest 100 = 84 success / 12 failure / 4 cancelled / 0 active; 431 branches; 85 open PRs.
- **Actual-source revalidation:** [run 46226939701](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46226939701) passed 27/27 offline tests and both public SEC data sets. Artifact [15296228499](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46226939701/artifacts/15296228499). Both ZIPs were downloaded temporarily and hashed; no raw archive was committed.
- **2018 Q1:** 6,570/6,570 SUBMISSION/COVERPAGE accession join; 2,764 OTHERMANAGER2 members / 2,744 groups / 6 multi-member; 1,879,731 INFOTABLE rows; 1,042,851 numeric group-reference tokens, 1,018,107 matched, 24,744 unmatched; 5,017 SummaryPage checks, zero mismatches.
- **2026 Jun–Aug:** 11,852/11,852 SUBMISSION/COVERPAGE join; 3,890 members / 3,887 groups / 2 multi-member; 3,830,274 INFOTABLE rows; 1,463,186 numeric reference tokens, 1,448,672 matched, 14,514 unmatched; 10,036 SummaryPage checks, zero mismatches.
- **Combined:** 5,710,005 INFOTABLE rows streamed; 39,258 unmatched numeric group-reference tokens remain unresolved; eight multi-member groups; zero duplicate/invalid member rows; zero notice INFOTABLE rows; zero orphan/unjoined INFOTABLE rows. The 4,096 distinct nonnumeric-label cap had zero overflow.
- This validates Phase 696's corrected official five-column OTHERMANAGER2 schema and streaming group graph against real archives. It does not parse economic holdings into a panel, run Phase 695 on actual filing chains, certify acceptance/public clocks, map historical F80 securities or produce a signal. All outputs remain signal-ineligible.
- Latest Form 144 [run 46219824418](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46219824418) succeeded: 1,006 structured accessions / 6,594 detail rows; 909 research-observation-eligible, 398 formal plan-date accessions, 353 plan-date/research-observation overlap, zero public-availability-certified and zero signal-eligible. Crosswalk still has 18 descriptive proposed-sale matches and zero signal-eligible matches.
- FINRA rights hold remains. Phase 616's 44-header 13D/G sample still needs manual workflow_dispatch with `run_live_sample=true`; the connected GitHub actions do not expose dispatch.
- **Disposition:** signals promoted 0; incremental alpha none; no new OOS/bootstrap/LOO; holdout untouched. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen. No strategy, universe, parameter, exposure, cost, capital or holding-period change. Data spend USD 0.

---

# Current research snapshot — Phase 694 (2026-11-29)

**Latest audit:** [Phase 694 — SEC 13F stacked-branch integration gate and source-state reconciliation](research/PHASE694_SEC_13F_STACK_INTEGRATION_AND_SOURCE_STATE_AUDIT_2026-11-29.md)  
**Reproducible summary:** [Phase 694 JSON](research/phase694_sec_13f_stack_integration_and_source_state_audit_2026-11-29.json)  
**Addendum:** [Phase 694 state addendum](research/SMART_MONEY_RESEARCH_STATE_ADDENDUM_2026-11-29_PHASE694.md)

- Preflight: main HEAD `bd0b7219a7009a35b7d6ff4cd192a76f31c0d70f`; 8,435 Actions runs; latest 100 = 84 success / 12 failure / 4 cancelled / 0 active/queued; 427 branches; 86 open PRs.
- Latest Form 144 [46193932626](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46193932626): both offline and live jobs succeeded; 52 feed observations, no new accessions/events; 1,104 event accessions, 996 structured accessions / 6,473 detail rows, 108 pending; 908 research-observation-eligible, 392 formal plan-date, 352 bounded plan-date, 40 initial-baseline plan-date without lower bound; zero public-availability-certified and zero signal-eligible. Crosswalk: 18 proposed-sale rows / 16 Form 4 accessions; 96 sale rows / 49 groups / 16 split groups; 3 ambiguous groups quarantined; 7 missing owner identities; 9 multi-owner accessions quarantined; 2 missing acceptance clocks; zero signal matches. Five artifacts and SHA-256 digests are recorded in the Phase 694 report.
- Latest natural Form 4 [46099559273](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46099559273): both jobs succeeded; 156 new accession events, 32 detail rows and 12 owner rows appended; 170 filing headers / 347 transaction rows; 93 code-P/acquired/non-derivative rows remain signal-ineligible. Artifact SHA-256 is recorded in the Phase 694 report.
- CFTC [46105422375]: 3,043 rows, no new reports/revisions, two prospective Russell observations only; insufficient for an outcome test. FINRA [46105917821] predates the rights hold. SEC 13F [46084129349] added four metadata observations but persisted zero raw transaction rows; zero research/signal rows.
- **13F integration block:** PR #230 (Phase 613) is stacked on Phase 612; PR #262 (Phase 675) is stacked on Phase 613. Phase 613 is 137 ahead / 789 behind main; Phase 675 is 145 ahead / 789 behind main. `research/phase48_sec_13f_asof_amendment_state_machine.py` is absent from main. Phase 675's eight new cases are synthetic (22/22 pass), with no holdings XML downloaded. Do not merge either PR directly to main or cherry-pick the selector alone; review/rebase the full dependency chain and validate actual holdings first.
- **SEC 13D/G:** Phase 616 workflow remains on main; the preregistered 44-header sample requires manual `workflow_dispatch` with `run_live_sample=true`. The connected GitHub interface cannot dispatch it.
- No new signal promoted, no incremental alpha, no new OOS/bootstrap/LOO, holdout untouched. FINRA rights hold remains. No vendor contact, quote, paid data or spend. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen; no universe, parameter, exposure, cost, capital, production or holding-period change.

---

# Current research snapshot — Phase 693 (2026-11-28)

**Latest audit:** [Phase 693 — Form 4 current-ledger PIT interval extension and source-state reconciliation](research/PHASE693_FORM4_CURRENT_LEDGER_PIT_INTERVAL_EXTENSION_2026-11-28.md)  
**Reproducible summary:** [Phase 693 JSON](research/phase693_form4_current_ledger_pit_interval_extension_2026-11-28.json)  
**Addendum:** [Phase 693 state addendum](research/SMART_MONEY_RESEARCH_STATE_ADDENDUM_2026-11-28_PHASE693.md)

- Preflight HEAD: `60665bb1eee140293630580244c87d0a75c1d531`; 8,435 Actions runs; latest 100 = 84 success / 12 failure / 4 cancelled / 0 active; 427 branches; 86 open PRs.
- Latest Form 144 [46193932626](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46193932626) ran both offline and live jobs successfully. 52 feed observations, zero new accessions/events; 1,104 event accessions; 996 structured accessions / 6,473 rows; 108 without detail; 908 research-observation-eligible, 392 formal plan-date, 352 bounded plan-date, 40 initial-baseline plan-date without lower bound; zero public-availability-certified and zero signal-eligible. Post-capture crosswalk: 18 proposed-sale rows / 16 Form 4 accessions; 96 Form 4 sale rows / 49 groups / 16 split groups; 3 ambiguous groups quarantined; 7 missing owner-identity sale accessions; 9 multi-owner accessions quarantined; 2 missing Form 144 acceptance clocks; zero signal matches.
- Latest natural Form 4 [46099559273](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46099559273) succeeded 2026-11-28 02:45:03–02:45:08 UTC: 156 Form 4 accession events, zero Form 4/A new events, 32 detail rows and 12 owner rows appended; zero parse errors/signal rows. Later PR validation [46186659751](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46186659751) was offline-only; live capture skipped.
- Current Form 4 details: 170 filing headers / 347 transaction rows; all 170 have bounded metadata-only first-seen and non-exact acceptance clocks. Interval width median 8.526h, p75 10.519h, p90/max 54.964h; 19 accessions share a weekend interval >54h. Acceptance-to-receipt-upper-bound median 6.373h and p90 53.236h; not actual publication latency.
- Exact code-P/acquired/non-derivative cohort: 93 rows / 62 accessions / 48 symbols; 54 direct / 39 indirect; 87 filing-grain single-owner rows / 6 multi-owner quarantined; 13 Rule 10b5-1 yes / 80 no. All 93 remain research/public-availability/F80/economic-event/signal-ineligible. The static 335 comparison list is not historical F80 membership.
- CFTC [46105422375](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46105422375): no new reports/revisions; 3,043 rows; zero historical signal rows; only two prospective Russell observations, neither high-crowding. FINRA rights hold remains; latest known run [46105917821](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46105917821) predates it and does not preserve raw bytes. SEC 13F remains metadata-only; Phase 616 13D/G live sample skipped pending manual dispatch; N-PORT Otter Creek short rows unchanged 20/20.
- Do not expand broad Form 4 detail backfill until effective-dated historical F80 membership/security identity is available. Use the first full XNYS session whose open follows the first-seen receipt upper bound; no same-day/intraday use.
- No signal promoted, no alpha/OOS/bootstrap/LOO result, no holdout use, no paid data/vendor contact, USD 0 spend. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen; no production or workflow schedule change.

---

# Current research snapshot — Phase 692 (2026-11-28)

**Latest audit:** [Phase 692 — Form 144 cadence reliability and post-Phase 691 backfill](research/PHASE692_FORM144_CADENCE_RELIABILITY_AND_POST_PHASE691_BACKFILL_AUDIT_2026-11-28.md)  
**Reproducible summary:** [Phase 692 JSON](research/phase692_form144_cadence_reliability_and_post_phase691_backfill_audit_2026-11-28.json)  
**Addendum:** [Phase 692 state addendum](research/SMART_MONEY_RESEARCH_STATE_ADDENDUM_2026-11-28_PHASE692.md)

- Repository preflight HEAD: `4ba1c26190f43ed05b30eb5059d61a598764d0b5`; 8,435 Actions runs; latest 100 = 84 success / 12 failure / 4 cancelled / 0 active; 427 branches; 86 open PRs.
- Form 144 [run 46193932626](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46193932626) succeeded. 52 feed observations appended, zero new accessions; 10 detail accessions backfilled into 64 rows; current detail ledger 996 accessions / 6,473 rows; 108 detail accessions remain. PIT counts: 908 research-observation-eligible, 392 formal plan-date, 352 bounded plan-date, 40 initial-baseline plan-date without lower bound, zero public-availability-certified, zero signal-eligible.
- **Operational constraint:** the Form 144 workflow declares an hourly cron, but the latest eight scheduled runs had seven gaps of 5.947–9.842 hours (median 8.557 hours; latest 7.332 hours). Treat first-seen as an upper bound only; no same-day/intraday use. Use a conservative next-full-session rule after that upper bound.
- Form 4 [run 46099559273](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46099559273) succeeded: 156 new accession events; ten structured backfills added 32 detail rows and 52 footnote references; 3,614 broad backfill accessions remain. Ten owner backfills added 12 owner rows; 20 bounded owner accessions remain. No signal eligible.
- CFTC TFF [46105422375](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46105422375): 3,043 rows, no new reports/revisions, zero signal rows.
- FINRA direct-CDN [46105917821](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46105917821) is pre-rights-hold only; rights hold remains active.
- SEC 13F [46084129349](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46084129349): four metadata accessions, no holdings.
- SEC 13D/G [45988473657](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45988473657): 34/34 offline tests; live 44-header sample skipped pending manual dispatch.
- N-PORT [46006090277](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46006090277): 20/20 Otter Creek short rows unchanged across original/amendment.
- Do not increase broad Form 4 backfill volume until effective-dated historical F80 membership is available; first map CIK/security/class/ticker/listing/universe, then backfill only relevant historical events. Keep historical backfill separate from prospective PIT observations.
- No signal promoted, no alpha/OOS/bootstrap/LOO result, no holdout use, no paid data or vendor contact. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen; no production or strategy change.

---

# Current Smart Money Research Snapshot — 2026-11-28 (Phase 690)

**Audit cutoff:** 2026-11-28 20:30 UTC. **Main HEAD at Phase 690 integration:** db9d099450d8c2ba0d80f6f9b982cb1d214c9acf.

- **Phase 690 integrated the Phase 687 crosswalk repair** via clean rebase PR #267; the stale, diverged PR #265 was closed as superseded. The existing Form 144 workflow now runs an offline Form 144/Form 4 crosswalk over committed ledgers and uploads its artifact. The PR live-capture jobs were skipped.
- **Validation:** Phase 403 run [46186659763](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46186659763) passed 110 tests and the actual-ledger crosswalk; Phase 476 run [46186659751](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46186659751) passed 89 tests. Both live-capture jobs were skipped. Crosswalk artifact [15279902397](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46186659763/artifacts/15279902397).
- **Actual crosswalk:** 987 Form 144 proposed-sale rows considered; 18 descriptive matches across 16 Form 4 accessions; 96 sale rows consolidated into 49 groups; 16 split-sale groups; 3 ambiguous transaction-reuse groups quarantined; 7 Form 4 sale accessions still missing a single-owner sidecar; 2 unresolved acceptance clocks; zero signal-eligible matches. Life360's 130,000-share split sale is now recovered descriptively with compensation/vesting context. ANET's 13,811-share five-row sale remains blocked in the actual ledger by missing owner sidecar; its regression fixture reconciles only when a verified single-owner sidecar is supplied.
- **Phase 689 correction remains active:** Phase 688's zero-overlap statement was wrong. The 93 code-P/acquired rows include 11 rows across TEAM and UPST (3 accessions) in the static 335-symbol comparison list. TEAM is indirect trust/10b5-1 context; UPST is indirect trust context. The static 335 list is not historical F80 membership. 88/93 rows match transaction/owner sidecars on XML and submission SHA-256; 5 rows across 4 accessions have no matching owner sidecar.
- **Purchase-cluster screen:** PRE (8 rows / 3 accessions / 3 reporting-person CIKs), HOS (2 / 2 / 2) and ACON (2 / 2 / 2) are descriptive direct/unflagged multi-reporting-person candidates only. Code P can mean open-market or private purchase; venue, exact public availability and historical F80 membership are unresolved. Zero public-availability-certified, zero research-observation-eligible and zero signal-eligible rows.
- **Actions preflight:** 8,434 total runs; latest 100 contain 84 success, 12 failure, 4 cancelled, zero active/queued. The last natural captures remain Form 144 [46155351208](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46155351208), Form 4 [46099559273](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46099559273), CFTC [46105422375](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46105422375), FINRA [46105917821](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46105917821) (before the rights hold), and 13F [46084129349](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46084129349).
- **SEC 13D/G:** Phase 616's bounded 44-header sample still requires manual workflow_dispatch with run_live_sample=true; no dispatch operation is exposed by the connected GitHub actions. PR #219 remains the Phase 603 pilot, not Phase 616.
- **Other open research drafts:** PR #230 (Phase 613 13F dissemination floor) and PR #262 (Phase 675 13F report-period selector) remain stacked drafts; no automatic merge. FINRA rights hold remains; Phase 20C remains no-go because its old backtest used a signal-date close after post-close publication.
- **Decision:** signals promoted 0; incremental alpha none; no new valid OOS/bootstrap/LOO; holdout untouched. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen. No universe, parameter, exposure, cost, capital or holding-period change. Data spend USD 0.

---

# Current Smart Money Research Snapshot — 2026-11-28 (Phase 689)

**Audit cutoff:** 2026-11-28 20:27 UTC. **Main HEAD at snapshot:** `7b0c1a1caeaac11bcbb8b5d3502ca5144d3e6f51`. Full report: [Phase 689 — Form 4 purchase-universe overlap correction and cluster triage](research/PHASE689_FORM4_BUY_UNIVERSE_OVERLAP_CORRECTION_AND_CLUSTER_TRIAGE_2026-11-28.md).

- **Phase 689 correction:** Phase 688's zero-overlap statement was wrong. Explicit join of 93 parsed non-derivative code-P/acquired rows to the static 335-symbol file finds **11 rows / 2 tickers (TEAM, UPST) / 3 accessions**. TEAM's nine rows are indirect, trust + Rule 10b5-1 context; UPST's two rows are indirect trust holdings. Neither is a clean discretionary-buy signal. The static 335 list is not historical F80 membership.
- **Purchase cohort:** 93 rows, 62 accessions, 48 issuers/tickers. 88 rows match the owner sidecar on both XML SHA-256 and submission SHA-256; five rows across four accessions lack a matching owner sidecar. All 93 have EDGAR acceptance and first-seen upper-bound timestamps; public-availability-certified 0, research-observation-eligible 0, signal-eligible 0.
- **Descriptive clusters:** PRE (8 rows / 3 accessions / 3 reporting-person CIKs / 127,435 shares / $1,264,440), HOS (2 / 2 / 2 / 249,300 / $1,246,655.20), and ACON (2 / 2 / 2 / 10,596 / $13,284.84) pass the descriptive direct/unflagged cluster screen. These are not proven independent decision-makers or confirmed open-market trades: Form 4 code P also includes private purchases. Public availability, venue and historical F80 membership remain unresolved. PICS, SEI, TROX and UPST are mixed/context; owner/date anomalies remain quarantined.
- **Phase 689 implementation:** PR #266 merged after 8/8 offline unit tests and actual-ledger assertions passed. Run [46186475109](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46186475109) succeeded; artifact [15279328671](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46186475109/artifacts/15279328671). The audit workflow is offline-only.
- **Phase 687 split-sale crosswalk:** PR #265 remains Draft and unmerged; now 25 commits ahead / 5 behind main and non-mergeable. Do not merge the stale branch automatically. Main's crosswalk remains at its prior implementation until the changes are reconciled.
- **Latest natural captures:** Form 144 [46155351208](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46155351208) succeeded; Form 4 [46099559273](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46099559273) succeeded; CFTC TFF [46105422375](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46105422375) succeeded; FINRA Reg SHO [46105917821](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46105917821) predates the Phase 683 rights hold; SEC 13F [46084129349](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46084129349) succeeded. No new live 13D/G sample.
- **Actions preflight:** 8,432 total runs; latest 100 contain 84 success, 12 failure, 4 cancelled, zero active/queued. Phase 687 PR validation runs [46179205524](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46179205524) and [46179205532](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46179205532) passed offline; live capture was skipped. Phase 689 run passed.
- **SEC 13D/G:** Phase 616's bounded 44-header sample remains pending manual workflow_dispatch with `run_live_sample=true`; the connected GitHub actions do not expose a dispatch operation. No full crawl or alpha test is authorized by the sample.
- **FINRA:** rights hold remains; no capture or predictive use after the hold. Phase 20C remains no-go because the old backtest used a signal-date close after post-close publication.
- **Decision:** signals promoted 0; incremental alpha none; new valid OOS/bootstrap/LOO 0; holdout untouched. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen. No universe, parameter, exposure, cost, capital or holding-period change. Data spend USD 0.

---

# Current Smart Money Research Snapshot — 2026-11-28 (Phase 686)

**Audit cutoff:** 2026-11-28. **Main HEAD at preflight:** `3ed1f4c92841c7e79ac11aa62d09e4bf2f94d8c6`. Full report: [Phase 686 — SEC F80 unmapped-symbol identity-role reconciliation](research/PHASE686_SEC_F80_UNMAPPED_SYMBOL_IDENTITY_ROLE_RECONCILIATION_2026-11-28.md).

- **Identity-role result:** the original 35-symbol gap is now classified as 28 fund classes with SEC header-observed CIK + Series ID + Class ID, and seven corporate issuer CIKs. Phase 686 added nine fund classes (BITO, IEFA, JETS, KRE, OIH, VEA, VNQ, VWO, XBI) and seven issuer CIKs (AVB, EA, EQR, LPRO, ROKU, WBD, WBS). Combined current identifier-role classification: 35/35.
- **Not historical PIT:** zero certified effective-dated ticker/class intervals, CUSIP/ISIN history, continuous listing status, historical F80 membership or public-availability clocks. No ticker mapping was backdated. Annual SEC Series/Class files were not downloaded/hashed. SEC `company_tickers_mf.json` and `company_tickers_exchange.json` are periodic current-state cross-checks only; SEC disclaims guaranteed accuracy/scope.
- **VWO role control:** filing archive-path CIK 0000052848 differs from Series OWNER-CIK 0000857489. Preserve archive path, filer, series owner and issuer roles separately.
- **Phase 616:** existing workflow/collector remain on main; 44-header live sample still pending. Last known run [45988473657](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45988473657) passed 34/34 offline tests and skipped live capture. PR #219 is Phase 603, not Phase 616.
- **Form 144:** run [46155351208](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46155351208) both jobs succeeded; 1,104 unique accessions, 986 structured-detail accessions, 6,409 detail rows, 118 pending, 908 research-observation-eligible, zero public-availability-certified and zero signal-eligible. Crosswalk: 17 proposed-sale rows, 16 Form 4 accessions, two unresolved Form 144 acceptance clocks, nine multi-owner accessions quarantined.
- **Form 4:** run [46099559273](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46099559273) both jobs succeeded; 170 structured accessions seen, 30 bounded accessions pending in that run, zero signal-eligible rows.
- **FINRA Reg SHO:** run [46105917821](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46105917821) both jobs succeeded before Phase 683 rights hold; one first-seen date, 327 symbol rows, zero signal-eligible. Rights hold remains.
- **CFTC TFF:** run [46105422375](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46105422375) succeeded; 3,043 rows, zero signal-eligible historical rows.
- **SEC 13F:** run [46084129349](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46084129349) both jobs succeeded; four metadata observations, no holdings downloaded.
- **Branches/drafts:** PR #219 Phase 603 open draft, not mergeable; PR #230 Phase 613 open draft stacked on Phase 612; PR #262 Phase 675 open draft stacked on PR #230. Phase 20C remains no-go due signal-date-close entry after post-close FINRA publication.
- **Actions visibility:** known runs' jobs, logs and artifacts were checked. The connected GitHub interface does not expose a full repository-wide Actions run inventory in this turn; no global active/queued count is asserted. No workflow was dispatched, rerun or duplicated.
- **Decision:** new signals promoted 0; incremental alpha none; new valid OOS/bootstrap/LOO 0; holdout untouched. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen. No universe, parameter, exposure, cost, capital or holding-period change. Data spend USD 0.

---

# Current Smart Money Research Snapshot — 2026-11-28 (Phase 685)

**Audit cutoff:** 2026-11-28. **Main HEAD at preflight:** `bd7fb7305343d4ecbd01451ae06f090da34aed6f`. Full report: [Phase 685 — SEC Series/Class historical identity source feasibility](research/PHASE685_SEC_SERIES_CLASS_HISTORICAL_IDENTITY_SOURCE_FEASIBILITY_2026-11-28.md).

- **New identity-source finding:** SEC's Investment Company Series and Class Information archive covers January 2010–June 2026 and provides registrant CIK, Series ID, Class ID and optional class ticker. Manual SEC EDGAR header checks recovered exact class identifiers for **19/35 (54.3%)** of Phase 603's unmapped F80 tickers. The annual CSV was not downloaded or hashed, so these are filing-header proofs of identity, not a completed annual-file crosswalk or historical PIT map.
- **19 header-confirmed symbols:** ARKG, ARKQ, ARKK, ARKW, ARKF, IWM, QQQ, SMH, SOXX, XLY, XLP, XLE, XLF, XLV, XLI, XLB, XLK, XLU, XLRE. Preserve CIK + Series ID + Class ID; do not collapse fund registrant CIKs to a single ticker. Remaining 16 are unresolved, not classified inactive.
- **SEC 13D/G correction:** Phase 616's workflow and collector are already present on `main`. The latest known offline run [45988473657](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45988473657) passed 34/34 tests; the live 44-header sample was skipped. Dispatch the existing workflow on `main` with `run_live_sample=true`; no merge is needed. PR #219 is Phase 603, not Phase 616. The old Phase 616 branch is 27 ahead / 208 behind and should not be merged. The collector includes the Phase 401 shared-contact fallback; Phase 603 previously used that fallback for 147/147 successful header requests, but Phase 616 has not yet made its live request.
- **Form 144:** run [46155351208](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46155351208) completed both jobs successfully; 52 feed observations, no new canonical accession; ten bounded backfills added 49 detail rows.
- **Form 4:** run [46099559273](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46099559273) completed both jobs; 17 proposed-sale crosswalk rows / 16 Form 4 accessions; two Form 144 acceptance clocks unresolved; three transaction-reuse and nine multi-owner cases quarantined; zero signal-eligible matches.
- **FINRA Reg SHO:** run [46105917821](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46105917821) completed before the Phase 683 rights hold; 327 unique-symbol observations, 28 duplicate-related rows quarantined, one research-eligible date and zero signal-eligible rows. Its artifact is only 2,246 bytes and does not include the original raw file. No predictive use while the rights hold remains.
- **CFTC TFF:** run [46105422375](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46105422375) completed; 3,043 rows, no new report/revision, zero signal-eligible history.
- **SEC 13F:** run [46084129349](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46084129349) completed; four new metadata accessions, no holdings downloaded, zero research/signal rows.
- **Branches / drafts:** `phase675-13f-latest-report-period-selector` is 145 ahead / 761 behind (PR #262 draft); `phase613-sec-13f-legal-dissemination-floor` is 137 ahead / 761 behind (PR #230); `phase20c-finra-walkforward` is 12 ahead / 833 behind and remains no-go due signal-date-close execution after post-close publication. Do not merge stale chains automatically.
- **Actions limitation:** inspected per-run jobs/logs/artifacts are complete. The current connected GitHub action set did not expose a full repository-wide run inventory in this turn, so no fresh global active/queued count is asserted. No workflow was dispatched, rerun or duplicated.
- **Decision:** signals promoted 0; incremental alpha none; new valid OOS/bootstrap/LOO 0; holdout untouched. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen. No universe, parameter, exposure, cost, capital or holding-period changes. Data spend USD 0.

---

# Current Smart Money Research Snapshot — 2026-11-28 (Phase 684)

**Audit cutoff:** 2026-11-28 UTC. **Main HEAD immediately before this state refresh:** `aa7b9d3ece6e1b15e483bcc11483cff7590a6798`. Full report: [Phase 684 — Smart Money source reconciliation and FINRA rights-hold enforcement](research/PHASE684_SMART_MONEY_SOURCE_RECONCILIATION_AND_FINRA_RIGHTS_HOLD_ENFORCEMENT_2026-11-28.md).

- **Repository preflight:** 8,409 Actions runs total; latest 100 = 80 success / 16 failure / 4 cancelled; 0 active / 0 queued. 86 open PRs. No duplicate dispatch or rerun.
- **Form 144:** run [46155351208](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46155351208) succeeded. 52 feed-observation rows appended (poll observations, not new accessions); canonical event ledger remains 1,104 accessions. Ten existing accessions gained 49 detail rows. Structured ledger: 986 accessions / 6,409 rows; 118 pending. Formal plan dates: 391; public availability certified: 0; signal eligible: 0.
- **Form 4:** run [46099559273](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46099559273) captured 156 bounded metadata accessions. Entity reconciliation: 149 single-reporting-owner filings and seven multi-owner filings; the 156 are not 156 verified trades. Research/signal eligible: 0. Refreshed Form 144/Form 4 crosswalk: 17 proposed-sale matches / 16 Form 4 accessions / 12 issuers / 16 owners; two Form 144 acceptance clocks unresolved; zero signal-eligible matches.
- **FINRA Reg SHO:** run [46105917821](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46105917821) retained 327 unique-symbol observations for one date after duplicate-symbol quarantine; zero signal-eligible rows. Under Phase 683, the scheduled direct-CDN workflow was paused in commit `066380e1e3c018aab9fcf02113f4d8076402add2`; manual live capture now requires explicit rights-clearance acknowledgement. This is a conservative contract-risk hold, not a legal finding of breach.
- **CFTC TFF:** run [46105422375](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46105422375) retains 3,043 rows; no new signal-eligible history.
- **SEC 13F:** latest natural capture [46084129349](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46084129349) found four new metadata accessions; no holdings downloaded and zero research/signal rows. PR #262 remains draft stacked on #230.
- **SEC 13D/G:** Phase 603's 147/147 header-identity pilot is a discovery result only. Phase 616's 44-accession/five-quarter live sample remains skipped; PR #219 is draft and manual dispatch with `run_live_sample=true` plus `SEC_USER_AGENT` remains a prerequisite.
- **Other sources:** SEC MIDAS catalog spans 2012 Q1–2026 Q3 but lacks certified per-quarter release clocks and permanent IDs; OCC Volume Query coverage is 96.27% on two recent dates but only 24 months and lacks buy/sell/open/close semantics; SEC FTD lacks a historical active-universe/zero-vs-inactive bridge; paid OPRA sources remain outside the USD 0 budget; N-PORT short-position rows are sparse and poorly mapped.
- **Phase 20C:** no-go because signal-date-close entry is not executable after the post-close FINRA release. Branch is 12 ahead / 831 behind main; not merged or rerun.
- **Decision:** zero new signals promoted; no incremental alpha, new OOS, bootstrap or LOO demonstrated. Holdout untouched. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen. No universe, parameters, exposure, costs, capital or holding-period policy changed. Paid data spend: USD 0.

---

# Current Smart Money Research Snapshot — 2026-11-27 (Phase 655)

**Audit cutoff:** 2026-11-27 02:37 UTC. **Main HEAD after Phase 655 documentation:** `59438e6fc9c74c1096d8a408a6dc00ac657972be`. Full report: [Phase 655 — Form 4 live-ledger overlap and UPST purchase-cluster audit](research/PHASE655_FORM4_LIVE_LEDGER_OVERLAP_AND_UPST_PURCHASE_CLUSTER_AUDIT_2026-11-27.md).

- **Repository preflight:** 8,358 Actions runs total; latest 100 = 73 success / 17 failure / 10 cancelled; 0 active or queued. Branch census 407; open PRs 85. No workflow was dispatched, rerun, cancelled, or duplicated.
- **Latest natural SEC captures:** Form 4 [45917890802] completed both jobs and passed 82/82 offline tests; no new accession/event, 53 transaction-detail rows and 206 transaction-linked footnote references appended, 29 additional footnote references appended, 13 owner rows appended. The owner backfill processed 10 accessions, leaving 20 bounded accessions pending. Form 144 [45906061652] completed with 835 accessions / 5,537 structured detail rows and zero eligible signals. SEC 13F [45910142871] completed with 29 existing accession observations, no new accession, no holdings downloaded and zero eligible signals.
- **Form 4 frozen-universe overlap:** 276 transaction rows, 41 exact-symbol overlap rows across 21 accessions and 12 symbols. Filing-level owner sidecar complete for 13/21 accessions; eight remain missing: LITE `0001489550-26-000018`, SYK `0001738369-26-000004`, LYV `0001356771-26-000015`, CVX `0000093410-26-000206`, LYV `0001337041-26-000025`, LYV `0001552281-26-000016`, LYV `0001870543-26-000018`, BLK `0002012383-26-003986`. Filing-level identity still does not verify transaction-line owner attribution.
- **UPST hypothesis:** one issuer cluster of two indirect trust-held code-P purchases: Paul Gu 50,000 shares on 2026-11-19 and Dave Girouard 60,000 on 2026-11-20; combined quantity-times-weighted-average-price reference value US$1,811,053. Both 10b5-1 boxes unchecked, but code P includes open-market or private purchases; venue and discretionary intent remain unverified. Conservative collector upper bound is 2026-11-23 07:48:52 UTC; first completed daily bar is the Nov 23 close and next executable session Nov 24. No prices or forward returns inspected.
- **FINRA Reg SHO:** PR #247 / Phase 650 merged; 62/62 offline tests passed. Latest run [45895296971] is PR validation and its live-capture job was skipped; prior natural capture [45754121648] predates the parser fix. No natural post-merge capture is visible yet, so the new partial-symbol quarantine has not been validated against a natural production poll. Do not dispatch or change cron merely to test it.
- **CFTC:** Phase 648 reproducible Russell feature pipeline merged after 10/10 offline tests. Historical CFTC archive remains not PIT-certified; prospective observations are insufficient for the preregistered OOS test, and no approved price/volatility source exists.
- **SEC 13D/G:** Phase 616 global-index/header discovery remains a promising free institutional-disclosure line, but the 44-accession live header sample has not run. Its workflow is manual-only and requires `run_live_sample=true`; the last known Phase 636 retrieval used the project-contact fallback because `SEC_USER_AGENT` was empty. Verify that gate before a live sample. The 43/44 parent-lineage result is not a completed historical coverage or signal test.
- **Options/data rights:** OCC account-type volume remains unusable under its automated-access terms and lacks buyer/seller/open-close semantics; Cboe/OPRA remains license-conditional. No vendor was contacted, no quote or purchase made, and data budget remains **USD 0**.
- **Decision:** all 41 Form 4 overlap rows remain research- and signal-ineligible; no new Smart Money signal promoted; no incremental alpha, new OOS, bootstrap or LOO demonstrated. Holdout untouched. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen; no universe, parameters, exposure, costs, holding-period policy, capital or production changes.

---

# Current Smart Money Research Snapshot — 2026-11-24 (Phase 595)

**Audit cutoff:** 2026-11-24 12:35 UTC. **Main HEAD before this state update:** `ade538f3943947952866aebdbf6ef155cb651ef7`. Full report: [Phase 595 — Form 4 Atom alias adjudication and SEC 13F PIT feasibility](research/PHASE595_SEC_FORM4_ATOM_ALIAS_AND_SEC_13F_PIT_COVERAGE_ADJUDICATION_2026-11-24.md).

- **Run-specific preflight:** FINRA [45339067236], CFTC [45338400329], Form 4 [45332760566] and Form 144 [45330252226] jobs are completed; artifacts remain unexpired. No workflow was dispatched or rerun. The previous repository-wide Actions inventory (8,109 total; latest 100 = 90 success / 10 failure; 0 active/queued) remains the Phase 594 cutoff snapshot; the current connected GitHub actions did not expose a fresh global run list.
- **Persisted capture freshness at cutoff:** Form 4 state still points to run 45332760566 (05:22:13 UTC); Form 144 to 45330252226 (05:01:16 UTC); FINRA Reg SHO to 45339067236 (06:15:25 UTC, rejected files / empty state); CFTC TFF last capture 2026-11-21 03:17:36 UTC with latest report date 2026-11-17. No later successful capture is reflected in state files. This does not prove a workflow was disabled or missed; no fresh global scheduled-run list or schedule definitions are exposed by the connected actions. No schedule was changed or run dispatched.
- **Form 4 Atom audit:** artifact [14892950135] and current accession-observation blob show 1,239 observations in run 45332760566, 579 unique candidate accessions, 516 canonical new events, 653 same-feed repeat occurrences and six cross-feed repeats. The 653 are repeated observations, not 653 duplicate filings. 575 accession groups repeat; 560 have two distinct unverified archive-path CIKs, with the remaining groups showing 3–10. Most repeats occur within the same page. Preserve all path aliases; do not infer issuer/owner identity from `feed_path_cik_unverified`. Canonical accession-level event emission remains one per accession; no signal eligibility.
- **SEC 13F Phase 47:** historical run [40859618228] / artifact [12890962085] passed accession join on two snapshots: 2018 Q1 (6,570 submissions / 1,879,731 holdings / 100% join / 25,816 CUSIPs / zero FIGIs / median 44-day report-to-filing lag) and 2026 Jun–Aug (11,852 / 3,830,274 / 100% / 34,951 CUSIPs / 22,519 FIGIs / median 42 days). This is a positive source-schema/PIT join result, not historical universe coverage or alpha. CUSIP crosswalk, amendment lineage, inactive names, and effective-dated 335-name coverage remain unresolved. 13F is now the next data-feasibility priority after the SEC access guard is corrected.
- **SEC access guard:** Phase45/47 scripts hard-code `research@example.com` in User-Agent; Phase47 live download runs on `pull_request`. Comments were posted on PRs [#6](https://github.com/jafelix81/NuevaEstrategia/pull/6) and [#8](https://github.com/jafelix81/NuevaEstrategia/pull/8) requesting `SEC_USER_AGENT` secret gating, offline-only push/PR validation, and explicit manual live retrieval. No secret values were inspected or changed.
- **Research decision:** new signals 0; incremental alpha none; new valid OOS/bootstrap/LOO 0. FINRA Phase20C same-day-close remains NO-GO; Phase372 next-open remains untested. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen with no universe, model, exposure, cost, holdout, holding-period or production change.

---

# Current Smart Money Research Snapshot — 2026-11-24 (Phase 593)

**Audit date:** 2026-11-24. **Main HEAD before this snapshot:** `b7ea5916ad6078baed88a20ca5b2a43a13d327c7`. Full report: [Phase 593 — FINRA Phase 20C PIT adjudication](research/PHASE593_FINRA_PHASE20C_PIT_ADJUDICATION_AND_SHORTFLOW_NO_GO_2026-11-24.md).

- **Actions inventory:** 8,109 total runs; latest 100 = 90 success / 10 failure; 0 active / 0 queued. Branches: 380; open PRs: 72; workflow files: 96.
- **SEC capture:** Form 4 run [45332760566](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45332760566) recovered both feed watermarks; 516 new accessions, 6,022 observations, 129 transaction rows and 61 owner-sidecar rows; bounded backfills appended 24 detail rows and 11 owner rows; no signal-eligible rows. Form 144 run [45330252226](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45330252226) added 118 accessions and 801 detail rows; cumulative 477 accessions / 3,360 detail rows; 238 backfills and five acceptance reconciliations remain unresolved; no signal-eligible rows.
- **FINRA current capture:** run [45339067236](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45339067236) received six HTTP-200 CNMS files but rejected all six under the duplicate-symbol fail-closed gate. BCPC/TPC account for 12 extra rows; zero valid/first-seen/eligible rows. No raw volumes were persisted.
- **Phase 20C adjudication:** the branch is 12 ahead / 596 behind main. The later artifact contains 1,382 historical CNMS files / 412,645 rows with zero duplicate (Date, Symbol) keys. However, the current Phase 20C return calculation uses signal-date close even though FINRA publishes the daily file after regular trading hours. The same-day-close test is look-ahead and is **NO-GO for promotion**. Its 12 pseudo-OOS date deltas are weak/unstable and all 95% intervals include zero; six final OOS signals remain sealed. Price inputs and effective-dated universe membership were not archived, so results are not fully reproducible.
- **CFTC TFF:** run [45338400329](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45338400329) retained 3,043 rows with no new report/revision; zero signal-eligible historical rows.
- **Decision:** no FINRA signal admitted; no incremental alpha demonstrated; no valid new OOS result. Do not merge or rerun the stale Phase 20C branch. Any successor must use next-session execution, frozen/hashed source and price data, effective-dated universe membership, identical exposure/costs, chronological validation, bootstrap/LOO and independent OOS.
- **Frozen baseline:** `F80_TOP20_PARTIAL50_BASELINE_C20` unchanged. No universe, parameters, exposure, costs, holding-period policy or production changes. No workflow was dispatched or rerun.

---

# Current Smart Money Research Snapshot — 2026-11-24 (Phase 592)

**Audit cutoff:** 2026-11-24 09:12 UTC. **Main HEAD at preflight:** `5347dfe5bb591e7c58a8e57680703bac1991597e`. Full report: [Phase 592 — Form 4 current-ledger purchase-cluster triage](research/PHASE592_FORM4_CURRENT_LEDGER_PURCHASE_CLUSTER_TRIAGE_2026-11-24.md).

- **Actions inventory:** the repository Actions runs API is now retrievable: 8,109 total runs; latest 100 = 90 success / 10 failure; 0 active / 0 queued. Branches: 380; open PRs: 72; workflow files: 96. This supersedes Phase 591/590's statement that no repository-wide run-list endpoint was exposed.
- **Latest run preflight:** Form 4 [45332760566](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45332760566), Form 144 [45330252226](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45330252226), FINRA Reg SHO [45339067236](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45339067236) and CFTC TFF [45338400329](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45338400329) are all complete. No active/queued duplicate was started.
- **Form 4 event triage:** current transaction ledger has 129 transaction rows. Exact matching against the static frozen 335 snapshot yields 15 rows across SE, APO and UPST. UPST has two P/A purchase rows totaling 110,000 shares / approximately US$1.811M, but also four disposal rows and one code-J transfer; do not net these heterogeneous events. UPST remains the only in-snapshot purchase cluster and is not signal-eligible. HOS has two direct purchase filings by CEO/director Todd M. Hornbeck and director Benjamin M. Fink (249,300 shares / approximately US$1.247M), but HOS is outside the frozen snapshot. PICS has three director purchase filings (114,962 shares / approximately US$556.7k), also outside the snapshot. SE's matched rows are 10b5-1 sales; APO's matched row is a code-J transfer.
- **PIT/identity:** no candidate has passed all public-availability, transaction-semantics, owner-line, security-identity and historical-universe gates. Form 4 code P and absence of a 10b5-1 flag do not prove open-market/discretionary buying. No forward-return or event study was run; new signals admitted: 0.
- **Research decision:** `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen. No model, universe, exposure, cost, holdout, holding-period or production changes.

---

# Current Smart Money Research Snapshot — 2026-11-24 (Phase 591)

**Audit cutoff:** 2026-11-24 08:37 UTC. **Main HEAD at preflight:** `101f5872aaa93b60031227c6c1010b23db030efc`. Full report: [Phase 591 — FINRA Reg SHO official schema, retention and license gate](research/PHASE591_FINRA_REGSHO_API_OFFICIAL_SCHEMA_RETENTION_AND_LICENSE_GATE_2026-11-24.md).

- **Actions limitation:** specific run/job/artifact retrieval is available, but no repository-wide Actions run-list endpoint is exposed; no global active/queued assertion is made. The four inspected runs are complete and their artifacts were downloaded and checked.
- **FINRA Reg SHO:** run [45339067236](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45339067236) returned HTTP 200 for six daily CNMS files but rejected all six. The downloaded artifact confirms repeated BCPC/TPC rows on all six dates, with overlapping facility sets and no exact raw-row duplicates. No raw volumes persisted; zero valid files and zero eligible observations. Keep Phase 469 fail-closed.
- **Official Query API correction:** FINRA's official `otcMarket/regShoDaily` docs show facility-coded sample rows and the seven fields, but the dataset is rolling 12 months only. The mock metadata description inconsistently labels the facility field with one-letter market codes while the sample rows use NQTRF/NYTRF/NCTRF. No stable CUSIP/issuer/share-class identifier is documented. This is a recent reconciliation/prospective source, not a 4-year OOS source. `shortParQuantity` already includes short-exempt volume; do not add `shortExemptParQuantity` again. See [official dataset documentation](https://developer.finra.org/docs) and [Equity Data terms](https://developer.finra.org/specific-terms-equity-data).
- **Workflow correction:** Phase 447 is hard-coded to `otcMarket/consolidatedShortInterest`; its OAuth pattern may be reused, but its retrieval workflow cannot query `regShoDaily` as-is. No new workflow or live request was made. FINRA Equity Data use is limited to non-commercial personal/professional use under the specific terms; confirm intended use and credential entitlement before querying.
- **SEC Form 4:** run [45332760566](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45332760566) confirms both watermarks, 516 new accession events, 20 Form 4 pages, zero signal eligibility. Bounded transaction-detail backfill added 24 rows with 2,273 remaining; owner sidecar added 11 rows and now has 20 accessions pending. Public availability and transaction-line attribution remain uncertified.
- **SEC Form 144:** run [45330252226](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45330252226) added 118 accessions and 801 detail rows; total 477 accessions / 3,360 rows; 238 backfill accessions and five acceptance reconciliations remain. Phase 549 still reports zero signal eligibility; Form 144 is proposed-sale notice only.
- **CFTC TFF:** run [45338400329](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45338400329) found no new reports/revisions; 3,043 rows remain prospective-only.
- **Branches:** `phase20c-finra-walkforward` is 12 ahead / 592 behind main; Phase 515 is 5/161, Phase 547 is 5/94, Phase 530 is 5/138 and Phase 548 is 2/94. None was merged or replayed.
- **Research decision:** zero new signals; no incremental alpha or new OOS/bootstrap/LOO result. No model, universe, exposure, cost, holding-period, holdout or production change. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.

---

# Current Smart Money Research Snapshot — 2026-11-24 (Phase 590)

**Audit cutoff:** 2026-11-24 07:51 UTC. **Main HEAD before this checkpoint:** `00d4ca975624c255133da4a5f2ce980df5783fee`. Full report: [Phase 590 — FINRA Reg SHO API facility-reconciliation feasibility](research/PHASE590_FINRA_REGSHO_API_FACILITY_RECONCILIATION_FEASIBILITY_2026-11-24.md).

- **Latest relevant scheduled runs:** FINRA Reg SHO [45339067236](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45339067236) completed successfully at workflow level, but all six HTTP-200 CNMS files were rejected for duplicate symbols BCPC/TPC; compact artifact [14895571787](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45339067236/artifacts/14895571787). Form 4 [45332760566](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45332760566) completed with both jobs successful and watermark continuity restored; artifact [14892950135](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45332760566/artifacts/14892950135). Form 144 [45330252226](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45330252226) completed with post-capture Phase 565 reconciliation; 477 accessions / 3,360 detail rows, 238 bounded backfills pending, zero signal-eligible filings. CFTC TFF [45338400329](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45338400329) found no new reports/revisions; 3,043 historical rows unchanged.
- **Actions inventory limitation:** the connected GitHub interface returns specific runs/jobs/artifacts but not a repository-wide run-list endpoint. All inspected jobs for the four runs above are completed; no global active/queued assertion is made.
- **New FINRA route:** the official `otcMarket/regShoDaily` Query API is described as daily short-sale volume aggregated by security. An independent client documents metadata fields including `reportingFacilityCode` and sample facility-coded rows. This may permit a controlled facility-level reconciliation of CNMS duplicates BCPC/TPC, but the live metadata/schema and security identity have not been independently verified. Phase 469 remains fail-closed. Issue [#214](https://github.com/jafelix81/NuevaEstrategia/issues/214) records the next bounded query.
- **Human gate:** the existing Phase 447 manual workflow needs an authorized FINRA token or client credentials and permitted-use rights. Its last recorded live attempt stopped at the credential guard. No secrets were inspected or changed. FINRA settlement 2026-11-13 Short Interest is scheduled for publication later today, 2026-11-24, by 4:40 PM ET / 21:40 UTC / 14:40 Hermosillo; no early request or dispatch.
- **Source ranking:** SEC Form 4/144 captures are operational but not signal-eligible; CFTC remains prospective-only; FINRA T1 ATS is venue concentration, not investor identity; Cboe OPRA/TradeFlow remains the strongest conditional options-flow family behind PIT/license/coverage gates; Massive is personal-use/license constrained; MIDAS is exchange-market-structure context only; SEC 13D/G subject-issuer rebuild remains quarantined.
- **Research decision:** zero new signals; no incremental alpha, return, OOS, bootstrap or LOO result. No universe, model, exposure, cost, holdout, holding-period or production change. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.

---

# Current Smart Money Research Snapshot — 2026-11-23 (Operational Recheck, 19:14 UTC)

**Main HEAD:** `d24615e46371000ae4d90fe222ff6bdf43417521`. This is an operational/source checkpoint, not a new alpha phase.

- **Actions and branches:** zero in-progress and zero queued runs; 376 branches. Phase 580 PR #209 and Phase 579 PR #208 are merged. Latest Phase 580/579 offline workflows [45236294572](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45236294572) and [45236295142](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45236295142) each passed 25/25 synthetic tests; no artifacts were expected. No live FINRA data was used.
- **SEC schedule continuity:** latest natural Form 144 remains [45137579123](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45137579123), 08:18:38 UTC; live post-capture reconciliation passed at 305 accessions / 2,244 detail rows, 118 formal plan dates, 258 bounded accessions pending and zero signal-eligible filings. Latest Form 4 remains [45133809578](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45133809578), 07:48:40 UTC; 28 new accession observations, 1,776 transaction-detail backfills remaining, 20 owner-enrichment accessions remaining, 3 descriptive crosswalk rows and zero signal-eligible matches. Their artifacts remain unexpired. No later schedule-event runs are visible through 19:14 UTC: 11 Form 144 hourly slots (08:47–18:47) and 11 weekday Form 4 slots (08:17–18:17) have no corresponding run. Issue [#194](https://github.com/jafelix81/NuevaEstrategia/issues/194) now records the recheck. The API cannot reveal workflow enablement or repository schedule-policy settings; a human must verify those settings. Do not manually dispatch, rerun or alter cron solely to test delivery.
- **FINRA Consolidated Short Interest:** official FINRA calendar confirms settlement 2026-11-13, due 2026-11-17, publication 2026-11-24. Developer documentation states availability by 16:40 ET (21:40 UTC / 14:40 Hermosillo). Existing Phase 447 supports one settlement and must explicitly receive `settlement_date=2026-11-13`. Authorized credentials and permitted-use rights remain prerequisites; no credential was inspected and no request/dispatch was made.
- **SEC MIDAS:** still the best conditional public market-structure candidate, not investor-identity flow. Official per-security catalog lists 59 quarterly files from 2012 Q1 through 2026 Q3. SEC methodology confirms HiddenVol concerns on-exchange executions against hidden resting orders and that these public metrics generally exclude off-exchange volume. Historical per-quarter first-public timestamps, ZIP payload integrity and effective-dated F80 identity/coverage remain unverified; no alpha test is authorized.
- **Research decision:** no new signal admitted; no incremental alpha or new return/OOS/bootstrap/LOO result. No model, universe, exposure, cost, holdout, holding-period or production change. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.

Sources: [FINRA short-interest calendar](https://www.finra.org/filing-reporting/regulatory-filing-systems/short-interest), [FINRA Developer Center](https://developer.finra.org/docs), [SEC MIDAS per-security catalog](https://www.sec.gov/data-research/sec-markets-data/marketstructuredata-security), [SEC methodology](https://www.sec.gov/featured-topics/market-structure-analytics/market-activity-report-methodology), [SEC MIDAS FAQ](https://www.sec.gov/securities-topics/market-structure-analytics/midas-feedback).

---

# Current Smart Money Research Snapshot — 2026-11-23 (Phase 580)

**Audit cutoff:** 2026-11-23 18:15 UTC. **Main HEAD after merge:** `db463ddba9176f9482d3f424e39a66b5eaafdfcd`. Full report: [Phase 580 — FINRA ATS tier-specific clock and entry-date identity guard](research/PHASE580_FINRA_ATS_TIER_AND_IDENTITY_ENTRY_GUARD_2026-11-23.md). PR [#209](https://github.com/jafelix81/NuevaEstrategia/pull/209) merged by squash.

- **Repository / validation:** 376 branches; 72 open PRs after merge. Phase 580 PR workflow [45236294572](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45236294572) and Phase 579 regression workflow [45236295142](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45236295142) both completed successfully. Each ran **25/25 synthetic tests**. No artifacts expected; both workflows are offline-only.
- **Phase 580 correction:** the 21/22-calendar-day publication clock is now explicitly restricted to a common, present `tierIdentifier=T1`. Missing, mixed, T2 and OTCE groups fail closed. This reflects FINRA API specification v0.4: T1 uses a two-week reporting delay; T2/OTC use four weeks. The prior gate was based on the Tier 1 census but did not enforce the tier field.
- **Identity correction:** effective-dated security-master records must cover both the report-week start and the first executable session, in addition to being known no later than that session's open, having certified record-time semantics, and uniquely identifying listing/security/issuer. A mapping expiring before entry no longer qualifies.
- **Data boundary:** no real FINRA rows, live API request, raw data, vendor identity sample or licensed data were used. No T2/OTCE clock was reconstructed. Historical identity, historical universe membership and complete active/inactive total-return/delisting coverage remain unresolved.
- **FINRA Consolidated Short Interest:** settlement 2026-11-13 remains scheduled for publication 2026-11-24; conservative availability gate 21:40 UTC / 14:40 Hermosillo. Existing Phase 447 single-date workflow must explicitly receive `settlement_date=2026-11-13`; authorized credentials and permitted-use rights remain prerequisites. No live request or dispatch.
- **Research decision:** no new signal admitted; no incremental alpha, return, event, walk-forward/OOS, bootstrap or LOO test. No model, universe, exposure, cost, holdout, holding-period or production change. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.

---



**Audit cutoff:** 2026-11-23 17:46 UTC. **Main HEAD after merge:** `b0bda48f94611014ef151bef65c7b63ee8006ee2`. Full report: [Phase 579 — FINRA ATS stable-row PIT gate implementation](research/PHASE579_FINRA_ATS_STABLE_ROW_PIT_GATE_2026-11-23.md). PR [#208](https://github.com/jafelix81/NuevaEstrategia/pull/208) merged by squash.

- **Actions / repository:** 8,097 total runs; latest 100 = 90 success / 10 failure; zero queued/in-progress. Branches: 375; open PRs: 72. Final Phase 579 push run [45231031680](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45231031680) and PR run [45231039604](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45231039604) passed; the offline contract compiled the module and passed **20/20 synthetic tests**. No artifacts expected.
- **Phase 579 implementation:** added `research/phase579_finra_ats_stable_row_pit_gate.py`, 20-test suite, and offline-only workflow. Stable symbol-week gate requires `lastReportedDate <= initialPublishedDate`, `lastUpdateDate = max(initialPublishedDate, lastReportedDate)`, 21/22-day publication lag, one common date, strict date-only fields, and at least one `ATS_W_SMBL` aggregate row. It requires an explicit caller attestation that the supplied exchange-session calendar is complete and selects the first regular session strictly after initial publication.
- **Identity and concentration separation:** security identity matches only when the alias is effective on the report week, record-known no later than next-session open, record-time semantics are explicitly certified, and exactly one listing/security/issuer tuple exists. Concentration additionally requires exact aggregate/firm share/trade reconciliation, unique complete participant keys using FINRA's actual `MPID` field with `firmCRDNumber` fallback (zero CRD is missing), and no De Minimis bucket. This is metadata-only; economic-test eligibility and signal admission are hard-coded false.
- **Validation history:** early incremental CI attempts caught an invalid negative fixture using a valid 22-day lag, a missing strict 10-character date guard, and an incorrect participant-key field assumption. Those were corrected; final push and PR workflows both passed 20/20 on the final head. PR #208 is merged. No FINRA API, vendor identity sample, credentials, raw data, price history or return data were used.
- **SEC delivery gap:** latest natural Form 144 remains [45137579123](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45137579123) at 08:18:38 UTC; Form 4 remains [45133809578](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45133809578) at 07:48:40 UTC. By 17:46 UTC, Form 144 :47 slots 08:47–16:47 and weekday Form 4 :17 slots 08:17–17:17 were absent. This is a delivery gap, not proof of administrative disablement. Issue #194 comment 7104521256 was updated in place. No dispatch, rerun, cron change or duplicate collector.
- **FINRA Short Interest:** settlement 2026-11-13 remains scheduled for publication 2026-11-24; conservative availability gate 21:40 UTC / 14:40 Hermosillo. Existing Phase 447 single-date workflow must explicitly receive `settlement_date=2026-11-13`; credentials and permitted-use rights remain prerequisites. No live request or dispatch.
- **Research decision:** stable-row code is not yet applied to real FINRA data. Effective-dated security master, historical universe membership and complete active/inactive total-return/delisting coverage remain unresolved. No return/alpha/OOS/bootstrap/LOO test; no new signal admitted. No universe, model, exposure, cost, holdout or production change. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.

---

# Current Smart Money Research Snapshot — 2026-11-23 (Phase 578)

**Audit cutoff:** 2026-11-23 16:06 UTC. Main HEAD at preflight: `917f683f0711875dce2a72579d2b6a367e9dc059`; Phase 578 report latest commit: `26dc85780dd58b93fa17e608ed88adc4102ee637`. Full report: [Phase 578 — FINRA ATS revision-clock semantics and stable-row PIT reclassification](research/PHASE578_FINRA_ATS_REVISION_CLOCK_STABLE_ROW_PIT_RECLASSIFICATION_2026-11-23.md).

- **Actions / repository:** 8,076 total runs; latest 100 = 96 success / 4 failure; zero queued/in-progress. Branches: 374 (100 + 100 + 100 + 74); open PRs: 72. Latest Phase 577 main run [45204833774](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45204833774) passed 16/16 synthetic tests; no artifacts expected.
- **SEC captures / operations:** latest natural Form 144 [45137579123](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45137579123) and Form 4 [45133809578](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45133809578) remain successful, with 305/2,244 Form 144 ledger counts and Phase 565 post-capture reconciliation, plus 10 Form 4 structured backfills / 39 detail rows and 10 owner rows. No signal-eligible observations. At 16:06 UTC, Form 144 :47 slots 08:47–15:47 and weekday Form 4 :17 slots 08:17–15:17 were absent. This is a delivery gap, not proof of administrative disablement. Existing Issue #194 comment 7104521256 was updated in place; no dispatch/rerun/cron change.
- **New FINRA ATS field-semantic resolution:** official FINRA API spec v0.4 defines `lastReportedDate` as the last time a firm sent an update to underlying data, `lastUpdateDate` as the later of lastReportedDate or initialPublishedDate, and initialPublishedDate as the first Monday/next business day after the T1/T2/OTC reporting delay. Therefore lastReportedDate/lastUpdateDate are not verified public revision-release timestamps. Revised rows (lastReportedDate > initialPublishedDate) remain quarantined; stable rows can use initialPublishedDate plus the first NYSE regular session strictly after it.
- **Existing stable-panel evidence:** Phase 385 validated the date-level T1 publication clock across 209/209 partitions; Phase 375 separately found 432,804/438,798 symbol-week groups revision-stable (98.633996%) and 96.943175% of mapped aggregate share volume. These metrics have different grains and denominators. Phase 535's broader recent API panel spans 259 consecutive weeks (2021-11-15 to 2026-10-26), but exact effective-dated F80 security identity and historical universe membership remain unverified. Phase 385 PR #61 is Draft and diverged 189 ahead / 455 behind main; do not merge as-is.
- **Other source gates:** FINRA Short Interest settlement 2026-11-13 is scheduled for 2026-11-24; documented availability gate 21:40 UTC / 14:40 Hermosillo, subject to authorized credentials and non-commercial permitted use. SEC 13D subject-issuer panel remains quarantined pending SEC_USER_AGENT and identity/dissemination controls. Cboe/Massive/ThetaData/OCC options remain license/PIT/coverage-gated; MIDAS is exchange-market-structure context only; CFTC TFF remains prospectively under-sampled; 13F is parked and N-PORT raw share-growth is killed.
- **Research decision:** no new signal, alpha, return/event/OOS/bootstrap/LOO test. No universe, model, exposure, cost, holdout or production change. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.

---

# Current Smart Money Research Snapshot — 2026-11-23 (Phase 577)

**Audit cutoff:** 2026-11-23 15:25 UTC. **Main HEAD after state refresh:** `c0596fdbd4a54ee88e26141cf9213361d19a38a7`; Phase 577 merge commit: `2d21adda55bccff0f6c7dc5067d55c467c296401`. Full report: [Phase 577 — FINRA async submission clock and result-host hardening](research/PHASE577_FINRA_ASYNC_SUBMISSION_CLOCK_AND_RESULT_HOST_HARDENING_2026-11-23.md).

- **Actions / repository:** 8,076 total runs; latest 100 = 96 success / 4 failure; zero queued/in-progress. Branches: 374 (100 + 100 + 100 + 74); open PRs: 72. Phase 577 PR [#207](https://github.com/jafelix81/NuevaEstrategia/pull/207) merged after clean compare (3 commits ahead, 0 behind) and 16/16 synthetic tests passed. Both PR run [45204732931](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45204732931) and post-merge main run [45204833774](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45204833774) completed successfully; no artifacts expected.
- **Phase 447 client hardening:** fixed `submitted_at_utc` to be captured after OAuth and immediately before the FINRA dataset POST; added run-start, auth-ready, submission-accepted, status-check, result-download-start and download-complete timestamps. Tightened pre-signed result URL validation to HTTPS, a dot-boundary `.amazonaws.com` host, no user-info and default/443 port only. Synthetic tests cover timestamp ordering and suffix-confusion/user-info/port rejection. Existing single-date filter, row-count reconciliation, private raw-file storage and manifest-only artifact policy are unchanged.
- **Latest natural SEC captures:** Form 144 [45137579123](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45137579123) and Form 4 [45133809578](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45133809578) remain the latest schedule runs. Form 144: 305 accessions / 2,244 detail rows; 10 existing accessions backfilled / 48 rows appended; 258 pending; zero new accessions, parse errors or hash mismatches; Phase 565 post-capture reconciliation passed. Form 4: 10 structured accessions / 39 detail rows, 10 owner rows, 20 owner accessions pending, 3 descriptive crosswalk rows / 0 eligible signals.
- **SEC delivery gap:** at 15:19 UTC, Form 144 :47 slots 08:47–14:47 and Form 4 :17 slots 08:17–14:17 were absent; Form 4 15:17 was too recent to classify. This is a delivery gap, not proof of administrative disablement. Issue #194 comment 7104521256 was updated in place. No manual dispatch, rerun, cron change or duplicate poll.
- **FINRA Short Interest:** settlement 2026-11-13 is scheduled for publication 2026-11-24; documented availability-by 16:40 ET = 21:40 UTC / 14:40 Hermosillo. Existing Phase 447 workflow remains manual-only; explicitly pass `settlement_date=2026-11-13` (workflow default remains 2026-09-30). Authorized credentials and permitted non-commercial personal/professional use rights are still required. No live request, credential inspection or dispatch was performed.
- **Other source gates:** PR #159 FINRA SI remains Draft/diverged; SEC 13D/G panel remains quarantined pending `SEC_USER_AGENT` and effective-dated issuer/security mapping; MIDAS remains market-structure context only; Cboe/Massive/ThetaData options and OCC stock-loan data remain license/PIT/coverage-gated; CFTC TFF remains prospectively under-sampled.
- **Research decision:** zero new Smart Money signals; no incremental alpha or new independent OOS/bootstrap/LOO result. No universe, model, exposure, costs, holdout or production change. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.

---

# Current Smart Money Research Snapshot — 2026-11-23 (Phase 576)

**Audit cutoff:** 2026-11-23 14:41 UTC. **Main HEAD before this checkpoint:** `7b8ba97b9bb30b8c4a653ff217055cd86cb18205`. Full report: [Phase 576 — FINRA short-interest release clock, license gate and SEC schedule recheck](research/PHASE576_FINRA_SHORT_INTEREST_RELEASE_CLOCK_LICENSE_GATE_AND_SEC_SCHEDULE_RECHECK_2026-11-23.md).

- **Actions / repository:** 8,074 total runs; latest 100 = 96 success / 4 failure; zero active/queued. Branches: 373; open PRs: 72. Latest natural Form 144 [45137579123](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45137579123) and Form 4 [45133809578](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45133809578) both succeeded; their jobs, steps, logs and artifact inventories were inspected.
- **Form 144:** 305 accessions / 2,244 detail rows; 10 existing accessions backfilled / 48 rows appended; 258 pending; zero new accessions in the capture; zero parse errors and zero hash mismatches. Phase 565 post-capture reconciliation passed; 118 formal plan dates across 70 dates, but zero public-availability-certified and zero signal-eligible filings.
- **Form 4:** 10 structured accessions backfilled / 39 detail rows; 10 filing-level owner rows; 20 owner accessions pending; no transaction-line owner attribution; zero signal-eligible rows. Public availability remains uncertified.
- **SEC delivery gap:** Form 144 :47 slots 08:47–13:47 UTC and Form 4 :17 slots 08:17–14:17 UTC are absent after the latest natural captures. This is an observed delivery gap, not proof of disabled workflows. Issue #194 updated; no dispatch, rerun, cron change or duplicate poll.
- **FINRA Short Interest:** official FINRA calendar sets settlement 2026-11-13 / publication 2026-11-24. Developer Center states consolidatedShortInterest (group otcMarket) is available by 16:40 ET on publication date. Conservative PIT gate = 2026-11-24 21:40 UTC / 14:40 Hermosillo. Existing Phase 447 workflow default is still 2026-09-30; explicitly pass 2026-11-13. No dispatch before publication.
- **Use rights:** FINRA Equity Data Specific Terms cover the otcMarket group and restrict internal use to non-commercial personal/professional use; redistribution is also non-commercial and subject to attribution/no-fee/no-further-redistribution terms. Individual accounts are intended for individual investors/researchers and not commercial purposes. Confirm the intended use and authorized acceptance before provisioning/using credentials; no secrets were inspected.
- **PR #159:** Draft/open, 7 commits ahead / 164 behind main and diverged; do not merge without refresh. MIDAS, Cboe, OCC and CFTC source gates remain unchanged.
- **Research decision:** zero new Smart Money signals, no incremental alpha or new independent OOS evidence; no model, universe, exposure, costs, holdout or production change. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.

---

---

# Current Smart Money Research Snapshot — 2026-11-23 (Phase 573)

**Audit cutoff:** 2026-11-23 11:37 UTC. **Main HEAD before this checkpoint:** `424011a05c444edabdf1ef82b4b538b70162be47`. Full report: [Phase 573 — OCC stock-loan security-level source gate and cross-source Actions audit](research/PHASE573_OCC_STOCK_LOAN_SECURITY_BALANCE_LICENSE_PIT_AND_ACTIONS_AUDIT_2026-11-23.md).

- **Actions / repository:** 8,074 total runs; latest 100 = 96 success / 4 failure; 0 active/queued. Branches: 373; open PRs: 72. Latest natural Form 144 [45137579123](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45137579123) and Form 4 [45133809578](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45133809578) both succeeded; their jobs, logs and artifacts were inspected and the relevant ZIP digests verified.
- **Form 144 / Phase 565:** first natural post-merge capture passed Phase 516 and Phase 549 reconciliations. Ledger 305 accessions / 2,244 detail rows; 10 existing accessions backfilled / 48 rows appended; 258 pending; 0 new accessions; 0 parse errors; 2,244 hash matches / 0 mismatches. Phase 549: 118 formal plan dates across 70 dates, median 183 days, range 72–546; 10 positive / 4 negative / 1 ambiguous / 290 no remarks mention; 0 public-availability-certified headers and 0 signal-eligible filings.
- **Form 4:** 28 unique new accessions (57 candidate occurrences including 29 same-feed duplicates); 59 observations including 2 pre-existing; 10 structured backfills / 39 detail rows; 10 owner rows; 20 owner accessions pending; crosswalk 3 descriptive rows / 0 eligible. New XML/raw transaction rows were not downloaded; public availability and transaction-line owner attribution remain uncertified.
- **Operational blocker:** no newer schedule runs by 11:37 UTC. Form 144 cron `47 * * * *`: 08:47, 09:47 and 10:47 slots absent. Form 4 cron `17 * * * 1-5`: 08:17, 09:17, 10:17 and 11:17 slots absent. This is a delivery gap, not proof of administrative disablement. Issue #194 updated; administrator must verify workflow enablement and scheduled Actions policy. No cron/dispatch/replacement workflow used.
- **New OCC source gate:** Stock Loan Balance by Security exposes a documented daily CSV batch endpoint and the parent Stock Loan report page states a 24-month window. It may be a partial-market cleared-loan balance context, not total short interest or borrow fees. OCC programs cover clearing-member Stock Loan/Hedge and Market Loan activity, not the whole market. The public OCC terms prohibit automated access and commercial exploitation; exact schema, per-security coverage and PIT vintages remain unverified. **Park pending written authorization.** OCC Volume by Account Type is also unsigned Customer/Firm/Market Maker volume, not buyer/seller intent; Phase 531's authorization gate remains unchanged.
- **Other gates:** SEC 13D/G legacy panel remains quarantined and rebuild awaits `SEC_USER_AGENT`; FINRA SI Phase 447 awaits authorized credentials/terms for settlement 2026-11-13 (publication 2026-11-24); Reg SHO awaits natural post-Phase-539 validation; CFTC TFF remains under-sampled; options data remains license/PIT-gated; Phase 20C remains 328/335.
- **PRs:** #159 Draft, 7 ahead / 155 behind; #204 Draft, 11 ahead / 32 behind. Neither is a safe merge candidate.
- **Research decision:** new sources/signals admitted 0; no incremental alpha or new OOS/bootstrap/LOO result; no model or production change. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.

---

# Current Smart Money Research Snapshot — 2026-11-23 (Phase 572)

**Audit cutoff:** 2026-11-23 08:20 UTC. **Main HEAD before this checkpoint:** `c1e44314a3eb93a723306a3e988b5dc9837f56f6`. Full report: [Phase 572 — first natural post-Phase-565 Form 144 validation and ledger refresh](research/PHASE572_FORM144_POSTCAPTURE_VALIDATION_AND_SMART_MONEY_STATE_UPDATE_2026-11-23.md).

- **Actions / repository:** 8,074 total runs; latest 100 = 96 success / 4 failure; 0 active/queued. Branches: 373; open PRs: 72.
- **Form 144 / Phase 565 first natural post-merge validation:** schedule run [45137579123](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45137579123), 2026-11-23 08:18:38–08:19:04 UTC; both offline-regression and live-capture succeeded. This is the first natural run validating the dedicated Phase 549 post-capture artifact after Phase 565 integration. Poll disposition: no new accessions (51 unique Form 144 and 2 Form 144/A feed accessions observed); 10 existing accessions backfilled, 258 remain; ledger 305 accessions / 2,244 detail rows; 0 parse errors; 2,244 source-hash matches / 0 mismatches. Phase 516 and Phase 549 count/control reconciliations passed. Artifact [14800277734](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45137579123/artifacts/14800277734), ZIP SHA-256 `7d8d62289b21ce28de22ebf408fd461534d1cea0b95034f00379b0e51e741c58`.
- **Phase 549 descriptive snapshot:** 118/305 accessions (38.69%) have a formal plan date across 70 dates; lag median 183 days, range 72–546; all precede notice. Remarks: 10 positive / 4 negative / 1 ambiguous / 290 no mention. Four explicit negative Fermi sell-to-cover notices total 2,253,270 proposed units; proposed notices are not confirmed executions. No alpha/OOS/bootstrap/LOO and signal_admitted=false.
- **Form 4:** natural run [45133809578](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45133809578) succeeded; 10 structured-detail accessions parsed (0 errors), 10 owner rows appended, 20 bounded owner accessions remain; crosswalk 3 descriptive rows, 0 signal-eligible matches. Artifact [14798359037](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45133809578/artifacts/14798359037).
- **Schedule:** Form 144 run arrived ~31m38s after 07:47 cron slot; Form 4 ~31m40s after 07:17. These are natural recoveries, not proof of uninterrupted cadence. Issue [#194](https://github.com/jafelix81/NuevaEstrategia/issues/194) updated; no cron change or manual dispatch.
- **Other gates:** FINRA Short Interest next publication 2026-11-24 for settlement 2026-11-13; Phase 447 only after authorized credentials and permitted-use confirmation. FINRA Weekly Summary is not strict-PIT admitted; Reg SHO awaits natural post-Phase-539 validation; SEC FTD PR #204 remains Draft/credential-gated; options remain license/PIT-gated; MIDAS is market-structure context only; CFTC TFF remains prospectively under-sampled; Phase 20C 328/335.
- **Research decision:** new signals 0; no incremental alpha or new OOS/bootstrap/LOO result; no universe/cost/exposure/holding-period/holdout/production change. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.

---

# Current Smart Money Research Snapshot — 2026-11-23 (Phase 571)

**Audit cutoff:** 2026-11-23 08:00 UTC. **Main HEAD after the natural Form 4 capture:** `bfadf949333f30557148979b31fbce9ca04df6b1`; Phase 571 report commit: `175a0fdc6395ba70b615d13e11810880da243c37`. Full report: [Phase 571 — Form 4 schedule recovery and tax/exercise crosswalk audit](research/PHASE571_FORM4_SCHEDULE_RECOVERY_AND_TAX_EXERCISE_CROSSWALK_AUDIT_2026-11-23.md).

- **Actions / repository:** 8,073 total runs; latest 100 = 96 success / 4 failure; 0 active/queued. Branches: 373; open PRs: 72.
- **Form 4 / Phase 476 recovery:** natural schedule run [45133809578](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45133809578), created 2026-11-23 07:48:40 UTC and completed 07:49 UTC (31m40s after the nominal 07:17 cron minute). Both jobs succeeded; 62/62 offline tests passed. Artifact [14798359037](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45133809578/artifacts/14798359037), ZIP SHA-256 `55a7d8fa26c06b523318c5b7e829d396a7afbcfadcdf181904ad834c18297033`. Poll recorded 28 unique new accession IDs, 57 candidate occurrences, 59 accession-observation rows (including 2 pre-existing), 28 canonical event rows, 29 repeated same-feed accession occurrences and 0 cross-feed duplicates. Poll first observed 07:48:51–52 UTC; feed latest `updated` time was 2026-11-21 02:48:30 UTC. Exact public availability is not certified; new filing XML/raw transaction rows were not downloaded; 0 signal-eligible rows. This is one natural recovery, not proof of uninterrupted schedule delivery.
- **Form 4 enrichment / crosswalk:** Phase 510 parsed 10 bounded accessions and appended 39 detail rows, 0 errors, 1,776 structured-detail accessions remain. Phase 525 parsed 10 owner accessions and appended 10 filing-level owner rows, 20 bounded owner accessions remain, transaction-line attribution unverified. The ATEA crosswalk has 3 descriptive rows: 2 proposed-sale matches (Bruce Polsky 8,750 shares; Bruno Lucidi 22,619 shares) and 1 prior-sale match (Bruno Lucidi 6,741 shares). Reported/gross values differ by <$1.28. Form 4 remarks indicate option-exercise/exercise-price/tax-planning/withholding context; execution intraday time unknown, historical F80 membership unverified, exact public availability uncertified, and 0 signal-eligible matches. Treat as crosswalk validation / negative control, not discretionary insider alpha.
- **Form 144 / Phase 403:** cron remains `47 * * * *`; latest natural run remains [45085664016](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45085664016) at 2026-11-22 23:53:30 UTC. The 2026-11-23 00:47–07:47 UTC slots are absent at this cutoff. No natural post-Phase-565 run or same-run Phase 549 artifact is validated. Issue [#194](https://github.com/jafelix81/NuevaEstrategia/issues/194#issuecomment-7094994617) records Form 4's one-run recovery and the continuing Form 144 gap; administrative enablement still requires human confirmation.
- **Open PRs:** #204 SEC FTD remains Draft, 11 ahead / 27 behind; #159 FINRA SI 7 ahead / 150 behind; #200 Cboe 5 ahead / 47 behind; #201 MIDAS 2 ahead / 47 behind; #199 Form 4 crosswalk 5 ahead / 47 behind; #188 Massive Options 5 ahead / 91 behind; #186 ThetaData 3 ahead / 94 behind. No stale branch merged/rebased.
- **FINRA next gate:** publication remains scheduled for 2026-11-24 for settlement 2026-11-13. Existing Phase 447 single-settlement workflow only after authorized credentials and permitted-use terms are confirmed; explicitly set `settlement_date=2026-11-13`. No live request or dispatch.
- **Research decision:** new signals 0; no incremental alpha, event/return/OOS/bootstrap/LOO result. No universe, costs, exposure, holding-period, holdout or production change. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.

---

# Current Smart Money Research Snapshot — 2026-11-23 (Phase 569)

**Audit cutoff:** 2026-11-23 05:39 UTC. **Main HEAD before this checkpoint:** `c3b78cb20773cfe130053c8426487ad61220decb`. Full report: [Phase 569 — open research-PR adjudication and post-Phase-565 operations recheck](research/PHASE569_OPEN_RESEARCH_PR_ADJUDICATION_AND_POST_PHASE565_OPERATIONS_RECHECK_2026-11-23.md).

- **Actions preflight:** 8,072 total runs; latest 100 = 96 success / 4 failure; zero queued/in-progress. 373 branches, 72 open PRs. No workflow was dispatched or duplicated.
- **Phase 565:** PR CI [45096929863](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45096929863) passed 80/80 offline tests; live capture skipped. Latest natural Form 144 [45085664016](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45085664016) predates the merge: 295 accessions / 2,196 detail rows, 268 backfill pending, 0 new accessions/events, 0 parse/hash errors and 0 signal-eligible filings. The new post-capture Phase 549 artifact remains unvalidated. Form 144 cron :47 has no visible run for 00:47–04:47 UTC at cutoff; 05:47 was not yet due.
- **Form 4:** latest natural run [44846461134](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44846461134) remains the latest visible capture; artifact [14683520646](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44846461134/artifacts/14683520646). Its live log shows 3 descriptive crosswalk rows, 2 matched accessions, 0 signal-eligible matches, 20 owner-sidecar accessions remaining and 8 accessions without single-owner identity.
- **FINRA/CFTC:** Reg SHO [44860690600](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44860690600) predates Phase 539 and rejected 8/8 files; natural post-merge validation remains pending. CFTC TFF [44860341977](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44860341977) has 3,043 archive rows but only two prospective report vintages; historical rows remain feature-ineligible.
- **New cross-PR adjudication:** Phase 548 kills the interpretation of SEC MIDAS hidden volume as dark/off-exchange institutional accumulation; MIDAS remains exchange-market-structure/liquidity context only. Phase 547 Cboe options remain blocked for strategy research absent a separate written, executed license authorization. Phase 546's SE Form 4 overlap is one Rule 10b5-1 planned-trading negative control, not seven discretionary insider-sale events. PRs #200/#201/#199 remain Draft and materially behind main; no stale branch was merged.
- **Phase 20C:** 328/335 histories; seven inactive/acquired/renamed names still lack reconciled terminal/successor total returns.
- **Decision:** no new signal, incremental alpha or OOS evidence; no exposure/cost/universe/holdout/production change. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.

---

## Prior snapshot — 2026-11-23 (Phase 567; superseded by Phase 569)

**Audit cutoff:** 2026-11-23 03:23 UTC. Main HEAD before this documentation update: `c280930ffd7060e57b7acce8627b6c06940076e2`. Report: [Phase 567 — FINRA Weekly Summary row-level PIT clock and schema reconciliation](research/PHASE567_FINRA_WEEKLY_SUMMARY_ROW_LEVEL_PIT_CLOCK_RECONCILIATION_2026-11-23.md).

- **New FINRA metadata finding:** official Weekly Summary metadata defines separate ATS/OTC symbol, firm, symbol-firm and volume-stat summary types; it documents `initialPublishedDate`, `lastUpdateDate` and `lastReportedDate`. The candidate final-value knowledge date is `max(initialPublishedDate,lastUpdateDate)`, with execution no earlier than the next regular session. This is a conservative proxy only; exact public timestamp and revision vintages remain unverified.
- **Existing coverage (not re-extracted):** Phase 518's weeklySummary + weeklySummaryHistoric panel contains 259 consecutive weeks, 2021-11-15–2026-10-26. Phase 100 sampled 10 partitions / 968,139 rows with Record-Total reconciliation, 100% initialPublishedDate on sampled symbol aggregates, and 1,882 rows whose lastUpdateDate followed initial publication. Two missing-symbol rows and two coarse-key LND ATS/OTC groups remain under review. The full composite key must include summaryTypeCode and participant identifier; do not silently deduplicate or sum.
- **FINRA source disposition:** upgrade from “date semantics unknown” to “conservative final-snapshot PIT proxy identified”; not strict-PIT admitted. The source measures ATS/OTC venue/reporting-entity activity, not beneficial-owner direction or institutional intent. Effective-dated active-universe coverage, delisted identities, row completeness, revisions and authorized-use terms remain gates. No API request, backfill or duplicate workflow was made.
- **Actions / jobs / artifacts:** latest independently verified PR CI is [45096929863](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45096929863): offline regression succeeded, **80/80 tests**, live-capture skipped as designed; artifact [14783278471](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45096929863/artifacts/14783278471) is the pre-capture Phase 560 descriptive refresh, not the Phase 565 post-capture artifact. Latest known natural Form 144 run remains [45085664016](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45085664016): both jobs succeeded, poll completed with no new accessions, 10 existing accessions backfilled, ledger 295 accessions / 2,196 rows, 268 remaining, zero parse errors/hash mismatches, zero signal-eligible rows. This natural run predates the Phase 565 merge, so the first natural post-merge Phase 549 artifact is still unvalidated.
- **Actions inventory limitation:** the connected GitHub action set does not expose a repository-wide workflow-run listing endpoint in this run. The last complete inventory remains Phase 566's 8,072 total / latest 100 = 96 success and 4 failures; no newer global active-run or total-run claim is made. Latest commits are the Phase 566 state commit [c280930](https://github.com/jafelix81/NuevaEstrategia/commit/c280930ffd7060e57b7acce8627b6c06940076e2).
- **Repository:** 373 branches verified over five branch-search pages; 72 open PRs. PR [#204](https://github.com/jafelix81/NuevaEstrategia/pull/204) remains Draft/open; current compare is 11 commits ahead / 17 behind main (diverged). A freshness comment was added; do not merge until deliberately refreshed. `SEC_USER_AGENT` remains a human prerequisite for the bounded two-file SEC test; no SEC request was made.
- **Other source lines:** SEC MIDAS remains exchange market-structure only; SEC FTD/13D-G remain credential-gated; FINRA short interest still awaits the Nov 24, 2026 publication and authorized one-settlement validation; Cboe/OPRA options remain conditional on license and PIT; Phase 20C remains 328/335; CFTC TFF remains prospectively under-sampled.
- **Research decision:** new signals 0; no return/event/alpha/OOS/bootstrap/LOO test; no universe, costs, exposure, holding-period, holdout or production change. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.

---

# Phase 566 checkpoint — 2026-11-23 02:49 UTC

- **FINRA short-interest release:** official FINRA 2026 calendar lists the 2026-11-13 settlement, 2026-11-17 6:00 p.m. ET filing deadline, and **2026-11-24** public publication. FINRA API availability is by 4:40 p.m. ET on publication day; use publication/first-receipt knowledge time, not settlement date, and trade no earlier than the next regular session.
- **Rulemaking recheck:** SEC marks SR-FINRA-2026-012 (weekly Rule 4560 proposal / proposed deleted-symbol final report) **withdrawn 2026-08-05**. Twice-monthly cadence remains operative. SEC Release 34-104303 exempts Rule 13f-2/Form SHO reporting through **2028-01-02**; first January 2028 reporting-period filings are due within 14 calendar days after month-end. Form SHO public output is aggregated by security, not a named-manager short book. Rule 10c-1a reporting/dissemination are also delayed until 2028/2029.
- **Source semantics:** FINRA daily Reg SHO short-sale volume is off-exchange FINRA-facility flow, not exchange-wide short flow or open short interest. Keep flow and position separate.
- **Prior gates unchanged:** Phase 31 SI panel remains unusable (102/102 successful synchronous requests hit the 5,000-row cap; four failures); Phase 445 zero-vs-missing rules control; Phase 447 async client has only synthetic validation and no successful live request; Phase 505 PR #159 remains Draft pending an authorized one-settlement async sample and appropriate credentials/terms. Phase 539 Reg SHO parser remains fail-closed pending natural post-merge row-grain evidence.
- **Actions / operations:** 8,072 total runs; latest 100 = 96 success / 4 failure; no active/queued runs. Latest PR CI [45096929863](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45096929863) passed offline regression; live capture skipped. Latest natural Form 144 run [45085664016](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45085664016) predates Phase 565 merge, so the post-capture Phase 549 artifact is not yet live-validated. At 02:49 UTC the 00:47 and 01:47 cron slots were absent; 02:47 was only two minutes old. Issue #194 records the gap; no manual poll, cron change or duplicate workflow.
- **Research decision:** signals 0; no new return/alpha/OOS/bootstrap/LOO test; `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.

Report: [Phase 566 — FINRA short interest and Form SHO regulatory/PIT recheck](research/PHASE566_FINRA_SHORT_INTEREST_AND_FORM_SHO_REGULATORY_PIT_RECHECK_2026-11-23.md).

---

# Post-merge checkpoint — 2026-11-23 01:53 UTC

- **Phase 565 integrated:** PR [#206](https://github.com/jafelix81/NuevaEstrategia/pull/206) merged as [4eea1a95](https://github.com/jafelix81/NuevaEstrategia/commit/4eea1a95735a559083ae0ea12e80e83dcfa6e653). The existing Phase 403 workflow now runs the Phase 549 classifier after successful post-capture Phase 516 reconciliation, checks accession/detail-row equality and `signal_admitted=false`, and uploads a separate post-capture artifact. No second collector or strategy code was added.
- **Failure-path hardening:** a successful SEC capture is committed even if a downstream Phase 516/549 audit fails; the workflow then fails closed after persistence. CI [45096929863](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45096929863) passed 80/80 offline tests. Live-capture was skipped for PR CI; first natural post-merge artifact validation is still pending.
- **Form 144 latest natural capture:** [45085664016](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45085664016), both jobs successful. 53 feed entries observed (51 Form 144 + 2 Form 144/A), but 0 new feed entries/accessions/events appended. Ten existing accessions were backfilled with 82 additional detail rows; current ledger **295 accessions / 2,196 rows**, 268 remain. Parse errors 0, unresolved backfill accessions 0, hash mismatches 0, public-availability-certified 0, signal-eligible 0.
- **Current descriptive 10b5-1 snapshot:** 9 positive / 4 negative / 1 ambiguous / 281 no mention; 108 formal plan-date accessions across 65 dates, 72–546 day lag, median 185; no plan dates after notice. Four negative Fermi cases are sell-to-cover/tax-withholding, not discretionary bearish supply. These classifications are descriptive only.
- **Actions / repository:** 8,072 total runs; latest 100 = 96 success / 4 failure; no active or queued runs. Branches: 373; open PRs: 72.
- **Scheduler:** cron remains `47 * * * *`. Latest natural schedule run remains 45085664016 at 23:53:30 UTC. At 01:53 UTC, the 00:47 slot was absent >66 minutes; the 01:47 slot was only about six minutes old and remains pending. Issue [#194](https://github.com/jafelix81/NuevaEstrategia/issues/194) was updated. No manual dispatch/rerun/cancellation or cron change.
- **SEC FTD / 13D-G:** PR [#204](https://github.com/jafelix81/NuevaEstrategia/pull/204) remains Draft/diverged, 11 commits ahead / 12 behind main. Human prerequisite remains Actions secret `SEC_USER_AGENT` with project identifier and monitored contact. No live FTD request or historical backfill.
- **FINRA / Phase 20C:** no Sunday FINRA capture expected. Latest known natural Reg SHO run [44860690600](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44860690600) predates Phase 539; Phase 20C remains 328/335 with seven unresolved histories. Options, MIDAS and CFTC remain conditional source-feasibility lines; no new PIT/coverage admission.
- **Research decision:** new signals 0; no new return/alpha/OOS/bootstrap/LOO evidence; no universe, cost, exposure, holding-period or production change. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.

---

# Post-merge checkpoint — 2026-11-22 18:41 UTC

- **Phase 560 integrated:** PR [#205](https://github.com/jafelix81/NuevaEstrategia/pull/205) merged as [7cd077ff](https://github.com/jafelix81/NuevaEstrategia/commit/7cd077ff8254ce2bcec7221ecf6b5fffdb322e58). Final Phase 403 PR check [45056358699](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45056358699) passed 74/74 tests with live-capture skipped; Phase 460 and Phase 461 PR checks [45056309162](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45056309162) and [45056309167](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45056309167) also passed. The classifier is now part of the existing offline-regression path; no second scheduled collector was added.
- **Repository / Actions:** 8,069 total runs; latest 100 = 96 success / 4 failure; zero active or queued. Branches: 372; open PRs: 72.
- **Form 144:** latest natural capture [45052961790](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45052961790) remains successful. Current ledger: 285 accessions / 2,114 detail rows; 278 remain in bounded backfill. Ten existing accessions yielded 42 new detail rows; no new accession/event. Zero parse errors, hash mismatches, public-availability-certified filings or signal-eligible filings.
- **Current 10b5-1 description:** 9 positive / 4 negative / 1 ambiguous / 271 no mention; 103 formal plan-date accessions and 64 distinct dates; lag 72–546 days, median 185; one plan termination. Four negative Fermi cases are sell-to-cover/tax-withholding notices, not discretionary bearish supply. See [Phase 560](research/PHASE560_FORM144_CURRENT_10B5_REFRESH_2026-11-22.md) and aggregate artifact [14767179586](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45056358699/artifacts/14767179586).
- **SEC FTD / 13D-G:** PR [#204](https://github.com/jafelix81/NuevaEstrategia/pull/204) remains Draft, 11 commits ahead / 2 behind main. No live request was made. Human prerequisite remains the SEC_USER_AGENT Actions secret with project identifier and monitored contact; bounded two-file validation must pass before any backfill.
- **FINRA / Phase 20C:** Sunday; no weekday FINRA live capture expected. Phase 539 still awaits natural post-merge validation; duplicate-symbol files remain rejected. Phase 20C remains 328/335 with seven unresolved histories.
- **Research decision:** zero new signals; no return/event/OOS/bootstrap/LOO test. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen; no universe, costs, exposure, holdout or production change.

---

# Current Smart Money Research Snapshot — 2026-11-22 (Phase 560)

**Audit cutoff:** 2026-11-22 18:38 UTC. Main HEAD at data cutoff: 7680c3d66f974622b4aef4764abe885a703742d2. Report: [Phase 560 — current Form 144 Rule 10b5-1 refresh](research/PHASE560_FORM144_CURRENT_10B5_REFRESH_2026-11-22.md).

- **Actions / repository:** 8,062 total runs at the 18:34 UTC preflight; 96 successes / 4 failures in the latest 100, zero active/queued before PR #205 was opened. Branches: 371; open PRs: 72. PR #205 adds the Phase 560 offline classifier refresh; its PR CI is [45056179069](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45056179069), 74/74 tests passed, live capture skipped as designed. Branch/PR counts increase by one with this new PR/branch. No existing live workflow was dispatched or duplicated.
- **Latest natural Form 144 capture:** [45052961790](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45052961790), created 2026-11-22 18:04:20 UTC on main; both jobs succeeded. Artifact [14765739720](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45052961790/artifacts/14765739720). Both feeds succeeded (51 Form 144 + 2 Form 144/A observations), pagination complete, prior watermarks present, no feed errors/window gap, no new accessions/events. Backfill parsed 10 known accessions and appended 42 rows; ledger = **285 accessions / 2,114 detail rows**, **278** remaining. Parse errors 0; hash mismatches 0; public-availability-certified 0; signal-eligible 0. This is one later natural schedule execution after the observed delivery gap, not proof of uninterrupted cron delivery.
- **Phase 560 Rule 10b5-1 refresh:** current 285-accession ledger classified using the unchanged Phase 549 accession-grain rules. Remarks polarity = **9 positive / 4 negative / 1 ambiguous / 271 no mention**. Formal plan dates = **103 accessions / 64 distinct dates**, 72–546 days before notice (median 185); zero dates after notice. One termination remains separately flagged. Four negative Fermi cases are sell-to-cover/tax-withholding notices, not discretionary selling. Form 4 sidecar = 40 accessions / 110 rows; AFF10B5ONE 3 checked / 37 unchecked / 0 unknown / 0 conflict. Aggregate artifact [14767855406](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45056179069/artifacts/14767855406). Descriptive only; not a signal or execution label.
- **SEC FTD:** PR #204 remains Draft and now 11 commits ahead / 1 behind main after the natural capture commit. Five offline tests passed; no live SEC request occurred. Human prerequisite remains SEC_USER_AGENT configured in repository Actions secrets with project identifier and monitored contact. Do not dispatch Phase 43/44 or start FTD backfill until the secret and two-file bounded validation are complete.
- **SEC 13D/G:** legacy 20,266-row panel remains quarantined pending subject/filer identity and PIT reconstruction; same SEC User-Agent prerequisite.
- **FINRA Reg SHO:** Sunday, so no weekday live capture expected. Last known natural run still predates Phase 539; eight files remain rejected for duplicate symbols. Wait for the next natural weekday capture; no aggregation/deduplication.
- **Other gates:** Phase 20C remains 328/335 with seven unresolved price/security-history cases; options remain conditional on license/PIT/coverage; CFTC historical rows remain PIT-ineligible; SEC MIDAS is a quarterly exchange-market-structure candidate, not off-exchange flow or participant identity, with per-file release clocks and exact universe coverage unverified.
- **Research decision:** signals admitted **0**. No event/return/alpha/OOS/bootstrap/LOO test. No universe/cost/exposure/holding-period/holdout/production change. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.

---

# Current Smart Money Research Snapshot — 2026-11-22 (Phase 558)

**Audit cutoff:** 2026-11-22 16:42 UTC. Main HEAD at audit start: `ee944e215ffc71a98b1762ac7ebcd3d27532e287`. Report: [Phase 558 — SEC FTD credential and integration re-entry audit](research/PHASE558_SEC_FTD_CREDENTIAL_AND_INTEGRATION_REENTRY_AUDIT_2026-11-22.md).

- **Actions / repository:** 8,052 total runs; latest 100 = 98 success / 2 failure; zero active or queued. Branches: 370; open PRs: 71. Latest natural Form 144 run remains [45012113618](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45012113618), with both jobs successful and no newer scheduled Form 144 event in the latest 100 at 16:42 UTC. No dispatch/rerun/cancel/cron change.
- **Phase 550:** natural capture and post-capture Phase 516 audit passed. Same-run reconciliation = 275 filing headers / 2,072 rows. Ten accessions / 166 detail rows backfilled; 288 remain. 53 feed observations; no new accession/event; complete pagination; zero parse errors, unresolved accessions or hash mismatches; zero public-availability-certified and zero signal-eligible headers. Artifact [14750197356](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45012113618/artifacts/14750197356) is unexpired.
- **SEC FTD / Phases 43–44:** representative files cover 253/335 (75.522%) in 2018H1 and 316/335 (94.328%) in 2026H2; 237/335 in both and 332/335 in either. This is against a fixed 335-name snapshot, not a date-appropriate active universe. FTD is an aggregate outstanding fails balance, not daily short-sale flow or evidence of naked shorting. Keep only as a conditional non-directional settlement-friction state candidate; next gate is effective-dated active-universe/CUSIP mapping, no returns yet.
- **SEC credential integration:** canonical main Phase 43 workflow still uses a generic User-Agent. Draft PR #198 proposes `SEC_USER_AGENT` secret use, but Phase 44 PR #5 still hardcodes `research@example.com` and does not pass the secret. PR #4 adds a misspelled duplicate `fase43` workflow. Integration comments were added to PRs #4/#5/#198. Human prerequisite: configure `SEC_USER_AGENT` with project identifier and monitored contact, then use only the bounded two-file sample. Do not expose the secret in code/chat.
- **SEC 13D/G:** high-priority hypothesis, but 20,266-row legacy panel remains quarantined pending subject/filer identity and PIT reconstruction; shares the SEC User-Agent prerequisite.
- **FINRA ATS:** Phase 535 archive access returned HTTP 530. Recent Query API sample has publication dates but 1,882 revised rows after initial publication; strict vintage/PIT gate not passed.
- **Options:** OPRA remains an independent broad-market candidate, Open-Close a venue-capacity complement, IvyDB TradeFlow the conditional all-venue signed-flow candidate; license, exact coverage and receipt/correction vintages unresolved.
- **FINRA Reg SHO:** latest natural run [44860690600](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44860690600) predates Phase 539; eight files invalid for duplicate symbols, zero valid/eligible. Wait for natural weekday validation; no aggregation/deduplication.
- **Phase 20C:** Phase 487 rejected Phase 20B/20C for promotion; seven price histories remain unresolved.
- **Research decision:** signals admitted **0**. No new return/OOS/bootstrap/LOO test. No universe/cost/exposure/holding-period/holdout/production change. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.

---

# Current Smart Money Research Snapshot — 2026-11-22 (Phase 556)

**Audit cutoff:** 2026-11-22 14:16 UTC. Main HEAD before this documentation update: `8ddaeabb18ef44cef0b3d590e7bcceb956e3115a`. New report: [Phase 556 — SEC 13D/G regime and PIT availability audit](research/PHASE556_SEC_13DG_REGIME_AND_PIT_AVAILABILITY_AUDIT_2026-11-22.md).

- **Repository / Actions:** latest repository commit observed before this update is Phase 555 state commit `8ddaeabb`. The connector in this run does not expose a full recent workflow-run inventory; last available aggregate snapshot is 8,052 total / latest 100 = 98 success, 2 failure, 0 cancelled / no active or queued as of 11:50 UTC. Independently verified jobs/logs/artifacts for known runs 45012113618, 44860690600, 44846461134, and 44860341977; all known jobs are completed. Cannot certify absence of a newer no-commit scheduled run. No dispatch/rerun/cancel/cron change.
- **Form 144 / Phase 550:** latest independently verified run 45012113618; both jobs success, artifact 14750197356 unexpired, post-capture reconciliation passed at 275 headers / 2,072 rows. Hash matches 2,072, mismatches 0, public-availability-certified 0, signal-eligible 0. Acceptance-to-first-seen upper-bound sample n=213: median 3.818h, p25 3.205h, p75 4.996h, max 7.201h; this measures collector observation delay, not SEC dissemination latency.
- **FINRA Reg SHO:** latest known run 44860690600 predates Phase 539; jobs completed but 8 files invalid, 0 valid, 0 signal-eligible. Natural post-Phase-539 validation still required; no aggregation/deduplication.
- **Form 4 / CFTC:** known runs 44846461134 / 44860341977 completed successfully but are older; no new signal eligibility.
- **SEC 13D/G:** Phase 555 priority remains. Phase 556 adds official EDGAR index/submissions discovery and timestamp/correction findings, plus explicit legal/schema regime splits: 2024-02-05 (13D deadlines/cut-off), 2024-09-30 (13G compliance), 2024-12-18 (structured XML required). SEC confirms no timestamp for exact first public availability; acceptance datetime is not the market-knowledge timestamp. The 20,266-row legacy panel remains quarantined; Phase 485 subject/filer parser is a building block only.
- **Human gate:** repository secret `SEC_USER_AGENT` with project identifier and monitored contact remains required before SEC parent-document retrieval. Connected interface cannot inspect or set it. Do not start full rebuild; bounded sample first after secret is configured.
- **Other gates:** Phase 20C remains 328/335 with seven terminal/security-history cases unresolved; options remain conditional on license/PIT/coverage; CFTC historical series remain non-PIT; MIDAS is exchange market structure only; 13F remains parked; N-PORT share-growth remains killed.
- **Research decision:** signals admitted **0**. No event study, forward-return test, backtest, OOS, bootstrap, LOO, or holdout use. No universe/cost/exposure/holding-period/production change. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.

---

# Current Smart Money Research Snapshot — 2026-11-22 (Phase 554)

**Audit cutoff:** 2026-11-22 11:50 UTC. Main HEAD before this state update: `01f456832bd50e0892db33db8f8b56dbed5d1474`. Phase 554 report and JSON are recorded in `research/PHASE554_FORM144_CURRENT_10B5_REMARKS_POLARITY_REFRESH_2026-11-22.md` and `research/PHASE554_FORM144_CURRENT_10B5_REMARKS_POLARITY_SUMMARY_2026-11-22.json`.

- **Actions / repository:** 8,052 total runs; latest 100 = 98 success / 2 failure / 0 cancelled; no active, queued, waiting or requested run. Branches: 370. Open PRs: 71. Latest natural run remains Form 144 Phase 403 [45012113618](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45012113618); both jobs succeeded. No workflow was dispatched, rerun, cancelled or duplicated.
- **Phase 550:** PR [#203](https://github.com/jafelix81/NuevaEstrategia/pull/203) is merged. Its first natural post-merge capture passed the Phase 516 post-capture audit and same-run reconciliation. Artifact [14750197356](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45012113618/artifacts/14750197356) contains the post-capture summary; 275 filing headers / 2,072 rows match the poll ledger.
- **SEC Form 144 / 144-A:** latest natural capture observed 53 feed entries (51 Form 144, 2 Form 144/A), no new accession/event, complete pagination, prior boundaries present and no possible feed gap. Backfill parsed 10 accessions / 166 detail rows; ledger: **275 accessions / 2,072 rows**, 288 bounded accessions remaining. Zero parse errors, unresolved accessions or source-hash mismatches. Phase 516 reports 0 public-availability-certified and 0 signal-eligible headers.
- **Phase 554 / Rule 10b5-1:** re-applied the clause-level Phase 549 classifier to the current 275-accession main ledger (2,072 detail rows). Current polarity: **8 positive / 4 negative / 1 ambiguous / 262 no mention**. One positive is the Verano Form 144/A plan-termination notice, not a new forward-sale event; excluding it leaves 7 positive proposed-sale notices across 6 issuers. Four Fermi negative notices are automatic sell-to-cover/tax-withholding cases. The compact Teva `10B51` mention remains ambiguous. Formal plan dates: 101 accessions / 62 distinct dates; median plan-date-to-notice lag 185 days. These are descriptive counts, not alpha. PR [#202](https://github.com/jafelix81/NuevaEstrategia/pull/202) remains Draft and non-mergeable/diverged; its original 245-accession summary is historical and must not be merged or cited as current without reconciliation.
- **SEC Form 4:** latest known natural scheduled capture [44846461134](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44846461134); no newer Form 4 scheduled run appears in the latest 100 Actions records. Owner/transaction attribution and PIT restrictions remain.
- **FINRA Reg SHO:** latest known natural capture [44860690600](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44860690600) predates Phase 539. Current state remains empty; all eight HTTP-200 files in that run were rejected for duplicate symbols. Natural post-Phase-539 validation remains pending; no aggregation/deduplication is authorized.
- **CFTC TFF:** latest known capture [44860341977](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44860341977); prospective sample remains insufficient and historical archive is not full-history PIT eligible.
- **Other gates:** Phase 20C remains 328/335 with seven unresolved terminal/security-history cases. Options remain conditional on licensing/PIT/coverage; MIDAS is exchange market-structure only; 13F remains parked; the specified N-PORT share-growth hypothesis remains killed; FINRA Short Interest and SEC FTD/13D-G remain credential-gated.
- **Research decision:** signals admitted **0**. No event study, forward-return test, backtest, OOS, bootstrap, LOO or holdout use. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.

Latest audit: [Phase 554 — current Form 144 Rule 10b5-1 polarity refresh](research/PHASE554_FORM144_CURRENT_10B5_REMARKS_POLARITY_REFRESH_2026-11-22.md).

---

# Current Smart Money Research Snapshot — 2026-11-22 (Phase 553)

**Audit cutoff:** 2026-11-22 10:33 UTC. Main HEAD after the natural Form 144 capture commit: `621aa29912f6297c828d984d30cbc5c69985e005`.

- **Actions / repository:** 8,052 total runs; latest 100 = 98 success / 2 failure / 0 cancelled; no active, queued, waiting or requested run. Branches: 370. Open PRs: 71. Phase 550 PR #203 is merged. No workflow was dispatched, rerun, cancelled or duplicated.
- **Phase 550:** PR [#203](https://github.com/jafelix81/NuevaEstrategia/pull/203) was squash-merged as [505e9234](https://github.com/jafelix81/NuevaEstrategia/commit/505e9234d5d99c1e1fcc0cf78a8a9bbc3169ff9f). First natural post-merge run [45012113618](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45012113618) passed both jobs. Artifact [14750197356](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45012113618/artifacts/14750197356) contains `phase516_post_capture_summary.json`; its 275 filing headers / 2,072 detail rows match the same-run poll summary. The live reconciliation passed. **Phase 550 is now integrated and live-validated.**
- **SEC Form 144 / 144-A:** latest natural capture [45012113618](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45012113618) observed 53 feed entries (51 Form 144, 2 Form 144/A), no new accessions/events, complete pagination, prior boundaries present and no possible feed gap. Backfill parsed 10 accessions / 166 detail rows. Ledger: **275 accessions / 2,072 rows**, 288 bounded backfill accessions remaining; zero parse errors, unresolved accessions or source-hash mismatches. Phase 516: 2,072 hash matches, 0 mismatches, 0 public-availability-certified headers, 0 signal-eligible headers. 101 formal plan-date accessions and 13 raw Remarks mentions are descriptive; polarity counts require a separate current-ledger refresh.
- **SEC Form 4:** latest known scheduled run [44846461134](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44846461134); no newer Form 4 scheduled run appears in the latest 100 Actions records. Existing owner/transaction attribution and PIT restrictions remain.
- **FINRA Reg SHO:** latest known natural run [44860690600](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44860690600) predates Phase 539. Natural post-Phase-539 validation remains pending; duplicate-symbol files stay fail-closed, with no aggregation/deduplication.
- **CFTC TFF:** latest known capture [44860341977](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44860341977); prospective sample remains insufficient and the historical archive is not full-history PIT eligible.
- **Other gates:** Phase 20C remains 328/335 with seven unresolved terminal/security-history cases. Options remain conditional on licensing/PIT/coverage; MIDAS is exchange market-structure only; 13F remains parked; the specified N-PORT share-growth hypothesis remains killed; FINRA Short Interest and SEC FTD/13D-G remain credential-gated.
- **Research decision:** signals admitted **0**. No new event study, forward-return test, backtest, OOS, bootstrap, LOO or holdout use. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.

Latest audit: [Phase 553 — Phase 550 first natural post-merge validation](research/PHASE553_PHASE550_NATURAL_CAPTURE_VALIDATION_2026-11-22.md).


---

# Current Smart Money Research Snapshot — 2026-11-22 (Phase 551)

**Audit cutoff:** 2026-11-22 07:22 UTC. Main HEAD before this documentation update: `4d7107c7b56926107f9049017947cdc7619483ce`.

- **Actions / repository:** 8,051 total runs; latest 100 = 98 success / 2 failure / 0 cancelled; zero active or queued. 370 branches, 72 open PRs, 94 workflow files. No workflow was dispatched, rerun, cancelled or duplicated.
- **SEC Form 144 / 144-A:** latest natural run [44977181082](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44977181082) succeeded at 02:40 UTC. It observed 53 feed entries, found no new accession/event, and backfilled 10 accessions / 78 rows. Current ledger: **265 accessions / 1,906 rows**, 298 remaining; zero parse errors, unresolved accessions or hash mismatches; zero public-availability-certified and zero signal-eligible filing headers. The hourly `47 * * * *` workflow has no later schedule run through the 06:47 UTC nominal slot; this is an observed delivery gap, not proof of disablement.
- **Phase 550:** PR [#203](https://github.com/jafelix81/NuevaEstrategia/pull/203) remains Draft, clean/mergeable, six commits ahead. Latest PR run [44993471381](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44993471381) passed 64/64 offline tests and exact artifact-path/schema smoke test; live capture skipped as designed. First natural post-merge artifact must verify the new post-capture Phase 516 summary and same-run count reconciliation.
- **SEC Form 4:** latest scheduled run [44846461134](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44846461134) captured 474 accession observations, 24 structured transaction rows and 15 owner rows; three descriptive crosswalk matches, zero signal-eligible. Current accession-observation ledger: 3,782 rows.
- **FINRA Reg SHO:** latest natural run [44860690600](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44860690600) received eight HTTP-200 files, rejected all eight for duplicate symbols, zero valid/eligible. Phase 539 metadata-only diagnostics are merged; next natural weekday capture is pending.
- **CFTC TFF:** latest capture [44860341977](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44860341977) observed four prospective report rows for 2026-11-17. Historical archive has 3,043 rows but is not full-history PIT-eligible; only two prospective vintages exist.
- **Other gates:** options candidates remain conditional on licensing/PIT/coverage; 13F remains parked; N-PORT share-growth remains killed; MIDAS is liquidity/market-structure only; SEC FTD/13D-G needs authorized `SEC_USER_AGENT`; FINRA Short Interest needs authorized credentials. Phase 20C remains 328/335 with seven unresolved terminal/security-history cases.
- **Research decision:** signals admitted **0**. No new return test, OOS, bootstrap, LOO, holdout or production change. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.

Latest audit: [Phase 551 operational and PIT gate reconciliation](research/SMART_MONEY_RESEARCH_STATE_ADDENDUM_2026-11-22_PHASE551.md).

---

# Current Smart Money Research Snapshot — 2026-11-21 (Phase 543)

**Audit cutoff:** 2026-11-21 08:54 UTC. Main HEAD before this documentation update: `c30b2d3263a974de737900035f3d0fe9a1da4c71`.

- **SEC Form 144 / 144-A:** natural run [44886726541](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44886726541) succeeded at 08:50 UTC after the prior successful poll at 00:58:15 UTC (7h52m07s). It observed 53 feed entries (51 Form 144, 2 Form 144-A), appended three new events and three acceptance reconciliations, with zero unresolved, zero candidate-issuer matches and zero signal-eligible events. The previous latest accession was present and `possible_feed_window_gap=false`; this is not proof that hourly schedule delivery was continuous because slots 01:47–07:47 UTC were absent. First-seen is a receipt upper bound, not certified public availability. The bounded detail backfill parsed ten accessions/55 rows; cumulative ledger 235 accessions/1,712 rows, 328 remaining.
- **SEC Form 4:** latest scheduled run remains [44846461134](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44846461134). It produced 474 feed observations, 24 structured detail rows, 15 owner rows and three descriptive crosswalk matches; zero signal-eligible. No newer scheduled Form 4 run appears in the latest 100 Actions records at the Phase 543 cutoff.
- **FINRA Reg SHO:** [44860690600](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44860690600) predates Phase 539 merge `c7666f0` by 13 commits; eight files were rejected, zero valid/eligible. The next natural post-merge poll is still required to validate the diagnostics.
- **CFTC TFF:** latest run [44860341977](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44860341977) passed 17 tests and captured four prospective report events; historical 3,043-row archive remains excluded from full-history PIT features.
- **SEC FTD / 13D-G:** PR [#198](https://github.com/jafelix81/NuevaEstrategia/pull/198) remains Draft pending human configuration of repository secret `SEC_USER_AGENT`; no FTD sample/backfill performed.
- **Phase 20C:** latest recorded price-history census remains 328/335; seven terminal/successor and corporate-action cases remain unresolved.
- **Research decision:** Form 144 delivery partially resumed for one natural poll, not yet stable. Signals admitted **0**; no new backtest, OOS, bootstrap, LOO or production change. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.

Latest report: [Phase 543 — SEC Form 144 delivery recovery and PIT disposition](research/PHASE543_SEC_FORM144_DELIVERY_RECOVERY_AND_PIT_DISPOSITION_2026-11-21.md).

---

# Current Smart Money Research Snapshot — 2026-11-21 (Phase 541)

**Current audit cutoff:** 2026-11-21 05:22 UTC. Historical snapshots below are retained for audit and superseded where noted here.

- **FINRA Reg SHO:** latest scheduled capture [44860690600](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44860690600) received eight HTTP-200 files, but all eight were rejected as `duplicate_symbol_in_consolidated_file`; zero valid, zero first-seen eligible and zero signal eligible. Phase 539 [PR #197](https://github.com/jafelix81/NuevaEstrategia/pull/197) is now merged at [c7666f03](https://github.com/jafelix81/NuevaEstrategia/commit/c7666f03a6e01c569fce7b98e1651490bf2376dc). The metadata-only duplicate diagnostic is fail-closed and awaits the next natural scheduled poll. No row aggregation or signal logic changed.
- **SEC Form 4 / Form 144:** scheduled runs [44846461134](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44846461134) and [44847230610](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44847230610) succeeded. Form 4 recorded 474 new accessions; 10 structured filings produced 24 detail rows and owner enrichment appended 15 owner rows. The strict crosswalk returned three descriptive matches and zero signal-eligible matches. Both proposed Atea sales remain linked to option-exercise costs/tax planning, not classified as discretionary bearish sales. Form 144 reconciled 91/91 new events to acceptance metadata; 676 structured detail rows were appended, with 338 bounded accessions remaining. Exact public availability and historical F80 membership remain uncertified.
- **CFTC TFF:** Phase 541 confirms the TFF Futures Only dataset remains weekly in observed prospective captures: report dates 2026-11-10 and 2026-11-17 only. The archive has 3,043 rows (853 each for ES, NQ and Dow from 2010-07-20; 484 Russell E-mini rows from 2017-08-15), but historical publication timestamps are insufficient for full-history PIT reconstruction, so backfill remains feature-ineligible. The CFTC's 2026-10-27 semiweekly announcement is not yet reflected in actual TFF report dates; existing weekday polling is adequate and no cron change is needed. Phase 387 remains weekly-only.
- **Phase 20C:** full-universe price history remains 328/335. AVB, EA, EQR, LPRO, ROKU, WBD and WBS still need terminal/successor total-return and corporate-action reconstruction. No ticker deletion or imputation.
- **FINRA ATS:** the historical archive endpoint returned HTTP 530; no retry/bypass. The Query API panel remains 259 weeks (2021-11-15–2026-10-26) with unresolved revision, identity and historical PIT controls. No stock-level ATS feature is admitted.
- **Options / Short Interest / SEC 13D-G:** options candidates remain conditional on licensing, lawful sample access, PIT/vintage and universe coverage; no vendor data purchased. FINRA Short Interest still needs authorized credentials and a complete asynchronous snapshot. SEC 13D/G retrieval still lacks the required authorized SEC contact configuration.
- **Other dispositions:** simple N-PORT aggregate share-growth ranking remains killed as standalone alpha (Phase 526); MOM120 standalone replacement remains rejected for promotion (Phase 499). SEC MIDAS catalog coverage is 59 quarters (2012 Q1–2026 Q3), but first-publication timestamps and historical universe identity remain unresolved; `HiddenVol` is on-exchange hidden-resting-order volume, not dark-pool volume.
- **Open research PRs:** Phase 537 [#196](https://github.com/jafelix81/NuevaEstrategia/pull/196) remains Draft and stale/non-mergeable against the current main snapshot; it contains historical documentation only. Older options feasibility PRs remain conditional. Phase 539 PR #197 is merged.
- **Frozen controls:** `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen. Signals admitted: **0**. No new backtest, OOS, bootstrap, LOO, exposure, cost, holdout, universe or production change.

Latest reports: [Phase 538 operational reconciliation](research/SMART_MONEY_RESEARCH_STATE_ADDENDUM_2026-11-21_PHASE538.md) · [Phase 539 FINRA duplicate diagnostics](research/PHASE539_FINRA_DUPLICATE_SYMBOL_METADATA_DIAGNOSTIC_2026-11-21.md) · [Phase 540 CFTC normalized net/OI audit](research/PHASE540_CFTC_TFF_NET_OI_FEATURE_AUDIT_2026-11-21.md) · [Phase 541 CFTC cadence/PIT recheck](research/PHASE541_CFTC_TFF_SEMIWEEKLY_CADENCE_AND_PIT_RECHECK_2026-11-21.md).

---

# Current Smart Money Research Snapshot — 2026-11-20 (Phase 535 final)

- **FINRA ATS archive:** official guide documents weekly security-by-ATS reports, historical downloads by year, and a machine-download table. First reports covered 2014-05-12 to 2014-05-16; FINRA began publishing on 2014-06-02. Current archive coverage remains unverified.
- **Live access result:** Phase 535 GET-only GitHub Actions audit returned HTTP 530 (text/html, 8,177 bytes) from ats.finra.org. No tblTrading table or report links were exposed. No challenge bypass, login, form submission, certification or terms acceptance was attempted. Corrected workflow passed 5/5 offline tests; run [44824072120](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44824072120), artifact [14672703365](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44824072120/artifacts/14672703365).
- **Licensing correction:** the old ATS professional/vendor fee schedule was removed; FINRA made ATS data publicly available at no charge effective 2015-07-13. Certification and use terms still apply.
- **PIT:** archive download columns include Shares_Last_Updated / Trades_Last_Updated but not initialPublishedDate. Do not backdate final revised values to report week. The separate Query API is a validated recent alternative, not a 2014+ substitute: weeklySummary (12 months) plus weeklySummaryHistoric (4 years) yielded 259 consecutive weeks (2021-11-15–2026-10-26) in Phase 518. Phase 521/522 proved no targeted symbol filter (HTTP 400); no full re-extraction until PIT identity, historical active universe and survivorship-aware returns pass.
- **API terms:** FINRA Equity Specific Terms permit individual Public credentials for non-commercial personal/professional use and derivative/Resultant Data subject to attribution/redistribution conditions; general API terms require API-only access and prohibit scraping/non-API bulk copying or bypass. No new credential or terms acceptance occurred in Phase 535; keep raw data out of the public repo.
- **Weekly API:** Phase 100 sampled 10 partitions / 968,139 rows; all API Record-Total counts reconciled, 100% initialPublishedDate on symbol aggregates, observed 21/35-day T1/T2 publication lags, 1,882 later updates, two missing-symbol rows and two LND duplicate-key groups. Strict data/integrity and PIT-vintage gates remain open.
- **blocksSummary:** market-wide ATS/MPID/month aggregate, no security identifier; stock-selection hypothesis killed, market-regime-only use parked.
- **SEC MIDAS:** Phase 534 merged; 59 quarterly per-security ZIPs (2012 Q1–2026 Q3), but HiddenVol is on-exchange hidden-resting-order volume, not dark-pool volume. Publication timestamps and historical coverage remain unverified.
- **SEC live capture:** latest post-Phase-525 runs remain Form 4 [44794670480](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44794670480) and Form 144 [44796839433](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44796839433). Atea owner-backfill queue awaits its next natural Form 4 run; no manual dispatch.
- **FINRA Reg SHO:** latest live capture [44669121290](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44669121290) returned 8 HTTP-200 files, 8 invalid and 0 valid; post-Phase-515 live validation remains pending.
- F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen. No new signal, OOS result, backtest, bootstrap/LOO, exposure, cost, holdout or production change.

Phase 535 report: [archive/PIT reconciliation](research/PHASE535_FINRA_ATS_ARCHIVE_ACCESS_AND_PIT_RECONCILIATION_2026-11-20.md) · [summary](research/PHASE535_FINRA_ATS_ARCHIVE_SUMMARY_2026-11-20.json) · [addendum](research/SMART_MONEY_RESEARCH_STATE_ADDENDUM_2026-11-20_PHASE535.md).

---

# Phase 535 preflight (superseded by final disposition above)

- The initial archive feasibility hypothesis and GET-only method are retained for audit history. The completed live result is HTTP 530; see the Phase 535 final snapshot and report above.
- **Licensing correction:** the 2014 ATS fee schedule was removed by SR-FINRA-2015-023; FINRA made ATS data publicly available at no charge effective 2015-07-13. Do not repeat the old $12k/$18k fees as current. The current site's certification/terms still apply.
- **PIT:** archive files do not document an explicit `initialPublishedDate` field. The nominal two-/four-week delay is not an exact timestamp. Reconcile per-row update dates against API `initialPublishedDate` / `lastUpdateDate` and first-seen capture before any signal use.
- **FINRA `blocksSummary`:** Phase 36's live schema has 123 monthly partitions (2016-06 through 2026-08) but no security identifier. Stock-level block hypotheses are killed; market-regime-only use is parked.
- **FINRA weekly API Phase 100:** 10 sample partitions / 968,139 rows; Record-Total reconciled; 100% `initialPublishedDate` coverage on symbol aggregates; observed publication lags 21 days T1 / 35 days T2; 1,882 later updates; two missing-symbol rows and two LND duplicate-key groups. Strict integrity and PIT-vintage gates remain open. No alpha test.
- **SEC MIDAS:** Phase 534 merged. 59 quarterly per-security ZIPs (2012 Q1–2026 Q3); `HiddenVol` is on-exchange hidden-resting-order volume, not dark-pool volume. Publication timestamps and historical F80 coverage remain unverified.
- **SEC live capture:** latest post-Phase-525 runs remain Form 4 [44794670480](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44794670480) and Form 144 [44796839433](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44796839433). The Atea owner-backfill queue remains pending its next natural Form 4 run; do not dispatch manually.
- **FINRA Reg SHO:** latest live capture [44669121290](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44669121290) returned 8 HTTP-200 files, 8 invalid and 0 valid. The post-Phase-515 live validation remains pending.
- `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen. No new signal, OOS result, backtest, bootstrap/LOO, exposure, cost, holdout or production change.

Phase 535 report: [archive/PIT reconciliation](research/PHASE535_FINRA_ATS_ARCHIVE_ACCESS_AND_PIT_RECONCILIATION_2026-11-20.md) · [summary](research/PHASE535_FINRA_ATS_ARCHIVE_SUMMARY_2026-11-20.json) · [addendum](research/SMART_MONEY_RESEARCH_STATE_ADDENDUM_2026-11-20_PHASE535.md).

---

# Current Smart Money Research Snapshot — 2026-11-20 (Phase 534)

- `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen. No new signal, alpha/forward-return test, OOS, bootstrap, LOO, holdout or production change has been admitted.
- **SEC MIDAS:** Phase 534 confirms the official *Metrics by Individual Security* catalog lists 59 quarterly ZIPs (2012 Q1–2026 Q3), >4,800 securities, and 19 daily per-security fields. The public `HiddenVol` field measures on-exchange executions against hidden resting orders; it is not dark-pool/off-exchange volume. The dataset is retained only as a conditional liquidity / market-structure risk hypothesis.
- **MIDAS gates:** quarterly first-publication timestamps, historical F80-335 coverage, permanent/effective-dated security identity, and sample schema/units remain unverified. Daily row dates are not daily availability timestamps. No sample ZIP was parsed; no backtest or signal is authorized. Preserve breaks at 2014-01, 2017-05-01 and 2025-11-03.
- **SEC live capture:** latest natural Form 4 [44794670480](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44794670480) and Form 144 [44796839433](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44796839433) succeeded after Phase 525. `reporting_owners.csv` now exists. The bounded owner queue places Atea Form 4 accessions `0001193125-26-469038` and `0001193125-26-469037` at positions 2 and 3 in the next ten-accession batch. The previous zero-row crosswalk is not a failed match test; allow the next natural Form 4 schedule to run without manual dispatch.
- **Actions snapshot:** 7,984 total runs; no queued/in-progress runs in the latest 100-run response. The next Form 4 cron slot at 20:17 UTC was not yet visible at the 20:26 UTC snapshot. Main HEAD at preflight: `8c1eb319efd31f355f8a07738410f0dbd0e67983`.
- **FINRA Reg SHO:** latest live run [44669121290](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44669121290) predates Phase 515 and returned 8 HTTP-200 files, 8 invalid, 0 valid. Post-fix live validation remains pending.
- Options feasibility drafts #186 (ThetaData), #188 (Massive) and #171 (OCC) remain conditional; no vendor data acquired.
- Phase 534 report: [report](research/PHASE534_SEC_MIDAS_SECURITY_METRICS_SEMANTICS_AND_PIT_AUDIT_2026-11-20.md) · [summary](research/PHASE534_SEC_MIDAS_SECURITY_METRICS_SUMMARY_2026-11-20.json).

---

# Current Smart Money Research Snapshot — 2026-11-20 (Phase 533)

- `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen. No new signal, alpha/forward-return test, OOS, bootstrap, LOO, holdout or production change has been admitted.
- **SEC scheduled-capture delivery blocker resolved operationally:** Form 4 [44794670480](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44794670480) and Form 144 [44796839433](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44796839433) ran naturally on `main` after Phase 525; both offline-regression and live-capture jobs passed. Issue [#185](https://github.com/jafelix81/NuevaEstrategia/issues/185) is closed as completed.
- **Form 4:** 91 new accessions; 10 structured accessions appended 27 detail rows (1,294 remain). Owner enrichment parsed 10 accessions and appended 14 owner rows (9 single-owner, 1 multi-owner); 20 owner accessions remain. `reporting_owners.csv` now exists. The first strict crosswalk returned 0 matches, but this is a bounded-queue result: Atea accessions `0001193125-26-469038` and `0001193125-26-469037` are ranked 2 and 3 in the exact next 10-accession owner-backfill batch. See [Phase 533 queue diagnostic](research/PHASE533_OWNER_BACKFILL_QUEUE_DIAGNOSTIC_2026-11-20.md). Allow the next natural scheduled Form 4 run to process them; do not dispatch manually or relax matching rules.
- **Form 144:** 21 new event rows and 53 feed observations; 21 acceptance reconciliations added with none unresolved; both 144/144A feeds succeeded with no possible feed gap. Ten structured accessions appended 110 detail rows; ledger total 121 accessions / 906 rows, 348 remain.
- SEC data remain descriptive-only and signal-ineligible. First-seen receipts are interval upper bounds, not exact public availability; Form 144 acceptance reconciliation is not first-public-receipt certification. Same-day intraday use remains unauthorized.
- SEC 13D/G parent retrieval [PR #37](https://github.com/jafelix81/NuevaEstrategia/pull/37) remains blocked by the monitored-contact `SEC_USER_AGENT` Actions secret. FINRA Reg SHO post-Phase-515 live validation remains pending; FINRA Consolidated Short Interest [PR #159](https://github.com/jafelix81/NuevaEstrategia/pull/159) still needs authorized credentials and terms.
- FINRA T1 aggregate weekly HHI remains killed for insufficient chronological sample; the symbol-week panel remains deferred pending PIT identity and survivorship-aware returns. CFTC TFF remains prospective only. N-PORT share-growth signal remains killed.
- Options research remains conditional on licensing, historical-vintage/PIT, coverage and bulk-cost gates. No vendor data were acquired.
- Latest operational record: [Phase 533](research/PHASE533_SEC_POST_PHASE525_LIVE_CAPTURE_VALIDATION_2026-11-20.md). No universe, parameters, exposure, costs, capital, holdout or production changes.

---

## Historical research log

# Current Smart Money Research State — 2026-11-20 (Phases 518, 521 and 522)

## Current disposition

- **F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.** No new signal, return/alpha test, OOS, bootstrap, LOO, holdout or production change has been admitted in Phases 518–522.
- **FINRA T1 aggregate weekly HHI path: killed for insufficient chronological sample.** Phase 518 validated 259 consecutive weekly observations (2021-11-15 to 2026-10-26), 50 new production weeks and both overlap clocks, but evaluation samples for the 5/10/20-session maturity diagnostics were only 137/136/132 versus the predeclared minimum of 150; high counts were 26/26/24 versus 30. No thresholds were relaxed.
- **FINRA T1 symbol-week panel: deferred, not yet killed.** Phase 375 counted 432,804 revision-stable symbol-week groups, but its artifact retained only weekly aggregates. Phase 521 showed that `weeklySummaryHistoric` rejects `domainFilters`. A follow-on one-request `issueSymbolIdentifier = EQUAL` probe in PR #177 also returned HTTP 400; FINRA's official docs state that the historic dataset permits only one time partition filter plus optional `tierIdentifier`, with no other filterable fields. A symbol panel would require a one-time full-partition extraction and in-memory filtering. Defer that work until PIT identity, historical active-universe and survivorship-aware return sources are resolved.
- **FINRA Reg SHO:** Phase 515 parser fix passed 59/59 offline tests, but the latest live run [44669121290](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44669121290) predates the merge and still had 8/8 invalid files. Post-merge live validation remains pending.
- **SEC Form 4:** latest scheduled run [44656159115](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44656159115) captured 457 new accessions; ten-document structured backfill appended 22 detail rows, 1,190 remain. Public-availability/identity/owner-attribution gates keep signal eligibility at zero.
- **SEC Form 144:** latest scheduled run [44662324343](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44662324343) captured 70 events and appended 542 structured detail rows; ledger total 80 accessions / 596 rows, 368 remain. Proposed sales, prior sales, 10b5-1 adoption and termination semantics are not execution evidence; signal eligibility remains zero.
- **CFTC TFF:** latest prospective capture [44668300202](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44668300202) contains 3,039 rows (852 each for Dow, E-mini S&P and Nasdaq Mini; 483 Russell) and no new report/revision. Historical `Updated` is not a defensible PIT availability clock.
- **Options research remains the higher-priority conditional Smart Money line:** Phase 373 ranks OptionMetrics IvyDB TradeFlow as the primary all-U.S.-options signed-flow candidate, Cboe Option Trades as independent OPRA trade/NBBO validation, and Cboe Open-Close EOD as complementary capacity × side × open/close data. All remain blocked by licensing, historical-vintage/first-receipt PIT and coverage gates. No vendor purchase, trial or contact was made.
- **Databento Security Master** is the strongest documented historical identity candidate, but no subscription/API key/sample was acquired. Pre-2026-12-10 production `listing_status` is not historical PIT; use the preview gateway for any authorized pre-cutover pilot and preserve both `ts_effective` and `ts_record`.

## Latest phase records

- Phase 518: [final disposition](research/PHASE518_FINRA_T1_PRODUCTION_WINDOW_EXTENSION_FINAL_DISPOSITION_2026-11-20.md) · [summary](research/PHASE518_FINRA_T1_PRODUCTION_WINDOW_EXTENSION_SUMMARY_2026-11-20.json) · [PR #175](https://github.com/jafelix81/NuevaEstrategia/pull/175).
- Phase 521: [domain-filter probe](research/PHASE521_FINRA_HISTORICAL_SYMBOL_DOMAIN_FILTER_PROBE_2026-11-20.md) · [summary](research/PHASE521_FINRA_HISTORICAL_SYMBOL_DOMAIN_FILTER_PROBE_SUMMARY_2026-11-20.json) · [PR #176](https://github.com/jafelix81/NuevaEstrategia/pull/176).
- Phase 522: [symbol-equality filter probe](research/PHASE522_FINRA_HISTORICAL_SYMBOL_EQUALITY_FILTER_PROBE_2026-11-20.md) · [summary](research/PHASE522_FINRA_HISTORICAL_SYMBOL_EQUALITY_FILTER_PROBE_SUMMARY_2026-11-20.json) · [PR #177](https://github.com/jafelix81/NuevaEstrategia/pull/177).

---

## Phase 461 — SEC Ownership v5.5 schema owner-link audit (2026-11-17)

- Main HEAD at preflight: `f7c24f7203fd4fe07be93fe106fa62261d091b31` (Phase 460 merged as PR #121). Actions total 7,703; explicit in-progress and queued queries both returned 0; branches 293; open PRs 56; workflow files 74.
- Latest Phase 460 PR/companion runs [44133573427](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44133573427) and [44133573367](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44133573367) passed 16/16; push run [44133517450](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44133517450) also passed 16/16. No artifacts. Earlier [44133170761](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44133170761) failed one split-remarks fixture; later corrected runs passed.
- Inspected pinned reduced-content XSD mirror `alexkouzel/sec-api` commit `50ac70b32e987c1dae2b747d499d86e964c1428e`; blobs: Form 4 `715807c0260af7b321afdc10933e718d68903a8a`, Form 4/A `c0b1617bbe11b1b759a51cd2b1a332bf3d809912`, common `c9f9da0b9cb4799894da50103ef7fb2290e76b7c`. Mirror README states these are reduced-content XSDs from SEC Ownership v5.5; official SEC v5.5 ZIP could not be byte-hash verified in this runtime.
- Both transaction types (derivative and non-derivative) have no transaction-owner CIK/reference element, no nested owner-reference field, no wildcard and no XSD key/keyref/unique. Form 4/A transaction structure matches Form 4. Root separates up to 10 reportingOwner blocks from transaction tables; each table independently allows up to 30 rows.
- Disposition: no schema-defined transaction-to-owner link in the pinned v5.5 mirror. Keep the Phase 459 line-owner allowlist empty; quarantine all multi-owner lines. Single-owner forms remain filing-grain only. Bulk-only owner-count clustering remains killed. Do not infer total >30 rows across both tables as a universal split; the XSD cap is 30 per table.
- SEC draft Ownership v5.6 dated 2026-11-06 is planned for 2026-12-07; re-audit after effective release. SEC Form 144 last scheduled run remains [44083941814](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44083941814), with no post-Phase-454 live capture observed. FINRA preflight [44007662531](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44007662531) stopped before API request due missing OAuth credentials.
- No raw SEC data, schema ZIP or vendor data committed. No forward-return, alpha, OOS, bootstrap, LOO or holdout test. `F80_TOP20_PARTIAL50_BASELINE_C20` and production remain frozen.
- Report: [Phase 461](research/PHASE461_FORM4_V55_SCHEMA_OWNER_LINK_AUDIT_2026-11-17.md) · [summary](research/PHASE461_FORM4_V55_SCHEMA_OWNER_LINK_SUMMARY_2026-11-17.json).

- **Post-merge completion:** PR [#122](https://github.com/jafelix81/NuevaEstrategia/pull/122) merged at 2026-11-17 17:34 UTC as `215b019cba6c96f4bded0dbe3f9f0a1e5cadc83f`. Phase 461 push run [44138177779](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44138177779) passed 21/21; PR run [44138210614](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44138210614) passed 21/21; the Phase 460 compatibility run [44138210184](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44138210184) passed 16/16. All three produced no artifacts.
- Post-merge snapshot: Actions total 7706; active 0; queued 0; branches 294; open PRs 56; workflow files 75. Main HEAD is `215b019cba6c96f4bded0dbe3f9f0a1e5cadc83f`.

---

## Phase 460 — Form 4 schema-gated attribution and explicit split-event guard (2026-11-17)

- Re-audited latest GitHub state before edits: main HEAD `a2d7e7f9c32c1d5e30b479173ba5e71e765f9cd6`; latest Phase 459 PR CI [44128628627](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44128628627) passed 9/9 offline tests and produced no artifact; 7,699 total Actions runs; no active/queued among latest 50; 292 branches; 56 open PRs; 73 workflow files.
- Code review found Phase 459's generic transaction tags (`reportingOwnerCik`, `ownerCik`, etc.) were synthetic and not validated against the applicable XSD. Removed that attribution path. The exact Ownership v5.5 ZIP could not be unpacked in this run, so the schema-approved owner-reference allowlist remains empty and the gate is `NOT_VERIFIED_FAIL_CLOSED`.
- Current 2026 XML sample with schemaVersion X0609 shows multiple reportingOwner blocks and a separate transaction table; no line-owner key was observed in the retrieved sample. This is sample evidence only, not exhaustive schema proof.
- New same-owner split example: Circle issuer CIK 0001876042 / owner CIK 0001539940 / 2026-07-06, accessions 0001876042-26-000217 and -000218. Both explicitly say first/second of two Forms 4 and that >30 rows require reading them together as one consolidated filing. Count as one disclosure event for owner breadth; preserve transaction lines and provenance, and do not deduplicate rows without line-level evidence.
- Added explicit split-remarks classifier for >10 reporting-person and >30 transaction-row limits. It flags candidates only; it does not automatically join accessions or deduplicate lines. All multi-owner transaction lines remain quarantined.
- SEC Form 144 scheduled run [44083941814](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44083941814) is still the last scheduled run and failed before Phase 454 merge. Phase 454 offline CI [44086525354](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44086525354) passed 24/24, but no post-migration live capture is visible in the latest run list. The workflow file contains the :47 hourly cron; enabled state is not exposed by the available read interface.
- FINRA live preflight [44007662531](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44007662531) stopped before any API request because OAuth credentials were absent.
- No SEC raw data, schema ZIP or vendor data committed. No forward-return, alpha, OOS, bootstrap, LOO or holdout test. `F80_TOP20_PARTIAL50_BASELINE_C20` and production remain frozen.
- Report: [Phase 460](research/PHASE460_FORM4_SCHEMA_AND_SPLIT_EVENT_GUARD_2026-11-17.md) · [summary](research/PHASE460_FORM4_SCHEMA_AND_SPLIT_EVENT_SUMMARY_2026-11-17.json).

---

## Phase 459 — Form 4 joint-owner attribution and duplicate-event gate (2026-11-17)

- Current SEC Form 4 instructions (SEC 1474, 03-26, Instruction 4(b)(v)) permit joint/group filings to include both the same transaction reportable by multiple beneficial owners and securities owned separately by any joint/group filer. Therefore, reporting-owner count is not trade count or independent-buyer count.
- SEC Ownership XML spec v3 (2010) models repeated reportingOwner blocks separately from nonDerivativeTable/derivativeTable; it says there is no primary owner and signatures are not tied to reporting owners. The current Form 4 instructions remain consistent with joint/group filing. Current XML v5.5 (2026-03-18) is listed by SEC; its ZIP was not unpacked in this phase, so a v5.5 schema-level recheck remains required.
- Real SEC example: CIK 0001612720, 2018-06-11, accessions 0001140361-18-028469 and 0001140361-18-028465 explicitly identify two Forms 4 split for the same event because of the >10 reporting-person limit. Do not count accession count as independent trade count.
- Inherited Phase 458 endpoint cohorts: P-coded rows inside multi-owner accessions = 1,134/7,180 (15.794%) in 2012Q1 and 694/5,183 (13.390%) in 2026Q3. These two endpoints are not a full-history prevalence estimate.
- Killed bulk-only proxy FORM4_MULTI_OWNER_OWNER_COUNT_CLUSTER. Quarantine multi-owner lines unless explicit unique line-to-owner evidence exists; do not use owner order, signature order/count, roles or proximity. Candidate split filings require explicit same-event evidence before deduplication.
- Added fail-closed XML attribution helper, nine synthetic regressions, machine-readable summary and offline CI. No raw SEC data, vendor data or live SEC request. No forward-return, alpha, OOS, bootstrap, LOO or holdout test. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.
- Report: [Phase 459](research/PHASE459_FORM4_JOINT_OWNER_ATTRIBUTION_FEASIBILITY_AUDIT_2026-11-17.md) · [summary](research/PHASE459_FORM4_JOINT_OWNER_ATTRIBUTION_SUMMARY_2026-11-17.json).

---

## Phase 458 — Form 4 amendment-state, reporting-owner grain and 10b5-1 audit (2026-11-17)

- Replayed immutable Phase 39 artifact [12781850078](https://github.com/jafelix81/NuevaEstrategia/actions/runs/40606706518/artifacts/12781850078), outer SHA-256 203d7b1d2e29c999da318456af72e621cb30ef9a470d8f1610d088f9bebecb66; nested 2012Q1 and 2026Q3 hashes verified.
- Bulk transaction rows have no reporting-owner CIK. Multi-owner filings contain 9.188%/7.412% of P-coded accessions and 15.794%/13.390% of P-coded rows in 2012Q1/2026Q3 respectively. Bulk-only insider breadth/cluster attribution is therefore not admitted; multi-owner filings require deterministic XML owner-to-line attribution or quarantine.
- Verified GDTC Form 4 / 4-A pair: original 0001493152-26-034516 reported two P/D rows; amendment 0001493152-26-034654 corrected both to P/A, explicitly “no other changes”. EDGAR acceptance: original 2026-07-24 12:33:42 ET; amendment 2026-07-24 21:01:08 ET. The correction is an amendment-time information update, not a new trade or a backdated purchase.
- Across the two endpoint archives, P-coded rows with A/D=D: 57 (2012Q1), 6 (2026Q3); same-quarter heuristic amendment matching found 1,046/291 unique pairs, 26/3 ambiguous, 790/333 with no in-quarter candidate. Only two P/D→P/A corrections were found in the 2026Q3 linked sample; the heuristic is not authoritative accession lineage.
- AFF10B5ONE is submission-level and absent from 2012Q1 (4,136 P accessions unknown, not false). In 2026Q3, 82/3,211 P accessions were flagged yes and 3,129 no. Preserve historical schema absence as unknown.
- TRANS_FORM_TYPE is transaction-line grain and differs from SUBMISSION.DOCUMENT_TYPE; 205/25 P rows have value 5 in 2012Q1/2026Q3. Do not collapse or drop without separate semantics.
- Added reproducible auditor, seven offline tests, aggregate JSON and artifact-backed PR workflow. No raw SEC rows committed. No forward-return, alpha, OOS, bootstrap, LOO or holdout test. Form 4 remains conditional; F80_TOP20_PARTIAL50_BASELINE_C20 and all production controls remain frozen.
- Report: [Phase 458](research/PHASE458_FORM4_AMENDMENT_OWNER_AND_10B5_AUDIT_2026-11-17.md) · [summary](research/PHASE458_FORM4_AMENDMENT_OWNER_AND_10B5_SUMMARY_2026-11-17.json).

---

## Phase 457 — SEC Form 3/4/5 full-history coverage and PIT-clock audit (2026-11-17)

- SEC's official Insider Transactions Data Sets page currently covers Jan 2006–Sep 2026 and lists 83 quarterly ZIPs (2006Q1–2026Q3); sum of displayed archive sizes is approximately 887.43 MB compressed. Dataset is quarterly/as-filed and includes Forms 3/4/5 plus amendments; bulk archive posting is not the filing's first-public-receipt time.
- SEC data dictionary: up to eight UTF-8 TSV tables; SUBMISSION includes ACCESSION_NUMBER, date-only FILING_DATE, PERIOD_OF_REPORT, DATE_OF_ORIG_SUB, document type, issuer CIK/name/symbol; REPORTINGOWNER includes owner CIK/role; transaction tables include TRANS_DATE, TRANS_CODE, shares/price, acquired/disposed and direct/indirect ownership; FOOTNOTES and OWNER_SIGNATURE are required context.
- Critical semantics: transaction code P is “open market or private purchase,” not confirmed exchange execution. Forms 4/A are amendments, not automatically new trades. SEC added AFF10B5ONE to 2023–2025 datasets in July 2025 and says future sets will include it; absent historical flags are unknown, not false.
- EDGAR ACCEPTANCE-DATETIME is in the complete submission header; SEC says sec.gov availability is often 1–3 minutes later but is not guaranteed and no exact public-availability timestamp is provided. Use accession acceptance plus prospective first-seen poll receipt; never use transaction date, filing date or quarterly archive date as a tradable event timestamp. Forms 3/4/5 submitted after 17:30 and before 22:00 ET can still receive same-day filing date/dissemination.
- Phase 455's six-quarter sample remains descriptive only (413 candidate rows, 262 accessions, 109 issuer CIKs, 224 issuer-filing events; five exact current-335 symbol overlaps across VRTX/CRSP/NTLA/OPEN). No representative full-history or point-in-time universe coverage established.
- Operational preflight at 2026-11-17 14:28 UTC: latest overall run [44087732566](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44087732566) passed 6 tests and uploaded aggregate artifact 14329718579; Phase 454 PR CI [44086525354](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44086525354) passed offline tests with live capture skipped; latest main scheduled SEC run [44083941814](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44083941814) failed before Phase 454 merge. The 13:47 UTC post-migration schedule slot was not observed by 14:28 UTC; workflow enabled state cannot be inspected through the current read interface. CFTC 22:25 UTC slot remains ahead. Actions total 7,696; zero active/queued; 289 branches; 56 open PRs; 71 workflow files.
- Next gates: confirm monitored-contact SEC_USER_AGENT; pilot official 2026Q3 archive; if valid, process all 83 archives sequentially with hashes and aggregate-only artifacts; join accession acceptance and prospective first-seen; finish effective-dated security-class/listing and historical F80 membership crosswalk. No full archive downloaded, no return/OOS/alpha test, no signal or production change. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.
- Report: [Phase 457](research/PHASE457_SEC_FORM345_FULL_HISTORY_PIT_AUDIT_2026-11-17.md) · [summary](research/PHASE457_SEC_FORM345_FULL_HISTORY_PIT_SUMMARY_2026-11-17.json).

---

## Phase 456 — Nasdaq investor activity and Options Pulse source-feasibility audit (2026-11-17)

- Main HEAD at preflight: `20544866495c1f9c5d36cd117c1498637489d2e8`. Latest overall run [44087732566](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44087732566) passed; audit job uploaded aggregate-only artifact 14329718579. Phase 454 CI [44086525354](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44086525354) passed offline regression; live capture was skipped on PR. Latest main scheduled SEC run [44083941814](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44083941814) passed offline tests but failed live capture on the pre-migration ledger schema. Phase 454 is now merged; next configured SEC slot is 2026-11-17 13:47 UTC. CFTC next configured slot is 22:25 UTC. Explicit in-progress/queued queries returned zero. Branches 288 (100+100+88 unique), open PRs 56, workflow files 71. No workflow was dispatched, rerun or duplicated.
- New source family audited from official Nasdaq documentation: UREF/DF daily retail flow (2016-01, 10,000+ tickers, buy/sell volume and VWAP, previous-day delivery by 10:00 UTC, PIT tickers, incomplete pre-2021 dates, <$1 exclusion); UREFINT 15-minute retail flow (2016-01, <30-minute stated lag, but dedicated and combined documentation expose inconsistent schemas); NOSI/Options Pulse (2019-01, 10-minute market/sector/symbol sentiment derived from customer and professional-customer opening buys, proprietary score and FIGI mapping); USRFH (2021-01, user-level retail trades/holdings with deliberately scaled/noisy volume and price, holdings monthly before 2024-10-29); and Nasdaq Trade Outline NOTO/PHOTO (venue-specific electronic option trades with participant-origin and opening/closing buy/sell fields, NOTO history 2011-11, PHOTO 2009-01).
- Disposition: NOTO/PHOTO is the highest-priority conditional Nasdaq options candidate because its open/close and participant-origin fields are more transparent than NOSI, but licensing, venue coverage, sample bytes and first-receipt timestamps remain gates. UREF/DF is a medium-priority retail crowding/contrarian control, not smart money; 335-name coverage and historical first receipt are unverified. UREFINT is conditional and lower priority until its schema conflict is resolved. NOSI is a low-priority comparator only. USRFH is low-priority retail breadth/crowding research; noisy absolute volume/price and monthly pre-2024-10-29 holdings limit its use. Free RTAT10 is top-ten activity-selected only, not a 335-name cross-sectional source.
- Nasdaq's Options Pulse whitepaper reports 1,548 observations from 2019-01 to 2025-02; Granger p-values are 0.7299 (1-day), 0.0001 (2-day), 0.0003 (3-day). The vendor's moving-average/next-day-entry/holding-x+1 portfolio description omits sufficient details for independent replication of thresholds, trade count, turnover, costs, risk, multiple testing and untouched OOS. Treat as a hypothesis, not alpha evidence.
- All candidate data remain premium/proprietary or otherwise gated. No vendor account, trial, purchase, API key, API request, raw data download or vendor contact was made. No signal, alpha, forward-return/OOS, bootstrap, LOO or holdout test ran. No production changes. `F80_TOP20_PARTIAL50_BASELINE_C20`, universe, parameters, capital, exposure, holding rules and holdout remain frozen.
- Report: [Phase 456](research/PHASE456_NASDAQ_INVESTOR_ACTIVITY_AND_OPTIONS_PULSE_FEASIBILITY_AUDIT_2026-11-17.md) · [summary](research/PHASE456_NASDAQ_INVESTOR_ACTIVITY_FEASIBILITY_SUMMARY_2026-11-17.json).

---

## Phase 455 — SEC Form 4 candidate overlap with frozen 335-symbol snapshot (2026-11-17)

- Replayed immutable Phase 342 six-archive artifact [13965917386](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43265704634/artifacts/13965917386), ZIP SHA-256 `16614b404f007b78f47951ef84604660ea6612f0c86f1b2ba5a6fa7b7d52d80c`; all six nested SEC ZIP hashes reconciled.
- Recovered the exact 335-symbol snapshot from Phase 44 commit `1aa1b91f383ce9cef375a43e775c736a27356a5f`, blob SHA-1 `7edbd62b4fb34a6123276e4ce45cb3c1c62479c7`, SHA-256 `f850655a22a8843dad90e9562b3152b9ca064560586109022b5bfd205a003dda`.
- Across six sampled quarters: 413 high-precision candidate transaction rows, 262 accessions, 109 issuer CIKs and 224 issuer×filing-date events. Strict exact as-filed ticker matching found 9 rows / 6 accessions / 4 issuer CIKs / 5 issuer-filing events across four snapshot symbols (VRTX, CRSP, NTLA, OPEN); all exact matches were in 2025Q3/2026Q3. No historical membership or security-class identity is established by this static ticker overlap.
- Two issuer CIKs had multiple as-filed symbols across the sampled periods (TKOI.OB→TKOI; AULT→GPUS), so effective dating remains mandatory. No symbol-to-multiple-CIK collision appeared in this candidate sample.
- Disposition: descriptive overlap only; continue candidate-specific identity and full quarterly census, but no event study or alpha until historical active-universe and security/class/listing crosswalks pass. Bulk filing date remains date-only, not exact first public receipt; Phase 342 candidate rows are not proof of discretionary exchange execution.
- Report: [Phase 455](research/PHASE455_FORM4_FROZEN_UNIVERSE_OVERLAP_AUDIT_2026-11-17.md) · [summary](research/PHASE455_FORM4_FROZEN_UNIVERSE_OVERLAP_SUMMARY_2026-11-17.json).
- PR [#116](https://github.com/jafelix81/NuevaEstrategia/pull/116) merged as `aff4a7d02efed0aa993d30af5bd2dc7cd652a90b`; CI [run 44087732566](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44087732566) passed 6/6 tests, reconciled the artifact-backed audit and uploaded aggregate-only artifact `14329718579`.
- No raw SEC rows or archives committed. No forward returns, alpha, OOS, bootstrap, LOO or holdout use. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.

---

## Phase 454 — SEC Form 144 event-ledger schema migration (2026-11-17)

- Real scheduled run [44083941814](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44083941814) reached live capture after the :47 re-arm. Offline tests passed; live capture failed in acceptance reconciliation with `ValueError: invalid literal for int() with base 10: '2026-11-16T16:55:39-05:00'`. No artifact or append commit; runner-workspace changes did not persist.
- Root cause: Phase 444 added `cross_feed_provenance_complete` and `capture_poll_status` to current `EVENT_FIELDS`, but committed `events.csv` retained the old header. The append routine wrote new-order rows without migrating the header, shifting subsequent values two columns; `feed_path_cik` then contained the raw feed-updated timestamp.
- Phase 454 adds an idempotent, atomic, fail-closed schema migration before the Phase 403 live capture. Existing values are preserved by column name; new fields remain blank for historical rows. Unknown/duplicate headers and extra row columns stop the migration rather than dropping data. The existing Phase 403 workflow runs the migration tests and includes a migration summary in its artifact.
- Report: [Phase 454 audit](research/PHASE454_FORM144_EVENT_LEDGER_SCHEMA_MIGRATION_2026-11-17.md) · [summary](research/PHASE454_FORM144_EVENT_LEDGER_SCHEMA_MIGRATION_SUMMARY_2026-11-17.json).
- PR [#115](https://github.com/jafelix81/NuevaEstrategia/pull/115) merged as `491d79f4f8d11d8cc76f7e53c9961d6e5040380c`; corrected idempotence fixture and post-fix CI [run 44086525354](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44086525354) passed 24/24 tests. Live capture was correctly skipped on PR CI; next scheduled main capture is the production validation gate.
- No manual replay, no fabricated first-seen time, no signal admission, no forward-return test. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.

---

## Phase 453 — SEC Form 345 as-filed issuer-symbol and security-class crosswalk audit (2026-11-17)

- Main HEAD at preflight: `cfe97c971cceb027a50f924ce9984ba6489492d5` (Phase 452 state update). Re-audited immutable SEC Form 345 artifact [12781850078](https://github.com/jafelix81/NuevaEstrategia/actions/runs/40606706518/artifacts/12781850078), outer SHA-256 `203d7b1d2e29c999da318456af72e621cb30ef9a470d8f1610d088f9bebecb66`; 2012Q1 and 2026Q3 nested ZIP hashes verified.
- Both actual quarterly SUBMISSION.tsv archives contain as-filed `ISSUERTRADINGSYMBOL`; the field is issuer/accession-level, not transaction-row/security-level. Form 4/4-A symbol field was nonblank in 63,678/63,678 2012Q1 submissions and 34,148/34,148 2026Q3 submissions, but sentinel values were 492 (0.773%) and 429 (1.256%). Transaction-level SECURITY_TITLE is available separately.
- Class ambiguity is real: 51 (2012Q1) and 85 (2026Q3) accessions contain multiple common class/series tokens; 48 and 84 respectively have only one issuer-symbol string. The symbol field alone therefore cannot identify every class-specific transaction. Raw collisions, comma lists, exchange prefixes, numeric values and multiple symbols per issuer-quarter are preserved as diagnostics, not silently normalized.
- Decision: use the bulk dataset's as-filed issuer symbol as the primary issuer-level anchor; retain effective-dated class/listing crosswalk and unresolved-state gates. Phase 439's 53/96 legacy-HTML figure is not a ceiling on bulk-field availability, but neither archive endpoint proves full F80 identity coverage. No return/alpha/OOS test or signal admission.
- Phase 453 report: [audit](research/PHASE453_FORM4_BULK_ISSUER_SYMBOL_CROSSWALK_AUDIT_2026-11-17.md) · [summary](research/PHASE453_FORM4_BULK_ISSUER_SYMBOL_CROSSWALK_SUMMARY_2026-11-17.json).
- Operational correction: Actions API branch pagination returned 185 branches (100 + 85; page 3 empty), not 285 in Phase 452. Open PRs 56; workflow files 69. Latest overall run [44009082677](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44009082677) passed 18/18 synthetic tests; latest main push [44007937167](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44007937167) passed 14/14. Zero in-progress/queued. SEC scheduled run remains [43970444015](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43970444015) with 144/A timeout; CFTC's 22:25 UTC slot is still ahead at audit time.
- No raw data committed; no alpha, forward-return, OOS, bootstrap, LOO or holdout test. `F80_TOP20_PARTIAL50_BASELINE_C20`, universe, parameters, capital, exposure and production remain frozen.

---

## Phase 452 — Post-Phase 451 operational and public-artifact audit (2026-11-17)

- Main HEAD at audit: `f5f1bdb6be9d6cf48e20b76e1627b7ffbb61f6ba`; 7,691 Actions runs, latest 100 = 62 success / 37 failure / 1 cancelled; zero in-progress/queued. Branches 285, open PRs 56, workflow files 69.
- Latest overall run [44009082677](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44009082677): Phase 448 PR CI, 18/18 synthetic tests; live capture skipped; no artifact. Its partial-feed output is a synthetic fixture. Latest main push [44007937167](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44007937167): 14/14 synthetic tests; no artifact.
- SEC Form 144 schedule query returns 17 events; latest remains [43970444015](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43970444015), 2026-11-16 22:28:47 UTC. Offline 15/15 passed; live capture failed on Form 144/A timeout after four retries; no artifact. Main YAML still has cron `47 * * * *`, but eight expected slots 03:47–10:47 UTC on Nov 17 are absent. Workflow enabled/disabled state is not exposed by the read interface; verify in Actions UI, enable once only if disabled, and do not keep changing cron or use manual mode to fabricate first-seen timestamps.
- CFTC Phase 384 main YAML remains `25 22 * * 1-5` UTC. At 11:10 UTC Nov 17 the next slot at 22:25 UTC had not occurred. Latest known run remains bootstrap [43525140200](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43525140200), artifact [14084802705](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43525140200/artifacts/14084802705), 3,035 warm-up rows, zero eligible observations. No manual dispatch.
- FINRA live validation [44007662531](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44007662531) failed before any request because all three credential variables were empty. SEC 13D/G still awaits monitored-contact `SEC_USER_AGENT`.
- Public Cboe artifact [13291147097](https://github.com/jafelix81/NuevaEstrategia/actions/runs/41762583602/artifacts/13291147097) remains available, 3,963,598 bytes, unexpired until 2027-02-02. Cboe's product page states raw data are internal-use only and may not be redistributed externally; whether the downloadable sample has a specific exception is unresolved. Human review/remove if the exact sample terms do not permit public redistribution. No delete action is available through the connected GitHub interface.
- Form 4 identity remains below gate (4/15 issuer, 16/42 accession, 16/41 issuer-filing units); raw IV spread/skew remains demoted to borrow-friction controls; Cboe EOD remains conditional only; N-PORT remains delayed quarterly context. No signal or return/OOS test admitted.
- Report: [Phase 452](research/PHASE452_POST_PHASE451_OPERATIONAL_AND_PUBLIC_ARTIFACT_AUDIT_2026-11-17.md).
- `F80_TOP20_PARTIAL50_BASELINE_C20`, universe, parameters, capital, exposure, holdout and production remain frozen.

---

## Phase 451 — N-PORT current disclosure cadence and rule-status revalidation (2026-11-17)

- Main HEAD at audit: `fda2bd347fbce0eb3dbdce301f08fe533af3961a` (Phase 450). Actions total 7,691; explicit in-progress/queued queries zero; 285 branches, 56 open PRs and 69 workflow files.
- Latest overall run [44009082677](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44009082677): Phase 448 PR CI, offline 18/18; live capture skipped by design; no artifact. Its partial/failure log payloads are synthetic regression fixtures, not a live SEC poll. Latest main push [44007937167](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44007937167): Phase 447, 14/14 synthetic tests; no artifact.
- Latest scheduled SEC Form 144 remains [43970444015](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43970444015): Form 144/A read timeout after four retries; no ledger commit or artifact. Phase 444's partial-feed persistence fix remains unvalidated by a post-merge live capture.
- Latest CFTC run remains bootstrap [43525140200](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43525140200), 3,035 warm-up rows and zero signal-eligible observations; artifact [14084802705](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43525140200/artifacts/14084802705). The next 22:25 UTC slot had not yet occurred at audit time. No workflow was dispatched or duplicated.
- SEC regulatory revalidation: 2024 Form N-PORT amendments were delayed by final rule IC-35538 to 2027-11-17 (Form N-PORT/instruction 2) and 2028-05-18 (instruction 3); corresponding compliance dates are 2027-11-17 for fund groups >= USD 1bn and 2028-05-18 for smaller groups. The separate February 2026 proposal IC-35962 / S7-2026-05 (additional 15 days to file monthly reports and restore quarterly public publication) is still listed as Proposed, not Final, on the SEC Rulemaking Activity index as of 2026-11-17.
- Disposition: keep current N-PORT public holdings at quarterly grain; use each accession's EDGAR acceptance/first-public timestamp, preserve amendments as separate vintages, and never backdate positions to report-period end. The 60/64-day lags in the two Phase 313 short-position cases remain case-specific, not a population estimate. No monthly interpolation or proposed-rule implementation.
- Report: [Phase 451](research/PHASE451_NPORT_CURRENT_DISCLOSURE_CADENCE_AND_RULE_STATUS_REVALIDATION_2026-11-17.md); machine summary: [Phase 451 JSON](research/PHASE451_NPORT_DISCLOSURE_CADENCE_STATUS_SUMMARY_2026-11-17.json).
- No raw SEC data, signal, return/alpha/OOS/bootstrap/LOO/holdout test or production change. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.

---

## Phase 450 — N-PORT short-position amendment-delta disposition (2026-11-17)

- Main HEAD before this entry: `89182f81bfd6d1275c596c4c75b4de1768f9b55d` (Phase 449). Current preflight: 7,691 Actions runs; latest 100 = 62 success / 37 failure / 1 cancelled; zero in-progress/queued. 285 branches, 56 open PRs, 69 workflow files.
- New branch evidence reviewed: Phase 311–314 N-PORT chain in open PRs #15–#17. Phase 313 verified 56/56 raw hashes; 53/56 series and class IDs match, 3 missing both, zero mismatches. Its deterministic 56-filing sample is not representative and contains 176 sign-concordant short-equity rows in only two filings (Otter Creek 20; Saba 156). Report-to-filing lags were 64 and 60 calendar days. Only 6/20 ticker-reported rows exactly match the legacy 335 ticker strings; 156 rows have no ticker and remain unknown.
- Phase 314 run [43160951691](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43160951691) succeeded; 8/8 tests passed; artifact [13917229995](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43160951691/artifacts/13917229995), SHA-256 `ec1a61d1172350778b9da1d4ef0e49f25a6279c1b3b328747992fdccc92ebe2b`. It examined 25 original candidates, found one unique but non-authoritative metadata parent candidate, and compared 20 original vs 20 amendment short rows: 20 unchanged, zero modified/added/removed. Kill amendment-delta-as-flow for this pair; no prevalence inference or return test.
- Disposition: N-PORT quarterly short-position levels remain low-priority delayed context only; do not reopen Phase 386's killed N-PORT Q/Q share-growth or parked 13F hypotheses. Re-entry requires representative position-level coverage, effective-dated CUSIP/ISIN security identity, authoritative amendment lineage and first-public timestamps. No signal admitted.
- Latest SEC scheduled run remains [43970444015](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43970444015), pre-Phase-444, with Form 144/A timeout and no artifact; no later scheduled run appears after Phase 448's :47 re-arm. Workflow enabled/disabled state remains unobservable through the read interface. CFTC's next 22:25 UTC weekday slot is not yet due; latest known run remains bootstrap [43525140200](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43525140200), 3,035 warm-up rows, zero eligible rows.
- FINRA live validation [44007662531](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44007662531) failed at the credential guard with all FINRA credential variables empty; no request was made. SEC 13D/G still needs a monitored-contact `SEC_USER_AGENT`.
- Report: [Phase 450](research/PHASE450_NPORT_SHORT_POSITION_AMENDMENT_DELTA_DISPOSITION_2026-11-17.md).
- No raw data, return/alpha/OOS/bootstrap/LOO/holdout test or production change. `F80_TOP20_PARTIAL50_BASELINE_C20`, universe, parameters, capital and exposure remain frozen.

---

## Phase 449 — Post-rearm scheduled-trigger delivery audit (2026-11-17)

- Main HEAD at preflight: `6a03d54164bd048ed1f7fd63919058b490c1f938`; Phase 448 merged at `2148f0de372039007faa19e6a10a0f7c4e09abab`. Actions reports 7,691 total runs; latest 100 = 62 success / 37 failure / 1 cancelled; explicit in-progress, queued, waiting and requested queries all returned zero. Branches 283, open PRs 56, workflow files 69.
- Latest run [44009082677](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44009082677) is Phase 448 PR CI: 18/18 synthetic offline tests passed; live capture was skipped and no artifact was expected. The partial-feed output in its log is a synthetic fixture, not a live SEC capture. Latest main push CI [44007937167](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44007937167) passed 14/14 Phase 447 synthetic tests.
- Latest SEC scheduled run remains [43970444015](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43970444015): offline job passed; live capture failed on Form 144/A read timeout after four retries; ledger commit skipped; no artifact. Schedule-filtered run query returns 17 historical events, with 43970444015 still newest.
- Phase 448 merged at 03:17:15 UTC and changed Phase 403 cron to :47 UTC. Expected slots 03:47 and 04:47 UTC are absent. Main YAML still contains the schedule and concurrency group; no active/queued run exists. The available read-only connector did not expose workflow enabled/disabled metadata, so scheduler suppression vs GitHub delivery delay is unresolved. Do not assert the workflow is disabled and do not keep shifting cron minutes without evidence.
- Human check: verify in GitHub Actions that **Phase 403 - SEC Form 144 prospective first-seen capture** is enabled; enable once only if the UI shows it disabled. If already enabled, leave the cron unchanged and treat delivery as unresolved. Manual mode is state-neutral and must not be used to fabricate first-seen observations.
- CFTC Phase 384 cron is now 22:25 UTC weekdays; the next 2026-11-17 slot is not yet due at audit time. Latest known CFTC run remains push/bootstrap [43525140200](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43525140200), with 3,035 warm-up rows and zero prospective observations; artifact [14084802705](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43525140200/artifacts/14084802705).
- FINRA single-settlement live validation remains blocked by missing `FINRA_CLIENT_ID` / `FINRA_CLIENT_SECRET`; SEC 13D/G remains blocked by missing monitored-contact `SEC_USER_AGENT`. No credentials or data were requested, copied or committed.
- Report: [Phase 449](research/PHASE449_POST_REARM_SCHEDULE_DELIVERY_AUDIT_2026-11-17.md).
- No workflow was dispatched or rerun; no raw data, alpha/OOS, bootstrap, LOO or holdout test. `F80_TOP20_PARTIAL50_BASELINE_C20`, universe, parameters, capital, exposure, holdout and production remain frozen.

---

## Phase 448 — FINRA short-interest five-year history and scheduled-capture re-arm (2026-11-17)

- Main HEAD at preflight: `aee5157cdd41f050efc90272ab9bbaf23b01be19`; Phase 448 PR [#112](https://github.com/jafelix81/NuevaEstrategia/pull/112) merged at 2026-11-17 03:17:15 UTC, commit `2148f0de372039007faa19e6a10a0f7c4e09abab`. Latest main PR CI [44009082677](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44009082677) passed 18/18 Phase 403 offline tests; live capture was skipped on pull_request; no artifact expected.
- Post-merge Actions reports 7,691 total runs; latest 30 inspected and all completed. Audited 283 branches and 56 open PRs; 67 workflow files. No active/queued run appeared in the latest-run page.
- Five Phase 447 live-validation branch-push runs were inspected. One failed at settlement-date parsing; four stopped at the missing credential guard. No FIP/FINRA request was made. The main live-validation workflow is manual-only.
- Official FINRA About Equity Short Interest page confirms five rolling years in the Equity API; the separate archive page states that archive files back to 2014 are OTC-only. FINRA says corrections expose only the latest data, so the five-year backfill is not an as-known vintage. Use it for coverage/warm-up only; prospective first-receipt and revision logging remain mandatory for PIT use.
- Individual/Public FINRA credentials are intended for individual investors/researchers' own non-commercial use. For firm/client/commercial use, use the appropriate Firm/Organization route and terms. Human action: configure `FINRA_CLIENT_ID` and `FINRA_CLIENT_SECRET` (preferred) or a valid `FINRA_ACCESS_TOKEN` in Actions secrets before one live settlement validation.
- SEC Form 144: last scheduled run [43970444015](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43970444015) failed on Form 144/A before Phase 444 merge; no artifact. Phase 444 passed 18/18 offline tests, but no post-merge live scheduled run appeared. Existing cron is now re-armed on main from :37 to :47 UTC.
- CFTC TFF: last run [43525140200](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43525140200) remains a branch-push bootstrap (3,035 warm-up rows, zero eligible observations; artifact [14084802705](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43525140200/artifacts/14084802705)). The 2026-11-16 22:15 UTC scheduled slot was absent; existing cron is now re-armed on main from 22:15 to 22:25 UTC. Next scheduled opportunity is 2026-11-17 22:25 UTC; any first receipt will use the actual capture timestamp, never the public release time retrospectively.
- Report: [Phase 448](research/PHASE448_FINRA_SI_FIVE_YEAR_API_CREDENTIAL_AND_SCHEDULE_REARM_AUDIT_2026-11-17.md).
- No raw data downloaded, no signal or alpha/OOS test admitted, no holdout use, and no production change. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.

---


## Operational preflight — 2026-11-16 19:17 UTC

- Main HEAD at start: `21502d5ccd2fb3223a70315e9fa322c3a2154702` (Phase 441). Latest 100 Actions runs: 62 success / 37 failure / 1 cancelled; total runs 7,676; zero queued or in-progress. Audited 276 branches, 56 open PRs and 67 workflows. No workflow was dispatched, rerun or duplicated.
- Latest run [43918910577](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43918910577), Phase 350 SEC 13D/G, failed only at the empty `SEC_USER_AGENT` contact-secret gate; SEC retrieval skipped, no artifact. PR #37 remains open pending that secret.
- Latest SEC Form 144 capture [43862500790](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43862500790) succeeded: 55 feed observations, zero new accessions/events, no feed-window gap; metadata artifact [14223876987](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43862500790/artifacts/14223876987).
- Latest CFTC TFF run [43525140200](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43525140200) was a push/bootstrap, not a scheduled prospective observation: 3,035 historical warm-up rows, zero signal-eligible historical rows, no persistent change. The 2026-11-16 CFTC release was scheduled for 20:30 UTC; existing capture is scheduled for 22:15 UTC.
- Phase 442 rechecks Norgate against Phases 390/414. Norgate remains a conditional price/identity cross-check, not a standalone terminal-return source; its official Platinum price is USD 346.50/6 months or USD 630/12 months. CRSP remains preferred for delisting outcomes if accessible. Report: [Phase 442](research/PHASE442_NORGATE_TERMINAL_RETURN_PYTHON_API_AND_LICENSE_GATE_RECHECK_2026-11-16.md) · [summary](research/PHASE442_NORGATE_TERMINAL_RETURN_LICENSE_GATE_SUMMARY_2026-11-16.json).
- No Norgate/CRSP account, trial, purchase, vendor contact, data download or raw-data persistence. No price fallback, signal or alpha admitted; Phase 20C remains blocked at 328/329. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.

## Phase 442 — Norgate terminal-return, Python API and license gate recheck

- New finding: Norgate explicitly does not provide delisting returns or terminal recovery values; a final available bar is an approximation, not observed terminal proceeds. It cannot alone supply strict total-economic-return labels through delistings.
- Confirmed the documented Python assetid API and explicit adjustment/padding controls, but prior ticker history, CUSIP/ISIN and record-known correction vintages remain absent.
- The current EULA (20261107) permits private cloud processing only for the individual's personal non-commercial use; no shared/public data access, business/client use, or post-expiry retention of extracted content. Current Platinum pricing is USD 346.50/6 months or USD 630/12 months.
- Decision: keep Norgate as a conditional price/identity cross-check only. Prefer CRSP's PERMNO/PERMCO and delisting-return fields for terminal outcomes if licensed access exists. No return/alpha/OOS test or portfolio change.

---

## Operational preflight — 2026-11-16 18:39 UTC

- Main HEAD at start: `aee7f4aa0ae1f95563a1f71329936efaa30c783b` (Phase 440). Latest observed Actions run: [43918910577](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43918910577), Phase 350 SEC 13D/G parent retrieval, failed at the secret-validation step because `SEC_USER_AGENT` was empty. Offline tests passed; exact archive retrieval was skipped; no artifact was produced.
- Explicit in-progress and queued status queries returned zero. No workflow was dispatched, rerun or duplicated.
- Audited 275 branches across three pages (100/100/75), 56 open PRs and 67 workflow files. Reviewed the Phase 286/287 Nasdaq and Phase 352–357 Cboe source branches before adding this update.
- Reused the existing Phase 54 public Actions artifact locally for a rights/retention review; no raw or derived sample data was added to this repository. Artifact 13291147097 contains the Cboe sample ZIP and extracted sample rows; its sample-specific public redistribution terms require human confirmation.
- No source, signal or alpha admitted; no return/OOS/bootstrap/LOO test; `F80_TOP20_PARTIAL50_BASELINE_C20` and all production/portfolio controls remain unchanged.

## Phase 441 — Cboe one-minute versus Nasdaq ten-minute source-selection update — 2026-11-16

- Report: [PHASE441_CBOE_1M_VS_NASDAQ_10M_COST_PIT_SOURCE_SELECTION_AUDIT_2026-11-16.md](research/PHASE441_CBOE_1M_VS_NASDAQ_10M_COST_PIT_SOURCE_SELECTION_AUDIT_2026-11-16.md).
- Machine-readable fee/PIT matrix: [PHASE441_OPEN_CLOSE_COST_PIT_MATRIX_2026-11-16.json](research/PHASE441_OPEN_CLOSE_COST_PIT_MATRIX_2026-11-16.json).
- New SEC filing evidence: Cboe 1-minute snapshots are cumulative and expected 2–5 minutes after each one-minute interval; filed C1 fees are $12,000/month, $4,000 per historical month under four years and $2,500 per historical month at five or more years. Eligible first-time recipients may qualify for up to six months of historical trial, subject to confirmation.
- Nasdaq 10-minute products remain lower-cost single-venue comparators: NOTO $2,000/month, PHOTO $3,000, ISE $2,500 and GEMX $1,500; historical intraday request rates $500/$1,000/$1,000/$750 per requested month, respectively. These are not consolidated OPRA and their histories/coverage are venue-specific.
- Decision: EOD first for daily research; if intraday timing is justified, sample a Nasdaq 10-minute venue before considering Cboe 1-minute. Cboe 1-minute is conditional, not priority; ten times as many snapshots do not establish ten times the predictive information.
- Legacy public Actions artifact 13291147097 (run 41762583602) contains the public Cboe sample archive and extracted sample rows. Because the repository is public and product terms restrict raw/derived redistribution, confirm sample-specific rights and remove the artifact if public redistribution is not permitted. No deletion was attempted because the available connector has no artifact-delete action.
- Human action: configure `SEC_USER_AGENT` with a project identifier and monitored contact email; separately confirm the legacy artifact's sample-specific redistribution rights.
- No trial, purchase, vendor contact, API key, raw-data upload, return test, alpha/OOS test, or production change. Frozen F80, universe, parameters, holdout, capital and exposure unchanged.

---

## Operational preflight — 2026-11-16 17:33 UTC

- Mainline state before Phase 440: Phase 439 merged at `43bc72fa2e0f223a850058ef2a18eda516f51fbe`; most recent observed repository commit `fd3b07c5d38e04e55e271ed580cc62423348132e` (16:45 UTC).
- Latest verified Actions run remains Phase 439 CI [43910774320](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43910774320): job 133451752102 completed successfully, compile passed, 5/5 offline tests passed, no artifact expected. Job steps and decoded log inspected. The 16:45 UTC state audit returned zero active/queued runs; no workflow was dispatched or duplicated in this phase. The next SEC Form 144 :37 slot was 17:37 UTC and was not yet due at audit time.
- Rechecked 274 branches (three full pages plus empty final cursor), 56 open PRs, and 67 workflow files. No unrelated PR or workflow was modified.
- **Phase 440:** official Cboe documentation identifies Open-Close EOD as the strongest conditional participant-capacity × buy/sell × open/close source in the current options source set. Historical starts: C1 2005-01-03; BZX/C2/EDGX 2018-01-02. It is four-venue Cboe data, not consolidated OPRA or beneficial-owner identity. EOD spec provides participant buckets and open/close sides, with preliminary OPRA and final OCC OI/industry-volume vintages. Historical first receipt and frozen-335 coverage are not established.
- **New licensing gate:** Cboe's product page restricts raw files to internal use and prohibits external redistribution; derived external distribution requires additional licensing/approval. The public GitHub repository must not store raw or vendor-derived Open-Close data or public Actions artifacts. A filed 2026 fee schedule lists a trial up to six months of historical EOD data for eligible recipients and historical rates of $600/month for 1–4 years and $300/month for 5+ years; eligibility/current order terms remain unverified. No account, trial, contact, purchase, or data acquisition was initiated.
- Public sample ZIP bytes could not be retrieved by this environment; no sample rows were inspected. No strict-PIT, return, alpha, OOS, bootstrap, LOO, or holdout test was run. No source admitted and no change to `F80_TOP20_PARTIAL50_BASELINE_C20`, universe, parameters, capital, exposure, or production.

## Phase 440 — Cboe Open-Close EOD participant-flow and license gate

- Report: [PHASE440_CBOE_OPENCLOSE_EOD_PARTICIPANT_PIT_LICENSE_AUDIT_2026-11-16.md](research/PHASE440_CBOE_OPENCLOSE_EOD_PARTICIPANT_PIT_LICENSE_AUDIT_2026-11-16.md).
- Machine-readable summary: [PHASE440_CBOE_OPENCLOSE_EOD_PIT_LICENSE_SUMMARY_2026-11-16.json](research/PHASE440_CBOE_OPENCLOSE_EOD_PIT_LICENSE_SUMMARY_2026-11-16.json).
- Decision: retain as the top conditional participant-capacity × side × open/close candidate; no signal admission. The six-month trial or authorized sample must be processed in a private, license-authorized environment, never in this public repository. The next gate is raw-byte/schema validation, preliminary/final version handling, arithmetic reconciliation, and exact historical coverage of the frozen 335-name universe.

---

## Operational preflight — 2026-11-16 16:45 UTC

- Main HEAD: `43bc72fa2e0f223a850058ef2a18eda516f51fbe` (Phase 439 merged). Latest Actions list: 7,675 total runs; latest Phase 439 CI [43910774320](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43910774320) completed successfully (5/5 offline tests). Explicit in-progress and queued queries both returned zero after completion. Inspected 274 branches (three pages), 56 open PRs and 67 workflow files. No unrelated workflow was dispatched or rerun.
- **SEC Form 144:** latest scheduled capture still [43862500790](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43862500790), receipt 2026-11-16 11:59:27 UTC; both jobs succeeded, 15/15 offline tests, 55 feed rows (50 Form 144 + 5 Form 144/A), zero new accessions/events and zero eligible events. Artifact [14223876987](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43862500790/artifacts/14223876987), SHA-256 `a1a806b330723ab6d8487727518b80fe70ea3ed93a9a30a93720a09f904d74aa`. No later :37 scheduled capture is visible through 16:45 UTC; the expected 12:37–16:37 UTC slots were not observed. Treat the schedule as irregular/best-effort; no manual poll or cron change.
- **CFTC TFF:** latest run [43525140200](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43525140200) remains the 2026-11-13 branch-push bootstrap (3,035 historical warm-up rows; zero signal-eligible rows). The next expected first-receipt poll is 2026-11-16 22:15 UTC after the 20:30 UTC release; no early or duplicate capture.
- **Research gates:** FINRA Phase 20C remains 328/329 valid price histories; date-level publication calendar does not close intraday first receipt, effective-dated identity or historical-return gates. SEC 13D/G remains blocked pending monitored-contact `SEC_USER_AGENT`. Form 4's 53/96 legacy match is now explicitly row-weighted only; Phase 439's independent-unit recount supersedes any coverage interpretation. MOM120's 2026 segment remains statistically unconfirmed.
- No source/signal admitted, no return/alpha/OOS/holdout test, and no changes to `F80_TOP20_PARTIAL50_BASELINE_C20`, universe, parameters, capital, exposure or production.

## 2026-11-16 — Phase 439 Form 4 identity denominator correction

- Re-audited immutable Phase 346 artifact [13985120745](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43307873506/artifacts/13985120745). The reported 53/96 exact ticker matches are **transaction-row-weighted**, not independent issuer/security coverage.
- The 96 PIT-eligible rows represent only 15 distinct issuer CIKs, 42 issuer-accession units and 41 issuer-CIK × filing-date units. Exact ticker evidence covers 4/15 issuers (26.67%), 16/42 accessions (38.10%) and 16/41 filing-date units (39.02%).
- Concentration: 48/53 matched rows (90.57%) come from ONTC (CIK 1427352), across 11 accessions; ONTC alone is 48/96 (50.00%) of the PIT row sample. The 53/96 (55.21%) figure remains valid only as a row-weighted descriptive rate and must not be called identity coverage.
- Phase 439 report: [PHASE439_FORM4_IDENTITY_BRIDGE_UNIT_WEIGHTED_COVERAGE_AUDIT_2026-11-16.md](research/PHASE439_FORM4_IDENTITY_BRIDGE_UNIT_WEIGHTED_COVERAGE_AUDIT_2026-11-16.md). Reproducible script/tests and result JSON are stored alongside it. Input candidate CSV SHA-256: `418c66f70c5ad67e065f59de312a961a0061dae79441ef116c1173424aedeb0b`; source artifact ZIP SHA-256: `b526112713cc4942db3c4a9050000e2da4190a17c1fe1f9cc6ded962693b6e9c`.
- This is a purposive historical sample, not an estimate of coverage across the frozen 335-name universe. It demonstrates that the legacy HTML evidence is highly concentrated and does not establish a broad identity bridge. Keep the 95% admission gate; no Form 4 return/alpha/OOS test is authorized.
- No source or signal admitted; no changes to `F80_TOP20_PARTIAL50_BASELINE_C20`, universe, parameters, holdout, capital, exposure or production.

## Phase 429 — ThetaData v3 access, extraction and license reconciliation (2026-11-16)

- Fresh official-doc review extends Phase 391. Options subscription matrix: FREE EOD from 2023-06-01; VALUE 1m from 2020-01-01; STANDARD tick from 2016-01-01; PRO tick from 2012-06-01. The detailed matrix and public pricing pages are inconsistent: retail Options Pro advertises 12 years while the detailed tier table starts 2012-06-01 and the commercial page advertises 14 years. Require written endpoint-by-endpoint history confirmation before any purchase.
- Historical option/history/trade_quote pairs OPRA trades with NBBO; set exclusive=true so quote_timestamp < trade_timestamp. option/list/contracts can list contracts traded/quoted on a specified historical date, a possible PIT optionability census. Neither establishes vendor first receipt, corrections/bust vintages, or full 335-name/inactive coverage.
- Extraction constraints are material: no market-wide historical wildcard; per-underlying requests, expiration=* for that underlying, multi-day maximum one month; recommended options tick chunks are one week and one day for very liquid names, keeping responses under ~1m ticks. Pro is 8 concurrent requests account-wide; requests may queue and a full queue can return 429. Historical flat files are only the most recent 7 calendar days (option trade_quote ~1.2GB/day), so they do not solve deep bulk backfill.
- OPRA OI normally arrives ~06:30 ET and represents the previous trading day's OI; absent messages are missing, not zero. Vendor's underlying equity history is UTP-dependent before 2020 and CTA-only examples (SPY, GE) lack older stock/Greek history; raw option flow may still exist, but historical Greek/delta weighting requires a separate validated underlying source.
- License gate: commercial Options Data listed at $1,600/month billed annually (startup discount advertised from $500/month); retail Options Pro at $160/month is individual/personal-use only. No account, trial, key, sample, contact or purchase initiated.
- Decision: retain ThetaData as a strong **conditional raw-OPRA microstructure** candidate, not a verified institutional-flow source. No sample bytes, PIT receipt/correction ledger, full-universe coverage, alpha/OOS or holdout test. No source/signal admitted; F80 and production unchanged. Full report: research/PHASE429_THETADATA_V3_ACCESS_EXTRACTION_AND_LICENSE_AUDIT_2026-11-16.md.

## Operational preflight — 2026-11-16 04:39 UTC

- Main HEAD before this documentation branch: 3e2ac4fcaa7f6d8bf36b5c0f2217cf14f8ebc638. Latest known SEC Form 144 run [43795660996](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43795660996): both jobs successful; 15/15 offline tests; 55 feed observations appended; zero new entries/accessions/events/candidate matches/XML resolutions; zero eligible observations; artifact [14194203412](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43795660996/artifacts/14194203412), SHA-256 40211212baf071dcc5eb232c923bebbcc4d65708b95eaa26264002363a782cb9. The actual poll receipt is 03:02:04 UTC, 3h53m26s after the previous successful receipt. No newer main commit was visible by 04:39 UTC; the expected :37 schedule remains irregular/best-effort. The state JSON records 7 persisted polls while the narrative labels this run “poll #12”; preserve these as distinct counters until their definitions are reconciled.
- The latest state audit at 03:47 UTC reported 7,666 historical Actions runs, 62 success / 37 failure / 1 cancelled in the returned 100-run page, zero active/queued in that page, 263 branches, 56 open PRs and 64 workflows. The current connector pass rechecked all 263 branches over three pages, 56 open PRs, latest commits, the latest known run's jobs/logs/steps/artifact, but could not re-enumerate the repository-wide Actions run list after 03:47 UTC. No workflow was dispatched or rerun.
- CFTC TFF remains bootstrap-only; the next expected weekday first-receipt poll is 2026-11-16 22:15 UTC after the 20:30 UTC release. No early/duplicate capture.
- FINRA Phase 20C remains 328/329 valid price histories; the 209/209 date-level publication-calendar pass does not close effective-dated identity, historical universe or delisting/return gates. Form 4's legacy ticker bridge remains 53/96 in the audited sample. FINRA short-flow × short-interest remains killed for the 335-name selection panel (~98 names joint coverage); N-PORT share-growth is killed; 13F parked; SEC 13D/G still awaits the monitored-contact SEC_USER_AGENT secret.
- MOM120 remains research-only: 2026 excess is +1.553 bps/session, with all tested block-bootstrap and HAC intervals including zero. No promotion or parameter change.

## Current operational status — 2026-11-16 03:47 UTC

- Mainline after the latest SEC capture commit: `8a07c73` (full parent/main SHA begins from the run's push log: `7fbd4c5..8a07c73`). Latest 100 Actions runs: 7,666 total historical runs; returned-page outcomes 62 success, 37 failure, 1 cancelled; explicit in-progress and queued queries returned zero. Inspected 261 branches across three pages, all 56 open PRs, and all 64 workflow files. No workflow was dispatched, rerun, or duplicated.
- **SEC Form 144 — scheduled poll #12:** run [43795660996](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43795660996), event `schedule`, created 2026-11-16 03:01:52Z and completed 03:02:09Z. Both jobs succeeded; offline regression 15/15. Live receipt 03:02:04Z; 55 feed rows appended (50 Form 144 + 5 Form 144/A), zero new accessions/feed entries/events/candidate matches/XML resolutions, and zero research/signal-eligible observations. Both feeds retained the previous latest accession and reported `possible_feed_window_gap=false`. Poll state now records `poll_count=7`, `acceptance_reconciled_accession_count=52`, latest run 43795660996. Artifact [14194203412](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43795660996/artifacts/14194203412), 1,183 bytes, SHA-256 `40211212baf071dcc5eb232c923bebbcc4d65708b95eaa26264002363a782cb9`. The interval from the prior successful receipt (2026-11-15 23:08:38Z) was 3h53m26s. The workflow declares `37 * * * *`, but this run began at 03:01:52Z rather than :37; the expected 03:37 slot was not visible by 03:47Z. GitHub schedule delivery remains irregular/best-effort. No manual poll or cron change.
- **CFTC TFF:** `research/data/cftc_tff_prospective/state.json` still records only the 2026-11-13 23:03:38Z branch-push baseline; historical backfill remains warm-up only and `historical_rows_are_signal_eligible=false`. The next expected weekday poll is 2026-11-16 22:15 UTC after the scheduled 20:30 UTC release. No prospective capture was due at this audit time; no early or duplicate run.
- **FINRA Phase 20C:** remains blocked at 328/329 required valid price histories. Phase 385's 209/209 date-level publication-calendar pass is necessary but insufficient: intraday first receipt, effective-dated security identity, historical universe and delisting/return gates remain closed. No provider mixing, universe reduction or price acquisition.
- **Other source gates:** SEC 13D/G PR #37 remains blocked on a monitored-contact `SEC_USER_AGENT` Actions secret; no retry. Form 4 schema and accession-level PIT gates pass, but the current legacy issuer/ticker bridge is only 53/96 in its audited sample and is not a universal crosswalk. FINRA short-flow × short-interest remains killed for frozen-335 stock selection because the joint short-interest panel covers only about 98 names. N-PORT raw share-growth is killed; 13F remains parked. ORATS/Cboe/OptionMetrics remain conditional on historical optionability, contract identity, first-receipt/correction vintages and business-use rights. Obscura Flow Metrics remains non-PIT-admitted due conflicting availability semantics.
- **MOM120:** Phase 426 is a promising historical, exposure-matched diagnostic, but Phases 427–428 show the recent 2026 segment is not statistically confirmed; it remains a momentum reweighting, not a Smart Money source. Prospective confirmation and point-in-time universe work are still required.
- No new source or signal admitted. No forward-return, alpha, OOS, bootstrap, LOO or holdout test was run in this operational update. `F80_TOP20_PARTIAL50_BASELINE_C20`, universe, parameters, holdout, capital, exposure and production remain unchanged.

---

## Current operational status — 2026-11-16 02:20 UTC

- Mainline preflight before Phase 428: `003d49571e7801836ab1d26d93b646120df947b6` (Phase 427 merge-verification commit). The latest 100 Actions runs reported 7665 total historical runs; returned-page outcomes: 61 success, 38 failure, 1 cancelled; active/queued/waiting/requested in the returned page: 0. Inspected 263 branches across three pages, all 56 open PRs, and 64 workflow files. No workflow was dispatched, rerun, or duplicated.
- **Phase 428 — MOM120 recent-segment uncertainty check:** downloaded the immutable Phase 426 artifact 14191029663 from run 43789923762 (47 files, 16.52 MB; artifact SHA-256 `2ae79509bb090c8e024f97b074fe1351b8a8747541091150cc991493a2d4450b`). Recomputed year-specific circular block-bootstrap intervals (50,000 replicates per segment/block; block lengths 20/40/60) and HAC lag sensitivity 20/40/60/80 from the paired C20 daily-return CSV (721 rows; input SHA-256 `4ac2215f18ba67d0f5b21a5549928a34fc37872e4a8361e42a4ea3112f846b1d`). 2026 mean excess is +1.553 bps/session; every tested block-bootstrap and HAC 95% interval includes zero. 2024/2025 intervals remain positive in these post-hoc slices. This reinforces “recent segment unconfirmed”; it does not establish a structural break, fresh OOS, or alpha. Two independent 50,000-replicate executions produced identical report SHA-256 `50212facaa15ca4881f30df1cc09a6a5d499fa6844054f07de0d19beb7f452a6`; 4 offline unit tests passed. Report: `research/PHASE428_MOM120_RECENT_SEGMENT_BLOCK_BOOTSTRAP_AUDIT_2026-11-16.md`; script/test: `research/phase428_mom120_recent_segment_bootstrap_audit.py`, `research/test_phase428_mom120_recent_segment_bootstrap_audit.py`.
- **Phase 426/427 operational evidence:** final Phase 426 run [43789923762](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43789923762) passed its research job and uploaded artifact 14191029663; accounting, exposure, timing and return-decomposition invariants passed. Earlier Phase 426 attempts 43788768009 and 43789531405 failed before the final successful run; no further rerun is needed. Phase 427 remains research-only and not promoted.
- **SEC Form 144:** latest visible scheduled run [43773157505](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43773157505) passed both jobs; offline regression 15/15; live receipt 2026-11-15 23:08:38Z; 55 feed observations (50 Form 144 + 5 Form 144/A), zero new accessions/events/candidate matches/XML resolutions and zero eligible observations; artifact [14185511467](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43773157505/artifacts/14185511467), SHA-256 `bd11931ee68dd3381663719a0690f516f7413a3af48767cfac55a23e1dd97521`. No schedule runs at the expected 2026-11-16 00:37 or 01:37 UTC slots were visible by 02:20 UTC; :37 hourly delivery remains unproven. No manual poll or cron change.
- **CFTC TFF:** latest run [43525140200](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43525140200) is a push/bootstrap, not a prospective schedule capture: 11/11 tests, 3,035 historical warm-up rows, zero signal-eligible rows; artifact [14084802705](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43525140200/artifacts/14084802705). Next expected capture: Monday 2026-11-16 22:15 UTC after the 20:30 UTC CFTC release. Do not infer a semiweekly TFF regime until observed.
- **FINRA Phase 20C:** remains blocked at 328/329 valid price histories. Phase 381 unauthenticated probes did not establish a fallback; Phase 414 ranks Massive Stocks Advanced as a conditional exact-universe trial candidate, not an admitted provider. No license, key, trial, contact, or purchase was initiated. Phase 385 PR #61's 209/209 date-level publication-clock result remains on a stacked draft branch; effective-dated security identity and return-test gates remain closed.
- **Other source gates:** SEC 13D/G PR #37 still requires a monitored-contact `SEC_USER_AGENT` Actions secret before any further SEC Archives request. Form 4's legacy HTML bridge remains partial (53/96 PIT-eligible sample rows with issuer-specific ticker mention; no universal crosswalk). Options remain conditional: ORATS sample reach is only a corrected one-date reconciliation, not historical PIT/optionability proof; Cboe Open-Close is venue-specific and sample-limited; OptionMetrics TradeFlow still needs version/vintage, licensing, and historical identity validation.
- No new source or signal admitted. No forward-return/alpha/OOS/holdout test was run in Phase 428. `F80_TOP20_PARTIAL50_BASELINE_C20`, universe, parameters, holdout, capital, exposure and production remain unchanged.

---

## Current operational status — 2026-11-16 00:14 UTC

- Main HEAD at audit start: `30f199330ebf664a79e8a971da7d84427145f850`; Phase 425 report added as `cb5bdc3c17d02c82f3e88532459ef2a064169ae8`. Rechecked latest 100 Actions runs (7,660 total reported): 62 success, 37 failure, 1 cancelled; all 100 returned runs completed, with no queued/in-progress/waiting/requested run visible. Inspected 261 branches across three pages, all 56 open PRs and all 63 workflow files. No workflow was dispatched/rerun; no PR changed.
- **Phase 425 — Form 144 timing and non-execution semantics:** current SEC Corporation Finance CFI page is last updated 2026-10-15; Question 136.05 was revised 2026-09-25. It states no waiting period is required between broker-order placement and execution if the Form 144 is transmitted concurrently to both the Commission and principal exchange. This means the SEC filing cannot be assumed to lead execution; the repository does not capture exchange-side receipt/dissemination. CFI 136.01 also says no amendment is required if the proposed securities are not sold, so absence of a 144/A cannot classify execution, cancellation or outstanding status. Keep Form 144 as a selective affiliate supply/order-placement hypothesis, not a confirmed sale or “smart-money” signal. Preserve original accession as event root and every 144/A as an immutable version; no backdating or amendment double-counting. Existing Phase 398 counts (87/193 matched amendments changed at least one audited tranche field) reinforce version-state treatment. Report: `research/PHASE425_FORM144_ORDER_TIMING_AND_NONEXECUTION_SEMANTICS_2026-11-16.md`. No code or workflow changed; no return test or signal admission.
- **SEC Form 144:** latest scheduled run [43773157505](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43773157505) passed both jobs; offline regression 15/15; receipt 2026-11-15 23:08:38Z; 55 feed rows (50 Form 144 + 5 Form 144/A), zero new accessions/events/candidate matches/XML resolutions and zero eligible observations; no feed-window gap. Artifact [14185511467](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43773157505/artifacts/14185511467), SHA-256 `bd11931ee68dd3381663719a0690f516f7413a3af48767cfac55a23e1dd97521`. Receipt interval since prior successful poll was 5h10m35s; hourly :37 delivery remains unproven. No manual dispatch or cron change.
- **CFTC TFF:** latest run [43525140200](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43525140200) is still a push/bootstrap, not prospective schedule data: 11/11 tests, 3,035 historical rows, zero signal-eligible rows, baseline preserved without overwrite. Artifact [14084802705](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43525140200/artifacts/14084802705), SHA-256 `c7a652038336f852e3c51792d1bdc96ebc1368176bdafdae0693332fb4224eef`. First expected post-release capture remains Monday 2026-11-16 22:15 UTC after the 20:30 UTC release; no duplicate/manual run.
- **Other gates:** SEC 13D/G PR #37 still awaits repository secret `SEC_USER_AGENT` with a monitored contact; no retry. FINRA Phase 20C remains 328/329 valid price histories. ORATS/Cboe/Obscura remain conditional. No source/signal admitted, no forward-return, alpha, OOS, bootstrap, LOO or holdout test. `F80_TOP20_PARTIAL50_BASELINE_C20`, universe, parameters, holdout, capital, exposure and production unchanged.

---

## Current operational status — 2026-11-15 23:41 UTC

- Main HEAD at audit start: `bedcdd77e4fe04bc6421fd2371bdc75ca7596ee3`, created by the latest SEC Form 144 scheduled capture. Rechecked the latest 100 Actions runs: 7,660 total reported; the returned page contains 62 successes, 37 failures and 1 cancellation, all completed (no queued/in-progress/waiting/requested runs in that page). Inspected 261 branches across three pages, all 56 open PRs, and all 63 workflow files. No workflow was dispatched/rerun and no PR was changed.
- **SEC Form 144 — new successful scheduled poll:** run [43773157505](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43773157505) completed both `offline-regression` and `live-capture` successfully. The live job log confirms Python compilation, capture, append-only state/ledger write and artifact upload. Receipt: 2026-11-15 23:08:38 UTC. It observed/appended 55 feed rows (50 Form 144 + 5 Form 144/A), but found zero new feed entries/accessions, zero events, zero candidate issuer matches, zero XML resolutions and zero signal/research-eligible observations. Both feeds reported `possible_feed_window_gap=false`; artifact [14185511467](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43773157505/artifacts/14185511467), 1,186 bytes, SHA-256 `bd11931ee68dd3381663719a0690f516f7413a3af48767cfac55a23e1dd97521`. First-seen time remains the actual poll receipt upper bound; public availability and same-day use are not certified.
- The new receipt is 5h10m35s after the prior successful poll receipt (17:58:03 UTC). This is another long, irregular interval, not evidence of hourly delivery. The feed response had no detected gap and no new accessions; do not infer that all missed hourly first-seen times are known. Do not manually dispatch, duplicate the poll or change the :37 cron based on this observation.
- **CFTC TFF:** no prospective scheduled capture is present in the latest 100 runs. Latest Phase 384 run [43525140200](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43525140200) remains a branch-push bootstrap with 11/11 tests, 3,035 historical warm-up rows and zero signal-eligible rows; artifact [14084802705](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43525140200/artifacts/14084802705). Next expected poll remains Monday 2026-11-16 22:15 UTC after the 20:30 UTC release; no duplicate/manual capture launched.
- **SEC 13D/G:** PR [#37](https://github.com/jafelix81/NuevaEstrategia/pull/37) remains open/draft with 44 explicit parent accessions. Parent retrieval remains blocked until the repository owner supplies a monitored-contact `SEC_USER_AGENT` Actions secret. Secret values cannot be read back in this audit; do not retry SEC Archives or expose an email in chat.
- **Options:** PR [#48](https://github.com/jafelix81/NuevaEstrategia/pull/48) remains draft. Phase 407's correction is retained: Cboe SLIM/capacity is an execution-category proxy, not beneficial-owner identity; published average lifecycle P&L was statistically insignificant, and this is not an underlying-equity prediction result. Cboe Option Trades still lacks sample-row validation and historical first-receipt/correction vintages. No options source admitted.
- FINRA Phase 20C remains blocked at 328/329 valid price histories; publication-calendar pass does not resolve intraday first receipt, effective-dated identity or historical-return gates.
- No new source/signal admitted; no forward-return, alpha, OOS, bootstrap, LOO or holdout test. No vendor data purchased. `F80_TOP20_PARTIAL50_BASELINE_C20`, universe, parameters, holdout, capital, exposure and production remain unchanged.

---

## Current operational status — 2026-11-15 21:28 UTC

- Main HEAD before Phase 423: `0c37e249421323625c29006716cfff36f123bab6`; Phase 423 report committed as `08172ccddfa1fc78ac4946cbea9dc8ef10a668b1`. Latest 100 Actions runs: 7,659 total reported; 62 success, 37 failure, 1 cancelled; zero queued/in-progress/waiting/requested. Inspected 261 branches across three pages, 56 open PRs and all 63 workflow files. No workflow was started/rerun and no PR was changed.
- **Phase 423 — commercial alternative-data/PIT catalog audit:** public Obscura schemas were triaged without account, key, row sample, trial, purchase or vendor contact. `flow_metrics` is an interesting daily microstructure candidate but is NOT PIT-admitted: the dedicated page says same-session `available_date=date(event_time)`, while the homepage's worked example shows next-day availability for a prior-session event_time; the public pages also differ on field count (126 vs 127). Raw feed identity, historical depth, symbol/inactive coverage, first-receipt/correction vintages and trailing-z-score stability remain unverified. The $1,000 notional “large” bucket is not institutional identity. `insider_sentiment` has an explicit unresolved filing-month vs transaction-month grain issue; its P-code aggregation also cannot be assumed to mean open-market purchases. `edgar_insider_transactions` may be a normalized cross-check, but raw SEC Form 4 already has 2006–2026 history and accession PIT work; no demonstrated incremental value yet. Obscura 13F remains blocked by the existing historical identity/coverage failure; 13D/G is only a possible parser cross-check; FINRA short-interest is symbol-only and not independent of FINRA; FINRA OTC weekly duplicates the official FINRA source; Legacy COT is not TFF. No source admitted. Report: `research/PHASE423_COMMERCIAL_ALT_DATA_CATALOG_AND_PIT_INTEGRITY_AUDIT_2026-11-15.md`.
- **SEC Form 144:** latest schedule run [43743993846](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43743993846) passed both jobs; offline regression 15/15; receipt 17:58:03 UTC; 55 feed observations; zero new accessions/events/candidate matches; no feed-window gap; artifact [14173342433](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43743993846/artifacts/14173342433). Its job log confirms append-only state write and artifact upload. No later Actions run is visible by 21:28 UTC; do not manually dispatch or edit the :37 cron.
- **CFTC TFF:** latest Phase 384 run [43525140200](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43525140200) remains a branch-push bootstrap, not a prospective capture: 11/11 tests, 3,035 historical warm-up rows, zero eligible; artifact [14084802705](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43525140200/artifacts/14084802705). Phase 411 regression runs [43681298839](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43681298839) and [43681270194](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43681270194) both passed. Next expected TFF poll remains Monday 2026-11-16 22:15 UTC after the 20:30 UTC release.
- FINRA Phase 20C remains blocked at 328/329 valid price histories. Mainline Phase 392 already records the Phase 385 209/209 date-level publication-calendar pass, but intraday first receipt, effective-dated security identity and historical return gates remain closed.
- No provider data acquired; no forward-return/alpha/OOS/bootstrap/LOO/holdout test. `F80_TOP20_PARTIAL50_BASELINE_C20`, universe, parameters, holdout, capital, exposure and production unchanged.

---

## Current operational status — 2026-11-15 19:58 UTC

- Main HEAD at audit start: `bd4d566f47fe6570985906ca2cee7773fb4eb657`; Phase 422 script/report added after preflight. Latest 100 Actions runs: 7,659 total; 62 success, 37 failure, 1 cancelled; zero queued/in-progress/waiting/requested. Inspected 261 branches across three pages, 56 open PRs and all 63 workflow files. No workflow was started/rerun and no PR changed.
- **Phase 422 — serial-persistence stress:** 100,000 synthetic Gaussian AR(1) paths per phi (0.0–0.8), seed 20261116, no CFTC data. The old 116+166 plan falls from 91.111% joint event-gate probability at phi=0 to 74.788% at phi=0.8; the 120+170 plan falls from 95.322% to 80.256%. HIGH-indicator lag-1 correlation rises to 0.540 at phi=0.8. Conditional stress envelopes across the tested grid: 135+185 gives 93.437% at phi=0.8 and 380 total weekly reports (~7.3 years); 140+190 gives 95.775% and 390 reports (~7.5 years). These are synthetic design sensitivities, not empirical CFTC frequencies, power or alpha. Do not estimate phi from archive rows for Phase 387. Report: `research/PHASE422_CFTC_AR1_ROLLING_RANK_EVENT_COUNT_STRESS_2026-11-15.md`; script: `research/phase422_cftc_ar1_rolling_rank_event_count_stress.py`.
- **SEC Form 144:** latest schedule run [43743993846](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43743993846) passed both jobs; offline regression 15/15; receipt 17:58:03 UTC; 55 feed observations; zero new accessions/events/candidate matches/XML resolutions; no feed-window gap at that poll; artifact [14173342433](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43743993846/artifacts/14173342433). Nominal 18:37 and 19:37 UTC slots were not visible by 19:58 UTC. Treat them as unobserved slots, not proof of deactivation; do not manually dispatch or edit cron.
- **CFTC TFF:** latest Phase 384 run [43525140200](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43525140200) remains a branch-push bootstrap: 11/11 tests, 3,035 historical rows, zero signal-eligible rows; artifact [14084802705](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43525140200/artifacts/14084802705). First expected post-release poll remains Monday 2026-11-16 22:15 UTC after the 20:30 UTC release. Phase 411's semiweekly readiness remains conditional; no TFF cadence transition observed.
- **Other sources:** BPR remains macro-only/low-frequency (25-month public retention); Form 4 PIT is promising but candidate security identity remains below the 95% gate; SEC 13D/G parent retrieval awaits `SEC_USER_AGENT` with monitored contact; N-PORT raw share-growth is killed; 13F parked; options and FINRA remain conditional.
- Phase 387 preregistration unchanged. No source/signal admitted, no forward-return/alpha/OOS/bootstrap/LOO/holdout test. `F80_TOP20_PARTIAL50_BASELINE_C20`, universe, parameters, holdout, capital, exposure and production unchanged. No vendor purchase/contact, credential change or workflow modification.

---

## Current operational status — 2026-11-15 19:34 UTC

- Main HEAD at audit start: `3d5a96847eef84ca1e667965885dfee71ae200dc`. Rechecked latest 100 Actions runs (7,659 total): 62 success, 37 failure, 1 cancelled; zero queued/in-progress/waiting/requested. Inspected 261 branches across three pages, 56 open PRs and all 63 workflow files. No workflow was started/rerun; no PR changed.
- **Phase 421 — explicit CFTC outcome-maturity gap:** Phase 420's joint event-count simulation used contiguous training/evaluation blocks while its calendar arithmetic separately included a four-report training-outcome maturity gap. Added a reproducible 200,000-path sensitivity that excludes 0, 4 or 5 report indicators between the training and evaluation blocks. Joint gate probabilities with a four-report gap are 82.2050% (111+161), 91.1355% (116+166) and 95.3600% (120+170), versus 82.1435%, 91.1070% and 95.3290% with no gap. The changes are only +0.0615, +0.0285 and +0.0310 percentage points. The 342-report (~6.6-year) and 350-report (~6.7-year) planning envelopes remain unchanged. This is synthetic IID event-count sensitivity, not empirical CFTC frequency, power analysis or alpha. Actual 20-NYSE-session outcome maturity must use session dates. Report: `research/PHASE421_CFTC_MATURITY_GAP_EVENT_COUNT_SENSITIVITY_2026-11-15.md`; script: `research/phase421_cftc_maturity_gap_event_count_simulation.py`.
- **SEC Form 144:** latest schedule run [43743993846](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43743993846) passed both jobs; offline regression 15/15; receipt 2026-11-15 17:58:03 UTC; 55 feed observations; zero new accessions/events/candidate matches/XML resolutions; no gap detected at that poll; artifact [14173342433](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43743993846/artifacts/14173342433). Persistent state: poll_count=5, 165 feed-observation rows, 52 initial events remain baseline-only. The nominal 18:37 UTC schedule slot was not visible by 19:34 UTC; no cause established. Next nominal slot 19:37 UTC. Do not manually dispatch or edit cron.
- **CFTC TFF:** latest Phase 384 run [43525140200](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43525140200) remains a branch-push bootstrap, not a prospective scheduled capture: 11/11 tests, 3,035 historical rows, zero signal-eligible rows; artifact [14084802705](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43525140200/artifacts/14084802705). Persistent state last capture 2026-11-13 23:03:38 UTC, mode branch_push_baseline. Next expected capture Monday 2026-11-16 22:15 UTC after the 20:30 UTC release. Keep Phase 387 weekly-only pending actual prospective report dates.
- **FINRA Phase 20C:** remains blocked at 328/329 valid price histories. ORATS/Cboe remain conditional feasibility candidates; no source/signal admitted.
- No forward-return, alpha, OOS, bootstrap, LOO or holdout test. `F80_TOP20_PARTIAL50_BASELINE_C20`, universe, parameters, holdout, capital, exposure and production remain unchanged. No data purchase, vendor contact, credential change or workflow modification.

---

## Current operational status — 2026-11-15 18:10 UTC

- Main HEAD at audit start: `0a1928b765b36faff962f1eab820fcfd1960341e` (automatic SEC capture commit). Rechecked the latest 100 Actions runs via the repository run-list endpoint: 7,659 total runs; latest 100 = 62 success, 37 failure, 1 cancelled; zero queued/in-progress/waiting/requested. The latest run is [43743993846](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43743993846), already completed; no workflow was started or rerun. Rechecked 261 branches across four pages and 56 open PRs. The previously inventoried workflow directory contains 63 workflow files.
- **SEC Form 144:** run [43743993846](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43743993846) is a third successful `schedule` poll. Both jobs passed; offline regression 15/15; live receipt 2026-11-15 17:58:03 UTC; 50 Form 144 + 5 Form 144/A feed entries; 55 feed-observation rows appended; zero new feed entries/accessions/events/candidate issuer matches/XML resolutions; no detected feed-window gap. Artifact [14173342433](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43743993846/artifacts/14173342433), SHA-256 `0f00cbcc4b2809f18cd8e7c0292b67713c21d55015aff6c06452d56031e50a10`. Persistent state now has poll_count=5 (two bootstrap polls plus three scheduled polls), and feed_observations.csv has 165 rows across schedule run IDs 43670461605, 43709012759 and 43743993846. Last receipt interval: 6h29m41s since the prior scheduled poll; the preceding interval was 8h26m20s. The hourly `:37` cron therefore remains unproven as an hourly capture clock. Do not manually dispatch, duplicate, or edit the cron based on this observation.
- **CFTC TFF:** latest Phase 384 run [43525140200](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43525140200) remains a push/bootstrap, not a prospective schedule capture: 11/11 tests, 3,035 historical rows, zero signal-eligible historical rows; artifact [14084802705](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43525140200/artifacts/14084802705). No newer Phase 384 run appears in the latest 100 Actions runs. Next expected poll is Monday 2026-11-16 at 22:15 UTC after the official 20:30 UTC release. Keep Phase 387 weekly-only until actual prospective TFF report dates establish a cadence change.
- **Phase 420 reproducibility QA:** independently reran the committed 200,000-path NumPy simulation with seed 20261115 and the same script logic. Results reproduce: marginal HIGH=0.20756788; joint gate probabilities 0.821435 (111+161), 0.911070 (116+166), 0.953290 (120+170); 150-observation rolling-count variance ratio=0.34104 versus independent-binomial variance. This confirms computational reproducibility only under the synthetic IID-continuous setup; it is not CFTC evidence, empirical event frequency, statistical power or alpha.
- **FINRA Phase 20C:** remains blocked at 328/329 valid price histories. ORATS/Cboe remain conditional feasibility candidates; no source or signal admitted.
- No CFTC historical rows were used for alpha; no forward-return, alpha, OOS, bootstrap, LOO or holdout test was run. `F80_TOP20_PARTIAL50_BASELINE_C20`, universe, parameters, holdout, capital, exposure and production remain unchanged. No data purchase, vendor contact, credential change or workflow modification.

---

## Current operational status — 2026-11-15 17:34 UTC

- Phase 420 report committed as `ab6f1f7d96a95de5112478a96cf4d2d5b3fb6879`; reproducible synthetic simulation script committed as `a3767240c8e81e75fec717b53272f03700c25ebf`. See `research/PHASE420_CFTC_ROLLING_RANK_DEPENDENCE_AND_SAMPLE_PLAN_CORRECTION_2026-11-15.md` and `research/phase420_cftc_rolling_rank_event_count_simulation.py`.
- Rechecked latest 100 Actions runs (7,658 total reported), 63 workflow files, 261 branches across three pages, and 56 open PRs (52 draft, 4 ready). Latest 100 runs: 62 success, 37 failure, 1 cancelled; zero queued/in-progress/waiting/requested. No workflow was started or rerun.
- **Phase 420 — correction to Phase 419:** the Binomial(n, 11/53) event-count approximation incorrectly assumes independent high-state indicators. Phase 387's percentile is a 52-observation rolling rank; overlapping windows create negative dependence even under IID continuous raw inputs. A 200,000-path synthetic rolling-rank simulation (seed 20261115; no CFTC data) gives a 91.11% joint probability for 116 complete-case training observations plus 166 consecutive evaluation observations, and 95.33% for 120 + 170. The first 52 reports are feature-reference warm-up; approximately four weekly intervals are added for training-outcome maturity and four for final evaluation-outcome maturity. Conditional weekly calendar envelopes are therefore 342 reports (~6.6 years) for the ~90% joint plan and 350 (~6.7 years) for the ~95% plan. Phase 419's 301/319 estimates are superseded. These are synthetic event-count planning diagnostics, not power analysis or empirical TFF frequencies.
- Phase 387's features, 0.80 threshold, 20/40 training and 30/100 evaluation event gates, 20-session outcomes, chronological rules, block bootstrap/HAC and kill rules remain unchanged. The first 52 warm-up reports have no valid percentile of their own and are not counted as complete-case high/non-high rows for paired baseline/augmented training.
- **SEC Form 144:** latest schedule run [43709012759](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43709012759) remains successful; both jobs passed, offline tests 15/15, receipt 2026-11-15 11:28:22 UTC, 55 feed observations, zero new entries/accessions/events and no detected feed-window gap; artifact [14159294388](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43709012759/artifacts/14159294388). No later schedule event appears in the latest 100 runs through 17:34 UTC. Do not manually dispatch or duplicate polling.
- **CFTC TFF:** latest run [43525140200](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43525140200) remains a push/bootstrap, not a scheduled prospective capture: 11/11 tests, 3,035 historical warm-up rows, zero signal-eligible historical rows; artifact [14084802705](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43525140200/artifacts/14084802705). Official next release: Monday 2026-11-16 20:30 UTC; Phase 384 poll expected at 22:15 UTC. Keep Phase 387 weekly-only until actual TFF report dates prove a cadence change.
- **FINRA Phase 20C:** still blocked at 328/329 valid price histories. ORATS/Cboe remain conditional feasibility candidates; no source or signal admitted.
- No CFTC historical rows were used in Phase 420; no forward-return, alpha, OOS, bootstrap, LOO or holdout test was run. `F80_TOP20_PARTIAL50_BASELINE_C20`, universe, parameters, holdout, capital, exposure and production remain unchanged. No data purchase, vendor contact, credential change or workflow modification.

---

## Current operational status — 2026-11-15 16:32 UTC

- Mainline Phase 419 report committed as `3cf7910553a3b6892c45d51147e1568667420fc9`; see `research/PHASE419_CFTC_TFF_PREREGISTERED_EVENT_COUNT_FEASIBILITY_2026-11-15.md`.
- Rechecked latest 100 Actions runs (7,658 total reported), all 12 schedule-filtered runs, latest SEC/CFTC/Phase 411 jobs, logs and artifacts, 217-file repository tree, 87 research entries, 261 branches across three pages and 56 open PRs. Latest 100 runs: 62 success, 37 failure, 1 cancelled. Explicit queued/in-progress/waiting/requested queries all returned zero. No workflow was started or rerun.
- **Phase 419 — CFTC Phase 387 event-count feasibility:** under an idealized IID continuous rank reference, the fixed >=0.80 percentile state has probability 11/53 = 20.7547%. The preregistered training gate of >=20 high events has only 0.26% probability at 52 observations, ~90.6% at 122 and ~95.1% at 130. The evaluation gate of >=30 high events has ~62.2% probability at 150 observations, ~90.0% at 175 and ~95.0% at 185. The 40/100 non-high gates are not binding under this reference. An indicative weekly path is about 301 reports (~5.8 years) for 90% event-count planning, including 20-session outcome maturation. This is a sample-count feasibility calculation, not empirical frequency, power analysis or a reason to change the preregistration.
- **SEC Form 144:** latest scheduled run [43709012759](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43709012759) remains successful. Both jobs passed; offline tests 15/15; live receipt 2026-11-15 11:28:22 UTC; 55 feed observations, zero new accessions/events, no detected feed-window gap; artifact [14159294388](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43709012759/artifacts/14159294388). No later schedule run is visible. Do not manually dispatch or duplicate polling; the first-seen clock remains interval-censored.
- **CFTC TFF:** Phase 384 remains on weekday 22:15 UTC. Next official release is Monday 2026-11-16 20:30 UTC (report date 2026-11-10); poll expected at 22:15 UTC. Latest run [43525140200](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43525140200) is push/bootstrap, not scheduled: 3,035 historical warm-up rows, zero eligible. Keep Phase 387 weekly-only until actual TFF report dates prove a cadence change.
- **FINRA Phase 20C:** remains blocked at 328/329 valid price histories; Massive remains conditional only. No subscription or data request.
- **Options:** ORATS 325/328 (99.09%) remains a one-date descriptive, denominator-corrected sample reach only; Cboe Open-Close 2025-03-28 is a 20% contract sample, not full-universe coverage. No options source or signal admitted.
- No forward-return, alpha, OOS, bootstrap, LOO or holdout test. `F80_TOP20_PARTIAL50_BASELINE_C20`, universe, parameters, holdout, capital, exposure and production remain unchanged.

---

## Current operational status — 2026-11-15 14:06 UTC

- Mainline Phase 418 report committed as `a2e8f9db01f115a11ac361a288e5b013109c305b`; see `research/PHASE418_OPTIONS_SAMPLE_HISTORICAL_DENOMINATOR_AND_COVERAGE_CORRECTION_2026-11-15.md`.
- Rechecked latest 100 Actions runs (7,658 total reported), 56 open PRs, branch search, relevant jobs/logs/artifacts, and Phases 414–417 research files. Latest 100 runs contain 62 successes, 37 failures and 1 cancellation; zero queued and zero in-progress at 14:06 UTC. No new workflow was started.
- **Phase 418 — historical options denominator correction:** ORATS 2024-01-03 raw sample (716,822 rows; 5,787 underlyings) had 324/335 current diagnostic tickers in Phase 417. Seven current symbols (ALAB, LOT, RDDT, DJT, GEV, WAY, TEM) did not begin public trading under those symbols until after the sample date. XYZ was not yet the ticker: Block traded as SQ and the retained ORATS coverage CSV has SQ with 599 rows. Corrected descriptive current-symbol reach is therefore 325/328 = 99.09%, not 96.72%; AMTD/HAPN/TELFY remain unresolved. This remains a one-date descriptive reconciliation, not historical F80 membership/optionability/PIT coverage.
- **Cboe Open-Close:** 2025-03-28 public sample is explicitly 20% of contract rows. Its 288/335 ticker reach is sample reach only, not full-universe coverage. Phase 355 arithmetic PASS remains one C1 sample only. Phase 356 regime matrix is documentation-only: candidate historical volume scaling, OI timing and session breaks are not numerically validated; participant-side scaling, exact first receipt and correction vintages remain unproven. Do not apply transforms or build signals from the matrix alone.
- **SEC Form 144:** latest scheduled run [43709012759](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43709012759) remains the latest schedule event; both jobs passed. Live receipt 2026-11-15 11:28:22 UTC, 55 feed observations, zero new accessions/events/candidate matches/XML resolutions, no detected feed-window gap, and zero eligible observations. No later schedule event is visible by 14:06 UTC; do not dispatch manually or duplicate polling.
- **CFTC TFF:** Phase 384 remains on weekday 22:15 UTC schedule; next expected prospective capture Monday 2026-11-16 22:15 UTC after the official 20:30 UTC release. Keep weekly semantics until prospective report-date/first-receipt observations prove a cadence change.
- **FINRA Phase 20C:** remains blocked at 328/329 valid price histories (AVB, EA, EQR, LPRO, ROKU, WBD, WBS). Massive remains conditional; no subscription or data request.
- No options source admitted to alpha; no forward-return/OOS/bootstrap/LOO/holdout test. `F80_TOP20_PARTIAL50_BASELINE_C20`, universe, parameters, holdout, capital, exposure and production remain unchanged.

---

## Current operational status — 2026-11-15 13:25 UTC

- Main HEAD before Phase 417 reconciliation: `46c9cf1362da93c8beab5af802c5d4232542d342`; Phase 417 report commit: `83a63169e0d592dcc3c335edc2522260cd86a1da`.
- Rechecked latest 100 Actions runs (7,658 total reported), 56 open PRs, branch-search pages, latest SEC jobs/log/artifact and the options source reports. Latest 100 runs contain 62 successes, 37 failures and 1 cancellation; zero queued and zero in-progress runs at 13:25 UTC.
- **Options evidence reconciliation (Phase 417):** clarified that Phase 416's "no Cboe sample bytes" applies to Cboe Option Trades, not the previously parsed Cboe Open-Close sample. Cboe Open-Close C1 EOD sample (2025-03-28, 20% sample) had 23,179 rows, 288/335 current diagnostic tickers (85.97%), 100% required-field completeness, and exact participant-bucket sum reconciliation on all rows. ORATS Near-EOD sample (2024-01-03) had 716,822 rows, 5,787 underlyings and 324/335 current diagnostic tickers (96.72%), with core schema passed. Both are one-date feasibility observations only; neither passes historical PIT F80 coverage, delisted/expired continuity, adjusted-deliverable, first-receipt/vintage or business-license gates. OCC Volume Query remains recent-only (24-month retention). TradeFlow remains the conditional signed-flow candidate; no source or signal admitted. Full report: `research/PHASE417_OPTIONS_SAMPLE_EVIDENCE_RECONCILIATION_AND_PILOT_ORDER_2026-11-15.md`.
- **SEC Form 144:** latest schedule run [43709012759](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43709012759) passed both jobs and 15/15 offline tests. Artifact [14159294388](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43709012759/artifacts/14159294388), SHA-256 `29f3d2b6ddcd78b7a7f46fdf86a534beedcc4c78f2e965da4a187a514b80c442`, contains 55 feed observations (50 Form 144 + 5 Form 144/A), zero new accessions/events/candidate matches/XML resolutions, and no detected feed-window gap. Persistent state: four successful polls. The 12:37 UTC schedule slot was not visible by 13:25 UTC; treat as not observed, not proof of deactivation. Do not dispatch manually or edit cron.
- **CFTC TFF:** Phase 384 remains scheduled weekdays at 22:15 UTC. Next expected capture is Monday 2026-11-16 at 22:15 UTC, after the official 20:30 UTC release. No Sunday run was due; historical baseline remains signal-ineligible.
- **FINRA Phase 20C:** still blocked at 328/329 valid price histories (AVB, EA, EQR, LPRO, ROKU, WBD, WBS). Massive remains conditional; no subscription/data request or provider mixing.
- No forward-return/alpha/OOS/bootstrap/LOO/holdout test was run. `F80_TOP20_PARTIAL50_BASELINE_C20`, universe, parameters, holdout, capital, exposure and production remain unchanged.

---

## Current operational status — 2026-11-15 12:44 UTC

- Main HEAD before Phase 416 report: `01d85972cc1551ab3983d3cc87f620aae16b35ef`. Rechecked latest 100 Actions runs, latest 20 run records, first 100 branch records, Phase 416 branch search, all 63 workflow files, 56 open PRs, relevant workflows, jobs, logs and artifacts. No run was queued or in progress at 12:44 UTC; no Phase 416 branch existed.
- **SEC Form 144:** latest scheduled run [43709012759](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43709012759) passed both jobs and 15/15 offline tests. Live log/artefact show 50 Form 144 + 5 Form 144/A entries, 55 feed observations, zero new accessions/events/candidate matches/XML resolutions, and no detected feed-window gap. Receipt 2026-11-15 11:28:22 UTC; artifact [14159294388](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43709012759/artifacts/14159294388), SHA-256 `29f3d2b6ddcd78b7a7f46fdf86a534beedcc4c78f2e965da4a187a514b80c442`. The configured 12:37 UTC slot was not visible by 12:44 UTC; treat as not yet observed, not a confirmed missed/disabled trigger. Do not manually dispatch or duplicate.
- **CFTC TFF:** Phase 384 remains scheduled weekdays at 22:15 UTC. No Sunday slot was due. Next expected capture: Monday 2026-11-16 22:15 UTC, after the delayed 20:30 UTC release. Keep weekly feature semantics until prospective TFF dates/first receipts establish any cadence change.
- **FINRA Phase 20C:** remains blocked at 328/329 valid histories (AVB, EA, EQR, LPRO, ROKU, WBD, WBS); Massive is conditional only. No vendor subscription or data request.
- **Options Phase 416:** Cboe Option Trades product page says January 2012 while Cboe FAQ says January 2010. Use 2012 conservatively until reconciled. Cboe Open-Close offers capacity × buy/sell × open/close but only on four Cboe venues; Customer includes institutional clients and Professional Customer is a proxy, not beneficial-owner identity. No sample bytes obtained. Full audit: `research/PHASE416_CBOE_OPTION_TRADES_ARCHIVE_FLOOR_AND_OPENCLOSE_PARTICIPANT_PROXY_AUDIT_2026-11-15.md`.
- No source/signal admitted; no return, alpha, OOS, bootstrap, LOO or holdout test. `F80_TOP20_PARTIAL50_BASELINE_C20`, universe, parameters, holdout, capital, exposure and production remain unchanged.

## Current operational status — 2026-11-15 11:42 UTC

- Main HEAD before this status update includes Phase 415 report commit `faf35b9a5ecdc19f9c20d2e778fe9c772fc3b3db`. Rechecked the latest 100 Actions runs, first 100 branch records, 56 open PRs, 63 workflow files, capture workflows, jobs, logs, artifacts and persistent research ledgers. No run was queued, waiting or in progress.
- **SEC Form 144:** second genuine scheduled run [43709012759](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43709012759) completed successfully. Offline and live jobs passed; offline regression 15/15. Artifact [14159294388](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43709012759/artifacts/14159294388), SHA-256 `29f3d2b6ddcd78b7a7f46fdf86a534beedcc4c78f2e965da4a187a514b80c442`, reports 50 Form 144 + 5 Form 144/A entries, 55 observations appended, zero new accessions/events/candidate matches/XML resolutions and no feed-window gap. Persistent state is poll_count=4, last run 43709012759, receipt 2026-11-15 11:28:22 UTC. The feed-observation ledger has 110 rows across the two scheduled polls; events.csv remains 52 baseline-only rows, all first seen in bootstrap 43639113589 and all signal-ineligible.
- Two Phase 403 schedule events are now visible in the latest 100 runs (43670461605 and 43709012759), separated by 8h26m20s between successful receipts. Both run timestamps differ from the configured :37 minute. The trigger is enabled and has succeeded twice, but hourly delivery is not established. No manual dispatch, duplicate poll or speculative cron edit.
- **CFTC TFF:** Phase 384 remains on the existing weekday 22:15 UTC schedule; no schedule run occurred on Sunday. The current official CFTC calendar lists Monday 2026-11-16 as a delayed 3:30 p.m. ET / 20:30 UTC release; next expected Phase 384 poll is 22:15 UTC. Keep TFF weekly semantics until prospective TFF report dates and receipt timestamps establish any semiweekly transition. Official calendar: https://www.cftc.gov/MarketReports/CommitmentsofTraders/ReleaseSchedule/index.htm.
- **FINRA Phase 20C:** remains blocked at 328/329 valid histories (AVB, EA, EQR, LPRO, ROKU, WBD, WBS). Massive remains a conditional price-provider candidate only; no subscription, API key, data request or vendor contact.
- Options, SEC Form 4, 13D/G, FINRA short-flow/short-interest and off-exchange research remain at their existing feasibility/PIT/identity gates. No new source or signal admitted.
- No forward-return, alpha, OOS, bootstrap, LOO or holdout test. `F80_TOP20_PARTIAL50_BASELINE_C20`, universe, parameters, holdout, capital, exposure and production remain unchanged.
- Full audit: `research/PHASE415_SEC_FORM144_SECOND_SCHEDULED_POLL_RECHECK_2026-11-15.md`.

## Current operational status — 2026-11-15 10:15 UTC

- Main HEAD before Phase 414: `13363ee35563bd578da5f70e2fc64efcad6be458`. Inspected latest 100 Actions runs, first 100 branch records, 56 open PRs, current research directory and relevant workflows. No queued/in-progress run; no Phase 414 branch or PR existed. Research report committed directly to main; no code or workflow changed.
- **SEC Form 144:** latest schedule event in the latest 100 runs remains [43670461605](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43670461605). Both jobs succeeded; 15/15 offline tests passed; 55 feed observations appended, zero new accessions/events, zero eligible observations, no detected feed-window gap. Last poll receipt 2026-11-15 03:02:02Z. No later schedule event appeared by 10:15Z. This is a delivery gap, not proof the workflow is disabled. Do not manually dispatch or duplicate polling.
- **CFTC TFF:** Phase 384 remains on the weekday 22:15 UTC schedule. Last run [43525140200](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43525140200) is push/bootstrap only: 3,035 historical warm-up rows, zero signal-eligible historical rows. Next expected scheduled capture is Monday 2026-11-16 22:15 UTC, after the official 20:30 UTC release.
- **FINRA Phase 20C:** Phase 414 ranks Massive Stocks Advanced as the strongest documented candidate for an authorized exact-universe trial; Norgate Platinum is the strongest independent cross-check; EODHD is a lower-cost but less complete delisted/corporate-action candidate; Tiingo remains unadmitted pending delisted coverage proof. No API key, data purchase, vendor contact or data request occurred. Exact 329/335 coverage remains unverified; Phase 20C is still blocked at 328/329 valid histories.
- SEC 13D/G parent retrieval remains blocked pending `SEC_USER_AGENT` contact secret. Open draft PRs remain stacked research backlog, not merge approval.
- No new signal admitted; no forward-return/alpha/OOS/bootstrap/LOO/holdout test run; `F80_TOP20_PARTIAL50_BASELINE_C20`, universe, parameters, capital, exposure and production remain unchanged.

## Phase 414 — FINRA price-provider candidate audit (2026-11-15)

- Added `research/PHASE414_FINRA_PRICE_PROVIDER_CANDIDATE_AUDIT_2026-11-15.md`. Massive Stocks Advanced is the primary conditional candidate because official documentation exposes listed US daily bars back to 2003-09-10 and effective-dated active/inactive ticker lists. Its security-master and corporate-action limitations are material: no vendor-as-known historical vintages, no permanent identifier across every security change, older identifiers/type/exchange fields can be blank, and daily bars are not a complete total-return series without explicit dividend treatment.
- Massive pricing is $199/month for individual use only. Norgate Platinum lists $630/year, daily history back to 1990, selected delisted securities and historical index constituents, but uses a local Windows workflow and its trial is limited to two years. EODHD lists $19.99/month personal EOD access and delisted EOD histories, but pre-2018 delisted names are documented as EOD-only. Tiingo's pricing page does not establish delisted completeness.
- Decision: no provider admitted until all 335 diagnostic symbols, seven missing names, delisted/predecessor identities, >=220 daily observations per required symbol, OHLC corporate-action adjustment and independent price concordance pass. No subscription, key, vendor contact or data request. No return test.

## Current operational status — 2026-11-15 07:10 UTC

- Main HEAD before the Phase 412 note was `1a168ca7914907356bba975dc32c76f480110e4d`; Phase 412 report commit is `9376420fb03eebf6742b1d330022da54e9efe9c1`. PRs #87 (Phase 410), #88 (Phase 411) and #89 (Phase 409 consolidation) remain merged. Latest Phase 411 PR regression [43681298839](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43681298839) passed 17/17 tests; it produced no artifact and made no CFTC request. The latest 100 runs, branches, open PRs and recent commits were inspected; explicit Actions queries returned zero queued and zero in-progress runs at 2026-11-15 07:06 UTC.
- **SEC Form 144:** workflow remains on main with `37 * * * *` and serialized concurrency. Latest actual scheduled run is [43670461605](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43670461605): both offline and live-capture jobs succeeded; artifact [14143174642](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43670461605/artifacts/14143174642). The live log confirms 55 feed observations appended (50 Form 144 + 5 Form 144/A), zero new accessions/events, zero eligible research observations, and no detected feed-window gap. Persistent state is poll_count=3, last successful poll 2026-11-15 03:02:02Z, with 52/52 acceptance reconciliations. Acceptance is not first-public-receipt certification; all events remain signal-ineligible.
- No later SEC schedule run is visible through 2026-11-15 07:06 UTC despite the subsequent hourly :37 slots; Actions reports zero queued and zero in-progress runs. The successful schedule run proves the workflow is enabled, but hourly delivery remains best-effort and later slots are not evidenced. Do not manually dispatch or duplicate polling; continue to use actual poll receipt timestamps only.
- **CFTC TFF:** mainline Phase 384 workflow is present with weekday `15 22 * * 1-5` (22:15 UTC). Mainline state remains the non-eligible push baseline from 2026-11-13 23:03:38Z: 3,035 rows across four contracts, historical rows are feature warm-up only. Run [43525140200](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43525140200) was the activation-branch push/bootstrap before PR #60 merged, not a scheduled capture. No weekday scheduled slot was due over the weekend. The next scheduled capture is Monday 2026-11-16 22:15 UTC, after the official calendar's 20:30 UTC release; only a real scheduled first receipt can create a prospective observation.
- **CFTC cadence:** Phase 411 is merged via PR #88 (merge commit `58f644f3984b7a254a6d1e2e1f04e10247e6a2e8`). The CFTC announcement is a plan; the official calendar/TFF dataset had not demonstrated a semiweekly TFF regime as of this audit. Keep weekly features suppressed unless actual TFF report-date/first-receipt observations establish the new cadence. Do not stitch weekly and semiweekly samples.
- **CFTC BPR:** Phase 410 merged via PR #87 (`4dc4a396d68671ea84e23c70e5f3cb2b56a567cd`). BPR is not admitted as standalone alpha: monthly, only 25 months retained, aggregated bank categories, no bank-level identity. Retain only a possible low-frequency macro cross-check.
- **Source priorities:** Phase 392 confirms FINRA ATS is venue/firm concentration, not investor identity, and OptionMetrics IvyDB TradeFlow is the primary conditional signed-flow candidate; its PIT/version/licensing/universe gates remain open. Cboe Option Trades is an independent raw OPRA/NBBO validation candidate; Open-Close is complementary; neither has been admitted. Phase 373's detailed Cboe source ranking remains in draft PR #48 and is not merged.
- **Insider identity:** Phase 346 found the legacy Form 4 HTML bridge too sparse for a universal security master (only one clean same-row class/exchange anchor group in its purposive sample); do not use it as a universal identity bridge. SEC 13D/G parent retrieval remains stopped pending the repository secret `SEC_USER_AGENT` with a monitored contact email.
- Open draft PRs remain a research backlog, not approval to merge stacked branches. In particular PR #59 is based on the unfinished Phase 383 branch; PR #60 is the separately merged mainline activation. Do not treat PR #59 as the live capture workflow.
- No new signal admitted; no forward-return/alpha/OOS/bootstrap/LOO/holdout test run; `F80_TOP20_PARTIAL50_BASELINE_C20`, universe, parameters, capital, exposure and production remain unchanged.

## Phase 412 — FINRA Phase 20C price-provider access and fallback recheck (2026-11-15)

- Phase 372 next-session-open retest run [43481200906](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43481200906) passed seven offline tests, then stopped before any return calculation because the fixed universe had 328/329 valid price histories; unresolved symbols: AVB, EA, EQR, LPRO, ROKU, WBD and WBS. This is a data-completeness failure, not a negative signal result. No pseudo-OOS or holdout result was produced.
- Phase 381 run [43500356535](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43500356535) and metadata artifact [14073108228](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43500356535/artifacts/14073108228) were re-inspected. Yahoo query1/query2 returned 2,514 rows for each control and zero for the seven unresolved symbols. Stooq returned no parseable CSV, but Phase 381 did not provide an API key; this does not establish missing historical coverage. Nasdaq's undocumented quote/historical endpoint returned HTTP 200 with empty rows for all 11 symbols, including controls. No alternative met the >=220-row rule and no return-concordance comparison was possible.
- Current external contract recheck: Stooq's third-party machine-readable Q API specification indicates a CAPTCHA-gated API key; Nasdaq's first-party Data Link Bars API is a subscriber route advertising 10+ years of U.S. equity history. Neither is admitted as a free unauthenticated fallback. No key, vendor account, trial, purchase, vendor contact or license acceptance occurred.
- Decision: retain the original universe and 329-valid-history gate; do not mix providers, drop symbols or impute. Phase 20C remains blocked pending one approved price source with complete daily OHLC/adjusted prices, effective-dated identity, delisted/predecessor coverage and corporate-action treatment for the exact 2016-10-24 to 2026-10-24 window. Report: `research/PHASE412_FINRA_PRICE_PROVIDER_ACCESS_AND_PHASE20C_BLOCKER_2026-11-15.md`.
- No forward returns, alpha, OOS, bootstrap, LOO or holdout test was run. F80, holdout, universe, capital, exposure and production remain unchanged.

## Phase 410 — CFTC Bank Participation Report feasibility (2026-11-15)

- Official CFTC audit finds BPR is monthly (positions normally first Tuesday, published first Friday after 3:30 p.m. ET) and the CFTC retains only the latest 25 months. The November 2026 report is dated 2026-11-03 and released 2026-11-06. Current archive index exposes 25 monthly vintages from November 2024 through November 2026.
- BPR aggregates only U.S. Banks and Non-U.S. Banks in markets with at least five reportable banks; category counts are suppressed when a category has fewer than four. CFTC Form 40 business-purpose classifications are not beneficial-owner identities. Gross-options positions are not delta-adjusted.
- November 2026 includes E-mini S&P 500, Nasdaq Mini, Russell E-mini and E-mini VIX futures, so a macro-regime cross-check is plausible. It does not provide issuer-level equity coverage. The 25-month / monthly sample is inadequate for a robust historical chronological OOS, bootstrap/LOO and holdout study.
- Decision: do not admit BPR as standalone alpha or stock-selection source; retain only a possible prospective low-frequency macro cross-check versus TFF/LTM/F80. No BPR capture workflow yet; no data downloaded, no return tests, no signal admission. F80, holdout, universe, capital, exposure and production unchanged. See `research/PHASE410_CFTC_BANK_PARTICIPATION_REPORT_FEASIBILITY_2026-11-15.md`.
- Official sources: https://www.cftc.gov/MarketReports/BankParticipationReports/ExplanatoryNotes/index.htm ; https://www.cftc.gov/MarketReports/BankParticipationReports/ReleaseSchedule/index.htm ; https://www.cftc.gov/MarketReports/BankParticipation/deanov26f.

## Phase 404 — SEC Form 144 cross-feed provenance integrity (2026-11-14)

- Audited the Phase 403 bootstrap's 55 feed entries (50 in type=144, five in type=144/A), which yielded 52 unique accessions and three cross-feed overlaps. All 52 unique event rows were captured and XML-resolved, but none retained more than one `feed_names` value: the shared accession set caused the second feed observation to be skipped after the first feed processed the accession. The three overlaps were 0001628280-26-073919, 0001950047-26-011100 and 0001950047-26-011101. This is provenance loss, not missing filing events.
- Phase 404 adds an accession-to-feed map, per-feed new-entry counts and a separate append-only `research/data/sec_form144_first_seen/feed_observations.csv` ledger keyed idempotently by (poll_run_id, feed_name, accession), retaining each feed's raw SHA-256, feed timestamp, URL, archive-path CIK and response-receipt time. The existing `events.csv` first-seen rows are not rewritten. New event rows retain all feed names; overlapping feed observations are no longer silently lost.
- At audit time, mainline state still has only two bootstrap polls (last 2026-11-14 20:48:22Z); no scheduled prospective interval has yet been recorded. The 52 bootstrap events remain research-ineligible. The next scheduled poll is expected at 21:17Z, subject to Actions delay.
- Added two offline regressions for cross-feed provenance and same-run idempotency; all existing PIT/gap/no-signal tests remain. No SEC network calls or return tests in CI. No signal, F80, production, capital, exposure or holdout change. See research/PHASE404_SEC_FORM144_CROSS_FEED_PROVENANCE_AUDIT_2026-11-14.md.
## Phase 403 — SEC Form 144 / 144-A prospective first-seen capture (2026-11-14)

- PR #80 merged to main at 2026-11-14 20:50:18Z; merge commit e9e5628e8b3c88da4cf22a9cbdb51da19fa63f9a. Added an hourly prospective poll of the official SEC Latest Filings Atom feeds filtered separately to Form 144 and 144/A. Initial bootstrap run 43639113589 completed successfully after correcting module invocation. It captured 52 unique accessions: 50 returned by the type=144 feed, five by type=144/A, with three overlapping. The 144 feed contained 47 Form 144 and three Form 144/A; the dedicated 144/A feed added two unique accessions.
- XML parsing succeeded for 52/52. Issuer CIK, issuer name, filer CIK and seller name were present for 52/52. Five issuer CIKs matched the frozen 290-CIK Phase 401 current-candidate manifest. This is diagnostic only; the manifest is not an effective-dated historical F80 security master.
- The requested feed count was 100, but the first live 144 response returned 50. Phase 403 now uses 50 as a conservative observed full-window threshold: if a 50-entry feed omits the previous latest accession, a possible coverage gap is flagged and the first-seen interval lower bound is suppressed. This is an observed response size, not a proven permanent SEC cap.
- The second bootstrap poll 43639405055 found no new accessions, found each previous latest accession still present, and flagged no feed-window gap. The 52 initial events retain INITIAL_BASELINE_NO_LOWER_BOUND and research_observation_eligible=false; bootstrap first-seen times are not prospective latency observations.
- Separate append-only acceptance_reconciliation.csv enrichment recovered SEC filing-detail Accepted timestamps for 52/52 accessions. Atom feed updated equaled SEC Accepted to the exact second for all 52/52; zero unresolved rows and zero negative timing anomalies. This validates feed updated as an acceptance-time mirror in this sample only, not as proof of first-public availability.
- The initial bootstrap receipt upper bound was 68,509–162,662 seconds after acceptance (median 83,007 seconds), reflecting a weekend baseline of older filings. These lags are not a publication-latency estimate. The exact first-public-receipt time remains uncertified.
- The first live bootstrap artifact is run 43639113589, artifact 14130762803. The corrected acceptance reconciliation artifact is run 43639405055, artifact 14130779748. Offline regressions passed 13/13 on run 43639405055. A prior test failure was corrected by aligning the gap threshold test to the observed 50-entry feed window.
- Hourly workflow is scheduled at minute 17 UTC. First-seen rows are append-only; acceptance enrichment is a separate accession-keyed table. Feed path CIK, issuer CIK and filer CIK remain separate. No corrected identity is backdated.
- Every captured event has signal_eligible=false, public_availability_certified=false and same_day_intraday_use_authorized=false. No forward returns, alpha, OOS, bootstrap, LOO or holdout tests were run. No feature admitted to F80/LTM; no production, capital, exposure or universe change.
- Promotion gate remains closed pending a longer prospective record, effective-dated historical F80/security identity, complete amendment lineage and price/corporate-action coverage. Conservative next-regular-session use remains unchanged.

## Phase 398 — Form 144/A amendment lineage and tranche-level security resolution (2026-11-14)

- Offline re-audit of Phase 67 artifact 13334881835 (ZIP SHA-256 939d5564b14ce0f41df23a2c9ab681977cfde141cd0ea2b3c1213b1c5bfaf613; issuer_event_raw.csv SHA-256 fd20e338bd3624e7c1e85c39ab911f9fd5d1d78e8a20ed185e42db299a868b20). Of 196 Form 144/A amendments, 193 parent records are in the candidate issuer-event panel, two parent accessions exist in the broader 14-quarter census but not the candidate panel, and one parent is outside/missing from that census. The 193 matched parents comprise 188 Form 144 and five Form 144/A records. Within those 193 matched pairs there are zero parent-date inversions, zero issuer/filer CIK mismatches and zero cycles. The two external parents are 0001318751-23-000002 (General Mills child 0001318751-23-000003) and 0001959173-23-003484 (Baker Hughes child 0001959173-23-003500); the latter child says issuer name and SEC file number were corrected. Their original payloads remain unrecovered, so issuer identity must be versioned and no CIK invariance is assumed for those external links.
- Only 106/193 matched amendments show no change across the audited tranche fields; 87 change at least one audited field. Numeric changes are aggregated by canonical security class. Overlapping counts: proposed units 44, proposed value 59, outstanding denominator 19, approximate sale date 18, broker 20, exchange 12, tranche count 3, security-class set 6. Four amendment chains reach a second amendment level in-panel. Form 144/A must be stored as a version of the original proposed-sale order, with each version known only from its own filing date; never count it as an independent new sale or backdate revised quantities/values.
- Of 291 ambiguous ticker rows, 290 are Zillow Group (CIK 0001617640) Z/ZG cases and one is an AMT/ASTS filer-versus-issuer case. Zillow: 275 Class-C-only rows, eight dual Class-A/Class-C rows and seven generic Common rows. Across 298 Zillow tranches, 283 Class C map to Z, eight Class A map to ZG, and seven generic Common remain unresolved. The single ASTS case has XML issuer CIK 0001780312 and filer/seller CIK 0001053507; issuer-side CIK resolves the subject to ASTS, subject to the effective-dated crosswalk. The SEC 2023/2025 Zillow 10-Ks and ASTS 2023 10-K predate the relevant observations and document these ticker/class mappings.
- Current eCFR 17 CFR 230.144(h)(3) still requires Form 144 concurrent with broker-order placement or direct market-maker execution. SEC Release 33-11159 extends EDGAR filing hours to 10 p.m.; it does not replace the concurrent requirement with a two-business-day deadline. Keep the conservative next-regular-session-after-filing-date daily clock; no accepted timestamp or first-public-receipt ledger exists in the Phase 67 panel.
- Decision: tranche/version-grain panel; preserve seven generic Zillow classes unresolved; recover the two broader-census parents and the one missing/out-of-census parent before use; retain Phase 397 validity masks. Historical F80 membership, complete issuer/security identity, predecessor/delisted coverage and corporate actions remain blockers. No forward returns, alpha/OOS/bootstrap/LOO/holdout test; no signal admitted; F80/production unchanged. See research/PHASE398_FORM144_AMENDMENT_LINEAGE_AND_TRANCHE_RESOLUTION_2026-11-14.md.

## Phase 397 — Form 144 PIT clock and event-payload integrity (2026-11-14)

- Offline audit of Phase 67 run 41828179718 / artifact 13334881835 (ZIP SHA-256 939d5564b14ce0f41df23a2c9ab681977cfde141cd0ea2b3c1213b1c5bfaf613; issuer_event_raw.csv SHA-256 fd20e338bd3624e7c1e85c39ab911f9fd5d1d78e8a20ed185e42db299a868b20). The 21,634-row panel contains 21,438 Form 144 originals and 196 144/A amendments.
- 168/21,634 notice_date values differ from SEC filing_date (141 earlier, 27 later); notice_date is rejected as a PIT clock. The Phase 67 CSV contains no accepted timestamp. SEC guidance supports a conservative next-regular-session-after-filing-date daily clock for Form 144/144-A, including filings submitted 5:30–10 p.m. ET; no intraday or same-day use is authorized because exact first public receipt is not recorded.
- Found 291 multi-candidate ticker rows (290 Z/ZG, one AMT/ASTS filer-versus-issuer case), 188 multi-tranche events, two zero/invalid proposed-unit rows, three zero/invalid proposed-value rows, seven zero/invalid shares-outstanding rows, and one 144/A parent reference not found in the 14-quarter census. Use tranche-level security-class mapping and explicit validity masks.
- Form 144 is treated only as a selective proposed insider-supply/order hypothesis, not a confirmed execution or “smart money” label. Historical F80 membership, security-class/ticker mapping, delisted/predecessor coverage and full amendment lineage remain blocking gates. No returns, alpha, OOS, bootstrap, LOO or holdout test; no purchase or SEC crawl; F80/production unchanged.
- Reproducible offline audit script, 3 unit tests and aggregate summary are in the Phase 397 report. See research/PHASE397_FORM144_PIT_CLOCK_AND_EVENT_INTEGRITY_2026-11-14.md.

# Current Smart Money Research State — 2026-11-14

## Phase 396 — CFTC TFF cadence implementation recheck (2026-11-14)

- Fresh official-page recheck confirms the CFTC's 2026-10-27 release 9316-26 is a plan for semiweekly COT by year-end, not proof that the TFF Futures Only Socrata dataset has transitioned. The COT landing page still describes Tuesday data / generally Friday release and still says once weekly; the 2026 release calendar lists 2026-11-16 as the next holiday-delayed release. The landing page displays reports dated 2026-11-03; the TFF data-hub page says last updated 2026-11-06. No second weekly TFF report date has been observed. Sources: https://www.cftc.gov/PressRoom/PressReleases/9316-26 ; https://www.cftc.gov/MarketReports/CommitmentsofTraders/index.htm ; https://www.cftc.gov/MarketReports/CommitmentsofTraders/ReleaseSchedule/index.htm ; https://publicreportinghub.cftc.gov/Commitments-of-Traders/TFF-Futures-Only/gpe5-46if.
- Run 43525140200 was a push-baseline run, not a scheduled prospective poll. The mainline state still has `last_capture_mode=branch_push_baseline`, latest report date 2026-11-03, and only baseline_manifest.json / historical_backfill.csv / state.json; no prospective events ledger exists yet.
- Phase 384's weekday cron is 22:15 UTC. The first weekday scheduled poll after this audit is Monday 2026-11-16 at 22:15 UTC, after the official 3:30 p.m. ET release. A report first observed then is usable no earlier than the next regular NYSE session. The actual first-seen timestamp, not the public schedule, remains the pipeline knowledge clock.
- PR #72 is merged. Initial Phase 395 CI run 43582784605 failed from a test import-path/cwd error; corrected run 43582818511 passed all 16 tests. Both are offline-only; no live capture or artifact. Actions has zero queued/in-progress runs as of 2026-11-14 10:21 UTC.
- Phase 387 remains frozen weekly. No semiweekly stitching, historical-backfill warm-up, forward outcome, alpha/OOS/bootstrap/LOO/holdout test or signal admission. F80 and production unchanged. See `research/PHASE396_CFTC_TFF_CADENCE_IMPLEMENTATION_RECHECK_2026-11-14.md`.

## Phase 395 — CFTC semiweekly transition readiness and atomic-batch guard (2026-11-14)

- Official CFTC press release 9316-26 (2026-10-27) announces a move to twice-weekly COT publication by year-end: Monday positions on Wednesday and Wednesday positions on Friday, both at 3:30 p.m. ET. The current official release schedule still lists the weekly calendar; its next release is Monday 2026-11-16 at 3:30 p.m. ET for positions as of 2026-11-10. The specific TFF Futures Only Socrata dataset gpe5-46if has not yet demonstrated the transition; verify actual report dates prospectively. Sources: https://www.cftc.gov/PressRoom/PressReleases/9316-26 and https://www.cftc.gov/MarketReports/CommitmentsofTraders/ReleaseSchedule/index.htm.
- Phase 384 weekday polling at 22:15 UTC is after the 3:30 p.m. ET release in both standard and daylight time and can observe either future release day. The first-seen timestamp remains the actual pipeline observation, not an inferred publication time.
- Found and fixed an atomic-batch edge case: if one scheduled API response contains multiple previously unseen report dates for the same contract, all share one first-seen timestamp and must not be treated as sequential observations. The newest new report per contract is the only research_observation_eligible row; older same-batch rows are retained as same_batch_catchup and ineligible. Revisions/late arrivals remain ineligible; contracts are handled independently; hashes still advance append-only.
- Added three offline regression tests and a dedicated no-network Phase 395 workflow. Raw-only Phase 388 event payload policy is preserved.
- Phase 387 remains a frozen weekly preregistration. No weekly/semiweekly stitching, count reinterpretation, threshold/horizon/sample-size changes or semiweekly model is authorized. Any semiweekly study requires confirmed TFF cadence and a separate preregistration with economic-time windows and overlap-aware inference.
- No live capture, return/alpha/OOS/bootstrap/LOO/holdout test, vendor contact, purchase or production change. F80 remains frozen. See research/PHASE395_CFTC_SEMIWEEKLY_TRANSITION_READINESS_2026-11-14.md.

## Phase 394 — Nasdaq Data Link Equities 360 / Bars price feasibility (2026-11-14)

- Official Nasdaq Data Link documentation describes Equities 360 as a Premium/custom API with 16,000+ U.S. companies across Nasdaq, NYSE, NYSE American and regional listings, including pricing, reference data and corporate actions. Its product page shows overall history from January 1998; the price-specific Bars/Charting family is separately described as historical since 2008. Do not conflate the overall product history with the Bars start.
- This is a stronger conditional price-history candidate than the public Nasdaq quote endpoint closed in Phase 393, but no authenticated sample, account, trial, key, price quote or vendor contact has been used.
- Unknown/failing gates: explicit inactive/delisted coverage, effective-dated security identity, record-known/first-delivery and correction vintages, exact seven-symbol coverage, field-level corporate-action adjustment policy, business-use rights and price.
- Decision: documentation-only candidate; no Phase 20C fallback admitted. If a lawful sample becomes available, first audit the seven missing names plus positive and inactive/delisted controls. Keep the 335-name universe/window unchanged; no ticker deletion, imputation or provider splicing.
- Official sources: [Equities 360](https://data.nasdaq.com/databases/E360), [Nasdaq Data Link Bars overview](https://www.nasdaq.com/es-es/products/data/data-link/api), [Nasdaq Basic context](https://www.nasdaq.com/products/data/equities/nasdaq-basic). Nasdaq Basic is not the same historical product.
- No prices, forward returns, alpha/OOS/bootstrap/LOO or holdout tests. F80 and production unchanged.

## Phase 393 — FINRA Phase 20C Nasdaq public endpoint retest (2026-11-14)

- Hosted run [43573077044](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43573077044) passed all 6 unit tests and research-only controls; artifact [14105217368](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43573077044/artifacts/14105217368), SHA-256 `407e9b5b42567e317d27139a5a95c4d0766d0dab978481d7020907325858d712`.
- ISO date parameters produced valid history for AAPL/MSFT/NVDA (2,499 rows each, 2016-11-14 to 2026-10-23) with very high daily-return concordance to Yahoo on common dates. Nasdaq omitted the first 15 sessions in the fixed 2016-10-24 start window; price adjustment/corporate-action equivalence remains unproven.
- All seven missing names (AVB, EA, EQR, LPRO, ROKU, WBD, WBS) returned application-level `rCode=400 / Symbol not exists` and zero rows despite HTTP 200. This is a symbol-resolution failure, not evidence that the securities have no historical data.
- SPY was incorrectly queried with `assetclass=stocks`; treat it as an invalid ETF control, not as a stock endpoint failure. No ETF-class retest was run. Three equity controls succeeded, but the preregistered all-four control flag remained false.
- **Decision:** stop using this public Nasdaq quote-history endpoint as a Phase 20C fallback; do not repeat the same request. The ISO-date defect was contributory for supported controls but did not resolve any of the seven missing names. No prices persisted, no returns/alpha/fallback/holdout test, no universe or production changes. Phase 20C remains blocked at 328/329 valid price histories.
- Next price-source candidate for feasibility-only review: official Nasdaq Data Link Equities 360 / Bars. Nasdaq describes 16,000+ U.S. companies across Nasdaq/NYSE/NYSE American/regional listings, premium custom API, and Bars history from 2008. This does **not** establish inactive/delisted coverage, historical record-known PIT, or complete adjustment lineage; no account, trial, sample or purchase has been used. Official references: [Equities 360](https://data.nasdaq.com/databases/E360), [Nasdaq Data Link Bars overview](https://www.nasdaq.com/es-es/products/data/data-link/api). Treat as conditional paid-source candidate only.

## Phase 392 — FINRA ATS scope reconciliation and OptionMetrics TradeFlow lineage (2026-11-14)

- **Phase 385 latest rerun is complete, not in progress.** Run [43536490386](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43536490386), job 132311996238, completed successfully at 2026-11-14 05:40:14 UTC. It retrieved 209/209 T1 partitions, 10,917,933 full T1 rows across 2,292 pages, and 438,822 raw `ATS_W_SMBL` aggregate rows. All 209 partitions had one valid `initialPublishedDate`, all matched the documented 21/22-day NYSE calendar (186 at 21 days; 23 at 22 days), and each mapped to the first NYSE regular session strictly after publication. Artifact [14100393795](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43536490386/artifacts/14100393795), ZIP SHA-256 `3630ce815040a2487ebfc86369552f21da3ee1b58e235f169cd0f604cffc3a46`. The earlier run 43536354917 also passed. As of 2026-11-14 06:08 UTC, no Actions runs are queued or in progress.
- **PIT boundary remains explicit:** Phase 385 sets `intraday_first_receipt_certified=false`, `effective_dated_security_master_gate_passed=false`, and `historical_return_test_authorized=false`. This is a conservative date-level availability bound, not an exact receipt ledger and not an alpha admission.
- **Count-grain reconciliation:** Phase 385 counts raw `ATS_W_SMBL` product-grain rows (438,822; 432,828 with `lastUpdateDate == initialPublishedDate`; 5,994 updated later). Phase 375 counts unioned symbol-week groups after reconciling distinct CTS/UTP product rows (438,798 groups; 432,804 stable; 5,994 revised). The 24-row difference is consistent with the distinct grains and Phase 374's product-type consolidation logic; no row-level crosswalk was retained. Keep these denominators separate and do not describe them as a failed reconciliation.
- **FINRA semantic correction:** FINRA Rule 4552 requires each ATS to report its weekly equity volume/trade count and use a unique MPID; FINRA publishes the reported volume for each security for each ATS and week. Therefore the 38 MPID/CRD-derived keys in Phase 375 are ATS/firm reporting entities (venues), not customers, traders, beneficial owners or verified institutions. The HHI/top-share measures are **off-exchange ATS venue concentration**, not institutional-investor or “smart money” concentration. Reclassify FINRA T1 ATS as a market-structure/venue-concentration candidate. It may be investigated for liquidity, venue fragmentation or concentration hypotheses only after security identity, historical-universe and price/delisting gates pass. Official sources: FINRA [Rule 4552 overview in the OTC Transparency User Guide](https://www.finra.org/sites/default/files/OTC-transparency-website-user-guide.pdf) and [Weekly Summary API](https://developer.finra.org/docs/api-explorer/query_api-equity-weekly_summary).
- **OptionMetrics product lineage is now confirmed at the product-family level:** the official TradeFlow page states that TradeFlow is an evolution of IvyDB Signed Volume. The September 28, 2026 methodology paper documents four relational tables (`Signed_Volume`, `Trade_Conditions`, `Market_Structure`, `Signed_Exchange`) keyed by option symbol, security identifier and date. The new paper confirms five proprietary flow buckets (Retail 1–3; Institutional 1–2); Institutional 1 is contained within Institutional 2 and must not be added to it. Institutional 2 is specifically aggressive liquidity demand at/through the quote and excludes passive execution, midpoint prints, patient position-building and market-making. These are execution-style proxies, not beneficial-owner identities or total institutional participation. The paper's worked example is one SPY/FOMC session, not an independent accuracy or predictive validation.
- **Remaining TradeFlow gates:** current product lineage is clear, but exact field-level backward compatibility with the repository's earlier four-table schema, methodology/version vintages, historical first-delivery/correction ledger, business-use license, broad F80/inactive-underlying coverage and sample reconciliation remain unproven. The advertised January 2016 history is backfill; it is not proof the current TradeFlow classifier or fields were available in 2016. Treat pre-prospective history as retrospective research only unless vendor vintages establish otherwise. No vendor contact, trial, account, sample acquisition or purchase occurred. Official sources: [TradeFlow product page](https://optionmetrics.com/ivydb-tradeflow/), [TradeFlow methodology paper](https://optionmetrics.com/research/g-desimone-a-gupta-ivydb-tradeflow-a-framework-for-options-volume-classification-and-microstructure-analytics/), [TradeFlow brochure](https://optionmetrics.com/wp-content/uploads/2026/08/TradeFlow-Brochure-1-1.pdf).
- No return, alpha, OOS, bootstrap, LOO or holdout test was run. No signal is admitted; F80, production, universe, capital, exposure and parameters remain unchanged. See [Phase 392 report](research/PHASE392_FINRA_SCOPE_AND_OPTIONMETRICS_TRADEFLOW_LINEAGE_2026-11-14.md).

## Phase 391 — ThetaData / OPRA options PIT feasibility (2026-11-14)

- Official ThetaData v3 subscriptions now document options tick history from 2012-06-01 at Pro (2016-01-01 Standard), OPRA trade_quote, quote, OI, IV and trade Greeks. trade_quote can pair each OPRA trade with a quote timestamp strictly earlier than the trade via exclusive=true; requests are bounded to one month and require an expiration. This is a strong independent raw-OPRA reconstruction candidate, but no sample, F80 coverage, inactive/delisted coverage, contract-adjustment, correction-vintage or first-receipt audit has been run.
- ThetaData OI is normally reported around 06:30 ET and represents the previous trading day's close. Its generated EOD report is created at 17:15 ET; created is a generation timestamp, not a first-receipt ledger. No historical file may be treated as strict PIT without verified first receipt/correction vintages.
- Retail Pro is listed at $160/month for individual personal use only; commercial use is separate. No account, key, trial, contact or purchase occurred.
- OptionMetrics IvyDB Signed Volume's current official page confirms buyer-/seller-initiated daily volume, 5m/30m snapshots and EOD, with advertised history for every option since 2016. It remains the primary conditional signed-flow candidate, but the exact relationship to the repository's four-table TradeFlow schema must be verified; 2016 backfill is not proof of contemporaneous availability.
- Cboe Open-Close covers BZX/C1/C2/EDGX, not all OPRA; it provides capacity × buy/sell × open/close and has venue/date-specific OI and volume convention breaks. Keep it complementary, not a substitute for consolidated raw flow. Databento OPRA remains a shorter-history independent timestamp/coverage check from 2023.
- Decision: no options source is PIT-, universe- or alpha-admitted. See [Phase 391 report](research/PHASE391_THETADATA_OPRA_OPTIONS_PIT_FEASIBILITY_2026-11-14.md). No forward-return test, OOS, bootstrap, LOO or holdout use. F80 remains frozen.


## Phase 390 — FINRA security-master/public-source feasibility (2026-11-14)

- FINRA T1's 209-week date-level publication clock and Phase 375 revision-stable panel are necessary but not sufficient for returns research: the weekly symbol field is not a permanent listing/security ID.
- SEC's public ticker/CIK/exchange files are periodically updated EDGAR search associations, with no guarantee of accuracy/scope and no historical record-vintage clock.
- Massive All Tickers is a newly ranked secondary effective-date cross-check (historical-date endpoint from 2003-09-10, active/inactive records), but Massive explicitly says the historical list is not a copy of the record as known then; old records can have later last_updated_utc, identifiers are incomplete/variable, and free-plan reference history is only two years. It fails strict record-known PIT.
- Databento remains the best-documented two-clock candidate (ts_record / ts_effective, listing/security/issuer IDs); CRSP remains the preferred active/inactive return/delisting benchmark; Norgate remains a separate index-defined universe candidate. No vendor sample, contact, purchase or API-key use occurred.
- Decision: no ticker-only FINRA joins and no historical FINRA return test until permanent/effective-dated identity, historical eligibility, inactive prices and terminal/delisting returns pass. See [Phase 390 report](research/PHASE390_FINRA_PUBLIC_SECURITY_MASTER_FEASIBILITY_2026-11-14.md).

## SEC source reconciliation — 2026-11-14

- **SEC Form 4 candidate identity (draft branches / PRs #31–#35):** the six non-contiguous archive cohorts contain 413 screened candidate rows. The 2023Q1–2026Q3 subset reaches 263/301 rows (87.38%) and 152/173 issuer-date event units (87.86%) with an identity anchor strictly before the transaction. The 2006Q1/2012Q1 XBRL route resolves 0/112; the legacy-HTML bridge salvages only a small candidate-level subset (one usable same-row class/exchange anchor group, two rows). The 95% identity gate is not met. No insider event study is authorized; do not continue expanding the same legacy HTML parser as a universal security master. See [PR #34](https://github.com/jafelix81/NuevaEstrategia/pull/34) and [PR #35](https://github.com/jafelix81/NuevaEstrategia/pull/35); both remain draft and unmerged.
- **SEC Schedule 13D/G identity/lineage (draft PR #36):** Phase 347's 200-filing structured sample has 197/200 valid nonzero CUSIP rows, 179 unique checksum-valid nonzero CUSIPs and no cross-subject collision in this purposive sample; four subject CIKs have multiple CUSIPs, so issuer-to-single-security collapse is prohibited. Phase 348 validated 2/2 explicit legacy-HTML parent references. Phase 349 produced 44 unique explicit parent targets (25 13D / 19 13G; 41 subject CIKs; 43 valid nonzero child CUSIPs; one zero sentinel quarantined). These are identity/lineage feasibility results, not alpha.
- **Human dependency — SEC parent retrieval:** Phase 350 [PR #37](https://github.com/jafelix81/NuevaEstrategia/pull/37) passed 10 offline tests but its first SEC Archives request returned HTTP 403; 0/44 parent documents were retrieved. The next retrieval requires a repository Actions secret named `SEC_USER_AGENT` containing a project identifier and monitored contact email. Do not put the email in source control or chat. Until the secret is configured, Phase 350/351 cannot verify parent CUSIP continuity and reporting-person overlap. PR #36 and PR #37 remain draft and unmerged; no historical security master or event study is admitted.
- **N-PORT / 13F disposition:** Phase 386's documentation-only [PR #62](https://github.com/jafelix81/NuevaEstrategia/pull/62) was merged to `main` on 2026-11-14 (commit `34384afcbf88a0888c2c4eaf9962d3048c5ad424`). The current N-PORT share-growth dose-response is archived/killed; broad-universe 13F remains parked pending deterministic historical security identity and PIT coverage.

No SEC source above changes the frozen F80 control or authorizes a return test. The Form 4 six-cohort sample is non-contiguous and purposively selected; the 13D/G 200-filing CUSIP sample is purposive. Do not interpret either as a population coverage estimate.


## Frozen control and promotion status
- `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen. No production, capital, universe, parameter or exposure changes.
- No Smart Money signal is admitted. No new alpha/OOS, bootstrap, LOO or holdout test has been run in this research cycle.
- The legacy holdout remains consumed and unavailable. No CAGR target or fixed portfolio holding-period limit is imposed.

## Active source work
- **FINRA T1 ATS:** Phase 375's 209-week revision audit passed (10,917,933 full T1 rows; 98.633996% revision-stable symbol-week coverage; 96.943175% stable share-volume coverage). Phase 385 run [43536354917](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43536354917) then validated the date-level publication clock for 209/209 weeks: one valid `initialPublishedDate` per partition, 209/209 schedule matches, 186 lags of 21 days and 23 holiday-adjusted lags of 22 days; first eligible session is the first NYSE session strictly after publication. Artifact [14096455337](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43536354917/artifacts/14096455337). This is a conservative date-level availability bound, not exact intraday first receipt. The second push-triggered run [43536490386](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43536490386) also completed successfully and produced artifact [14100393795](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43536490386/artifacts/14100393795). No further retrieval is needed. Phase 375 concentration is ATS/firm venue concentration, not investor or beneficial-owner concentration. Effective-dated security identity and historical universe membership remain unpassed, so no return/alpha test is authorized. See [Phase 385 result](research/PHASE385_FINRA_T1_PUBLICATION_CLOCK_RESULT_2026-11-14.md).
- **CFTC TFF:** Phase 384 prospective first-receipt capture is active on `main` after PR #60 merged. The 3,035-row static archive remains diagnostic only and is not PIT-certified. Weekday capture is scheduled for 22:15 UTC. The first scheduled capture has not yet occurred; the next relevant CFTC release is scheduled for 2026-11-16 at 3:30 p.m. ET.
- **Phase 387 hypothesis:** the prospective ES/NQ Leveraged Money crowding/downside-risk preregistration is merged to `main` through [PR #65](https://github.com/jafelix81/NuevaEstrategia/pull/65), commit `43919cdb8de49b7804a8d9a973ae9393e4e45cff`. It is not a directional COT return strategy. The protocol fixes the prior-52 prospective mid-rank percentile, a single 80th-percentile high-crowding indicator, expanding OLS baseline using only fully matured prior outcomes, 20-session drawdown severity, OOS residual effect and paired MAE. Evaluation requires at least 52 matured training observations including 20 high/40 non-high, then 150 evaluation observations per contract; bootstrap seed is fixed at 20261114. Static CFTC backfill cannot supply features or training history. No test has started.
- **Phase 388 data-lineage correction:** merged to `main` in commit `9a57acb005f6496f707bfc6faf685925553930d4`. Scheduled CFTC event payloads now contain raw source rows, first-receipt metadata, hashes and eligibility flags only; archive-derived features and cadence labels are no longer attached. Hosted regression passed 13/13 tests ([43539923574](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43539923574)). Downstream Phase 387 features must be recomputed from prospectively first-seen eligible events only.
- **Options:** OptionMetrics TradeFlow remains the leading historical signed-flow candidate, but access, licensing, historical-vintage/PIT and broad-universe gates remain unresolved. Cboe Open-Close EOD sample accounting passed, but one-day C1 sample coverage is not a historical PIT or alpha pass. No vendor contact or purchase.
- **FINRA Short Flow / Phase 20C:** corrected economic retest remains blocked by seven unresolved original price histories. Do not alter the original universe to force a run.
- **SEC:** standalone Form 4 and the tested N-PORT share-growth/dose-response hypothesis are killed. 13F remains parked for security-identity/PIT coverage. 13D/G remains in identity/event-normalization feasibility, not alpha-ready.

## Immediate gates
1. Phase 385 date-level publication clock is complete on runs 43536354917 and 43536490386; do not repeat retrieval. The next FINRA gate is effective-dated security identity and historical universe membership.
2. Verify the first scheduled CFTC capture and preserve its actual first-receipt timestamp.
3. Accumulate at least 52 valid prospective weekly CFTC observations before computing the Phase 387 crowding reference; no archive substitution.
4. Require at least 52 fully matured prior prospective outcomes before Phase 387 evaluation, then at least 150 evaluation observations per contract with the preregistered event counts.
5. Resolve historical security identity and point-in-time universe membership before any FINRA ATS return test.
6. Keep candidate tests chronological, net of realistic costs, exposure-matched to frozen LTM/F80, and subject to dependence-aware bootstrap/LOO before promotion.

---

# Smart Money Research State

Updated: 2026-11-04

## Frozen control
- F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.
- MOM120 is a validated control candidate but not promoted: realized portfolio metrics slightly exceeded LTM, but incremental daily excess was small and the block-bootstrap CI included zero.

## Phase 31 — FINRA short-flow × short-interest divergence
- Status: KILLED as independent alpha.
- Valid OOS run: 40164323397.
- PIT: short flow through signal close; short interest only after conservative knowledge date.
- Result: horizon-dependent sign reversal; economic spreads' bootstrap intervals included zero. Do not tune horizons to rescue.

## Phase 21C — SEC Form 4 insider transactions
- Status: KILLED as a standalone signal in the current frozen-universe diagnostic.
- Run 39369692938 completed successfully with 24 training signal dates and 6 untouched final OOS dates (2025-02-25 through 2026-09-29).
- Official SEC dataset coverage is strong from 2016Q1 through 2026Q3; 301/335 universe CIKs mapped in the current implementation. KnowledgeDate uses filing date and downstream requires KnowledgeDate < SignalDate; same-day filings are excluded.
- Training-selected features were BUY_DAYS20 (H5), BUY_EVENTS60 (H10), and BUY_ADTV20 (H20). Final OOS mean top-minus-bottom was -0.12% (H5), +0.65% (H10), and -0.46% (H20); all bootstrap 95% CIs included zero. Residualized Spearman means were negative at all three horizons (-6.33%, -2.54%, -2.99%).
- Decision: do not tune insider features/horizons to rescue this implementation. The dataset remains reusable for other hypotheses only if a materially different, pre-registered mechanism is justified.

## Phase 22C — SEC 13F feasibility
- Status: NOT PRODUCTION-READY; continue identity-resolution research only if it can materially improve coverage without lookahead.
- Run 40064660452 / artifact phase22c-sec-13f-mapping-audit-v6: name/former-name mapping coverage ranged from 70.4% (2016Q1) to 93.0% (2024Q1) across the frozen candidate universe; conclusion was INSUFFICIENT_COVERAGE_FOR_PRODUCTION.
- Run 40081509388 / artifact phase22c-pit-issuer-cusip-audit-v8: report-date 13F issuer/CUSIP mapping restricted to non-derivative common equity produced minimum coverage 54.8% (2016Q1); conclusion 13F_IDENTITY_MAPPING_NEEDS_FURTHER_RESOLUTION.
- Important: this is a data-identity feasibility result, not evidence against 13F economically. The direct PIT CUSIP route is preferable to name fuzzy matching, but still has material class/ADR/legacy-CUSIP ambiguity.
- Next decision gate: only pursue another 13F mapping iteration if it uses deterministic security identity resolution and materially improves the worst-quarter coverage while preserving PIT. Otherwise park 13F.

## Phase 23C — CFTC COT positioning
- Status: KILLED for the tested equity-index positioning hypothesis.
- Run 39375172026 completed successfully with 12 walk-forward test dates for NASDAQ and S&P 500 families.
- NASDAQ mean strategy return was +0.192% at H5 versus +0.890% unconditional and -0.460% at H20 versus -3.370% unconditional. S&P 500 mean strategy return was -0.049% at H5 versus +1.024% unconditional and -3.058% at H20 versus -1.443% unconditional; H20 hit rate was only 16.7% for S&P 500.
- Decision: no evidence of a robust incremental equity-selection edge. Archive rather than optimize feature/direction choices.

## Phase 24B — listed-options historical feasibility
- Status: current public OCC endpoint path is insufficient for event-level historical option-flow research.
- Run 39398787569 tested 11 historical sample dates. Contract-volume, DLP HTTP, and trade-volume endpoints returned effectively empty payloads; daily volume statistics were substantive, while volume-by-account-type was substantive on only 2/11 samples despite successful HTTP responses.
- Decision: do not infer historical options flow/open-interest/IV/skew from these endpoints. A future options experiment requires a source with stable historical contract-level identifiers, PIT availability timestamps, and broad coverage.

## Phase 27O — SEC N-PORT institutional holdings dose-response
- Status: KILLED in the tested dose-response form.
- Run 39503800069 completed successfully across six annual formation periods (2020Q4–2025Q4) using the PIT 27N2 share-accumulation signal and a fixed 63-trading-day forward return.
- Top-minus-bottom decile returns were -11.77%, -5.56%, +12.03%, +6.12%, -4.78%, and -1.74% across the six periods. The sign is not stable and the sequence does not establish a monotonic institutional-flow effect.
- Decision: do not optimize the dose threshold or holding horizon. N-PORT remains archived unless a genuinely different pre-registered mechanism is proposed.

## Phase 32 — market microstructure
- Feasibility audit indicates event-level historical order/quote data would be valuable, but reproducible execution currently requires a licensed historical dataset. Do not synthesize microstructure from inadequate aggregates.

## Phase 35/49 — SEC 13D/13G subject-issuer identity
- Superseding status: FILER-SIDE RETRIEVAL/PARSER PIPELINE PASSED FOR ITS SAMPLE; SUBJECT-SIDE UNIVERSE COVERAGE NOT PROVEN; ECONOMIC TESTING NOT AUTHORIZED.
- Corrected run 41575083622 completed successfully on 2026-11-03 using the repaired Phase 35 branch and published artifact `phase35-13dg-pit-event-crosswalk-audit` (SHA-256 `1ba55129f8a2f2365b37e20f557759fbccd2ab2f22781f03930065c11f16337`).
- Audit: 335 frozen-universe names; 307 selected CIKs; 27 unresolved tickers; 20,266 candidate filings; 20,265 resolved filings; 303 unique issuers; 14,541 amendments; 19,679/20,265 filings with event_date (97.11%); zero submission errors; one isolated SEC HTTP 503 resolution error.
- Resolved rows contain issuer_cik, filing_date and accession. KnowledgeDate is filing_date. The resulting dataset is now suitable for the next identity/event-normalization gate; it must not yet be treated as alpha evidence.
- Important correction to the old Phase 49 diagnosis: the old primary-document parser was invalid, but the repaired Phase 35/28D pipeline now provides issuer-level identity. The repository state should no longer describe 13D/13G as currently blocked by the old parser.
- Remaining gates: deterministic amendment/original-event consolidation; 13D vs 13G mechanism separation; reporting-person/group normalization; historical active-universe membership; coverage analysis of the 27 unresolved F80 names; and only then a pre-registered economic hypothesis versus frozen LTM/F80.
- No F80/LTM changes and no 13D/13G alpha claims are permitted until those gates pass.

## Current priority
- Keep the frozen F80/LTM control unchanged.
- Do not spend further cycles rescuing FINRA, the existing Form 4 standalone hypothesis, CFTC COT, or the current N-PORT dose-response hypothesis.
- Advance 13D/13G from identity/PIT feasibility into event normalization and historical active-universe validation.
- In parallel, prioritize Smart Money sources that can deliver genuinely different information with reliable PIT timestamps: reproducible institutional/options microstructure and deterministic institutional-ownership sources. Options remain conditional on broad historical coverage, stable contract-level identifiers, access/licensing and reproducibility.

## Research principle
"Smart money" is a hypothesis, not an assumption. Candidate sources must pass historical coverage, ex-ante availability, timestamp/PIT, universe overlap, incremental-information, chronological OOS, bootstrap and LOO tests before portfolio promotion.


## 2026-11-04 update — Phase 71–82 feasibility and scope corrections

### Historical universe is still a hard research limitation
- Phase 71 traced the original 335-name universe through Phase 0/5/6/8/9 and the recovered Phase 9D CERE script. The same 335 unique tickers are present, but no reproducible screening rule, source date, inclusion/exclusion criteria, replacement ledger or historical membership snapshots were recovered.
- The Phase 68 current SEC ticker map now resolves 335/335 names to 319 distinct candidate CIKs. Six CIKs are shared by multiple tickers and two tickers have multiple CIK candidates. Fund series/class IDs are retained, but current mapping is not historical security identity.
- Consequence: historical tests on the fixed 335 remain conditional on a present-day curated list. Do not describe them as a fully PIT, survivorship-bias-free eligible cross-section. A PIT security master cannot restore omitted securities or historical membership.

### 13D/13G: role-correct parser passes, subject discovery remains open
- Phase 72 structured XML parser and schema tests passed; 13D and 13G use distinct schemas, and amendments carry direct previousAccessionNumber links.
- Phase 73/77 corrected 80-filing complete-submission pilot: 80/80 files parsed; XML issuer = SEC header SUBJECT COMPANY in 80/80; XML filer = header FILED BY in 80/80; accession/form/filing-date concordance 80/80. Acceptance timestamp matched submissions API for 54/54 records where that secondary API metadata existed. Reporting-person rows: 147. This is a small filer-side validation sample, not a global subject-issuer census.
- Important identity correction: accession-prefix CIK is the submitting account and can differ from the beneficial owner named in FILED BY. Keep submitter, filer, subject issuer and reporting-person identities separate.
- Phase 74/76 found the global SEC quarterly master index as a candidate discovery route. FOXA control 0000950157-25-000788 is archived under subject CIK 0001754301 while the accession prefix is a different submitting account. The index CIK and archive-path CIK remain candidates until the SEC header/XML confirms role.
- Phase 78 exact-CIK EFTS queries did not recover the four cross-filer positive controls. Phase 79's unit tests passed, but its live query diagnostic was not triggered; no live EFTS pass is established.
- Phase 80 raw Entity Landing Page audit: five pages returned HTTP 200, but none of six known accessions appeared in raw HTML. The SEC JavaScript exposed legacy own-disp links; Phase 81 corrected the interpretation: getissuer/getowner are tied to insiderTransaction flags and Forms 3/4/5, not a cross-filer 13D/13G subject index. The 13D/G beneficialOwnership display is filtered from the issuer page's own submissions. Phase 81 is archived as a source-scope false lead; no live SEC request was made.
- Phase 82 prepares a 43-quarter (2016Q1–2026Q3) global master-index-only audit, with raw index snapshots, retrieval timestamps/hashes, form counts and overlap against the 319 current candidate CIKs. Offline CI runs 41877316897 (Phase 81) and 41877957909 (Phase 82) are queued with no runner assigned; neither live SEC crawl has been triggered. The Phase 82 workflow still needs to pass the frozen candidate-CIK file into the index-only command before its explicit live trigger.

### Options data: best candidates are stronger, but no economic gate passed
- Phase 61 ORATS public Near-EOD sample: one date, 716,822 rows, 5,787 underlyings, 324/335 current tickers (96.72%). Core schema present; volume/OI/IV fields contain many true zeros. Snapshot is approximately 14 minutes before close, OI is prior-night, and file publication/PIT, delisted retention and contract multipliers remain unverified. ORATS is context (quotes/OI/IV/Greeks), not signed flow.
- Phase 54 Cboe Open-Close EOD public sample: C1 20% sample, 23,179 contract rows, 288/335 current tickers (85.97%), all required participant/open-close fields present. Cboe capacity labels are not investor identities; Customer includes retail and institutions. Venue coverage is not full OPRA; full history, price, PIT delivery and contract mapping remain conditional.
- Phase 55 Cboe Option EOD Summary sample passed schema only on four underlyings (SPX, SPY, TSLA, VIX); 335-name coverage was not tested. Cboe Option EOD is context, not participant flow.
- Phase 59–63 vendor screen: OptionMetrics IvyDB + Signed Volume is the highest-priority historical signed-volume candidate (advertised from 2016); IVolatility EOD/trade-level OPRA is a potentially richer alternative (EOD advertised from 2005, trade guide history from 2014 but current schema/coverage must be reconfirmed); ThetaData OPRA trade_quote offers transparent trade/NBBO reconstruction but historical corrections, delisted coverage and business licensing are unresolved. Databento OPRA is a conditional independent reconstruction route. MIAX Open-Close is a later venue replication candidate.
- No data purchase, vendor entitlement, PIT-vintage proof, historical F80 optionability coverage, or alpha test has been completed. No source is promoted as "smart money".

### Current next actions
1. Complete the Phase 82 43-quarter master-index coverage audit only after offline CI passes and the queued jobs clear; preserve raw indexes and candidate overlap but do not infer subject role from CIK overlap.
2. If Gate A passes, run only a deterministic stratified complete-submission sample and measure subject/filer identity, candidate recall and filer-only false positives before any broad filing download.
3. In parallel, seek a written sample/quote and exact business-use/PIT terms for OptionMetrics Signed Volume and/or IVolatility/ThetaData raw trade+NBBO; no purchase without explicit authorization.
4. Keep Cboe Open-Close as the strongest existing public-sample participant-capacity candidate, but do not spend on MIAX or multi-year history until a Cboe hypothesis has a data gate and preregistered test plan.
5. Keep the fixed-335 universe limitation visible in all OOS interpretation; reconstruct historical membership separately before claiming a general cross-sectional edge.

F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen. No forward-return or alpha test was run in Phases 71–82, and no production feature or portfolio parameter was changed.

## 2026-11-04 superseding correction — Phase 87 filer/subject identity audit

- **Phase 35 run 41878429289 / artifact 13363886486 is rejected as a subject-issuer event panel.** Its code queries `data.sec.gov/submissions/CIK{cik}.json` for each target ticker CIK and assigns that queried CIK to `issuer_cik`; it does not consistently resolve the structured 13D/13G `issuerCik` / SEC header `SUBJECT COMPANY` role. The 20,266 rows are a CIK-submissions/filer-side extraction diagnostic, not 20,266 validated subject-issuer events.
- Confirmed SEC positive control: artifact row accession `0000895421-24-000178` was labelled `MS` / CIK 895421. The SEC XML for linked accession `0000895421-25-000185` identifies `previousAccessionNumber=0000895421-24-000178`, subject issuer CIK 1793855 (abrdn Global Infrastructure Income Fund), and reporting persons Morgan Stanley / Morgan Stanley Smith Barney LLC. It also says the prior 2024 filing misstated its event date. See [official SEC XML](https://www.sec.gov/Archives/edgar/data/895421/000089542125000185/primary_doc.xml).
- Additional artifact defects: `filing_lag_business_days` is invalid (19,539 rows equal -1 due to a negative-range bug); one row per accession plus first-match regex helpers does not preserve all reporting persons; old-submissions JSON exceptions are swallowed. The 97.11% event-date field coverage is not subject-issuer coverage.
- Phase 35 is therefore **filer-side diagnostic only** until rebuilt from global index discovery + role-aware complete submission/XML parsing. No Phase 35 rows may enter alpha tests.
- Detailed audit: [Phase 87 report](https://github.com/jafelix81/NuevaEstrategia/blob/phase87-13dg-filer-subject-correction/research/PHASE87_13DG_FILER_SUBJECT_IDENTITY_CORRECTION_2026-11-04.md).

### Phase 84 live role-aware pilot

- Offline tests passed on run 41914491120; the disjoint 600-filing SEC role-aware pilot is currently running after the frozen Phase 82 index artifact (run 41892370262 / artifact 13353118959) downloaded successfully.
- Do not launch another SEC retrieval workload until Phase 84 completes. Phase 69's Form 144 live scan was skipped and remains unexecuted.
- Phase 83's original 120-filing preregistered gate failure remains unchanged. Phase 84 can authorize only the next subject-coverage/event-normalization gate, not alpha or production.

### Options source work — Phases 85–86

- Cboe Open-Close EOD remains the first practical participant-capacity/open-close sample candidate; OptionMetrics IvyDB Signed Volume remains the parallel historical signed-aggressor-flow candidate. Neither has passed historical F80 optionability coverage, point-in-time delivery, licensing and sample gates.
- Full Cboe Trade-by-Trade history is not economically justified at current quoted prices; no vendor was contacted or purchased.
- Phase 86's preregistered design separates Cboe participant capacity/position-side flow from OptionMetrics aggressor-signed volume and explicitly controls for return-chasing, leverage, volatility and dealer-hedging explanations. See [Phase 86 design](https://github.com/jafelix81/NuevaEstrategia/blob/phase85-cboe-options-flow-source-feasibility/research/PHASE86_OPTIONS_FLOW_ECONOMIC_HYPOTHESES_AND_PIT_DESIGN_2026-11-04.md).

F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen. No forward-return test or production change was made in this update.

## 2026-11-04 — Phase 88 CFTC TFF feasibility and source triage

- Phase 88 screens CFTC Traders in Financial Futures (TFF) as a **broad equity-index regime** input, not stock-level alpha. Official archives include S&P 500 and Nasdaq-100 contracts and public weekly position data by Dealer/Intermediary, Asset Manager/Institutional, Leveraged Funds, and Other Reportables.
- Historical data are available back to 2006, but early classifications are backcast. The CFTC explicitly states that historical publication dates are not centrally available beyond the latest 13 months. The 2025 funding lapse caused a report dated 2025-09-30, originally due 2025-10-03, to be published 2025-11-19. Therefore a standard Friday-after-Tuesday PIT rule is invalid in that period.
- Decision: retain TFF only as a secondary macro-regime candidate. Strict PIT gate fails until a reproducible historical publication calendar is reconstructed; no return test is authorized. See [Phase 88 feasibility audit](https://github.com/jafelix81/NuevaEstrategia/blob/phase88-cftc-tff-index-positioning-feasibility/research/PHASE88_CFTC_TFF_EQUITY_INDEX_POSITIONING_FEASIBILITY_2026-11-04.md).
- Other public microstructure candidates remain gated: SEC FTD has broad raw coverage but Phase 45 could not prove historical active-universe identity; SEC MIDAS has long daily coverage but no reliable per-quarter historical release timestamps; Cboe market-center volume is aggregate by market center and is suitable only as a possible market-regime control, not a stock-selection signal.
- Form 144 remains a more concrete event-panel candidate than the invalidated Phase 35 13D/G extraction: Phase 67 validated XML subject/filer roles and 21,634 issuer-event rows in a 2023Q2–2026Q3 census, but historical F80 membership, security-class/ticker mapping, acceptance-time availability and amendment-chain semantics still block alpha. Phase 69's ten-CIK incremental scan remains unexecuted pending completion of Phase 84 SEC retrieval.

### Current execution

- Phase 84 live disjoint 600-filing 13D/13G role-aware pilot: run 41914491120; offline tests succeeded, Phase 82 artifact downloaded, live SEC retrieval still in progress at the latest check. No additional SEC scan has been launched.
- Phase 87 invalidates Phase 35 run 41878429289 as a subject-issuer panel; preserve it only as filer-side diagnostic.
- No forward-return test, feature tuning, vendor purchase, or production change. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.


## 2026-11-05 — Research governance and source-gate supersession

### Research objective and model-selection policy
- Adopted `research/RESEARCH_OBJECTIVE_AND_MODEL_SELECTION_POLICY_2026-11-05.md`.
- The objective is robust net return relative to risk, drawdown/tail control, capacity, liquidity and execution feasibility; **no CAGR target** and no fixed holding-period limit.
- F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen as a benchmark/control, not a protected incumbent. A standalone challenger may replace it; F80 may be retired. No forced blend or ensemble. Independent, complementary and regime-specialized models are all eligible, but each must pass the same chronological OOS and economic gates.
- Research priority is based on expected value of information and source feasibility, not on novelty, vendor marketing or a single user observation. No vendor contact or purchase without explicit consent.

### Phase 96 — Phase 35 subject-issuer identity revalidation
- Run 41915300321 completed successfully and produced artifact 13378568483 (ZIP SHA-256 `db1be2f91f10aab72e6e13dd1f3f10105d40800c7f3ea04b6e1c7d7b0256b55f`). Offline inspection of its 20,253-row `phase28d_events.csv` found that accession `0000895421-24-000178` and linked amendment `0000895421-25-000185` are assigned to ticker MS / CIK 0000895421.
- The official SEC XML for the 2025 amendment identifies Morgan Stanley (CIK 0000895421) as the submitting filer and abrdn Global Infrastructure Income Fund (subject issuer CIK 0001793855) as the issuer; the amendment references the 2024 accession and says the prior filing misstated its event date. The Phase 35 row also retains 2024-12-31 as event date despite a 2024-02-12 filing date.
- Decision: Phase 35 run 41915300321/artifact 13378568483 is **diagnostic only, not a subject-issuer panel**. Exclude its rows from issuer event studies, returns, features and model training unless rebuilt and role-validated row by row. See `research/PHASE96_PHASE35_SUBJECT_IDENTITY_REVALIDATION_2026-11-05.md`.
- Do not repeat the CIK-specific crawl to reconfirm this known failure. Keep it separate from the role-aware Phase 84/89/91/93 sample.

### SEC 13D/G role-aware feasibility — corrected status
- Phase 84 live retrieval run 41914491120 retrieved and hashed 600/600 complete submissions with zero fetch errors. Its original workflow status remains **FAIL** because the first mandatory-XML denominator incorrectly counted one SC TO-T/A tender-offer record as Schedule 13D/G.
- Phase 89 corrected the denominator using actual SEC-HEADER form/date; 192/192 actual mandatory Schedule 13D/G XML documents were present. Phase 91 independently replayed 600/600 hashes and timestamps, parsed 200/200 structured XML filings, and reconciled XML subject/filer/form to SEC-HEADER 200/200 with zero errors. Do not rewrite the original Phase 84 run conclusion.
- Phase 84 candidate audit: 367 target-CIK candidate accessions; 89/232 unique-candidate rows resolved to target subject (38.36%); 135/135 ambiguous rows resolved to target subject; 143/367 (38.96%) were filer-only false positives. Candidate-population estimate is descriptive and not an inferential population estimate.
- Phase 93 reparsed 200/200 structured filings with zero hash/identity errors and 17 regression tests passed. Of 97 amendments, 51 lacked explicit previousAccessionNumber; only two unique parent candidates were emitted and neither was confirmed. Event tags are keyword triage, not investor intent. No returns test authorized.

### Form 144 — incremental current-CIK extension
- Phase 67 completed current-CIK census for 14 quarters (2023Q2–2026Q3): 21,648 candidates, 21,634 issuer-event rows, 14 filer-only false positives excluded, zero unresolved rows, zero XML processing errors, and 280/280 controls concordant.
- Phase 68 expanded the current map to 335/335 tickers and 319 candidate registrant CIKs; fund series/class identity must not be fanned out across every ticker under a trust.
- Phase 69 run 41959603351 is currently in progress on branch `phase69-incremental-form144-fund-registrants`; offline regression tests passed. The incremental ten-CIK SEC scan is running. Do not launch a duplicate while this run is active. No economic test is authorized.

### Binding blocker and current priority
- Phase 70/71 did not recover the original 335-name universe-selection rule or dated historical membership. Fixed-335 results remain conditional on a present-day curated set; a security master alone cannot restore omitted delisted/failed names.
- After Phase 69 completes, prioritize a PIT broad-universe/security-master feasibility decision (Databento/AlgoSeek/CRSP/Norgate candidates already audited) and a separate broad-universe research line if the original F80 rule cannot be recovered. Do not silently replace F80's universe.
- Keep FINRA short-flow × short-interest, tested standalone Form 4, CFTC equity-index positioning and tested N-PORT dose-response killed. CFTC TFF remains regime context only pending historical publication-time reconstruction.
- DOOD is **conditional, not automatically prioritized**: Phase 94 arithmetic tests passed 12/12, but Phase 95 did not pass units/history/PIT gates. No vendor contact, purchase, data acquisition or return test.
- No F80/LTM production changes, no forward-return test, and no strategy promotion were made in this update.


### Phase 97 — PIT security-master and broad-universe source re-ranking
- Added `research/PHASE97_PIT_SECURITY_MASTER_AND_BROAD_UNIVERSE_SOURCE_RERANK_2026-11-05.md` after a fresh official-documentation review.
- Current ranking: CRSP is the preferred active/inactive return and delisting benchmark if accessible; Databento is the best-documented two-clock PIT reference layer (`ts_record` / `ts_effective`, listing/security/issuer IDs), but public docs disagree on history start (2005 vs 18 years) and US class-share symbology needs careful joins; Norgate offers daily exact index membership and stable `assetid` for a separate Russell/Nasdaq universe but its trial is only two years and its index membership lacks announcement dates; AlgoSeek ASID is a useful lifecycle crosswalk but record-known vintages remain unproven.
- If the original F80 335-name selection rule remains unrecoverable, build a separate broad-universe line (index-defined or all eligible major-exchange common equities). Freeze the eligibility/security-type/lagged-liquidity rules before return inspection. Do not silently replace F80's universe.
- No vendor contact, purchase, data acquisition or returns test occurred.


### Phase 98 — Phase 69 Form 144 incremental scan completed
- Run 41959603351 / artifact 13385365595 completed successfully; artifact SHA-256 `f84644200a8925c6fc190a823ca0dcd6b40c7bee127a8d2740a5ea67cae56519`.
- The 14-quarter 2023Q2–2026Q3 scan found **zero candidate accessions** involving the ten newly mapped current fund-registrant CIKs. New/overlap accessions: 0; incremental issuer events: 0; no XML errors or unresolved rows. The expanded panel remains unchanged: 21,648 candidates, 21,634 issuer events, 14 filer-only false positives excluded, 289 unique issuer CIKs, and 280/280 controls concordant.
- Qualification: the original run reported `data_gate=PASS`, but XML-specific checks had zero denominators and were vacuous. The Phase 69 branch was corrected after the run to mark XML identity validation `NOT_APPLICABLE_NO_CANDIDATES` and the overall result `PASS_NO_INCREMENTAL_CANDIDATES`; two offline regression tests were added. No SEC rescan was performed for this code-only correction.
- Decision: close this ten-CIK extension as no incremental coverage for the tested period. Do not repeat without a materially changed candidate set/period. No forward returns or supply-pressure feature test.
- See `research/PHASE98_PHASE69_FORM144_NO_INCREMENTAL_CANDIDATES_2026-11-05.md`.
\n\n## 2026-11-05 code-only validation addendum\n\n- Corrected Phase 69 zero-candidate denominator semantics on branch `phase69-incremental-form144-fund-registrants` (script commit `c12e9631344d52f609743eed58599c08e36a7784`; test commit `9ef816fd4346f85edccdf3c2c542a8192afab8b8`). XML identity sub-gates now show `null` when no incremental candidate exists, and the summary reports `NOT_APPLICABLE_NO_CANDIDATES` / `PASS_NO_INCREMENTAL_CANDIDATES`.\n- Hosted offline regression run 41959973317 passed **45 tests**; the live incremental-scan job was skipped. No SEC rescan was performed.\n

### 2026-11-05 — Legacy workflow trigger guard
- Main commit `b4bd844b567d4779b474a212c73ef37f7928c30a` changed the Phase 22C 13F audit to manual-dispatch only (unrelated pushes no longer launch it) and disabled the Phase 35 CIK-specific 13D/G crawler after the Phase 96 subject/filer failure.
- An unrelated main-branch state update had already triggered legacy push-on-any-commit workflows before this guard landed. Phase 22C run 41960053553 was cancelled. Phase 35 run 41960053552 remains reported in progress; guarded replacement run 41960188506 is pending with the audit job disabled. The available GitHub connector does not expose a direct cancel action, so this run may require manual cancellation if it does not clear. No further Phase 35 crawl was intentionally dispatched.
- Future research-state commits do not match the new workflow path filters and should not trigger these SEC jobs.


## 2026-11-14 — current research reconciliation (Phases 392–399)

This section supersedes any older “in progress” status above where later completed runs are recorded.

### Repository and workflow state
- Main at start of Phase 399: 8350587261b7b84c70b0aea342ef136a9164bca7.
- Phase 396 PR #73 is merged (merge commit 1f241fc277dbacf073c051af0e0d4b7b6611677c). Phase 397 PR #74 and Phase 398 PR #75 are merged.
- Phase 398 run 43606247659 completed successfully. Job 132481396570 passed all steps; the run had no artifact because it was an offline regression.
- No workflow was running when this audit began. The latest 20 repository runs were reviewed before starting Phase 399.

### FINRA / Phase 20C
- Phase 385 run 43536490386 completed successfully: 209/209 weekly publication dates were retrieved and the conservative first-eligible-session clock was derived. Its date-only artifact is 14100393795 (SHA-256 3630ce815040a2487ebfc86369552f21da3ee1b58e235f169cd0f604cffc3a46).
- Phase 393 Nasdaq ISO-date retest did not resolve the seven missing target symbols. Three equity controls returned data; all seven target names returned application-level “symbol not exists” responses. Do not repeat this public endpoint fallback.
- FINRA remains a venue-concentration / market-structure hypothesis, not direct evidence of beneficial institutional ownership. Historical identity and security-master gates remain open; no economic test is authorized.

### CFTC TFF
- Phase 395 atomic-batch guard is merged; offline regression passed 16/16. Phase 396 rechecked the announced semiweekly transition; TFF remains weekly until the actual dataset proves otherwise.
- Phase 384 schedule is 22:15 UTC on weekdays (cron 15 22 * * 1-5). Runs 43525140200 and 43524170382 were push events, not scheduled prospective captures.
- Main contains a 3,035-row historical baseline across ES, NQ, Dow and Russell E-mini. Manifest mode is branch_push_baseline, historical availability is NOT_CERTIFIED, and signal_eligible is false. No prospective first-receipt observation has yet been recorded.
- Next scheduled polling opportunity after this audit is Monday 2026-11-16 at 22:15 UTC. Keep Phase 387 weekly; do not convert a future semiweekly schedule into equivalent weekly sample size.

### SEC Form 144 — Phases 397–399
- Phase 397 validated the conservative next-regular-session-after-filing-date PIT rule and identified Notice Date as an unsafe availability clock.
- Phase 398 audited 21,634 issuer-event rows (21,438 Form 144; 196 Form 144/A), matched 193 amendment parents in the candidate panel, and identified three unmatched parent accessions requiring follow-up. Amendments remain versions, not independent sale events.
- Phase 399 audited 21,863 sale tranches. Seven have missing/nonpositive outstanding-share values; 99 raw units/outstanding ratios exceed 1%, 13 exceed 10%, and two exceed 100%. Five SEC annual-report cross-checks show no common scale/accuracy rule for the Form 144 noOfUnitsOutstanding field.
- Decision: kill noOfUnitsOutstanding as a numeric denominator or feature. Retain it only as a raw versioned field. Proposed USD value may later be normalized by strictly lagged PIT dollar ADV, only after independent price/volume and event-time gates pass.
- Parent accessions still not fully recovered: WFC amendment 0001766264-23-000004 -> parent 0001766264-23-000002; GIS amendment 0001318751-23-000003 -> parent 0001318751-23-000002; BKR amendment 0001959173-23-003500 -> parent 0001959173-23-003484. The BKR secondary parent row indicates issuer CIK 0000808362 while the amendment says 0001701605; original parent SEC XML is still required before identity reconciliation.

### Strategy controls
- F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.
- No Smart Money signal admitted; no new economic/OOS test; holdout untouched.
- No capital, exposure, universe, or production changes.
- No data vendor contacted and no data purchased.


## Phase 400 — Form 144 external parent issuer-identity corrections (2026-11-14)

- Supersedes the Phase 398 statement that the three external parent payloads remained unrecovered. All three original parent primary_doc.xml files were retrieved from SEC EDGAR and reconciled to their 144/A children through explicit previousAccessionNumber links.
- WFC: parent 0001766264-23-000002 identifies issuer CIK 0000740906 (Wells Fargo Bank N A; file 028-01341); child 0001766264-23-000004 identifies issuer CIK 0000072971 (Wells Fargo & Company/MN; file 001-02979). Filer CIK remains 0001766264. Proposed units/value remain 91,383 / $3,516,874; raw outstanding remains 582,647.
- GIS: parent 0001318751-23-000002 identifies issuer CIK 0001635007 (Mason Investment Advisory Services, Inc.; file 150-05248), while its security class says General Mills Common Stock. Child 0001318751-23-000003 identifies issuer CIK 0000040704 (General Mills Inc; file 001-01185). Filer CIK remains 0001318751. Proposed units/value remain 8,675 / $785,608; raw outstanding changes 587,500,000 -> 587,350,000.
- BKR: parent 0001959173-23-003484 identifies issuer CIK 0000808362 (Baker Hughes Holdings LLC; file 001-09397); child 0001959173-23-003500 identifies issuer CIK 0001701605 (Baker Hughes Co; file 001-38143). Filer CIK remains 0001742205. Proposed units/value/outstanding remain 10,000 / $351,900 / 1,009,653,944. Child remarks explicitly say issuer name and SEC file number were corrected.
- All three external parent-child pairs have an issuer-CIK change, stable filer CIK, unchanged proposed units and unchanged proposed aggregate value. These three cases are selected unmatched exceptions, not a random sample; 3/3 is not an estimate of correction prevalence.
- Phase 67 panel reconciliation: 196 144/A rows; 193 parents matched inside issuer_event_raw.csv; two parent accessions were in the broader 14-quarter census but not the candidate panel; one was outside/missing from that census. The 193 matched pairs have zero issuer-CIK changes and 16 issuer-name text differences. This does not contradict the three external corrections because those parents were outside the matched subset.
- The Phase 67 inclusion rule only admits a row to issuer_event_raw.csv when XML issuerCik is in the current candidate CIK set. For these three cases, the incorrect/affiliate parent issuer CIK caused the original parent to be excluded while the corrected amendment issuer CIK entered the panel. This is a selective identity-correction blind spot.
- PIT rule: preserve the original parent version and its original issuer fields; mark issuer attribution conflicted/unresolved if the parent XML issuer CIK conflicts with the later corrected security issuer. Do not attach the corrected issuer CIK/ticker to the parent date. Treat the 144/A as a new version of the same proposed-sale order, not a new sale. The corrected issuer identity is first known on the amendment filing date and can be used no earlier than the first regular NYSE session strictly after that date. Never backdate.
- The raw noOfUnitsOutstanding field remains killed as a denominator/feature; retain only for version comparison. No evidence here that a proposed sale executed.
- Report/data/script/tests: research/PHASE400_FORM144_EXTERNAL_PARENT_IDENTITY_CORRECTIONS_2026-11-14.md, research/PHASE400_FORM144_EXTERNAL_PARENT_IDENTITY_SUMMARY_2026-11-14.json, research/phase400_form144_external_parent_identity_audit.py, research/test_phase400_form144_external_parent_identity_audit.py.
- The Form 144 offline regression workflow is extended through Phase 400 and runs once on the PR event; no live SEC crawler or price/return data is used.

## 2026-11-14 — latest Actions and CFTC capture reconciliation

- GitHub Actions REST list returned 7,622 historical runs. Latest runs were 43613198487 (Phase 398-399 PR regression, success) and 43613156045 (same branch push regression, success); all 30 newest runs were completed, with no queued or in-progress run.
- Latest Form 144 job 132502533044 passed 8/8 Phase 398-399 tests. No artifact was produced because the run is offline-only.
- Latest CFTC capture run 43525140200 is explicitly event=push, not schedule. It returned BASELINE_ALREADY_EXISTS_NO_OVERWRITE, 3,035 rows (851 each for ES, NQ and Dow; 482 Russell E-mini), zero signal-eligible historical rows, and ALPHA_TEST=NOT_AUTHORIZED. Artifact 14084802705 (1,068 bytes; SHA-256 c7a652038336f852e3c51792d1bdc96ebc1368176bdafdae0693332fb4224eef) contains the anonymized audit summary.
- PR #60 was merged into main at merge commit e88e553afc235916e37e9236e1890b714163c229, activating the Phase 384 weekday schedule on the default branch. No scheduled event appears in the latest run list because the audit is Saturday 2026-11-14; the next weekday poll is Monday 2026-11-16 at 22:15 UTC. Do not manually duplicate it.
- Phase 384 remains a capture clock only. Historical backfill remains ineligible; no prospective first-receipt event has yet been observed.

## Strategy controls after Phase 400

- F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.
- No Smart Money signal admitted; no new economic/OOS test; holdout untouched.
- No capital, exposure, universe, parameter or production change.
- No vendor purchase or contact.


## 2026-11-14 — Phase 401 full-market Form 144/A parent-identity census (validation correction)

- The initial Phase 401 draft used invalid expected counts (56,167 accessions / 609 amendments). Reconciliation against Phase 67 artifact 13334881835 establishes the correct 2023-04-13–2026Q3 baseline: 125,977 Form 144/144-A index accessions, 21,648 candidate-index accessions, and 196 candidate Form 144/A issuer events. The all-market SEC-wide 144/A child census is a separate 1,446-row set.
- Run 43621827885 retrieved 1,446/1,446 child XMLs with zero child fetch errors, 100% form/index and filer+issuer CIK-pair concordance. It resolved 1,442/1,446 parent links (99.723%); four unresolved parent accessions are explicitly retained. Parent form and CIK-pair concordance were 100% among resolved parents; no date inversions among comparable resolved links. The run failed only because the initial 56,167/609 gates were wrong; corrected baseline gates and tests are being rerun.
- Across 1,442 resolved pairs: 49 issuer CIK changes (24 with explicit identity-correction remarks), 96 issuer-name changes, 108 seller-name changes, and 767 proposed-sale tranche payload changes. Candidate-boundary transitions: three parent-noncandidate → child-candidate and one parent-candidate → child-noncandidate. The latter is a Teradyne → Weatherford correction: original Form 144 accepted 2025-12-05 10:28:07 ET; Form 144/A accepted 12:03:06 ET and explicitly says the issuer name was corrected. Preserve the version transition; never backdate.
- SEC EDGAR filing detail pages / complete submission text expose ACCEPTANCE-DATETIME, but SEC says no timestamp records first public availability; availability is often 1–3 minutes after acceptance, can be longer, and is not guaranteed. Acceptance time is not first-public-receipt. Keep the next-regular-session PIT rule until a prospective first-seen ledger validates public availability. Official sources: https://www.sec.gov/about/webmaster-frequently-asked-questions ; https://www.sec.gov/submit-filings/filer-support-resources/how-do-i-guides/file-form-144-electronically.
- Existing Form 144 → Form 4 descriptive matching work is already on draft PRs #29/#30; Phase 401 does not repeat it or treat document-linkage significance as alpha.
- Corrected script separates the 125,977 Phase 67 date-window accessions, 21,648 candidate accessions and 196 candidate 144/A rows from the 1,446 all-market 144/A children. Historical F80 membership, inactive/predecessor security identity, exact first-public-receipt and economic validation remain blockers. No forward returns, alpha/OOS/bootstrap/LOO/holdout test; no signal admitted; F80/production unchanged.

## 2026-11-14 — CFTC historical publication-time feasibility correction

- Official CFTC Historical Viewable states that archive dates are report dates, not release dates. The About COT page says Futures Only reports are generally released Friday at 3:30 p.m. ET, but the agency's historical release-date list is available only for the latest 13 months. The public release schedule is tentative and holiday-adjusted.
- Historical release timing is not safely reconstructed as report-date + 3 days. CFTC's 2025 shutdown special announcement shows the 2025-09-30 report originally scheduled for 2025-10-03 was not published until 2025-11-19, with other reports released in catch-up order. A naive report-date clock would introduce material lookahead for that period.
- Therefore the Phase 384 prospective first-receipt ledger is not merely conservative; it is required for reproducible PIT beyond the CFTC's 13-month release-date history. Historical backfill stays ineligible. Phase 387 remains weekly until the TFF dataset itself demonstrates the announced semiweekly schedule.
- Official sources: CFTC Historical Viewable (https://www.cftc.gov/MarketReports/CommitmentsofTraders/HistoricalViewable/index.htm); About the COT Reports (https://www.cftc.gov/MarketReports/CommitmentsofTraders/AbouttheCOTReports/cot_about.html); Release Schedule (https://www.cftc.gov/MarketReports/CommitmentsofTraders/ReleaseSchedule/index.htm); Historical Special Announcements (https://www.cftc.gov/MarketReports/CommitmentsofTraders/HistoricalSpecialAnnouncements/index.htm); CFTC release 9316-26 (https://www.cftc.gov/PressRoom/PressReleases/9316-26).

## Strategy controls after Phase 401 preflight

- F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.
- No Smart Money signal admitted; no new return/OOS/alpha test; holdout untouched.
- No capital, exposure, universe, parameter or production change.
- No vendor purchase, trial, account or contact.


## Phase 401 — final corrected full-market Form 144/A parent-identity census (2026-11-14)

- PR [#78](https://github.com/jafelix81/NuevaEstrategia/pull/78) merged to main as `4005a1f77a10f8e497cbd31a4b2ee4530df69e2c`.
- Final run [43626453375](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43626453375) completed successfully: offline-regression 13/13 tests and live-census SUCCESS. Artifact 14126667342; ZIP SHA-256 `6ce994213e507d6c0637162c520b003bb7e2a239b922f2a13cc24aaadd5d011c`.
- Correct frozen baselines: 125,977 Phase 67 window accessions, 21,648 candidate-index accessions, 196 candidate 144/A events, and 1,446 all-market 144/A children. 1,442/1,446 parent links resolved; four retained as unresolved.
- Among 1,442 resolved pairs: 49 issuer CIK changes (24 with explicit correction remarks), 96 issuer-name changes, 108 seller-name changes and 767 tranche-payload changes. Candidate-boundary transitions: three parent-noncandidate → child-candidate and one parent-candidate → child-noncandidate.
- The artifact was downloaded and inspected; no returns, alpha, OOS, bootstrap, LOO or holdout test was run. No signal admitted; F80 and production unchanged.


## Phase 402 — final targeted Form 144 parent recovery and acceptance-time audit (2026-11-14)

- Run [43632820744](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43632820744) completed successfully: offline-regression and live-audit jobs both SUCCESS. Live artifact 14129225020; SHA-256 `24a24b8cad6b37091863168a149cc33c5ec79f70814c6e65f3ad3e7a1c55e477`.
- Frozen eight-pair scope: four candidate-boundary pairs and four Phase 401 unresolved links. Retrieved 14/16 expected XMLs and 14/16 acceptance timestamps (87.5% full-scope coverage; 100% among the 14 retrieved docs). Six of eight parents recovered. No filing-date or acceptance-order inversions; all eight child previousAccessionNumber links match.
- All four candidate-boundary pairs are fully recovered. BKR and Teradyne→Weatherford amendments explicitly correct issuer identity; WFC and GIS CIK transitions have no explicit correction remark and remain ambiguous, not automatically classified as corrections.
- Two previously unresolved pairs recovered. Music Licensing has a seller-name order variation (“Noch Jake P.” / “Jake P. Noch”), requiring controlled identity normalization. A10 Networks confirms a seller correction: Brian Becker → Dhrupad Trivedi; the 2024 Form 144/A expressly says the original seller name was incorrect. Preserve the original seller until the amendment's own availability date; never backdate.
- Two parents remain unresolved: Freightos parent `0001976408-23-000153` was not found in targeted quarterly/daily indexes or tested archive paths; do not infer deletion. Legacy Housing parent `0001000275-24-000021` appears in the 2024-03-11 daily index as Form 144 but its archive/detail URLs return 404 and it is absent from the current quarterly index. This is consistent with SEC-described post-acceptance removal/correction behavior, but the specific cause is not proven. Both remain excluded from pair-level payload comparison.
- SEC Form 144 guidance states that covered electronic submissions accepted 6 a.m.–10 p.m. ET on business days are deemed filed and publicly disseminated the same business day; the 10 p.m. extension became effective 2023-03-20 and covered electronic filing began 2023-04-13. SEC Webmaster FAQ says exact first-public-availability is not timestamped, often 1–3 minutes after acceptance, may be longer, and is not guaranteed. ACCEPTANCE-DATETIME orders versions but is not first-public receipt; no intraday use. Keep the next-regular-session date-level rule provisionally and build prospective SEC first-seen capture.
- Sources: SEC Form 144 guide https://www.sec.gov/submit-filings/filer-support-resources/how-do-i-guides/file-form-144-electronically ; filing-hours announcement https://www.sec.gov/newsroom/whats-new/edgar-extension-144-030323 ; Accessing EDGAR Data https://www.sec.gov/search-filings/edgar-search-assistance/accessing-edgar-data ; Webmaster FAQ https://www.sec.gov/about/webmaster-frequently-asked-questions.
- Phase 402 is archived as completed with explicit unresolved links, not as a clean full recovery. No forward returns, alpha, OOS, bootstrap, LOO or holdout test; no Smart Money signal admitted. Historical F80/effective-dated security identity and first-public-receipt gates remain closed. F80/production/capital/exposure/universe unchanged.

## Phase 403/404 — SEC Form 144 first-seen capture and cross-feed provenance (2026-11-14)

- Phase 403 PR [#80](https://github.com/jafelix81/NuevaEstrategia/pull/80) is merged to main at `e9e5628e8b3c88da4cf22a9cbdb51da19fa63f9a`. Bootstrap run [43639113589](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43639113589) and acceptance reconciliation run [43639405055](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43639405055) succeeded. The bootstrap captured 52 unique accessions (50 entries from type=144, five from type=144/A, three overlaps); all 52 XMLs and filing-detail acceptance timestamps reconciled. Atom `updated` equaled SEC Accepted to the second in this sample, but neither is certified first-public availability. All 52 remain baseline-only and signal-ineligible.
- Phase 404 PR [#81](https://github.com/jafelix81/NuevaEstrategia/pull/81) merged at `d9d2b66b7c41bad10eb2f055a40dd17d364533b0`. The capture now preserves an append-only `feed_observations.csv` row per (poll, feed, accession), including overlaps and raw-feed hashes; event-level first-seen rows remain immutable. PR validation run [43640913016](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43640913016) passed 15/15 offline tests; its live-capture job was correctly skipped for the pull_request event and no artifact was expected.
- Operational check at 2026-11-14 22:52 UTC: the Phase 403 workflow file is present on default branch `main` with cron `17 * * * *`, but the Actions API showed no schedule-triggered Phase 403 run for the 21:17 or 22:17 UTC slots. The latest persistent state is still `poll_count=2`, last successful poll `2026-11-14T20:48:22Z`, mode `bootstrap`; `feed_observations.csv` contains only its header because Phase 404 deliberately does not fabricate historical per-feed observations. The absence of a run is not a failed poll and does not establish a continuous observation interval. Keep all bootstrap records ineligible; do not bridge the gap unless a later successful poll passes both feed-window checks.
- GitHub documents that scheduled events can be delayed or dropped under load and only run from the default branch; the workflow is on `main`, but its enabled/disabled state could not be read through the available Actions interface. Continue monitoring. If no scheduled run appears after subsequent slots, a maintainer should verify the workflow is enabled in Actions and use workflow_dispatch for a diagnostic poll; manual mode must remain non-persistent unless explicitly reviewed. Source: https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule.
- No new SEC signal, return/alpha/OOS/bootstrap/LOO/holdout test, or same-day use is authorized. Historical F80 membership and effective-dated security identity remain unverified. F80, universe, parameters, capital, exposure and production remain unchanged.

## Phase 405 — SEC scheduled-capture reactivation / minute change (2026-11-14)

- PR [#82](https://github.com/jafelix81/NuevaEstrategia/pull/82) merged to main as `2ccff73f646463f7558e487394e1b02ea9cc2ae1`.
- The Phase 403 workflow had no visible schedule-event run for its first two post-merge slots (21:17 and 22:17 UTC); the latest poll remained the two-poll bootstrap at 20:48:22 UTC. The cron was moved from minute 17 to minute 37 to refresh/reactivate the schedule and remain away from the top of the hour. Existing workflow_dispatch/manual mode and fail-closed interval rules remain unchanged.
- Validation run [43650633912](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43650633912) succeeded: offline regression 15/15; live-capture correctly skipped for pull_request; no artifact expected. Main now contains cron `37 * * * *`.
- First expected post-change schedule slot: 2026-11-14 23:37 UTC. Until an actual `schedule` event completes, the capture remains unproven and no prospective interval is admitted. GitHub schedule remains best-effort; verify the next run rather than infer one.

## Phase 406 — Cboe Option Trades / OPRA schema and trade-condition feasibility (2026-11-14)

- PR [#83](https://github.com/jafelix81/NuevaEstrategia/pull/83) merged to main as `268c9ac009abc24551a4987702cab0a2dfc9c3a5`.
- Cboe Option Trades advertises OPRA-wide U.S. stock/ETF/index option trades from 2012-01, with millisecond Eastern trade timestamps, OPRA sequence numbers, trade conditions, exchange, trade price/size and prevailing NBBO; GTH and RTH are included. Optional trade-time IV/Greeks can default to zero when unavailable/invalid; underlying quotes can also default to zero. The file does not provide a separate NBBO quote-event timestamp or beneficial-owner/capacity identity.
- OPRA trade-type flags were implemented 2019-11-04. Published LiveVol mapping identifies condition 114 as SLAN (single-leg non-ISO price-improvement auction), 115–118 as other single-leg auction/cross/floor types, 119–133 as multi-leg/stock-option categories, and 40–43 as cancellation-related types. The official Cboe condition workbook must be reconciled before implementation.
- Economic interpretation is deliberately conservative: SLAN is a retail/wholesaler-auction proxy, not an investor identity. Published evidence finds short-horizon predictability in retail options flow more consistent with intermediary hedging/price pressure than informed trading. Separate auction/retail-like flow from complex package flow; do not label either “smart money.”
- The Cboe product page exposes a public sample link, but ZIP bytes were not obtained; no sample rows were inspected. Exact cancellation/bust linkage, historical inactive-underlying coverage, first-delivery/correction vintages, commercial rights and price remain open. No vendor contact, trial, purchase or data acquisition.
- Report: [Phase 406](https://github.com/jafelix81/NuevaEstrategia/blob/main/research/PHASE406_CBOE_OPTION_TRADES_OPRA_SCHEMA_AND_TRADE_CONDITION_AUDIT_2026-11-14.md); structured summary: [JSON](https://github.com/jafelix81/NuevaEstrategia/blob/main/research/PHASE406_CBOE_OPTION_TRADES_OPRA_SCHEMA_SUMMARY_2026-11-14.json).

## Strategy controls after Phases 405–406

- F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.
- No Smart Money signal admitted; no new return/alpha/OOS/bootstrap/LOO/holdout test.
- No universe, parameter, capital, exposure or production change.
- No vendor purchase, trial, account or contact.


## Phase 407 — Cboe SLIM evidence reconciliation and Option Trades PIT-delivery gate (2026-11-14)

- Phase 407 adds a material literature correction to Phase 406. Amaya, Garcia-Ares, Pearson & Vasquez (2025-04-07), *New Evidence on the Performance of Customer Options Trades* (Cboe-hosted; acknowledges Options Institute data-research grant support), finds that the BPS-style quote rule misclassifies 42.4% of Cboe SLIM trades / 42.6% of volume in its Cboe subset. 42.4% of SLIM trades / 42.6% of volume are closing trades; opening volume is 57.4%. Cboe customer capacity is >98% of SLIM volume, but the paper notes "customer" includes hedge funds, mutual funds and other institutional public customers; it is not a retail or beneficial-owner label.
- The paper reports average net lifecycle P&L of +$0.34m/day (t=0.29) for Jan 2020–Jun 2023 and +$2.07m/day (t=1.19) for Jan 2020–Jun 2021. Both are statistically insignificant; net P&L excludes commissions. It cannot match individual closing trades to their opening trades and assumes positions opened in the SLIM channel close in that channel. This is not an underlying-equity prediction test and does not establish alpha. Source: https://cdn.cboe.com/resources/education/research_publications/Retail_Profitability.pdf.
- Correct interpretation: SLAN/SLIM is an execution-mechanism proxy, not beneficial-owner identity. Do not label customer flow as retail/institutional informed flow. Separate estimated option-side direction, capacity, opening/closing and complex/package structure; quote-rule aggressor signing may be materially misclassified. The 2025 paper challenges blanket "retail loses" claims but does not demonstrate predictive equity alpha.
- Cboe Option Trades historical-start conflict: product page advertises Jan 2012; DataShop FAQ availability table lists Jan 2010. Keep start unresolved until actual date/symbol availability or written clarification. Product page: https://datashop.cboe.com/option-trades ; FAQ: https://datashop.cboe.com/faqs.
- Cboe FAQ says daily files are T+1 via SFTP, typically 00:05–03:00 ET, but delays can push delivery until after the next market open; files remain on SFTP for 30 days; intraday delivery requires separate contact. Therefore no assumption of next-open availability: capture actual first receipt, archive raw files/hashes and corrections, and if receipt is after 09:30 ET, defer use to the next eligible session. No account, vendor contact, sample purchase or data acquisition.
- The official condition workbook link was identified (https://datashop.cboe.com/documents/livevol_trade_condition_ids.xlsx) but XLSX bytes were not inspectable; the Option Trades public sample ZIP (https://datashop.cboe.com/download/sample/216) was likewise not inspectable due binary-content handling. No condition map or sample rows are claimed as verified.
- Existing Phase 351 TBT sample remains only a 3% one-day C1 sample (2025-03-28), with 17.86% blank OPEN_CLOSE, 0.45% incomplete contract identity, 69 unmapped SIDE rows and unresolved session/segment semantics. Its sampling rule is unverified; no population calibration or prevalence estimates. See draft PR #38 / branch phase351-cboe-tbt-public-sample-row-grain-audit.
- Report: research/PHASE407_CBOE_SLIM_EVIDENCE_AND_OPRA_PIT_DELIVERY_2026-11-14.md; structured summary: research/PHASE407_CBOE_SLIM_EVIDENCE_AND_OPRA_PIT_DELIVERY_SUMMARY_2026-11-14.json.

## Strategy controls after Phase 407

- F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.
- No Smart Money signal admitted; no forward-return, alpha, OOS, bootstrap, LOO or holdout test.
- Holdout remains untouched; no universe, parameter, capital, exposure or production change.
- No vendor purchase, trial, account or contact.


## Phase 408 — SEC Form 144 schedule and SEC 13D/G access-gate recheck (2026-11-15)

- Mainline HEAD at audit start was Phase 407 commit `9edbf49727242ec90f39f42e2da89ab599ecf2e4`. PR #84/#83/#82 are merged. Latest directly inspectable Phase 405 validation run 43650633912 passed 15/15 offline tests, but its live-capture job was skipped because it was a pull-request event.
- The last confirmed live Form 144 poll remains bootstrap run 43639405055 at 2026-11-14 20:48:22Z. Mainline `state.json` remains at poll_count=2 / mode=bootstrap; `events.csv` contains 52 ineligible baseline rows; `feed_observations.csv` contains only its header. Search of capture commit messages finds only the two bootstrap commits. Since the Phase 403 client appends per-feed observations and poll state on every non-manual poll, no successful scheduled poll is evidenced. The GitHub connector cannot list all repository workflow runs, so a queued/in-progress schedule cannot be definitively ruled out; no manual or duplicate capture was started.
- Phase 350 / PR #37 remains blocked: run 43327053770 passed 10/10 offline tests but SEC Archives returned HTTP 403 on request 1/44. Zero parent documents were saved. The effective `SEC_USER_AGENT` shown in the log contains only the project URL and no monitored contact email. Human action required: set/update repository Actions secret `SEC_USER_AGENT` with a project identifier and monitored contact email before resuming; do not paste the email into chat. Artifact 13991999046 preserves the blocked summary.
- Cboe Option Trades sample ZIP and official condition workbook remain inaccessible to current binary inspection tools; no sample rows or mapping were newly validated. Phase 351 TBT remains one-day 3% C1 diagnostics only, with 17.86% blank OPEN_CLOSE, 0.45% incomplete contract identity, 69 unmapped SIDE rows and unresolved segment semantics.
- No new source or signal admitted; no forward returns/alpha/OOS/bootstrap/LOO/holdout test. F80 remains frozen; holdout, universe, capital, exposure and production unchanged. No vendor data acquired.
- Full audit: `research/PHASE408_SEC_CAPTURE_AND_13DG_ACCESS_GATE_RECHECK_2026-11-15.md`.


## Phase 409 recheck — first successful SEC scheduled poll (2026-11-15 03:47 UTC)

- The earlier Phase 409 statement that no scheduled SEC poll had been observed is superseded. Run [43670461605](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43670461605) explicitly has `EVENT_NAME=schedule`; both jobs succeeded and offline regression passed 15/15. Live-capture began 03:01:58Z and completed 03:02:02Z.
- Artifact [14143174642](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43670461605/artifacts/14143174642), SHA-256 `a518f07b6bb6b67582d3c578ff0e8656171179df5c67ef169cfe588c1dd04c3a`. Poll disposition: `POLL_COMPLETE_NO_NEW_ACCESSIONS`; 50 Form 144 + 5 Form 144/A entries; 55 per-feed observations appended; zero new accessions/events/candidate matches/XML resolutions. Both prior latest accessions remained in their feed windows; no possible feed-window gap.
- Mainline state: poll_count=3, mode=schedule, run 43670461605, receipt 2026-11-15T03:02:02Z. The 52 initial events remain baseline-only; no event was newly written; no public-availability certification or signal eligibility.
- This confirms Phase 403 is enabled and has completed a scheduled poll. The earlier human action to verify workflow enablement is no longer required. The cron remains :37; actual job start was 03:01:58Z, so schedule delivery is not an exact wall-clock guarantee. Do not manually duplicate polls; the connector cannot conclusively list queued/in-progress later runs.
- CFTC Phase 384 remains weekday 22:15 UTC. Latest inspected run 43525140200 is still push/bootstrap, 3,035 historical rows, no new events, no alpha authorization. Official next release: Monday 2026-11-16, 3:30 p.m. ET / 20:30 UTC; see https://www.cftc.gov/MarketReports/CommitmentsofTraders/ReleaseSchedule/index.htm. No TFF cadence change is inferred from the semiweekly announcement.
- No new source or signal admitted; no return/alpha/OOS/bootstrap/LOO/holdout test. F80 remains frozen; holdout, universe, parameters, capital, exposure and production unchanged.


## 2026-11-15 — Phase 411 CFTC semiweekly TFF transition readiness

- CFTC Press Release 9316-26 announced a plan for Monday-position/Wednesday-publication and Wednesday-position/Friday-publication COT releases by year-end. The announcement does not explicitly establish TFF Futures Only scope or an effective date.
- The official 2026 calendar remains weekly as of 2026-11-15 (next: Nov 16 for positions Nov 10); TFF Futures Only last updated Nov 6. Treat semiweekly as planned, not effective.
- Phase 384 weekday 22:15 UTC polling already covers possible Wednesday/Friday releases. Its 2–5 day semiweekly detector and weekly-feature suppression are retained. Added a regression for the exact 2,5,2,5-day Monday/Wednesday report-date pattern. No capture workflow or cron change.
- Phase 387 remains weekly-only until TFF prospective report dates confirm a new cadence and a separate preregistration is approved. No signal, return test, or strategy change.
- Report: research/PHASE411_CFTC_SEMIWEEKLY_TRANSITION_READINESS_2026-11-15.md.


- Full Phase 409 SEC scheduled-trigger and CFTC release-clock audit: `research/PHASE409_SEC_SCHEDULED_TRIGGER_DELIVERY_AUDIT_2026-11-15.md` (consolidated after Phase 411).


## Phase 413 — SEC Form 144 schedule-delivery recheck (2026-11-15)

- Main HEAD at audit start: `25fcbf6b5b1e4a44285435bca6f0dc5672bb8b33`. Latest 100 Actions runs, schedule-filtered runs, jobs, logs and artifacts were checked. Zero runs were queued or in progress.
- The only Phase 403 `schedule` event in the inspected history is run [43670461605](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43670461605), 2026-11-15 03:01:47–03:02:06 UTC, using commit `3d450a4d1d27f13663303cbf65f987150571a282`. The workflow at that commit already contained `cron: "37 * * * *"`; no later schedule event appears through 09:14 UTC. The observed run start is not an exact :37 wall-clock execution. One successful scheduled poll confirms enablement but does not demonstrate reliable hourly delivery. No root cause established; no manual dispatch, duplicate workflow, or speculative cron change.
- Both jobs succeeded. Artifact [14143174642](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43670461605/artifacts/14143174642) (SHA-256 `a518f07b6bb6b67582d3c578ff0e8656171179df5c67ef169cfe588c1dd04c3a`) reports 55 feed observations, zero new accessions/events, no feed-window gap at that poll, zero eligible observations. State remains poll_count=3; last receipt 2026-11-15 03:02:02 UTC; 52 initial events baseline-only.
- Phase 384's latest inspected run [43525140200](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43525140200) remains a push/bootstrap, not a scheduled capture; 3,035 historical rows remain ineligible. Next expected weekday capture is 2026-11-16 22:15 UTC after the scheduled 20:30 UTC COT release. Phase 411 run [43681298839](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43681298839) passed 17/17 offline tests and made no CFTC request.
- Repository currently has 56 open PRs, mostly draft/stacked. PR #60 is the merged mainline CFTC activation; open #59 is a different stacked bootstrap PR. PRs #57 and #61 remain draft on non-main bases; #48 Cboe and #37 SEC 13D/G also remain draft. No PR was merged/rebased.
- Phase 20C remains blocked at 328/329 histories (AVB, EA, EQR, LPRO, ROKU, WBD, WBS). No provider mixing or universe reduction. OptionMetrics/Cboe/SEC insider candidates remain feasibility-only.
- No new signal, return/OOS/bootstrap/LOO/holdout test, vendor purchase/contact, credential change, or production change. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen; holdout, universe, capital and exposure unchanged.
- Full audit: `research/PHASE413_SEC_FORM144_SCHEDULE_DELIVERY_RECHECK_2026-11-15.md`.

---

## Current operational status — 2026-11-15 22:06 UTC

- Main HEAD before this audit: `0615d8738bc83ef09e4b3cd5717752821103f36b`. Phase 424 report: `research/PHASE424_SEC_CAPTURE_CADENCE_AND_13DG_ACCESS_GATE_2026-11-15.md`; report commit `f84a7a110667624a08de6367f12bb4c1ea11934a`.
- Latest 100 Actions runs: 7,659 total reported; 62 success, 37 failure, 1 cancelled; no queued/in-progress/waiting/requested run in the latest page. Inspected 261 branches across three pages, 56 open PRs and 63 workflow files. No workflow was started/rerun and no PR changed.
- **SEC Form 144:** latest schedule run [43743993846](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43743993846) passed both jobs; offline regression 15/15; live receipt 17:58:03Z; 55 feed observations, zero new accessions/events/candidate matches and no feed-window gap; artifact [14173342433](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43743993846/artifacts/14173342433). The mainline cron is `37 * * * *`, but the latest three schedule run starts were 03:01:47Z, 11:27:32Z and 17:57:31Z (gaps 8h25m45s and 6h29m59s). No run was visible for the expected 18:37–21:37Z slots by 22:06Z. Treat this as an observed delivery gap, not proof of permanent deactivation; do not manually dispatch or change cron. First-seen precision remains bounded by actual successful poll receipts.
- **CFTC TFF:** mainline workflow `.github/workflows/phase384_cftc_tff_prospective_capture.yml` is active on `main` after PR #60 merged at 2026-11-14 00:45Z; weekday cron is `15 22 * * 1-5`. Latest run [43525140200](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43525140200) remains a branch-push bootstrap: 11/11 tests, 3,035 historical warm-up rows, `BASELINE_ALREADY_EXISTS_NO_OVERWRITE`, zero signal-eligible rows; artifact [14084802705](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43525140200/artifacts/14084802705). Next expected capture: Monday 2026-11-16 22:15 UTC after the 20:30 UTC release. No Sunday capture or manual dispatch.
- **SEC 13D/G:** PR #37 remains open/draft with 44 exact parent accession references. Prior run [43327053770](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43327053770) passed 10 offline tests but stopped on the first SEC Archives request (HTTP 403): 1 attempted, 0/44 retrieved. Human unblock remains: repository owner must add/update Actions secret `SEC_USER_AGENT` with project identifier + monitored contact email. Do not paste the email into chat. Secret values are not readable through this audit; no retry until owner confirms the secret is set. Existing throttle remains 2 requests/second.
- **Form 4:** schema/history and accession PIT remain feasible, but previously measured frozen-universe identity coverage (54.6% in 2016 Q1; 65.4% in 2020 Q1; 76.4% in 2024 Q1; 83.3% in 2026 Q3) is still below the stable full-universe gate. **FINRA Phase 20C** remains blocked at 328/329 valid price histories. Obscura Flow Metrics remains conditional; no source admitted.
- No provider data acquired; no forward-return/alpha/OOS/bootstrap/LOO/holdout test. `F80_TOP20_PARTIAL50_BASELINE_C20`, universe, parameters, holdout, capital, exposure and production unchanged.

## Phase 426 — 2026-11-16: MOM120 exact F80 engine and exposure-matched shadow

- Re-tested the Phase 29 positive MOM120 candidate using the exact Phase 11 v4 frozen engine and its signal calendar, TOP20/PARTIAL50 state machine, position/gross caps and next-open execution. 335/335 tickers loaded; 2,573 cross-sectional snapshots; OOS 2024-01-02 to 2026-11-13; nine OOS 80-session signal refreshes.
- Raw C20 results favored MOM120, but its average gross exposure was higher (68.52% vs 63.30%), so the raw comparison was not accepted as exposure-controlled.
- Ran a separate shadow simulation with both rankings normalized at every daily open to the same 59.8667% gross target, fixed from frozen LTM C20 training-period average exposure (2016–2023). Same 10/20/50 bps per-side costs were applied to selection and gross-normalization trades.
- At C20, matched-exposure MOM120: 2.126x OOS multiple, 1.056 Sharpe, -27.20% max drawdown; frozen LTM: 1.474x, 0.624 Sharpe, -29.39% max drawdown. Average close gross exposure was 59.864% vs 59.853%.
- Paired MOM120-minus-LTM excess: 5.169 bps/day; HAC lag-80 t=3.79; block-bootstrap 95% CI remained positive for 20/40/80/120/160-session blocks; daily LOO positive 100%; eight of ten rebalance cycles positive and cycle LOO positive for every omission. Cost sensitivity remained positive at 10/20/50 bps per side.
- MOM120 is highly redundant with LTM (mean cross-sectional Spearman 0.948; TOP20 overlap 15.78/20). It is a momentum reweighting, not a new smart-money source.
- Decision: PROMISING_HISTORICAL_DIAGNOSTIC_REQUIRES_PROSPECTIVE_CONFIRMATION. This is not a fresh holdout: 2024+ was already examined in Phase 29/30, the 335-name universe is not PIT/survivorship-free, and only nine OOS rebalance refreshes are available. Phase 29 validation was weak.
- No baseline, holdout, universe, parameters, capital, production or exposure policy was changed. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.
- Next: prospective shadow tracking, point-in-time universe reconstruction, and a MOM120 residual/conditional test versus LTM before any promotion.
- Final Actions run: [43789923762](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43789923762); artifact [14191029663](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43789923762/artifacts/14191029663); report [Phase 426](research/PHASE426_MOM120_FROZEN_F80_EXACT_ENGINE_AND_EXPOSURE_MATCHED_SHADOW_2026-11-16.md).

## Post-Phase 426 mainline audit — 2026-11-16 02:08 UTC

- Main HEAD: 0861881c02eced895d1ee50b675d1e908420116a. PR #90 merged cleanly; Phase 426 report, script and isolated workflow are now on main.
- Latest 100 Actions runs: 61 success, 38 failure, 1 cancelled (7,665 total runs reported). The two Phase 426 failures were transient implementation/serialization fixes; final run 43789923762 passed. No active, queued or in-progress runs after merge.
- Repository audit: 262 branches, 56 open PRs, 64 workflow files. No unrelated PR was merged and no production workflow was dispatched.
- SEC Form 144 latest scheduled run remains 43773157505 (23:08:24Z), successful with 55 feed observations and zero new eligible filings. No 00:37Z hourly run was visible at this audit; cadence remains unproven. No manual dispatch or cron change.
- CFTC TFF remains bootstrap-only (3,035 historical warm-up rows; zero eligible observations). Next expected prospective capture remains Monday 2026-11-16 22:15 UTC after the 20:30 UTC release. No early or duplicate capture.
- SEC 13D/G remains gated on repository owner setting SEC_USER_AGENT with a project identifier and monitored contact email; FINRA Phase 20C remains at 328/329 valid price histories. No new Smart Money source passed admission.
- F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen. Phase 426's MOM120 result is a promising historical diagnostic only; prospective confirmation and PIT universe work are required before any promotion.



## Phase 430 — options signal identification and borrow-fee confounding (2026-11-16)

- Literature update: Pan & Poteshman (2006) find predictive content in buyer-initiated option volume that opens new positions; generic volume/put-call ratios do not reproduce that construct. Muravyev, Pearson & Pollet (2025, JFE 172, 104153) find IV spread/skew return predictability is substantially explained by stock-borrow fees; excluding high-fee stocks reduces predictability by at least two-thirds and fee-adjusted portfolio abnormal returns are insignificant. Do not treat raw IV spread/skew as Smart Money alpha; require point-in-time borrow-fee control or demote to friction/context features. FINRA short interest/short volume are not borrow-fee substitutes.
- Cboe Open-Close remains the leading conditional prospective source because it distinguishes capacity and opening/closing position-side flow, but its buy/sell fields are not aggressor flags, capacity is not beneficial-owner identity, and four Cboe venues are not all OPRA. ThetaData trade_quote provides a separate prior-NBBO aggressor estimate but lacks capacity/open-close. Do not collapse these measurements or call either institutional flow.
- No sample, license, historical PIT, coverage gate, return/alpha/OOS/LOO/holdout test or signal admission. F80, universe, parameters, capital, exposure and production remain unchanged.
- Report: [Phase 430](research/PHASE430_OPTIONS_SIGNAL_IDENTIFICATION_BORROW_FEE_CONFOUNDING_2026-11-16.md).
- Operational preflight at 2026-11-16 05:35 UTC: latest 100 Actions runs 62 success / 37 failure / 1 cancelled (7,666 total reported); zero active/queued/waiting/requested. Inspected 264 branches, 56 open PRs and 64 workflows. SEC Form 144 run 43795660996 passed both jobs and 15/15 tests, appended 55 observations, zero new accessions/events/eligible observations; artifact 14194203412, SHA-256 40211212baf071dcc5eb232c923bebbcc4d65708b95eaa26264002363a782cb9. Last receipt 03:02:04 UTC; prior receipt 23:08:38 UTC (3h53m26s). Workflow run_number 12 is distinct from persisted poll_count 7; state history has seven capture commits, while feed_observations has 275 rows over five scheduled run IDs because its ledger was initialized after two bootstrap captures.
- CFTC TFF remains bootstrap-only (3,035 warm-up rows, zero eligible); next expected capture 2026-11-16 22:15 UTC after 20:30 UTC release. SEC 13D/G still awaits SEC_USER_AGENT with monitored contact; FINRA Phase 20C remains 328/329 valid price histories. No workflow was dispatched or duplicated.


## Phase 431 — SEC Form 4 AFF10B5ONE schema and semantics audit (2026-11-16)

- Reused immutable Phase 39 actual-file artifact 12781850078 from run 40606706518 (outer ZIP SHA-256 203d7b1d2e29c999da318456af72e621cb30ef9a470d8f1610d088f9bebecb66); no new SEC request.
- Actual 2012Q1 SUBMISSION.tsv has no AFF10B5ONE field across 63,678 Form 4/4A filings; classify as unknown, never unchecked. Actual 2026Q3 SUBMISSION.tsv has AFF10B5ONE (also present in archive metadata and HTML readme), but NONDERIV_TRANS.tsv does not. The SEC-hosted PDF readme table omits the field, so vintage-specific actual TSV + archive metadata take precedence.
- 2026Q3 Form 4/4A: 34,148 filings; 5,035 checked (14.74%) and 29,113 unchecked. Raw encodings include 1/true and 0/false. AFF10B5ONE is accession/filing-level, not transaction-row-level. 1,608 checked filings with transaction rows have multiple distinct transaction codes; 1,573 include S plus another code and two include P plus another code. Do not blindly propagate the flag to every row; checked accessions are conservatively plan-associated/contaminated unless original filing/footnotes allow adjudication.
- Form 4/4A P-code sample: 5,183 rows / 3,211 accessions, 82 checked accessions (2.55%); P means open-market **or private** purchase. S-code: 25,430 rows / 9,837 accessions, 4,777 checked (48.55%). These are filing-level associations, not row-level labels. Form 5 P/S rows are excluded from the Form 4 feature counts.
- SEC final rule: effective 2023-02-27; amended Forms 4/5 compliance from 2023-04-01. SEC C&DI 135.04 says the checkbox does not apply to plans adopted before the amendments' effective date. Unchecked does not mean discretionary; checked says intended to satisfy amended Rule 10b5-1(c), not legal validation of the affirmative defense. Quarterly bulk data remain a historical aid; use accession-level EDGAR acceptance time for PIT.
- Decision: schema/semantics gate PASS; Form 4 still NOT admitted for alpha because legacy identity remains 53/96 (55.21%), below the 95% full-universe gate. Next: inspect 2023Q2/Q3 actual vintages and continuity, footnote/Item 408 plan context, and continue effective-dated issuer/security identity. No return/alpha/OOS/LOO/holdout test.
- Report: research/PHASE431_FORM4_AFF10B5ONE_SCHEMA_AND_SEMANTICS_AUDIT_2026-11-16.md; reproducible script/test and compact sample JSON are adjacent.
- PR #94's hosted regression run [43816028156](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43816028156) completed successfully: compile passed, 5/5 offline tests passed. No SEC request, data purchase or production change.

## Operational preflight — 2026-11-16 06:20 UTC

- Main HEAD before Phase 431: 61cece0bb79e34bc84c0fda4c080791855b32146 (Phase 430). Latest 100 Actions runs before PR #94: 7,666 historical runs, 62 success / 37 failure / 1 cancelled; queued=0 and in-progress=0. Inspected all 265 branches (three pages), 56 pre-existing open PRs, and 64 existing workflows. Phase 431 adds one PR-only regression workflow; PR #94 is the 57th open PR while under review. No existing scheduled workflow was dispatched, rerun or duplicated.
- Latest SEC Form 144 scheduled run [43795660996](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43795660996): both jobs successful; 15/15 offline tests; live receipt 2026-11-16 03:02:04Z; 55 feed observations; zero new accessions, events, candidate matches, research-eligible or signal-eligible observations; no feed-window gap. Artifact [14194203412](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43795660996/artifacts/14194203412), SHA-256 40211212baf071dcc5eb232c923bebbcc4d65708b95eaa26264002363a782cb9. The previous receipt was 23:08:38Z (3h53m26s earlier); scheduled delivery remains irregular.
- CFTC TFF latest run [43525140200](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43525140200) remains a push/bootstrap, not a prospective scheduled capture: 11/11 tests, 3,035 historical warm-up rows, zero signal-eligible rows. Next expected first-receipt poll is 2026-11-16 22:15 UTC after the 20:30 UTC CFTC release. No early or duplicate capture.
- FINRA Phase 20C remains at 328/329 valid price histories. SEC 13D/G still awaits a monitored-contact SEC_USER_AGENT secret. No provider mixing, universe reduction or retry.
- No new source/signal admitted. No return/alpha/OOS/LOO/holdout test. F80_TOP20_PARTIAL50_BASELINE_C20, holdout, universe, parameters, capital, exposure and production remain unchanged.


## Phase 431 mainline merge verification — 2026-11-16 06:22 UTC

- PR #94 merged by squash to main in commit 103dbb3c4e4c6eaeb9ab2a5deb34df1bd2545b55.
- Final PR regression run [43816138832](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43816138832) succeeded: compile passed and 5/5 offline tests passed. Initial PR run [43816028156](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43816028156) also passed. No artifact was expected from this test-only workflow.
- Post-merge repository audit: latest 100 runs show 62 success / 37 failure / 1 cancelled (7,668 total historical runs); zero queued/in-progress. Inspected 266 branches and 56 open PRs. Workflow count is 65 after adding the Phase 431 PR-only regression workflow. No scheduled workflow was duplicated or manually dispatched.
- Phase 431 report, audit script, tests, compact sample summary and SMART_MONEY_RESEARCH_STATE.md are present on main. No return/alpha/OOS/LOO/holdout test, source admission, or production change.
- F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.


## Phase 432 — Item 408 trading-arrangement PIT feasibility (2026-11-16)

- New candidate source: SEC Regulation S-K Item 408(a) quarterly disclosure of director/officer Rule 10b5-1 and non-Rule 10b5-1 trading arrangements. Decision: structured-source and schema feasibility PASS; PIT is conditional on EDGAR acceptance time; historical depth limited to staggered 2023 starts; universe/person coverage unmeasured; NOT admitted for alpha.
- SEC final rule effective 2023-02-27. Form 4/5 checkbox compliance applies to filings on/after 2023-04-01. Item 408(a) periodic-report compliance starts with first full fiscal period beginning on/after 2023-04-01 for non-SRCs and 2023-10-01 for SRCs. Calendar-year first expected quarters: 2023 Q2 and 2023 Q4 respectively. Item 408(a) covers domestic issuer directors/officers only, not all Section 16 reporting persons; FPIs and registered investment companies are outside this Reg S-K requirement.
- ECD taxonomy provides IndividualAxis and TradingArrAxis plus standard facts for person name/title, Rule/non-Rule adoption/termination, adoption/termination dates, duration/expiration, aggregate shares and material-terms text block. Parser must preserve both dimensions, contextRef, units and hidden iXBRL facts. Natural expiration/completion is not a reportable termination (SEC C&DI 133A.01); absent termination is not evidence a plan remains active.
- Real SEC sample: NOW Inc. 2023 Q3 10-Q accession 0001373715-23-000419 accepted 2023-10-25 19:20:50Z. It reports CEO William R. McDermott's Rule 10b5-1 plan adopted 2023-08-31 (30,489 shares plus net shares from 9,986 gross shares; expiration 2025-02-18) and director Paul E. Chamberlain's plan adopted 2023-08-21 (540 shares; expiration 2024-09-03). Acceptance preceded the 90-day dates by 35 and 25 days respectively. This is a real ex-ante example, not evidence all disclosures precede first plan trades; compare each filing acceptance against the plan's rule-based earliest eligible date.
- Use EDGAR acceptance timestamp as knowledge time, never plan adoption date or period end. Version 10-Q/A amendments as new events. Item 408 has no individual owner CIK; link names to Form 4 owners only with auditable match grades. Aggregate shares are plan capacity, not actual execution; do not sum multiple contexts/plan dimensions blindly. Distinguish Rule and non-Rule plans.
- Historical coverage is short (roughly 3–3.5 years through 2026 Q3) and event-sparse; SEC Form 345 bulk page says 2023–2025 datasets were updated in July 2025 to include AFF10B5ONE, but 2023Q2/Q3 ZIP bytes were not independently hash-verified in this phase. No alpha/OOS/LOO/holdout test or signal admission. Next: parser + stratified filing census, PIT issuer/person identity coverage audit, prospective raw ledger.
- Report: [Phase 432](research/PHASE432_ITEM408_TRADING_ARRANGEMENTS_PIT_FEASIBILITY_2026-11-16.md).
- Operational preflight 2026-11-16 ~08:08 UTC: latest 100 Actions runs 62 success / 37 failure / 1 cancelled (7,668 total reported), zero active/queued. Inspected 266 branches, 56 open PRs and 65 workflow files. Main HEAD before Phase 432: e84b23183e59ccd91e11f37b65c87f31976e4fdd. PR #94 is merged; final run [43816138832](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43816138832) succeeded (compile + 5/5 offline tests; no artifact expected).
- SEC Form 144 latest known run [43795660996](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43795660996) passed both jobs and 15/15 offline tests; live capture appended 55 feed observations, zero new accessions/events/eligible observations, no feed-window gap; artifact [14194203412](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43795660996/artifacts/14194203412), SHA-256 40211212baf071dcc5eb232c923bebbcc4d65708b95eaa26264002363a782cb9. The workflow cron is `37 * * * *`; no later scheduled run was present in the latest Actions page by 08:08Z, so expected slots 03:37–07:37Z were not observed. Treat this as a delivery gap; do not manually dispatch or alter the cron.
- CFTC TFF latest run [43525140200](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43525140200) is a push/bootstrap on the activation branch, not a prospective scheduled capture: 11/11 tests, 3,035 warm-up rows, zero signal-eligible rows, no persistent capture changes; artifact [14084802705](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43525140200/artifacts/14084802705), SHA-256 c7a652038336f852e3c51792d1bdc96ebc1368176bdafdae0693332fb4224eef. Next scheduled capture remains 2026-11-16 22:15 UTC after the 20:30 UTC release; do not run early or duplicate it.
- SEC 13D/G PR #37 remains draft and blocked on repository owner adding monitored-contact secret `SEC_USER_AGENT`; no retry until confirmed. FINRA Phase 20C remains at 328/329 valid price histories.
- No source/signal admitted, no return/alpha/OOS/LOO/holdout test, no data purchase and no production change. `F80_TOP20_PARTIAL50_BASELINE_C20`, holdout, universe, parameters, capital and exposure remain frozen.


## Phase 433 — Item 408 parser scaffold and EDGAR acceptance-clock correction (2026-11-16)

- Corrected Phase 432's sample: CIK 0001373715 is ServiceNow, Inc., not "NOW Inc."; its 2023 Q3 Form 10-Q Item 5 lists three plans (Gina Mastantuono, William R. McDermott and Paul E. Chamberlain), not two. The omitted CFO plan is 2023-07-28, 317 shares plus net shares from 8,019 gross vesting shares, stated expiration 2024-05-24. CEO: 2023-08-31, 30,489 plus net shares from 9,986 gross vesting shares, expiration 2025-02-18. Director: 2023-08-21, 540 shares, expiration 2024-09-03. These are plan terms/capacity, not executions.
- Material PIT correction: SEC SGML header `<ACCEPTANCE-DATETIME>20231025192050` is Eastern wall-clock, not 19:20:50Z. SEC PDS specification labels acceptance time EST; 17 CFR 232.12–.13 specifies EST or EDT whichever is currently in effect. On 2023-10-25 New York was EDT (UTC−04:00), so the converted instant is 2023-10-25T23:20:50Z. The official 10-Q filing date is 2023-10-26 because acceptance occurred after the 5:30 p.m. Eastern cutoff. Earlier Phase 432 wording labelled the raw clock UTC and was four hours too early.
- Additional no-lookahead refinement: SEC says there is no timestamp for when filing content first becomes available on sec.gov; documents are often available 1–3 minutes after acceptance, sometimes materially later. Treat acceptance as an EDGAR event, not guaranteed external availability. For historical daily tests, use next regular trading session after Eastern acceptance date unless a captured PDS/first-seen receipt proves earlier availability. Preserve acceptance and official filing date separately.
- Added `research/phase433_item408_ixbrl_parser.py`: standard-library Inline XBRL parser preserving IndividualAxis/TradingArrAxis, contexts, hidden facts, continuation chains, nil/unresolved states, numeric scale and duplicate fact grain; no plan-status, execution, intent or aggregation inference. Added 12 synthetic regression tests in `research/test_phase433_item408_ixbrl_parser.py`; all 12 passed locally. The fixture is synthetic, not raw ServiceNow filing bytes; real-byte integration/hash remains pending.
- Report: `research/PHASE433_ITEM408_PARSER_AND_ACCEPTANCE_CLOCK_CORRECTION_2026-11-16.md`. PR-only regression workflow: `.github/workflows/phase433_item408_ixbrl_parser.yml`.
- Admission: parser scaffold PASS on synthetic fixtures only; real raw-file integration PENDING; exact public dissemination timestamp unavailable in archive; history limited to staggered 2023 start; issuer/security coverage unmeasured; person-to-Form-4 identity unresolved; alpha/OOS NOT AUTHORIZED. The SEC contact secret `SEC_USER_AGENT` remains a prerequisite for automated raw-file retrieval; no secret was read or changed.
- No alpha, return, OOS, bootstrap, LOO or holdout test; no new source/signal admitted; no data purchased. `F80_TOP20_PARTIAL50_BASELINE_C20`, holdout, universe, parameters, capital, exposure and production remain frozen.

## Operational preflight — 2026-11-16 11:36 UTC (before Phase 433 changes)

- Main HEAD: `15c07c33b44d8ca2f8aed0788f8f2b8b1ab77a82`. Latest 100 Actions runs: 7,668 total historical runs reported; returned page 62 success / 37 failure / 1 cancelled; zero active, queued, waiting, pending or requested runs. Inspected all 267 branches across three pages, 56 open PRs, and 65 workflow files. No running workflow was duplicated.
- Latest Phase 431 regression run [43816138832](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43816138832): offline-regression job succeeded; compile passed; 5/5 tests passed; no artifact expected.
- Latest SEC Form 144 run [43795660996](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43795660996): both offline-regression and live-capture jobs succeeded; 15/15 offline tests; live receipt 2026-11-16 03:02:04Z; 55 feed observations, zero new accessions/events/eligible observations. Artifact [14194203412](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43795660996/artifacts/14194203412), 1,183 bytes, SHA-256 `40211212baf071dcc5eb232c923bebbcc4d65708b95eaa26264002363a782cb9`. The capture log shows the append-only state commit and artifact upload. Scheduled delivery gap remains; no manual dispatch or cron change.
- Latest CFTC TFF run [43525140200](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43525140200): prospective-capture job succeeded; 3,035 warm-up rows; zero signal-eligible rows; no persistent capture changes. Artifact [14084802705](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43525140200/artifacts/14084802705), SHA-256 `c7a652038336f852e3c51792d1bdc96ebc1368176bdafdae0693332fb4224eef`. Next expected first-receipt poll remains 2026-11-16 22:15 UTC after the 20:30 UTC release; not run early.
- FINRA Phase 20C remains 328/329 valid price histories. Form 4 identity remains 53/96 in the audited legacy sample. SEC 13D/G automated retrieval remains blocked on the monitored-contact SEC_USER_AGENT secret. No provider mixing, universe reduction, retry or purchase.
- No source/signal admitted; no return/alpha/OOS/LOO/holdout test. F80 and production remain unchanged.


## Phase 433 mainline merge verification — 2026-11-16 11:46 UTC

- PR [#96](https://github.com/jafelix81/NuevaEstrategia/pull/96) merged by squash to main at `3a4626830f046e9accd38c2eda09694d8c21d23a`.
- Hosted PR workflow [43860427565](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43860427565) completed successfully. Its only job, `offline-regression`, passed compilation and all 12/12 Item 408 parser tests. No artifact was configured or expected.
- Main HEAD verified at the merge commit. Phase 433 report, parser, tests, workflow and updated research state are present on main.
- Post-merge repository audit: latest 100 Actions runs 62 success / 37 failure / 1 cancelled; 7,669 total historical runs reported; zero active/queued/waiting/requested. Inspected all 268 branches (100/100/68), 56 open PRs and 66 workflow files. No existing workflow was dispatched, rerun or duplicated.
- Merge verifies only the synthetic parser contract and the corrected public-record interpretation. Raw ServiceNow filing bytes, SHA-256 and real-file parser integration remain pending the declared SEC_USER_AGENT prerequisite. No alpha/OOS/LOO/holdout test, source admission, data purchase or production change.
- `F80_TOP20_PARTIAL50_BASELINE_C20`, holdout, universe, parameters, capital, exposure and production remain frozen.


### Phase 433 addendum — SEC C&DI 120.29 cooling-off dates (2026-11-16)

- Checked SEC C&DI Question 120.29. The filing date of the relevant 10-Q/10-K does not count as the first business day; if filed Monday, trading may commence Thursday absent holidays. For ServiceNow's Thursday 2023-10-26 10-Q filing, the two following business days were Friday 2023-10-27 and Monday 2023-10-30, so the first potential trading date after that limb expired was Tuesday 2023-10-31.
- Assuming no later plan modification or other restriction, earliest Rule 10b5-1 cooling-off dates are: Gina Mastantuono 2023-10-31 (later than her 90-day date 2023-10-26); William R. McDermott 2023-11-29 (90-day limb dominates); Paul E. Chamberlain 2023-11-20 (90-day date 2023-11-19 fell on Sunday; next regular session). Conservative Item 408 availability begins no earlier than the 2023-10-26 session: five calendar days before Gina's potential first trade, 34 before McDermott's and 25 before Chamberlain's. This is regulatory timing only, not evidence of execution or plan continuity.
- Updated report: `research/PHASE433_ITEM408_PARSER_AND_ACCEPTANCE_CLOCK_CORRECTION_2026-11-16.md`. Source: SEC Exchange Act Rules C&DI 120.29, https://www.sec.gov/rules-regulations/staff-guidance/corporation-finance-interpretations/exchange-act-rules.

 
## Phase 434 — Item 408 / Form 4 cross-source temporal reconciliation (2026-11-16)

- Hand-audited ServiceNow 2023 Q3 Item 408 against selected Form 4 XML records for Gina Mastantuono, William R. McDermott and Paul E. Chamberlain. Casebook, analyzer and tests: research/PHASE434_ITEM408_FORM4_CASES_2026-11-16.json, research/phase434_item408_form4_temporal_reconciliation.py, research/test_phase434_item408_form4_temporal_reconciliation.py; report: research/PHASE434_ITEM408_FORM4_CROSS_SOURCE_TEMPORAL_RECONCILIATION_2026-11-16.md.
- Gina: Form 4 accession 0001373715-23-000411 has AFF10B5ONE=1 and two S-coded, plan-footnoted disposals dated 2023-10-09 (193 shares each; 386 total) tied to a plan dated 2023-07-28. The Item 408 10-Q was filed 2023-10-26. Under SEC C&DI 120.29 date-only calculation, the two-business-day limb expires 2023-10-30 and the first subsequent weekday session is 2023-10-31. The 2023-10-09 transactions precede that calculated threshold. Flag as an apparent chronology inconsistency only, not a legal conclusion; the cooling-off condition governs the affirmative defense, not a blanket ban on trading. A later 922-share S-coded Form 4 disposal is dated 2023-11-01.
- William: Item 408 adoption 2023-08-31; first observed plan-footnoted S-coded Form 4 event in this sample 2024-02-20, after the 2023-11-30 conservative first session. Item 408 preceded this observed event by 117 calendar days.
- Paul: Item 408 adoption 2023-08-21 vs Form 4 footnote adoption 2023-08-31, a 10-day discrepancy. The 135-share S-coded Form 4 transaction dated 2023-11-30 is after either calculated threshold.
- Sample result: 3 plans, 1 adoption-date mismatch, 1 plan with a selected S-coded transaction before the Item 408-based calculated threshold, and 2 plans where Item 408 filing preceded the first observed S-coded transaction. These are descriptive counts from one issuer, not a population estimate.
- Method rule: keep AFF10B5ONE as a form-level filer flag; count plan-linked transactions only when row-level footnotes explicitly tie them to the plan; do not infer open-market venue, plan continuity, execution of disclosed capacity, or legal compliance. Use filing/first-seen availability, never plan adoption date, for PIT.
- Item 408 remains a conditional potential-supply source. Universe coverage, full lifecycle, identity coverage across the 335-stock universe and incremental value versus LTM/F80 remain unaudited. No alpha/OOS/LOO/holdout test; no source admission.
- No production, trading parameter, universe, capital or exposure changes. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.

## Operational preflight — 2026-11-16 12:57 UTC

- Main HEAD before Phase 434: 292a5286a34b330d830cec7aefa29d3f2774da6c. Latest 100 Actions runs: 7,670 total historical runs reported; 62 success / 37 failure / 1 cancelled; zero active, queued, waiting, pending or requested runs. Latest SEC Form 144 run 43862500790 (11:59:13Z) completed successfully with both jobs passing; 55 feed observations, zero new accessions/events/eligible observations; append-only state commit 292a528; artifact 14223876987 (1,181 bytes; SHA-256 a1a806b330723ab6d8487727518b80fe70ea3ed93a9a30a93720a09f904d74aa). The interval from the prior capture at 03:01:52Z was 8h57m21s; cadence remains irregular.
- Latest CFTC TFF capture remains run 43525140200 (2026-11-13 23:10:50Z): prospective-capture job successful, 3,035 historical warm-up rows, zero signal-eligible rows, no persistent capture changes; artifact 14084802705 (1,068 bytes; SHA-256 c7a652038336f852e3c51792d1bdc96ebc1368176bdafdae0693332fb4224eef). No prospective receipt yet. Next expected first-receipt poll remains 2026-11-16 22:15 UTC after the 20:30 UTC release; not run early.
- Phase 433 Item 408 PR regression run 43860427565 succeeded; 12/12 tests passed, no artifact configured. Latest 100-run sample contained no active run.
- Inspected latest 100 Actions runs, latest SEC Form 144 and CFTC jobs/logs/artifacts, Phase 433 regression, latest commits, all 268 branches (100/100/68), 56 open PRs and 66 workflows. No running workflow was duplicated or manually dispatched.
- FINRA Phase 20C remains 328/329 valid price histories; Form 4 legacy identity audit remains 53/96; SEC 13D/G raw retrieval still requires the monitored-contact SEC_USER_AGENT secret. No secret was read or changed.

 
## Phase 434 mainline merge verification — 2026-11-16 13:11 UTC

- PR #97 merged by squash at commit ceb2b8e937fa00718902db25dbd5919b7e6efdf6. Mainline contains the Phase 434 report, casebook, analyzer, tests, extended regression workflow and this research-state entry.
- Hosted regression run 43873169362 completed successfully: compile passed; all 12 Phase 433 parser tests and 10 Phase 434 reconciliation tests passed (22 total). No artifact was configured or expected.
- Post-merge Actions audit: 7,671 total historical runs; latest 100 = 62 success / 37 failure / 1 cancelled; zero active/queued/waiting/requested runs. Latest SEC Form 144 capture remains 43862500790; latest CFTC prospective capture remains 43525140200. No workflow was manually dispatched or duplicated.
- Repository audit after merge: 269 branches across three pages (100/100/69), 56 open PRs, 66 workflows. PR #97 is closed/merged.
- Phase 434 remains a one-issuer source-semantic case study only. It does not establish legal noncompliance, universe coverage, alpha or OOS edge. No source admission or production change.


## Phase 435 — Compass Item 408 / Form 4 / Form 144 execution reconciliation — 2026-11-16

- Added a second issuer case study: Compass, Inc. (COMP), CIK 0001563190. The 2024-06-30 Form 10-Q (accession 0001563190-24-000141), filed 2024-08-02, disclosed a May 10, 2024 Rule 10b5-1 arrangement for up to 10,500,000 shares by Robert Reffkin and the 2021 Reffkin Remainder Interest Trust, expiring 2025-12-31.
- The same 10-Q reports 505,199,755 shares outstanding as of 2024-07-29. The plan ceiling equals 2.0784% of that dated share count.
- The later Form 144 (accession 0001968582-24-000960; filed 2024-11-04) lists nine sales from 2024-08-12 through 2024-09-10: 3,000,000 direct Reffkin shares plus 500,000 trust shares, 3,500,000 total, gross proceeds $17,131,613. This is 33.3333% of the disclosed ceiling and 0.6928% of the dated shares-outstanding figure.
- First reported sale: 2024-08-12, ten calendar days after the 10-Q filing, with five complete intervening trading sessions (Aug 5–9). Plan adoption preceded public filing by 84 calendar days. The adoption date is not the PIT signal date; use filing date and next-session eligibility.
- Two selected Form 4 accessions independently corroborate 2.37m shares (67.7143% of the Form 144 total): 0001563190-24-000146 (filed Aug 14; Aug 12–13 transactions) and 0001563190-24-000150 (filed Aug 27; Aug 23–26 transactions). Form 4 rows are cross-checks only and are not double-counted on top of Form 144.
- The 7.0m difference between the plan ceiling and observed Form 144 sales is not interpreted as active remaining capacity. The sample is one issuer/one plan, not a coverage census or alpha test. Certified first-public-receipt timestamp, multi-issuer coverage, lifecycle/amendment handling, returns, price impact, incremental value vs LTM/F80, OOS, bootstrap, LOO and holdout were not tested.
- Decision: retain Item 408 as a conditional potential-supply / overhang source; no signal admitted. No production, universe, holdout, capital, exposure or frozen baseline changes.
- Added casebook, Decimal-based analyzer and 11 offline tests. Extended the existing Phase 433/434 regression workflow rather than creating a new workflow.

### Phase 435 preflight and CI — 2026-11-16 14:00 UTC

- Before changes, latest Actions list: 7,671 total runs; latest 100 = 62 success / 37 failure / 1 cancelled. Latest runs: Phase 434 regression 43873169362 success (22 tests); SEC Form 144 capture 43862500790 success; Phase 433 regression 43860427565 success. No active or queued runs (both status queries returned zero).
- SEC Form 144 run 43862500790: both jobs succeeded; live capture returned POLL_COMPLETE_NO_NEW_ACCESSIONS, no possible feed-window gap, zero research-observation-eligible rows and zero signal-eligible rows. Artifact 14223876987 SHA-256 verified in its run metadata.
- CFTC TFF run 43525140200: prospective-capture job succeeded, 11/11 tests passed, but capture output was BASELINE_ALREADY_EXISTS_NO_OVERWRITE and SIGNAL_ELIGIBLE_HISTORICAL_ROWS=0. Artifact 14084802705, SHA-256 c7a652038336f852e3c51792d1bdc96ebc1368176bdafdae0693332fb4224eef. No new eligible observation; next scheduled receipt is still 2026-11-16 22:15 UTC after the 20:30 UTC release, so it was not run early.
- Inspected all 269 branches across three pages (100/100/69), all 56 open PRs, 66 workflow files, latest 12 Actions runs, and relevant Phase 433/434, SEC Form 144 and CFTC jobs/logs/artifacts. No running workflow was duplicated or manually dispatched.


### Phase 435 merge verification — 2026-11-16 14:07 UTC

- PR #98 merged by squash at main commit 943b0cb21ff1c70f8657bbd9f52e3bdad32a27ac. Mainline contains the Compass casebook, analyzer, 11 tests, report, extended regression workflow and Phase 435 state entry.
- Hosted regression run 43882300678 completed successfully: Python compilation passed; all 33 offline tests passed (12 Phase 433 + 10 Phase 434 + 11 Phase 435). No artifact was configured or expected.
- Post-merge Actions audit: 7,672 total runs; latest 100 = 62 success / 37 failure / 1 cancelled; zero active and zero queued runs. Latest SEC Form 144 capture remains 43862500790; latest CFTC prospective capture remains 43525140200.
- Repository audit after merge: 270 branches across three pages (100/100/70), 56 open PRs, 66 workflow files. PR #98 is closed/merged.
- No workflow was manually dispatched or duplicated. No trading code, baseline, universe, holdout, capital, exposure or production configuration changed.


## Phase 436 — Item 408 cross-issuer schema and plan-semantics stress audit — 2026-11-16

- Added a purposive six-issuer SEC sample: Juniper Networks (JNPR), Dexcom (DXCM), CarGurus (CARG), Powell Industries (POWL), Celanese (CE), and General Mills (GIS). This is a schema/semantics stress sample, not a random sample, universe coverage estimate, or alpha sample.
- The casebook contains 12 plan actions: 11 adoptions and one termination. Direction classes: 9 sell, 1 buy, 1 exercise-and-sell, and 1 unresolved. One action is a $45,000 plan termination, not a share count. No amounts are summed across USD/shares, buy/sell, gross/net, conditional awards or unresolved direction.
- Juniper's 188,669-share row is under a “purchased or sold” heading and does not resolve direction; it remains unknown. Celanese's 4,000-share plan is explicitly in the purchased column. General Mills' 57,879-share plan is tied to stock-option exercise and sale. CarGurus includes both new adoptions and a prior plan termination, and gross future-award amounts before withholding. Dexcom has future vesting/tax/PSU/ESPP/limit-order caveats and a trust relationship. Powell's filing supplies explicit future plan-window start dates.
- Code review: the current Phase 433 ECD concept allowlist contains aggregate-available and text-block concepts but no dedicated buy/sell direction concept. Direction must be recovered from narrative/table semantics or left unknown; the aggregate-available fact alone is not a sale signal.
- First eligible sessions are conservative next-regular-session boundaries after the filing date. SEC filing-index acceptance timestamps are preserved in Eastern time but are not certified first-public receipt.
- Decision: Item 408 remains a conditional plan-activity / potential-supply source, not an admitted sell signal. The naive “shares in 10b5-1 plan = future selling” feature is rejected because it would misclassify purchases, exercise-and-sell awards, gross/conditional quantities, lifecycle terminations and unknown direction.
- No stock-return, price-impact, alpha, incremental LTM/F80, OOS, bootstrap, LOO or holdout test was run. No production or frozen baseline changes.
- Added the Phase 436 casebook, analyzer, tests and report. Extended the existing Phase 433 regression workflow; no new workflow or live capture was created.

### Phase 436 preflight — 2026-11-16 14:36 UTC

- Before this branch, latest 100 Actions runs: 7,672 total historical runs; returned-page outcomes 62 success / 37 failure / 1 cancelled; explicit in-progress and queued queries returned zero. Latest research CI run 43882300678 completed successfully (33 tests; no artifact). Its job log was inspected. No running workflow was duplicated.
- SEC Form 144 run 43862500790: both offline-regression and live-capture jobs completed successfully. Live capture receipt 2026-11-16 11:59:27Z; 55 feed observations (50 Form 144 + 5 Form 144/A), zero new accessions/feed entries/events/candidate matches/XML resolutions, zero research-eligible and signal-eligible observations, no possible feed-window gap. Candidate manifest contains 290 CIKs and is explicitly not the historical F80 security master. Public availability is not certified and alpha is not authorized. Artifact 14223876987, SHA-256 a1a806b330723ab6d8487727518b80fe70ea3ed93a9a30a93720a09f904d74aa.
- CFTC TFF run 43525140200 was a **push/bootstrap**, not a scheduled prospective release capture (EVENT_NAME=push, MODE=push). Its job passed 11/11 tests, retained the pre-existing 3,035-row baseline (BASELINE_ALREADY_EXISTS_NO_OVERWRITE), and reported zero signal-eligible historical rows; no new observation was persisted. Artifact 14084802705, SHA-256 c7a652038336f852e3c51792d1bdc96ebc1368176bdafdae0693332fb4224eef. The next expected scheduled poll remains 2026-11-16 22:15 UTC after the 20:30 UTC release; do not run early.
- Inspected 270 branches across three pages (100/100/70), all 56 open PRs, 66 workflow files, latest run list, relevant run jobs/logs/artifacts and Phase 435 research files. The new Phase 436 branch increases branch count to 271. PR #98 is merged. No workflow was manually dispatched or duplicated.


### Phase 436 merge verification — 2026-11-16 14:42 UTC

- PR #99 merged by squash at main commit c3ff2326f83cf6f41e41ca3e07a96a48e69c759a. Mainline contains the six-issuer Item 408 casebook, analyzer, tests, report, updated existing regression workflow and this state entry.
- Hosted regression run 43888472039 completed successfully: Python compilation passed and all 49 offline tests passed (12 Phase 433 + 10 Phase 434 + 11 Phase 435 + 16 Phase 436). No artifact was configured or expected.
- Post-merge Actions audit: 7,673 total historical runs; latest 100 returned 63 success / 36 failure / 1 cancelled. Explicit in-progress, queued, waiting and requested queries each returned zero.
- Repository audit after merge: 271 branches across three pages (100/100/71), 56 open PRs, 66 workflow files. PR #99 is closed/merged. No workflow was manually dispatched or duplicated.
- No stock-return test, signal admission, trading code change, F80 baseline change, universe/holdout change, capital/exposure change or production change.


## Phase 437 — Item 408 issuer-specific XBRL extension preservation — 2026-11-16

- Phase 436's CARG cross-issuer sample exposed issuer-specific extension facts not captured by the Phase 433 ECD-only allowlist: `carg_Rule10B51ArrModifiedFlag`, `carg_NonRule10B51ArrModifiedFlag`, `carg_TrdArrExpirationDate`, and CARG-specific IndividualAxis / TradingArrAxis members. SEC rendering confirms these extension concepts and dimensions in CARG's 2024 Q1 Item 408 facts.
- Updated the Phase 433 parser to retain standard ECD facts and issuer-specific Item 408 extension facts separately, including namespace URI, context, dimensions, period, units, scale, raw value, nil and hidden state. Added standard ECD modified-flag concepts to the allowlist. No direction, active-plan state or execution is inferred from extension fact names.
- Added 8 synthetic regression tests. The fixture uses actual CARG extension concept names observed in the SEC rendering but is not the original filing bytes. Raw-byte parser validation remains pending the SEC_USER_AGENT integration.
- Decision: parser robustness improved, but Item 408 remains conditional source research only. No alpha, return, incremental LTM/F80, OOS, bootstrap, LOO or holdout test. No trading/production/baseline/universe/holdout/capital/exposure change.
- Extended the existing Item 408 regression workflow through Phase 437; no new workflow or live capture created.

### Phase 437 preflight — 2026-11-16 14:45 UTC

- Started from main commit 2203d798dadcd0340c391557ee62d018b2324c97 after Phase 436 merge/state verification.
- Latest Actions list: 7,673 total historical runs; latest 100 = 63 success / 36 failure / 1 cancelled. In-progress, queued, waiting and requested status queries all returned zero before Phase 437. Latest completed research CI was 43888472039 (49 tests; no artifact).
- Latest SEC Form 144 capture remains run 43862500790; latest CFTC TFF record remains push/bootstrap run 43525140200. No capture was manually dispatched or duplicated.
- Repository preflight: 271 branches, 56 open PRs, 66 workflow files. PR #99 is merged. No active workflow was duplicated.


### Phase 437 merge verification — 2026-11-16 14:45 UTC

- PR #100 merged by squash at main commit 12ceb947bd6583424dfefe52a59670f138cfa97f. Mainline contains the parser extension-preservation change, eight Phase 437 tests, report, and updated existing regression workflow.
- Hosted regression run 43889092341 completed successfully: Python compilation passed and all 57 offline tests passed (12 Phase 433 + 10 Phase 434 + 11 Phase 435 + 16 Phase 436 + 8 Phase 437). No artifact was configured or expected.
- Post-merge Actions audit: 7,674 total historical runs; latest 100 returned 63 success / 36 failure / 1 cancelled. In-progress, queued, waiting and requested queries each returned zero.
- Repository audit after merge: 272 branches across three pages (100/100/72), 56 open PRs, 66 workflow files. PR #100 is closed/merged. No workflow was manually dispatched or duplicated.
- The CARG extension regression remains synthetic; raw SEC filing bytes have not yet been parsed. No alpha, signal admission, trading code, F80 baseline, universe, holdout, capital, exposure or production change.


### Phase 437 merge verification — 2026-11-16 14:45 UTC

- PR #100 merged by squash at main commit 12ceb947bd6583424dfefe52a59670f138cfa97f. Mainline contains the issuer-extension preservation change, eight Phase 437 tests, report and extended existing Item 408 workflow.
- Hosted regression run 43889092341 completed successfully: Python compilation passed and all 57 offline tests passed (12 Phase 433 + 10 Phase 434 + 11 Phase 435 + 16 Phase 436 + 8 Phase 437). No artifact was configured or expected.
- Post-merge Actions audit: 7,674 total runs; latest 100 returned 63 success / 36 failure / 1 cancelled. In-progress, queued, waiting and requested queries each returned zero.
- Repository audit after merge: 272 branches across three pages (100/100/72), 56 open PRs, 66 workflow files. PR #100 is closed/merged. No workflow was manually dispatched or duplicated.
- Raw CARG bytes remain unparsed pending a monitored-contact SEC_USER_AGENT. No alpha, signal admission, trading code, F80 baseline, universe, holdout, capital, exposure or production change.


### Phase 438 — Item 408 post-amendment information-content and disclosure-lag audit — 2026-11-16

- New full-text 2025 working-paper evidence (Kim, Kim & Rajgopal) finds 10b5-1 plan sales made within 90 days of adoption fell from 31.1% to 1.7% after the 2022 amendments; plan terminations disclosed in 10-Q/K filings averaged 82.4 days after the actual termination (median 83; n=311, June 2023–May 2025). Reported positive abnormal returns are measured around the termination event, not necessarily from public disclosure; only two sample terminations were promptly disclosed on 8-K. Treat the economic termination date as latent/non-tradable when public disclosure is delayed.
- 2026 IREF article by Yun Ma (DOI 10.1016/j.iref.2026.105650; abstract only accessible) reports reduced predictive content of preplanned trades after the amendments and non-preplanned signals confined to the short term. Older pre-amendment 10b5-1 evidence is regime-dependent and must not be pooled mechanically with post-reform data.
- CarGurus casebook cross-check: Quinn plan terminated 2024-03-04 and was disclosed in the 2024-05-09 10-Q, a 66-calendar-day lag. This is one case, not a population estimate.
- Item 408 is downgraded to a low-priority plan-lifecycle/context source; no directional signal is admitted. Any future test must use first public EDGAR acceptance, compare event-date diagnostics with post-disclosure returns, and test incremental value vs frozen LTM/F80 under chronological OOS and identical costs/exposure.
- Preflight: main HEAD fa5a2dac98dd0a465788aa92494ac0318ff1025e; latest 100 Actions runs 63 success / 36 failure / 1 cancelled; 7,674 total runs; zero active/queued; 272 branches, 56 open PRs, 66 workflows. Research CI run 43889092341 passed 57/57. SEC Form 144 run 43862500790 passed both jobs and 15/15 offline tests, observed 55 feed rows and zero new accessions/events; artifact 14223876987 SHA-256 a1a806b330723ab6d8487727518b80fe70ea3ed93a9a30a93720a09f904d74aa. CFTC run 43525140200 remains a Nov 13 push/bootstrap, 3,035 warm-up rows, zero eligible rows; no Nov 16 scheduled capture was yet due at audit time. No workflow was dispatched or duplicated.
- No return/OOS/alpha test, signal admission, trading-code change, F80 change, universe/holdout/capital/exposure change or production change. Form 4 identity bridge remains 53/96, below the 95% gate. SEC_USER_AGENT/raw-byte validation remains unresolved.


## Operational preflight — 2026-11-16 22:31 UTC (Phase 443)

- Main HEAD: `8d5118ad75e7f6c01416ddfb1d412978960d6679` (Phase 442). Latest 100 Actions runs: 99 completed / 1 in progress; 7,677 total. The only in-progress run is SEC Form 144 [43970444015](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43970444015); offline regression passed and live capture is still running. No CFTC capture is active; no workflow was duplicated.
- The official TFF Futures Only page now displays positions as of 2026-11-10 (changes from 2026-11-03). The official 2026 release calendar lists the holiday-delayed 2026-11-16 3:30 p.m. ET release, followed by Nov 20 and Nov 30. CFTC's Oct 27 semiweekly announcement remains a plan for year-end; no TFF semiweekly cadence has been observed. Sources: [TFF report](https://www.cftc.gov/dea/futures/financial_lf.htm), [release calendar](https://www.cftc.gov/MarketReports/CommitmentsofTraders/ReleaseSchedule/index.htm), [press release 9316-26](https://www.cftc.gov/PressRoom/PressReleases/9316-26).
- Phase 384 state still ends at the 2026-11-13 23:03:38 UTC branch-push baseline: 3,035 warm-up rows; latest report date 2026-11-03 for all four contracts. The expected Nov 16 22:15 UTC scheduled capture is not present in Actions by 22:31 UTC. Root cause is not established.
- If the Nov 10 report is first observed by the next scheduled poll (expected Nov 17 22:15 UTC), the pipeline will use that actual first_seen_utc, not backdate to Nov 16 or the report date. It may become a research observation from the next regular equity session; signal_eligible remains false. Manual mode is state-neutral and must not be used to simulate first receipt.
- No source data downloaded, event fabricated, signal admitted, alpha/OOS/holdout test run, or production change. Keep Phase 387 weekly preregistration and `F80_TOP20_PARTIAL50_BASELINE_C20` frozen.


## Phase 445 — FINRA short-interest zero-vs-missing semantics re-audit (2026-11-17)

- Decision: **reopen for data-semantics / effective-coverage reconstruction only; no alpha re-admission**.
- Phase 37's 98/335 figure was positive-row incidence in the Phase 31 artifact, not necessarily missing-data coverage. FINRA Regulatory Notice 16-32 explicitly says firms need not submit a zero position when a previously reported issue has no short position in the current cycle. A no-row observation may therefore be a structural zero only after the entire settlement snapshot is proven complete, the security is proven active/in-scope on that date, and the effective-dated identity is resolved. Failed/partial snapshots and unresolved/inactive/out-of-scope symbols remain unknown, never zero.
- Phase 31 artifact facts remain: 9,420 consolidated-SI rows, 98 unique symbols with rows, 84–96 symbols with positive rows per audited settlement, dates 2022-06-15 to 2026-09-30. These counts measure positive-position incidence, not full effective coverage. Phase 31's unstable horizon directions and bootstrap intervals including zero remain non-promotable; this phase did not run a return test.
- FINRA's January 2023 release notes state five years of history and all-exchange short-interest data from June 2022. FINRA API docs say the consolidated dataset is available by 4:40 p.m. ET on the official publication date. The current calendar remains twice monthly; Nov 13 settlement is due Nov 17 at 6 p.m. ET and publishes Nov 24. SEC marks SR-FINRA-2026-012 withdrawn on Aug 5, 2026; proposed weekly cadence, arranged-financing additions and deleted-symbol final reports are not in force.
- Preserve `revisionFlag`, `stockSplitFlag`, raw current/previous short quantities, complete-snapshot status, active security identity, official publication clock and prospective first-seen clock. Do not treat FINRA reported short interest as total economic short exposure or direct institutional identity.
- Required next gate: reconstruct full per-settlement snapshots with explicit states (positive row / structural zero / unknown), then recompute effective 335-name coverage using effective-dated security identity. Only if that gate passes may a new chronological diagnostic be designed against frozen LTM/F80 with identical exposure/costs, bootstrap/LOO and return-chasing controls.
- Report: [Phase 445](research/PHASE445_FINRA_SHORT_INTEREST_ZERO_VS_MISSING_SEMANTICS_AUDIT_2026-11-17.md) · [machine-readable summary](research/PHASE445_FINRA_SHORT_INTEREST_ZERO_VS_MISSING_SUMMARY_2026-11-17.json).

## Operational preflight — 2026-11-17 01:10 UTC (Phase 445)

- Main HEAD: `a5f4da0609d49b30a5335296f29e298a8ef3e2d6` (Phase 444 CI validation record). Branch enumeration completed across three pages: 279 branches. Open PRs: 56.
- Latest known Phase 444 CI run `43990197952`: offline validation passed 18/18. Its log includes synthetic fixtures, not live SEC accessions.
- SEC live run `43970444015`: Form 144/A timed out after retries; no artifact. Phase 444 fixed partial-feed persistence; no post-merge live capture was confirmed at this preflight.
- CFTC run `43525140200` remains a bootstrap/push capture: 3,035 warm-up records, zero prospective eligible records; artifact `14084802705`, SHA-256 `c7a652038336f852e3c51792d1bdc96ebc1368176bdafdae0693332fb4224eef`. Next scheduled capture was not due.
- The GitHub connector did not expose a current workflow-run listing endpoint in this session. No manual workflow was dispatched or duplicated; no assertion is made about unqueried live runs.
- No new data download, alpha/OOS test, signal admission, code/production change, universe/parameter/holdout/capital/exposure change. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.


## Phase 446 — Phase 31 FINRA short-interest artifact truncation audit (2026-11-17)

- Decision: **Phase 31 short-interest panel is killed as retrieved; FINRA source remains conditional on complete asynchronous re-ingestion.**
- Downloaded and inspected existing GitHub artifact `12588045711` from run `40164323397` (ZIP SHA-256 `91f7683cf984cb2b00a6bd772608c3243ac9a56717930c6fd2092696e092a266`). No new FINRA API request was made and no raw data was added to the public repo.
- `si_download_audit.csv`: 106 settlement requests; 102 successes and 4 errors. **All 102 successful requests returned exactly 5,000 rows**, the documented FINRA synchronous API ceiling. The audit saved no `Record-Total`, `Record-Offset`, `Record-Limit`, async request ID or pagination-complete metadata. None of the 102 snapshots is proven complete.
- `short_interest_features.csv`: 9,420 filtered rows, 102 settlement dates (2022-06-15 to 2026-09-30), 98 unique observed tickers. All 98 begin A–D (34 A, 19 B, 32 C, 13 D); no E–Z. All retained current short quantities are positive. This is strongly consistent with prefix truncation, although raw API response order was not preserved. **98 is only the observed symbol count in a capped subset, not full positive-position incidence and not effective 335-name coverage.** No absent symbol may be zero-filled from this artifact.
- Four failed settlements: 2024-01-15, 2024-03-29, 2026-10-15 and 2026-10-30. The last is beyond Phase 31's 2026-10-23 OOS end.
- FINRA API docs state 5,000 synchronous and 100,000 asynchronous record ceilings and document response headers such as Record-Total/Offset/Limit. Next re-ingestion must use async requests (or deterministic partitions), retain request IDs/timestamps/headers, and reconcile each settlement to its source total before any structural-zero inference.
- Phase 445's zero-vs-missing semantics remain valid in principle, but its structural-zero rule cannot be applied to the Phase 31 artifact because snapshot completeness was never established. Phase 37's kill of the existing Phase 31 panel remains valid and is strengthened; the source itself is conditional on complete retrieval.
- Local reproducible audit script plus five synthetic tests passed 5/5: [report](research/PHASE446_FINRA_SHORT_INTEREST_ARTIFACT_TRUNCATION_AUDIT_2026-11-17.md) · [summary](research/PHASE446_FINRA_SHORT_INTEREST_ARTIFACT_TRUNCATION_SUMMARY_2026-11-17.json) · [auditor](research/phase446_finra_si_artifact_audit.py) · [tests](research/test_phase446_finra_si_artifact_audit.py).
- No signal, alpha, OOS test, data download, production workflow, trading code, F80 parameter, universe, holdout, capital or exposure change.

## Operational preflight — 2026-11-17 01:17 UTC (Phase 446)

- Main HEAD before this phase: `e9cb6510492ca5c9b520c897ab366696d1798b53` (Phase 445). Branches: 280; open PRs: 56.
- Latest known completed research CI: Phase 444 run `43990197952`, 18/18 offline tests passed; synthetic dummy accession only.
- SEC live run `43970444015`: Form 144/A timeout after retries, no artifact. Phase 444 partial-feed fix is merged; no post-merge live capture was confirmed in this audit.
- CFTC run `43525140200`: bootstrap only, 3,035 warm-up records, zero prospective eligible records; artifact `14084802705`, SHA-256 `c7a652038336f852e3c51792d1bdc96ebc1368176bdafdae0693332fb4224eef`. Next scheduled capture was not due.
- Current workflow-run listing is not exposed by the connected GitHub interface in this session. Known run/job/log/artifact records were fetched directly; no manual workflow was dispatched or duplicated.
- No CI workflow was triggered by the Phase 445 merge commit. Phase 446 is a research audit; local synthetic tests passed 5/5. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.


## Phase 447 — FINRA consolidated short-interest async retrieval contract (2026-11-17)

- Disposition: **ready for one controlled live settlement-date validation; historical re-ingestion and alpha remain unauthorized**.
- Main HEAD preflight: `c397e3edef9e8babd947f062b87fd7063963739c`. Latest Actions run `43990197952` was a Phase 444 PR run (18/18 offline tests; live capture skipped). Latest main SEC scheduled run `43970444015` failed on Form 144/A timeout after four retries; no state write/artifact. SEC 13D/G run `43918910577` passed 11/11 offline tests but stopped because `SEC_USER_AGENT` was empty. CFTC `43525140200` remains a branch-push/bootstrap (3,035 warm-up rows; zero prospective eligible rows). Branches 281; open PRs 56; workflow files 67. No run was duplicated.
- Phase 446 remains binding: the old Phase 31 short-interest panel is killed as retrieved. 102 successful synchronous requests all returned exactly 5,000 rows; four failed; 9,420 filtered rows/98 observed symbols do not prove complete coverage or structural zeros.
- Official FINRA docs confirm async POST `async=true` -> HTTP 202/Location; poll at most once per minute; HTTP 200 completion provides pre-signed resultLink/expiry and record metadata headers; omit Authorization on the pre-signed result download; async ceiling 100,000 rows, synchronous 5,000, offset ceiling 500,000.
- Added `research/phase447_finra_async_snapshot_client.py` and `research/test_phase447_finra_async_snapshot_client.py`. Client uses one settlement-date filter, captures completed headers, reconciles downloaded row count and settlement date, rejects over-limit snapshots, writes raw JSON/hash manifest only to private local output, and never authorizes zero inference or signals. No live FINRA request was made.
- Local synthetic tests: 11/11 passed; Python compilation passed. The client also validates the pre-signed HTTPS AWS S3 host, rejects an invalid poll interval before submission, and writes output with restrictive local permissions. Added an isolated offline CI workflow; no live secret is exposed to the job.
- Next gate: one controlled live async request for a single historical settlement date. Only if the actual production response matches the contract should the 106 historical dates be re-ingested under FINRA throttling. Effective-dated identity and in-scope membership remain separate gates.
- FINRA Individual API accounts are documented for personal/non-commercial use; no credential/account/purchase/contact was created or changed.
- No alpha, return, OOS, bootstrap, LOO or holdout test. No raw data/secret committed. No production capture schedule changed. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.
- Report: [Phase 447](research/PHASE447_FINRA_ASYNC_SHORT_INTEREST_SNAPSHOT_RETRIEVAL_CONTRACT_2026-11-17.md) · [summary](research/PHASE447_FINRA_ASYNC_SHORT_INTEREST_SNAPSHOT_RETRIEVAL_SUMMARY_2026-11-17.json).


### Phase 447 OAuth extension / live credential gate (2026-11-17)

- Extended the FINRA async client to obtain short-lived bearer tokens using FINRA's documented FIP OAuth client-credentials flow when FINRA_ACCESS_TOKEN is not provided. It uses FINRA_CLIENT_ID and FINRA_CLIENT_SECRET from the environment; the token is never logged or persisted.
- Local synthetic tests now pass 14/14; Python compilation passes. The merged offline CI run 44007179732 passed the original 11-test suite.
- Live one-settlement check 44007662531 failed closed at the credential guard. GitHub Actions showed FINRA_ACCESS_TOKEN, FINRA_CLIENT_ID and FINRA_CLIENT_SECRET all empty. Capture was skipped; zero FIP/FINRA API requests were made.
- The live workflow is manual workflow_dispatch only, no schedule. Human action: configure FINRA_CLIENT_ID and FINRA_CLIENT_SECRET GitHub Actions secrets (preferred), or a valid FINRA_ACCESS_TOKEN. Then run exactly one settlement-date validation before any 106-date batch.
- No raw data, token or secret committed. No alpha/OOS test or production integration. F80 remains frozen.


### Phase 447 final merge / CI (2026-11-17)

- OAuth extension merged: PR #111, commit 13b028593213108077dc100f0a81fed688ad9a70.
- Post-merge CI run 44007937167 passed Python compilation and 14/14 synthetic tests.
- Manual-only live workflow is now on main. It requires FINRA_CLIENT_ID + FINRA_CLIENT_SECRET (preferred) or FINRA_ACCESS_TOKEN. The live credential check confirmed all three were empty; the guard skipped the capture, so no FIP or FINRA request was made.
- No historical data was downloaded, no alpha/OOS test ran, and no signal or production setting changed. F80 remains frozen.

## Phase 463 — Independent SEC ownership lake audit (2026-11-17)

- Reviewed external MIT implementation `austin-starks/sec-ownership-disclosures` (0.4.1) and its parser, tests, date utilities, crosswalk and methodology. Retain only as a conditional secondary parser/crosswalk audit; no external binary snapshot was downloaded or pinned.
- The parser stores one transaction leg per accession and one filing row per reporting owner. This avoids duplication but supplies no transaction-to-owner link; multi-owner transaction rows remain quarantined.
- SEC code P means open-market **or private** purchase. P/A without footnote/filing evidence of an open-market execution remains unresolved; the external parser does not publish the FOOTNOTES table in its transaction rows.
- Its Form 4 `resolvedTicker` is based on filer-entered issuer ticker text and first-class parsing, not an effective-dated security-class master. Its 13F helper supports date spans, but the public example passes undated pairs from one N-PORT quarter; historical mapping is not admitted.
- Quarterly `availableAt` is filing-date end-of-day New York: conservative next-session only, not intraday. 13F is a lagged holdings snapshot, not trade flow.
- Exact snapshot manifest/hash and source commit remain unpinned; GitHub README and Hugging Face card report different snapshot vintages/counts. No source or signal admitted.
- Phase 463 report: [external SEC ownership lake audit](research/PHASE463_SEC_OWNERSHIP_LAKE_EXTERNAL_SOURCE_AUDIT_2026-11-17.md) · [summary](research/PHASE463_SEC_OWNERSHIP_LAKE_EXTERNAL_SOURCE_SUMMARY_2026-11-17.json).
- No alpha/OOS/bootstrap/LOO test. `F80_TOP20_PARTIAL50_BASELINE_C20` and production remain frozen.

## Phase 464 — SEC Form 144 first production capture (2026-11-17)

- Phase 454 ledger migration was applied to the real production file: 52 historical rows, 41 to 43 columns; new provenance fields remain blank historically.
- Scheduled run [44179257367](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44179257367) succeeded. It added 54 event/version rows, 58 feed-observation rows and 54 acceptance reconciliations; 54 XML documents were resolved and acceptance-reconciled.
- Form 144 returned 50 new entries but did not include the prior accession watermark; all 50 remain quarantined for a possible feed-window gap. Form 144/A yielded four bounded, parent-linked amendment versions; they are not four independent sale events.
- Zero signal-eligible rows; public availability and historical F80 membership were not certified. The run predates Phase 465 pagination.

## Phase 465 — SEC Atom pagination and CFTC delivery audit (2026-11-17)

- Added fail-closed SEC Atom pagination (up to 10 pages / 1,000 raw entries) and per-page provenance. Pagination has **not** been live-validated.
- The new PIT interval uses the prior successful poll start as the lower bound. Because the old state stored only final-page receipt times, the first post-upgrade poll has no usable lower bound; one clean poll is a reset, and a subsequent clean poll is required before bounded intervals can be admitted.
- CFTC TFF dataset `gpe5-46if` was updated 2026-11-16 with report date 2026-11-10, but the expected 2026-11-17 22:25 UTC capture was not observed. Last run remains push/bootstrap 43525140200, 3,035 warm-up rows, zero prospective observations, all four contracts latest report date 2026-11-03.
- FINRA OAuth secrets were absent; no new FINRA API request was made.

## Phase 466 — CFTC schedule delivery and PIT feasibility (2026-11-17)

- Existing CFTC workflow remains configured for `25 22 * * 1-5` UTC. The connector does not expose its administrative enabled/disabled state; no scheduled run was evidenced. The preregistered weekly sample requirement is 202 prospective observations per contract; historical bootstrap rows do not satisfy it.
- SEC Form 144 workflow remains configured for `47 * * * *` UTC. The latest verified live capture is still 44179257367, before Phase 465 pagination; post-merge live validation was not inspectable at the Phase 466 cutoff.
- No source signal, alpha test, or strategy change.

## Phase 467 — FINRA Reg SHO flow-only and Phase 31 PIT label audit (2026-11-18)

- Independently downloaded and inspected existing GitHub artifact 12588045711 from Phase 31 run 40164323397; ZIP SHA-256 `91f7683cf984cb2b00a6bd772608c3243ac9a56717930c6fd2092696e092a266`. The flow panel contains 362,727 rows, 334 symbols, and 1,104/1,104 XNYS sessions from 2022-06-01 to 2026-10-23; daily cross-section is 321–333 (median 330), and 313/334 symbols have at least 1,100 observations. This reopens **flow-only data feasibility** as a conditional candidate, not alpha.
- Material PIT correction: Phase 31 uses same-day flow rows `Date <= signal_date` but computes forward returns from `close[signal_date]`. FINRA says the daily file is posted after regular trading hours. The label therefore starts before the flow observation is available. Phase 31 return/IC/spread results are diagnostic only and invalid as strict-PIT evidence; do not use for alpha claims or feature selection.
- FINRA Daily Short Sale Volume is off-exchange FINRA-facility short-marked volume, not consolidated market volume, net short flow, persistent short interest, or institutional identity. FINRA explicitly distinguishes it from short-interest positions. Historical exact first-seen times are not present in the daily files; prospective capture or explicitly lagged sensitivity is required.
- The joint Phase 31 flow × short-interest panel remains non-admissible: the old SI snapshots were capped/incomplete. No flow-only return test, OOS, bootstrap, LOO, signal admission, or production change was performed.
- Report: [Phase 467](research/PHASE467_FINRA_REGSHO_FLOW_ONLY_AND_PHASE31_PIT_LABEL_AUDIT_2026-11-18.md) · [summary](research/PHASE467_FINRA_REGSHO_FLOW_ONLY_AND_PHASE31_PIT_LABEL_SUMMARY_2026-11-18.json).

## Operational preflight — 2026-11-18 00:29 UTC (Phase 467)

- Main HEAD before this branch: `bc4a2ccecd32962340831eea54563743dadfe6c6`. Latest 100 Actions runs: 69 success, 30 failure, 1 cancelled; 7,728 total; zero active/queued. Branches 300; open PRs 56; workflows 76.
- Latest scheduled SEC run 44179257367 was created at 21:23:10 UTC and polled at 21:23:27–21:23:39 UTC. No later scheduled event appears in the latest-100 inventory by 00:29 UTC. The :47 slot at 00:47 UTC was still in the future at audit cutoff.
- No CFTC scheduled run appears after the 2026-11-13 push/bootstrap; the 2026-11-17 22:25 UTC slot is not evidenced.
- Human check required: verify existing Phase 403 SEC Form 144 and Phase 384 CFTC TFF workflows are enabled in GitHub Actions. The connected read interface does not expose the enabled/disabled state. Do not create duplicate workflows or change cron values before checking.
- `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen; no universe, parameter, holding-period, capital, exposure, cost, holdout, or production change.


---

## Phase 470 — FINRA delayed first-seen recovery (2026-11-18)

- Preflight: PR #129 merged to main as `843dcf2601ab04e0a7901f9b988c99252ed68115`. Final PR run [44224662699](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44224662699) completed: offline regression succeeded (20/20); live capture was skipped as designed; no artifacts. The new Phase 469 schedule had not yet reached its first post-merge slot (22:30 UTC on 2026-11-18) at this audit cutoff.
- Phase 469's same-New-York-date-only eligibility rule would permanently classify a file as bootstrap if two scheduled polls had recorded HTTP 403/404 and the valid file first arrived on a later day. This discards a genuinely prospective local first receipt even though the collector has evidence it did not receive the file earlier.
- Phase 470 adds `late_first_seen` only when the append-only poll ledger contains an earlier scheduled `not_available` poll for the exact trade date, with its poll end before the current poll start and after 16:00 ET. Without that evidence, old-date first captures remain bootstrap. Manual polls, invalid files and revisions cannot qualify.
- Phase 468 now accepts late first-seen events but still requires receipt strictly after the original trade-date close; entry is the first XNYS open strictly after the actual later receipt. Signal age is retained, and every observation remains `signal_eligible=false`.
- This is collector-specific first-receipt evidence, not a claim about the exact public release time. No historical availability is imputed and no backdating is permitted.
- SEC Phase 403 known production run [44179257367](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44179257367) completed both jobs successfully and produced artifact [14371301851](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44179257367/artifacts/14371301851), but it predates Phase 465 pagination. CFTC Phase 384 known bootstrap run [43525140200](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43525140200) completed successfully and produced artifact [14084802705](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43525140200/artifacts/14084802705); it is not a scheduled prospective capture. The connected GitHub interface does not expose a complete current workflow-run listing or administrative enabled state, so no claim is made about current global active runs or workflow enablement.
- Official FINRA semantics remain restrictive: daily short-sale files include only publicly disseminated transactions, are not consolidated with exchange data, and do not represent short-interest positions. FINRA also describes offsetting customer purchases that can be absent from the public file. Sources: https://www.finra.org/rules-guidance/notices/information-notice-051019 and https://www.finra.org/sites/default/files/2021-06/Regulatory-Notice-21-19.pdf.
- No raw market data, credentials, backtest, alpha/OOS/bootstrap/LOO or signal admission. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.


## Phase 471 — CFTC first prospective receipt and SEC pagination live audit (2026-11-18)

- Main HEAD at audit: `079399dfaada718d5ba38d2bdceb37ba89f52890`; Actions total 7,767; explicit in-progress/queued queries 0/0; branches 300; open PRs 56. No workflow was dispatched or duplicated.
- CFTC scheduled run [44232546204](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44232546204) succeeded and uploaded artifact [14395926632](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44232546204/artifacts/14395926632). It appended the first four prospective report events (report date 2026-11-10; actual first receipt 2026-11-18 03:44:57 UTC) to the 3,035-row bootstrap, bringing total rows to 3,039. All four are research-observation eligible but signal-ineligible; no feature engineering from backfill, forward returns, or alpha test. Only ES/NQ codes 13874A/209742 belong to Phase 387's primary preregistration; DJIA/Russell remain outside it. The prior-52-observation percentile is unavailable. Official release schedule lists the report for Nov 16, 3:30 p.m. ET; our collector receipt remains the only local PIT clock.
- SEC scheduled run [44228413864](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44228413864) succeeded and uploaded artifact [14393319006](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44228413864/artifacts/14393319006). Live Form 144 pagination returned two pages, found the previous watermark, completed without a possible feed-window gap, resolved 90 new XML filings and 90 acceptance timestamps, and appended 109 feed-observation rows. Form 144/A pagination also found its watermark. This was the first post-upgrade poll: both feeds correctly remain `INITIAL_BASELINE_NO_LOWER_BOUND`; 0 research-eligible and 0 signal-eligible events, no certified public-availability time, and no alpha authorization. A later clean scheduled poll is required for bounded intervals.
- FINRA Phase 469's first post-merge scheduled slots (22:30/23:30 UTC on Nov 18) were still in the future at the 04:06 UTC audit cutoff; no live FINRA capture is claimed.
- Reports: [Phase 471](research/PHASE471_CFTC_SEC_LIVE_CAPTURE_DELIVERY_AUDIT_2026-11-18.md) · [summary](research/PHASE471_CFTC_SEC_LIVE_CAPTURE_DELIVERY_SUMMARY_2026-11-18.json).
- No source signal, alpha, OOS, bootstrap, LOO or holdout test was run. `F80_TOP20_PARTIAL50_BASELINE_C20` and production remain frozen.


---

## Phase 472 — Cboe Complex Order Flow, sample rights, and live-capture audit (2026-11-18)

- Main HEAD at preflight: `395363a92a7a5147bf2138f22bfaf334b85ec4ef`; Actions total 7,769; latest 100: 79 success / 15 failure / 6 cancelled; 0 active / 0 queued; 303 branches; 56 open PRs; 78 workflow files. No duplicate or manual workflow run.
- SEC scheduled run [44228413864](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44228413864) passed both jobs. Live capture paginated Form 144 over two pages / 200 raw Atom entries, found its prior watermark, reported no possible feed gap, resolved 90 XML filings and acceptance datetimes, and appended 109 feed observations. It remains the first post-Phase-465 baseline (`INITIAL_BASELINE_NO_LOWER_BOUND`), with zero research-eligible or signal-eligible events. A second clean scheduled poll is required for bounded intervals.
- CFTC scheduled run [44232546204](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44232546204) passed 17 offline tests and appended four first-receipt report events (report date 2026-11-10; first receipt 2026-11-18 03:44:57 UTC), bringing the ledger to 3,039 rows. Only ES/NQ belong to Phase 387's primary preregistration. All events remain signal-ineligible; no backfill features or returns were used.
- FINRA Phase 469's first scheduled post-merge slots (22:30/23:30 UTC on Nov 18) were still in the future at this cutoff; no live FINRA receipt is claimed.
- Cboe website Terms section 2 restrict copying, electronic storage, publication and distribution of Materials without prior written consent; the DataShop market-data library directs users to the Global Data Agreement and applicable Data Policy/Fees. The public sample link does not establish permission to republish the sample in a public Actions artifact. Issue [#132](https://github.com/jafelix81/NuevaEstrategia/issues/132) was updated with official Terms and a recommendation to delete artifact [13291147097](https://github.com/jafelix81/NuevaEstrategia/actions/runs/41762583602/artifacts/13291147097) unless written sample-specific permission is confirmed. Artifact deletion is not exposed by the available connector; human cleanup remains pending.
- New conditional source: Cboe Complex Order Flow EOD has five strategy files (RevCon, box spread, jelly roll, tied outright, tied spread), U.S. options OPRA plus equity CTA/UTP legs, RTH/GTH, and leg-level execution/theoretical price/delta fields. The published spec does not document participant capacity, beneficial owner, aggressor side, NBBO, stable execution ID, historical start date, or product-specific first-receipt SLA. Treat it only as a potential financing/hedging confounder/control, not a directional smart-money signal. History, licensing, price, sample rights and first-receipt PIT remain unproven.
- No new Cboe sample/data was downloaded or uploaded; no vendor contact, trial, purchase or license acceptance. No forward-return, alpha, OOS, bootstrap, LOO or holdout test. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.
- Report: [Phase 472](research/PHASE472_CBOE_COMPLEX_ORDER_FLOW_AND_SAMPLE_RIGHTS_AUDIT_2026-11-18.md) · [summary](research/PHASE472_CBOE_COMPLEX_ORDER_FLOW_AND_SAMPLE_RIGHTS_SUMMARY_2026-11-18.json).
---

## Phase 473 — FINRA Phase 20C price-provider response census (2026-11-18)

- Replayed the original Phase 11 universe download for all 335 configured symbols. Current yfinance 1.7.0 coverage: 328/335 satisfy the 220-observation threshold; seven return only 1–2 observations. The seven are AVB, EA, EQR, LPRO, ROKU, WBD and WBS.
- The provider behavior is not treated as proof that seven otherwise active companies have a Yahoo defect. Phase 474 reconciles these symbols to mergers, delisting or ticker succession. No replacement tickers or prices were inserted.
- No price-provider fallback, backtest, OOS, bootstrap, LOO or alpha test was run.

## Phase 474 — delisted universe corporate-action reconciliation (2026-11-18)

- Reconciled the seven low-coverage symbols to corporate events: AVB/EQR residential merger and successor identity; EA cash take-private; LPRO cash acquisition; ROKU FOX stock/cash acquisition; WBD cash merger; WBS Santander ADS/cash acquisition.
- Contractual terms are documented, but final trading dates, terminal prices, dividends, fractional-share cash and successor price histories are not yet reconstructed. The 335-name historical universe remains intact; no symbol is removed or replaced.
- PR #134 merged; offline corporate-action regression passed 8/8. This is identity/terms work only, not a completed total-return panel.

## Phase 475 — delisted historical price-source feasibility (2026-11-18)

- Ranked Massive Advanced (advertised 20+ year U.S. equity history including delisted securities) as the first candidate for an authorized sample; Sharadar SEP as the second candidate. CRSP remains the preferred academic reference for delisting returns if access/licensing is feasible.
- Massive Advanced was advertised at USD 199/month; the Developer plan's rolling 10-year window did not reach the exact 2016-10-24 baseline cutoff at the audit date. Sharadar's public material describes long history and inactive securities, but PIT vintage/version availability remains unverified.
- No account, trial, purchase, download or license acceptance. No provider is approved until a stratified sample covers all seven missing symbols, verifies exact dates/adjustments/corporate actions, and matches a second source. PR #135 merged; 10/10 offline tests passed.

## Phase 476 — SEC Form 4/4-A prospective first-seen metadata capture (2026-11-18)

- Added a separate scheduled collector because Phase 403 captures Form 144/144-A and no Form 4/4-A first-seen workflow existed in the main workflow inventory. PR #137 merged at main commit 13155f11acdc3907c66213d17c0143a3c45e917e; CI [44291410592](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44291410592) passed all 32 offline tests. The live-capture job was skipped on the PR as designed; no SEC poll or artifact was generated.
- New workflow .github/workflows/phase476_sec_form4_first_seen_capture.yml polls Form 4 and Form 4/A Atom feeds hourly on weekdays at minute 17 of each UTC hour, separate from the Phase 403 minute-47 poll. It pages 100 raw rows at a time through the prior accession watermark (maximum 20 pages), stores append-only accession/form/filing-date/URL metadata, local response receipt intervals and page SHA-256 hashes. It does not download filing XML/text or transaction rows.
- First scheduled run will be an initial baseline. A later successful poll must find the prior watermark to establish a bounded metadata interval. Even bounded events remain research_observation_eligible=false and signal_eligible=false; feed updated is not treated as exact public-availability time, and security identity, F80 membership, owner attribution and transaction semantics remain unverified. Manual runs are diagnostic and do not persist state.
- Actions preflight after merge: 7,834 total runs; explicit active/queued queries 0/0; 307 branches; 56 open PRs; 82 workflows. No active or queued run was duplicated.
- SEC Form 144 latest observed scheduled run [44228413864](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44228413864) succeeded, but no later hourly Phase 403 schedule event appeared in the latest 100-run inventory through 09:57 UTC despite the minute-47 cron. Issue [#136](https://github.com/jafelix81/NuevaEstrategia/issues/136) asks for a manual enabled-state/default-branch check; this is a delivery gap, not proof of a disabled workflow.
- CFTC latest scheduled run [44232546204](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44232546204) succeeded and retained the first four prospective TFF report events (report date 2026-11-10; local first receipt 2026-11-18 03:44:57 UTC). No CFTC signal or return test is authorized.
- FINRA Phase 469 latest observed run [44228802578](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44228802578) was PR CI, not a scheduled live capture; first post-merge capture remains pending at 22:30/23:30 UTC on Nov 18.
- Cboe sample artifact [13291147097](https://github.com/jafelix81/NuevaEstrategia/actions/runs/41762583602/artifacts/13291147097) remains publicly accessible pending rights review or deletion; Issue [#132](https://github.com/jafelix81/NuevaEstrategia/issues/132) remains open. No new Cboe data was downloaded or uploaded.
- No new alpha, backtest, OOS, bootstrap, LOO or holdout test. F80_TOP20_PARTIAL50_BASELINE_C20, the 335-name universe, parameters, capital, exposure, costs and production remain frozen.
 
## Phase 477 — SEC Form 4/4-A feed timestamp consistency gate (2026-11-18)

- PR #138 merged at main commit 23e4768247c7194b38df8ab0f095bb467fac57c9. CI [44292113931](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44292113931) passed all 35 offline tests; the live-capture job was skipped as designed. No live Form 4/4-A poll or artifact was produced.
- Tightened Phase 476 event-level boundedness. A scheduled poll still requires the previous accession watermark and a prior successful poll. Each event is now BOUNDED_METADATA_ONLY only if the SEC Atom updated timestamp parses with timezone, is strictly later than the previous successful poll end, and is no later than the local response receipt. Missing, stale or future timestamps are quarantined. Atom updated remains a consistency check, not exact public availability; first-seen receipt remains an upper bound.
- Even bounded Form 4/4-A metadata remains research-ineligible and signal-ineligible. Security identity, historical F80 membership, owner attribution and transaction semantics remain unverified. No filing XML/text, transaction rows, prices or raw Atom payloads are downloaded or stored.
- Current repository preflight after merge: 7,836 total Actions runs; explicit active/queued queries 0/0; 308 branches; 56 open PRs; 82 workflows. No duplicate workflow run.
- Phase 476 first scheduled baseline remains pending at the next weekday minute-17 UTC slot. Phase 403 Form 144 still has a delivery gap; issue #136 requests a manual enabled-state/default-branch check. Cboe sample artifact issue #132 remains unresolved.
- No event study, backtest, alpha, OOS, bootstrap, LOO or holdout test. F80_TOP20_PARTIAL50_BASELINE_C20 and production remain frozen.
- Report: [Phase 477](research/PHASE477_SEC_FORM4_FEED_TIMESTAMP_CONSISTENCY_GATE_2026-11-18.md) · [summary](research/PHASE477_SEC_FORM4_FEED_TIMESTAMP_CONSISTENCY_GATE_SUMMARY_2026-11-18.json).


## Phase 478 — SEC Form 4/4-A fail-closed timestamp and retry integrity hardening (2026-11-18)

- Corrected two latent Phase 476 collector defects before the first live poll: timezone-naive Atom `updated` values can no longer be silently interpreted as UTC; candidates from incomplete watermark/pagination polls are no longer appended to canonical `events.csv` and cannot poison later successful retries.
- Incomplete polls retain page-level observations and candidate/suppressed counts, but do not advance the last successful watermark/end or create canonical event rows. A later complete retry can re-evaluate the same accession. Naive/missing timestamps remain quarantined.
- Added two offline regressions (expected suite 37 tests): naive timestamp rejection and baseline → incomplete poll → successful retry recovery; strengthened the existing gap test.
- Preflight at 2026-11-18 11:13 UTC: main `b17b5c53d3dcc16d8bed70a64e7a292989988801`; 7,836 Actions runs; active/queued 0/0. Latest Phase 476 CI [44292113931](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44292113931) passed the prior 35 tests; live capture skipped, no artifact. First scheduled Phase 476 slot at 11:17 UTC remained pending. No manual dispatch or duplicate workflow.
- No live SEC data, filing XML/text, transaction rows, price data, alpha, backtest, OOS, bootstrap, LOO or holdout test. `F80_TOP20_PARTIAL50_BASELINE_C20` and production remain frozen.
- Report: [Phase 478](research/PHASE478_SEC_FORM4_FAIL_CLOSED_RETRY_INTEGRITY_2026-11-18.md) · [summary](research/PHASE478_SEC_FORM4_FAIL_CLOSED_RETRY_INTEGRITY_SUMMARY_2026-11-18.json).

- Phase 478 closeout (2026-11-18 11:18 UTC): final Phase 476 offline CI [44293347434](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44293347434) passed 37/37 tests after correcting an initial test-fixture syntax error; adjacent Phase 460/461 checks [44293347507](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44293347507) and [44293347425](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44293347425) passed. Live capture skipped, no artifacts. PR #139 merged at `1cbecf4d0281dd64881fb575d5d1e672e5314412`. The 11:17 UTC first schedule slot was not yet visible in the schedule inventory at closeout; next slot after merge is 12:17 UTC. No manual dispatch.

---

## Phase 520 — Databento security master PIT identity feasibility update (2026-11-20)

- Current official documentation advertises 21 years of PIT security-master history (2005-01-01 to present), 860,000+ securities and 215 venues; the feed guide says weekly updates and listing-level records. Reference API `security_master.get_range` supports `ts_effective` and `ts_record`, up to 2,000 symbols per request, and exposes listing/security/issuer IDs, listing/delisting dates, CIK, CUSIP/US code, ISIN and FIGI.
- The exact 335 Phase 21C research snapshot fits one documented request, but its exact coverage has not been tested. The snapshot is not a historical active-universe membership table; date-appropriate listed/active status remains mandatory.
- Strong candidate for the effective-dated identity bridge for FINRA T1, SEC FTD and SEC ownership data. `ts_record` is only a candidate record-known clock: public docs do not define it as exact first public availability or quantify upstream lag; weekly update frequency must be measured and confirmed.
- Identity limits: documented continuity across name/ticker changes, mergers and demergers; no continuity for spin-offs or securities permanently delisted without relisting. Security master does not provide terminal delisting returns. Retain the independent CRSP/price-source gate.
- Pricing is internally inconsistent on the product page (Standard: $0.50/additional symbol/month; FAQ Starter: $1.75); obtain a written quote. New-user $125 credits are advertised. Internal use is permitted; external redistribution is prohibited. Do not put raw licensed rows in public artifacts.
- No account, trial, purchase, API key, API request or raw download. Next gate is an authorized one-shot 335-symbol pilot with aggregate-only output after `DATABENTO_API_KEY` and terms are confirmed. No alpha/OOS/returns test; F80 baseline remains frozen.
- Report: [Phase 520](research/PHASE520_DATABENTO_SECURITY_MASTER_PIT_IDENTITY_FEASIBILITY_2026-11-20.md) · [summary](research/PHASE520_DATABENTO_SECURITY_MASTER_PIT_IDENTITY_FEASIBILITY_SUMMARY_2026-11-20.json).
- Official sources: https://databento.com/security-master · https://databento.com/docs/api-reference-data/security-master?lang=python · https://databento.com/docs/datasets/security-master · https://indexes.morningstar.com/research-data-products/crsp-us-stock-databases.
 
### Phase 520 vendor update — Databento Reference API migration (2026-11-20)

- Databento's 2026-11-10 announcement says production `listing_status` currently repeats the latest status across historical rows; it is not safe for historical as-of status before the 2026-12-10 cutover. The preview gateway `hist-preview.databento.com` has corrected period-specific status now. Pilot on preview, version the gateway, and compare production after Dec 10.
- `nasdaq_symbol` formatting for some NYSE class/suffix securities changes; use stable identifiers/CUSIP/FIGI for joins. Product-page coverage counts also differ (860,000+ headline versus 310,000+ listed/delisted body count); clarify with vendor.
- Source: https://databento.com/blog/reference-api-changes-2026-11.


---

## Phase 531 — Obscura multi-source PIT feasibility and OCC reconciliation (2026-11-20)

- Main preflight: `49bf4c2a6529fa1eb4b64e7a1f22a147952071f9`; zero in-progress/queued Actions runs. Latest scheduled Form 4 and Form 144 captures remain 44716430351 (10:06:51 UTC) and 44720422923 (10:34:45 UTC), both before Phase 525. Form 4 cron is 17 minutes hourly on weekdays; Form 144 cron is 47 minutes hourly. Slots 16:47 and 17:17 UTC were missed by the 17:23 UTC audit. Form 4 main workflow contains Phase 525 steps, but `reporting_owners.csv` is absent. Issue #185 updated; no manual dispatch.
- Reconciled archived OCC Phase 53 runs: Daily OI run 41762027453/artifact 13290557109 returned monthly market-wide asset-class totals, not per-contract OI. Corrected Volume Query run 41763113005/artifact 13292225481 passed recent response coverage (325/335 = 97.01% on 2025-01-03; 320/335 = 95.52% on 2026-11-02; 645/670 valid), but is limited to about 24 months and lacks buy/sell, strike, expiry, open/close and actual OI. It is descriptive only. OCC Website Terms prohibit automated systems; no new OCC requests.
- New conditional vendor candidate: Obscura (125-dataset catalog). `flow_metrics` offers daily quote/tick-rule aggressor-classified equity flow factors, but exact history start, 335-universe coverage, source/venue lineage and correction policy remain unverified. Its dataset page lists 126 columns and session-day `available_date`; the homepage example says 127 fields and next-day availability. Treat the PIT formula and field count as unresolved until vendor confirmation; no same-day-close execution for full-session aggregates.
- Obscura's `sec_midas_security_metrics` offers daily per-security SEC MIDAS measures (source resources 2012Q1–2026Q2); vendor claims six missing quarters. Per-quarter public release dates, 335-universe overlap, ticker continuity and missing-quarter claims need independent validation.
- Obscura's FINRA short-volume/short-interest tables may simplify delivery, but short volume is not short interest; the daily file is posted after regular hours and must be used only in a later session. Short-interest `available_date` formula and ticker-only identity need validation. Obscura Form 4 rows may be used only as a cross-check after multiple-owner and amendment reconciliation.
- Licensing: published Standard is USD 199/month for non-professional use; Professional is USD 600/month billed annually; Enterprise is the only plan advertising redistribution rights. No account, subscription, API key, query, download or vendor contact. Keep any licensed raw/derived data and artifacts private; do not put them in this public repository without redistribution rights.
- Phase report: [Phase 531](research/PHASE531_OBSCURA_MULTISOURCE_PIT_AND_OCC_RECONCILIATION_2026-11-20.md) · [summary](research/PHASE531_OBSCURA_MULTISOURCE_PIT_AND_OCC_RECONCILIATION_SUMMARY_2026-11-20.json).
- Post-PR #189 offline checks [44783867533](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44783867533) and [44783866875](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44783866875) both passed; neither was a live capture and neither produced artifacts.
- No alpha test, no new signal, no backtest and no F80 changes. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.


## Phase 532 — SEC MIDAS official quarterly catalog reconciliation (2026-11-20)

- Corrected Phase 531's interpretation of Obscura's six claimed missing MIDAS quarters. The current official SEC [Metrics by Individual Security index](https://www.sec.gov/data-research/sec-markets-data/marketstructuredata-security) lists 59 continuous quarterly ZIP distributions from 2012 Q1 through 2026 Q3, covering January 2012–September 2026 and more than 4,800 securities. All six quarters flagged by Obscura (2014 Q2, 2016 Q1–Q4 and 2019 Q4) are listed by SEC. Reclassify them as possible Obscura ingestion gaps, not official-source gaps. SEC has a dedicated 2014 Q2 file page: https://www.sec.gov/file/individualsecurity2014q2updated.
- The SEC index page was last reviewed/updated 2026-09-30; this is a page-level date, not a per-quarter release timestamp. Actual ZIP payloads, file integrity, exact 335-universe overlap, historical identity and per-quarter PIT release dates remain unverified. No alpha test authorized.
- The earlier Phase 42B branch had already recorded a continuous SEC/Data.gov quarterly sequence through 2026 Q2; current SEC index extends it one quarter to 2026 Q3. Data.gov's 58-resource inventory through Q2 is behind the current SEC page.
- Actions preflight at 2026-11-20 18:32 UTC: latest overall runs [44784058203](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44784058203) and [44784057531](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44784057531) are successful PR checks (16/16 and 21/21 tests), not live captures. No in-progress/queued runs. Schedule inventory has 38 runs; latest Form 4 and Form 144 schedule captures remain 44716430351 (10:07 UTC) and 44720422923 (10:35 UTC). Form 4 reporting-owner ledger remains absent. Default branch confirmed as main; workflow administrative enablement remains inaccessible. Issue #185 updated; no manual dispatch/rerun.
- Phase report: [Phase 532](research/PHASE532_SEC_MIDAS_OFFICIAL_QUARTERLY_CATALOG_RECONCILIATION_2026-11-20.md) · [summary](research/PHASE532_SEC_MIDAS_OFFICIAL_QUARTERLY_CATALOG_RECONCILIATION_SUMMARY_2026-11-20.json).
- No new signal, backtest or OOS result. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.


## Phase 533 — Post-Phase-525 SEC scheduled live-capture validation (2026-11-20)

- Form 4 [44794670480](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44794670480) and Form 144 [44796839433](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44796839433) both ran naturally on `main` after Phase 525 and completed successfully. Offline regression and live capture jobs passed; no manual dispatch or duplicate poll was made. Operational Issue #185 is resolved.
- Form 4 captured 91 new accessions / 91 canonical events and 186 accession-observation rows. Ten structured accessions appended 27 detail rows (1,294 remain). Phase 525 owner enrichment parsed ten accessions and appended 14 owner rows (nine single-owner, one multi-owner; 20 owner accessions remain). The new `reporting_owners.csv` exists. Crosswalk output is zero matches; it remains descriptive-only. Previously manually reviewed Atea Form 4 accessions 0001193125-26-469037 and 0001193125-26-469038 are in transaction_details.csv but not yet in reporting_owners.csv, so the bounded owner backfill has not reached them. Check the remaining queue before interpreting the zero crosswalk count.
- Form 144 captured 21 new event rows and 53 feed observations; added 21 acceptance reconciliations with zero unresolved. Both feeds succeeded, with no possible feed gap. Ten structured accessions appended 110 detail rows; ledger total 121 accessions / 906 rows, 348 remain.
- Form 4 first-seen and Form 144 first-seen intervals remain receipt-bounded upper limits, not exact public availability. Form 144 acceptance reconciliation is not first-public-receipt certification. Public availability remains uncertified, same-day intraday use is unauthorized, and both pipelines report zero signal-eligible rows.
- Artifacts: Form 4 [14658766152](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44794670480/artifacts/14658766152); Form 144 [14658079177](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44796839433/artifacts/14658079177). No raw filing XML was added to the public repository beyond the existing structured metadata ledgers.
- No event study, alpha, backtest, OOS, bootstrap, LOO or holdout test. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.


### Phase 533 follow-up — Atea owner-backfill queue diagnostic (2026-11-20)

- Reproduced the Phase 525 owner-enrichment candidate selection from code and the current ledgers. Of 30 structured accessions, 10 were already enriched and 20 remained. Candidates are stable-sorted by first-seen receipt; the next scheduled limit-10 batch contains Atea Form 4 accessions 0001193125-26-469038 and 0001193125-26-469037 at ranks 2 and 3.
- Their transaction rows are already present in Form 4 `transaction_details.csv`; corresponding Form 144 accessions 0001950047-26-011348 and 0001950047-26-011363 are present in `sale_details.csv`. They were absent from `reporting_owners.csv` because the first owner-enrichment run had not yet reached them.
- Let the next natural scheduled Form 4 run process the batch and then inspect the strict crosswalk. No manual dispatch, relaxed match, signal, alpha test or strategy change.

---

## Phase 555 — SEC 13D/G rule-clock and hypothesis priority (2026-11-22)

- Current official SEC Regulation 13D-G interpretations were last updated 2026-11-17. Initial Schedule 13D is due five business days after the acquisition trade date; material 13D amendments are due within two business days. Schedule 13G deadlines vary by filer category and are generally slower for quarterly material-change updates. SEC guidance updated 2026-09-02 also makes clear that 13G does not automatically mean no engagement or no influence.
- Re-rank a rebuilt Schedule 13D event panel ahead of broad 13F/N-PORT ownership-change work. Keep 13G separate as slower holder-state/context data; do not pool the two forms or treat 13G as uniformly passive.
- The historical 20,266-row Phase 28D/35 panel remains quarantined: Phase 484 confirmed filer-vs-subject issuer misattribution; Phase 485's separate SEC-HEADER SUBJECT COMPANY / FILED BY parser is not yet applied to the full panel. Two future-dated event-date source anomalies remain quarantined; filing/publication date stays the knowledge clock.
- Human prerequisite remains repository Actions secret `SEC_USER_AGENT` with project identifier + monitored contact email before the 44 exact-parent SEC retrievals/full subject-issuer rebuild. Do not paste the contact email into chat.
- Phase 555 report: [SEC 13D/G rule-clock and hypothesis priority](research/PHASE555_SEC_13DG_RULE_CLOCK_AND_HYPOTHESIS_PRIORITY_2026-11-22.md).
- Preflight at 2026-11-22 13:36 UTC: 8,052 Actions runs; latest 100 = 98 success / 2 failure; zero active/queued. 370 branches, 71 open PRs, 94 workflows. Form 144 Phase 550 natural capture [45012113618](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45012113618) passed post-capture 275-accession / 2,072-row reconciliation; zero signal-eligible observations. Form 4 latest [44846461134](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44846461134) has 3 descriptive crosswalk rows and zero eligible matches. FINRA [44860690600](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44860690600) predates Phase 539; CFTC [44860341977](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44860341977) has 3,043 ledger rows and zero signal-eligible historical rows.
- No new signal, return test, OOS, bootstrap/LOO or production change. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.


---

## Phase 561 — Smart Money source PIT and operational reconciliation (2026-11-22)

- Main preflight: `4b09dfc9f47b7491e2ca5b396e3ca5c83c72e864`; 8,069 Actions runs; latest 100 = 96 success / 4 failure; zero active/queued/waiting/requested. 372 branches, 72 open PRs, 94 workflow files. No duplicate workflow.
- Phase 560 PR #205 is merged. Latest Phase 403 PR CI [45056358699](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45056358699) passed 74/74 offline tests; live capture skipped. Latest natural Form 144 run [45052961790](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45052961790) passed both jobs; artifact [14765739720](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45052961790/artifacts/14765739720) reconciles 285 accessions / 2,114 detail rows, 278 backfill pending, zero parse/hash errors, zero public-availability-certified and zero signal-eligible filings. No new accession/event; 42 detail rows were backfilled.
- Phase 560 current-ledger Form 144 classifier: 9 positive explicit, 4 negative explicit, 1 ambiguous, 271 no mention; 103 formal plan dates across 64 distinct dates. Four negative Fermi cases are mechanical sell-to-cover/tax-withholding, not discretionary bearish supply. The 285 Phase 516 header-level descriptive observation flags are not 285 signal-eligible feed/event rows; Phase 403 reports zero research-eligible feed/event rows and zero signal-eligible rows.
- Latest natural Form 4 [44846461134](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44846461134), artifact [14683520646](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44846461134/artifacts/14683520646): 474 new accessions, 988 observation rows; 10 structured accessions added 24 detail rows; 20 owner-sidecar accessions remain in bounded queue. Strict crosswalk now has 2 proposed-sale + 1 prior-sale Atea matches (two distinct single owners); option-exercise/exercise-price/tax context is present, open-market language absent, execution time unknown, historical F80 membership unverified; 0 signal-eligible matches.
- Latest natural FINRA Reg SHO [44860690600](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44860690600), artifact [14688803921](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44860690600/artifacts/14688803921): 8 HTTP 200, 8 invalid, 0 valid, 0 eligible. It predates the required natural post-Phase-539 validation.
- Latest natural CFTC TFF [44860341977](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44860341977), artifact [14689726870](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44860341977/artifacts/14689726870): 4 prospective report events appended; total 3,043 rows; three index contracts have 853 weekly observations each since 2010-07-20, Russell E-mini has 484 since 2017-08-15. First receipt 2026-11-21 03:17:36 UTC. No return/alpha test.
- New source ranking: SEC MIDAS individual-security public quarterly files cover 2012 Q1–2026 Q3 and 4,800+ securities, with daily market-structure metrics (trades, lit/odd-lot/hidden activity, cancels and order/trade volume). It is the best next low-cost public market-structure candidate, but the page's 2026-09-30 update date is not a per-quarter first-public clock; ticker identity and F80 overlap remain unaudited. It is not investor identity and no PIT/alpha admission is granted.
- FINRA T1 ATS remains a date-clock-validated venue-concentration source (209 weekly partitions; 10,917,933 full T1 records; 438,822 target-grain rows), not investor/institutional concentration. Cboe OPRA remains the strongest conditional independent options-flow candidate, with historical first-receipt/correction and licensing gates open. IvyDB TradeFlow buckets remain execution-style proxies, not beneficial-owner labels.
- Phase 403 cron remains `47 * * * *`; no run is visible for 18:47 or 19:47 UTC after the 18:04 natural run at this audit cutoff. Issue #194 remains open; do not alter cron or dispatch manually before verifying workflow enabled-state.
- PR #204 remains Draft/open; branch compare is 11 ahead / 3 behind current main and diverged. Refresh before any merge. `SEC_USER_AGENT` remains a human prerequisite for the bounded SEC FTD sample; no live request was made.
- Report: [Phase 561](research/PHASE561_SMART_MONEY_SOURCE_PIT_AND_OPERATIONAL_RECONCILIATION_2026-11-22.md).
- No new signal, incremental OOS evidence, event/return/backtest/bootstrap/LOO/holdout test or production change. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.


## Phase 563 — SEC MIDAS 2012 Q1 archive-link integrity and operational recheck (2026-11-22)

- Main HEAD before this report: `67e30de1e88717f4cd7434e6891009817f396d99`; report commit: [d14ee018](https://github.com/jafelix81/NuevaEstrategia/commit/d14ee018f0fcc3934eacf170a381af6a31288047).
- Found a specific catalog URL mismatch for the oldest **Metrics by Individual Security** archive. The SEC quarterly index and Data.gov distribution metadata label 2012 Q1 but point to `individual_security_2012_q10.zip`; the dedicated SEC static-file page for 2012 Q1 points to `/files/individual_security_2012_q1.zip`. This is a link/metadata mismatch, not proof of a missing quarter or a confirmed HTTP 404. No ZIP bytes, redirect chain, status, or hash were obtained. The exchange-partitioned 2012 Q1 link has the expected `individual_security_exchange_2012_q1.zip` name.
- SEC Data Library RSS endpoint discovered at `https://www.sec.gov/rss/data`; current retrieval client rejects `application/rss+xml`, so no item timestamps were extracted. Strict quarterly PIT remains unproven; Phase 42B's 2/3/4-month lag framework remains sensitivity-only.
- Actions: 8,069 total; latest 100 = 96 success / 4 failure / 0 active or queued. Latest overall run [45056358765](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45056358765) is a successful PR check, not a live capture. Latest natural Form 144 remains [45052961790](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45052961790); both jobs succeeded and artifact [14765739720](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45052961790/artifacts/14765739720) reconciles 285 headers / 2,114 rows, 278 backfill pending, zero parse/hash errors, zero public-availability-certified and zero signal-eligible rows.
- Phase 403 cron remains `47 * * * *`; no schedule run is visible for 18:47 through 22:47 UTC after the 18:04 natural capture. Issue [#194](https://github.com/jafelix81/NuevaEstrategia/issues/194) received a 22:50 UTC recheck comment [7087150953](https://github.com/jafelix81/NuevaEstrategia/issues/194#issuecomment-7087150953). This is an observed delivery gap, not proof the workflow is disabled; administrative enabled-state remains inaccessible. No dispatch, rerun, cron change or duplicate poll.
- Repository: 372 branches; 72 open PRs. PR #204 remains Draft/open and diverged (11 ahead / 6 behind main); no merge.
- MIDAS remains conditional market-structure/liquidity context, not investor identity or dark-pool flow. No file payload validated, no signal/backtest/OOS/bootstrap/LOO test, and no strategy/production change. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.
- Report: [Phase 563](research/PHASE563_SEC_MIDAS_2012Q1_ARCHIVE_LINK_INTEGRITY_AND_OPERATIONAL_RECHECK_2026-11-22.md).


## Phase 564 — SEC FTD release cadence, balance semantics and PIT gate (2026-11-22)

- Official SEC Fails-to-Deliver Data documentation now explicitly confirms the post-July-2009 release pattern: first-half files at month-end; second-half files about the 15th of the following month. The SEC also explicitly does **not** guarantee posting by a particular date or data accuracy. Pre-July-2009 files are monthly settlement-date files archived quarterly.
- FTD is an aggregate NSCC CNS **outstanding net balance** across all members, not new daily fails, short-sale volume, short interest, or participant identity. It includes carryover + new fails − settled fails; the age/source of individual fails cannot be inferred. Fails may arise from long or short sales. Pre-2008-09-16 reporting omits balances below 10,000 shares; post-boundary zero balances have no row.
- PIT policy: settlement date is not the knowledge date. The documented cadence is approximate, not strict PIT. Use prospective append-only first-seen timestamps; historical lag variants remain sensitivity-only. Post-2008 absent rows may be zero only within a complete validated file and a valid effective-dated CUSIP mapping; otherwise unknown. Pre-2008 absence is threshold-censored.
- Existing fixed-335 FTD coverage diagnostics (253/335 in 2018H1; 316/335 in 2026H2) remain non-historical-universe diagnostics, not date-appropriate coverage.
- Latest known run audit: [45056358765](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45056358765) was a successful offline-only PR check (16 tests, no artifact); latest known natural Form 144 capture remains [45052961790](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45052961790), both jobs successful, artifact [14765739720](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45052961790/artifacts/14765739720). This connector does not expose a repository-wide Actions run-list endpoint, so no newer full run census or active-run claim is made.
- Branch inventory reconciled 372 branches; open PR search returned 72. PR #204 remains Draft/open; current compare is 11 ahead / 8 behind main and diverged. It is not ready to merge. `SEC_USER_AGENT` remains a human prerequisite for the bounded Phase 43/44 SEC sample; no live SEC request was made.
- Report: [Phase 564](research/PHASE564_SEC_FTD_RELEASE_CADENCE_AND_BALANCE_SEMANTICS_PIT_AUDIT_2026-11-22.md).
- No signal, return/event/backtest/OOS/bootstrap/LOO/holdout test or production change. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.


# Phase 568 checkpoint — 2026-11-23 04:13 UTC

- **Operational recheck:** 8,072 total Actions runs; latest repository-wide query showed zero in-progress and zero queued. Latest PR CI [45096929863](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45096929863) passed offline regression; live capture skipped. Latest natural Form 144 run remains [45085664016](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45085664016), 2026-11-22 23:53:30 UTC, before Phase 565 merge. Both jobs succeeded; artifacts [14779385856](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45085664016/artifacts/14779385856) and [14778539572](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45085664016/artifacts/14778539572) are unexpired.
- **Phase 565 gate:** first natural post-merge run and `phase565-form144-10b5-post-capture` artifact remain unvalidated. PR CI artifact 14783278471 is pre-capture and cannot substitute. Job step summaries were inspected; decoded log retrieval returned GitHub storage BlobNotFound, so no log-content claim is made.
- **Form 144 scheduler:** cron remains `47 * * * *`; slots 00:47, 01:47, 02:47 and 03:47 UTC after the latest natural run are absent at the 04:13 cutoff. The 04:47 slot had not occurred. Issue [#194](https://github.com/jafelix81/NuevaEstrategia/issues/194) updated; repository Actions administrative enabled/scheduled-permission settings are not exposed to this API connection and require human verification. No manual dispatch, rerun, cancellation or cron change.
- **FINRA short interest:** existing Phase 447 manual workflow is ready for one settlement date only; the 2026-11-24 publication relates to settlement 2026-11-13. Explicitly pass `settlement_date=2026-11-13` (workflow default remains 2026-09-30) only after an authorized maintainer confirms appropriate credentials and terms. No credentials, request or dispatch used. PR #159 remains Draft, 7 ahead / 142 behind main; PR #204 remains Draft, 11 ahead / 19 behind main.
- **Research disposition:** Form 144 latest natural ledger 295 accessions / 2,196 detail rows, 268 pending; zero new accession/event, parse errors, hash mismatches or signal-eligible filings. No new source/signal admission, no return/alpha/OOS/bootstrap/LOO test and no production change. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.
- Report: [Phase 568 operational and FINRA readiness checkpoint](research/SMART_MONEY_RESEARCH_STATE_ADDENDUM_2026-11-23_PHASE568.md).


## Phase 568 cross-source schedule follow-up — 2026-11-23 04:13 UTC

- Form 4 / Phase 476 cron is `17 * * * 1-5`; latest natural run [44846461134](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44846461134) succeeded on both jobs with artifact [14683520646](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44846461134/artifacts/14683520646). Monday 00:17–03:17 UTC expected slots are absent at cutoff.
- Latest natural CFTC TFF run [44860341977](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44860341977) succeeded; artifact [14689726870](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44860341977/artifacts/14689726870). Latest natural FINRA Reg SHO run [44860690600](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44860690600) succeeded; artifact [14688803921](https://github.com/jafelix81/NuevaEstrategia/actions/runs/44860690600/artifacts/14688803921), but predates Phase 539 parser merge and does not validate its row-grain guard.
- Issue [#194](https://github.com/jafelix81/NuevaEstrategia/issues/194) updated with Form 4 schedule gap and cross-source capture status. No duplicate/manual collectors.


---

# Current Smart Money Research Snapshot — 2026-11-24 (Phase 594)

**Audit cutoff:** 2026-11-24 11:28 UTC. **Main HEAD before this checkpoint:** `3b9faa75b1412ceea4cbe7c8033ec29ffad5d9d1`. Full report: [Phase 594 — FINRA prospective label-pipeline and next-open retest blocker audit](research/PHASE594_FINRA_PROSPECTIVE_LABEL_PIPELINE_AND_NEXT_OPEN_RETEST_BLOCKER_AUDIT_2026-11-24.md). Tracking issue [#216](https://github.com/jafelix81/NuevaEstrategia/issues/216).

- **Actions preflight:** 8,109 total runs; latest 100 = 90 success / 10 failure; 0 in-progress / 0 queued. Branches 380; open PRs 72; workflow files 96; research files 504. Latest relevant runs and jobs were inspected: FINRA [45339067236], CFTC [45338400329], Form 4 [45332760566], Form 144 [45330252226]. All jobs completed; artifacts are unexpired. No workflow was dispatched, rerun or duplicated.
- **FINRA live poll:** Phase 469's two jobs completed successfully at workflow level, but all six HTTP-200 CNMS files for 2026-11-16/17/18/19/20/23 were rejected. Each has repeated BCPC and TPC rows (12 repeated-symbol occurrences / 12 extra rows total); facility sets overlap and rows are not exact raw-row duplicates. Diagnostic metadata contains hashes/line numbers/facility sets, not raw rows or volume values. The 2026-11-24 file returned HTTP 403. `state.json` remains `files: {}`; no accepted first-seen events or eligible rows.
- **New pipeline integration gap:** Phase 469 explicitly discards raw response bytes after hashing/parsing and reports `raw_market_data_persisted=false`. Phase 468's actual-first-receipt executable labeler is synthetic-tested but is not wired to a validated per-symbol flow panel or price/security-master input. Do not commit raw data to the public repo without a terms/storage/redistribution review.
- **Phase 372 next-open retest:** latest run [43481200906] failed before any performance output or artifact at 328/329 valid price histories; unresolved symbols AVB, EA, EQR, LPRO, ROKU, WBD, WBS. Branch is 20 ahead / 598 behind main, with five failed runs. No stats were generated. The next-session-open hypothesis is untested, not rejected. Phase 468's actual first-receipt clock is the preferred successor contract.
- **Price panel:** prior Phase 475 remains conditional: Massive Advanced, Sharadar SEP and CRSP are candidates only; no sample, license or source was admitted. The seven inactive names require terminal/corporate-action reconciliation; no dropping or provider mixing.
- **Other sources:** Form 4 watermarks recovered; owner sidecar/crosswalk still has pending identity and zero eligible matches. Form 144 has 477 accessions / 3,360 detail rows, 238 bounded backfills and five acceptance reconciliations pending; zero eligible signals. CFTC remains at 3,043 rows with no new observations. Cboe options remains rights/PIT/coverage gated; MIDAS remains exchange market-structure context only.
- **Research decision:** same-day-close Phase 20C is NO-GO for look-ahead. Phase 372 produced no performance result. New signals 0; incremental alpha none; new valid OOS/bootstrap/LOO 0. No model, universe, exposure, costs, holdout or production changes. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.


---

## Phase 600 — SEC Form 144 delayed capture and Form 4 cadence recheck (2026-11-24 17:14 UTC)

- Actions: 8,110 total; latest 100 = 90 success / 10 failure; 0 in-progress / queued / waiting / requested. Branches 380; open PRs 72; workflows 96; research entries 495.
- Form 144 natural schedule run [45437675674](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45437675674) completed both jobs. It appended 27 accession events / 53 feed observations, resolved 27 XMLs, added 32 acceptance reconciliations, and appended 130 new structured detail rows plus 59 backfill rows. Current ledger 514 accessions / 3,549 detail rows; 228 backfill accessions remain. First-seen interval is 05:00:47–16:29:37 UTC (11h28m50s), a bounded poll interval rather than exact public availability. Zero signal eligibility.
- Four new Form 144 records match the 290-CIK candidate manifest (JD.com, Axon, Amazon, Verizon), but that manifest is not a historical F80 security master. No issuer-CIK overlap exists in the current 61-row Form 4 owner sidecar / 199-row transaction ledger.
- Post-capture Phase 549: 183 formal plan dates across 91 dates; median plan-date-to-notice lag 183 days; 16 sell-to-cover/tax-withholding accessions; four Fermi negative-control notices totaling 2,253,270 proposed units. Descriptive only.
- Form 4 latest natural run remains [45332760566](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45332760566) at 05:21 UTC; the 16:17 weekday slot is absent. Form 144's 16:29 scheduled event appears ~42 minutes after its 15:47 nominal slot; the 16:47 slot was not visible by cutoff. Issue #194 remains open; no dispatch/rerun/cron change.
- FINRA: six files rejected (BCPC/TPC repeated), 12 extra rows, zero valid/eligible. CFTC: 3,043 rows, no new reports/revisions. No new signal, alpha, OOS, bootstrap or LOO result.
- Databento OPRA remains conditional; IvyDB TradeFlow remains the leading direct-flow hypothesis; ORATS remains context-only. No sample/license/account/data purchase.
- No universe, exposure, costs, parameters, holdout or production changes. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.
- Full report: [Phase 600](research/PHASE600_SEC_FORM144_CAPTURE_RECOVERY_AND_FORM4_CADENCE_GAP_AUDIT_2026-11-24.md); addendum: [Phase 600 state](research/SMART_MONEY_RESEARCH_STATE_ADDENDUM_2026-11-24_PHASE600.md).


## Phase 688 — Form 4 purchase coverage and PIT anomaly audit (2026-11-28)

- Current Form 4 ledger: 347 parsed transaction rows; 94 code-P/acquired rows across both tables (93 non-derivative, one derivative). The 93 non-derivative rows cover 62 accessions / 48 issuers / 48 normalized tickers (47 named plus one N/A).
- Zero of the 93 non-derivative purchase rows overlap the static 335-symbol FINRA comparison list. This is not historical F80 membership; a date-effective F80 security master is still required.
- Owner sidecar: 54 single-owner, 4 multi-owner and 4 missing across the 62 purchase accessions. All 93 rows have EDGAR acceptance and first-seen upper-bound timestamps, but zero are public-availability-certified.
- Median transaction-to-first-seen-upper-bound lag 2.78 calendar days; two long-delay anomalies: Crescent Private Credit Form 4/A (80.07 days, five owners, N/A ticker) and SHMD accession 0002125667-26-000005 (transaction date 2006-11-25 in a 2026 filing; raw price field 1,731,429; source hash not comparable, raw XML unavailable). Both are quarantined.
- Footnote context is not exclusive: 11 Rule 10b5-1 rows / 2 accessions, 13 trust rows / 5, 3 compensation/vesting rows / 3, 1 option/cashless row / 1.
- Form 4 code-P purchase hypothesis is not admitted for F80: no static-universe overlap, no historical F80 membership and no certified public-availability clock. No return/alpha/OOS/bootstrap/LOO test; no holdout or baseline change. FINRA rights hold unchanged; data spend USD 0.
- Full report: [Phase 688](research/PHASE688_FORM4_PURCHASE_UNIVERSE_COVERAGE_AND_PIT_ANOMALY_AUDIT_2026-11-28.md).


---

## Phase 695 — SEC 13F as-of state machine clean mainline integration (2026-11-29)

- Current preflight: main `0d3503aca2405379335c8611c20da6b80a5e54b9`; 8,435 Actions runs; latest 100 = 84 success / 12 failure / 4 cancelled; zero active/queued; 86 open PRs. The Phase 675 source branch is 145 ahead / 793 behind main, so the 145-commit stack was not merged.
- Isolated the Phase 48/675 pure-Python manager-period state machine and its 22 synthetic tests onto a clean branch. The helper has no network, capture-ledger or signal side effects. It handles original/restatement/new-holdings/13F-NT semantics, future-event exclusion, fail-closed amendment chains and latest-report-period selection. All outputs remain signal-ineligible.
- A dedicated PR-only offline workflow compiles the helper and runs the 22 tests. This is not a holdings parser or production data pipeline; actual 13F XML and F80 CUSIP/FIGI coverage remain absent.
- Latest source state: Form 144 run 46193932626 (52 feed observations, zero new canonical accessions, 996 structured accessions / 6,473 rows); Form 4 run 46099559273 (successful bounded capture/backfill, zero eligible signals); FINRA run 46105917821 is pre-rights-hold and its 327 parsed symbol rows remain excluded from predictive use; CFTC run 46105422375 (3,043 rows, no new report/revision); SEC 13F run 46084129349 (four metadata observations, zero holdings XML); SEC 13D/G run 45988473657 (offline passed, live sample skipped).
- FINRA direct CDN remains on the Phase 683/684 rights hold; no API migration, vendor contact or data purchase. SEC 13D/G live sample remains a manual workflow-dispatch gate.
- No signal, alpha, return/OOS, bootstrap, LOO or holdout result. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen; no parameter, universe, exposure, cost or capital change. Data spend USD 0.


### Phase 695 post-merge verification (2026-11-29)
- PR #268 merged as `ee150e9fad95a4d48082945d49ae76773791df8c`.
- Phase 695 offline workflow [46209950456](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46209950456) passed 22/22 tests. The automatically triggered existing Form 4 regressions also passed: Phase 460 [46209950451] 16/16 and Phase 461 [46209950374] 21/21. No live capture ran.
- Main HEAD verified at the merge commit; latest Actions page showed zero active/queued runs. The utility remains data-only and signal-ineligible; actual holdings XML, OTHERMANAGER graph, exact acceptance/public clock and effective-dated F80 identity remain unbuilt.


---

## Phase 696 — SEC 13F sequence-group graph clean-mainline integration (2026-11-29)

- Main preflight: 8,438 total Actions runs; explicit active and queued queries both returned zero. Branches 428; open PRs 86 before Phase 696 PR creation. No duplicate live workflow was started.
- Prior source evidence: Phase 607 reconciled six original SEC 13F filing document sets and established that OTHERMANAGER sequence numbers identify groups, not unique manager rows. Phase 608 graph regression passed 11/11. Phase 609 parsed full 2018 Q1 and 2026 Jun–Aug SEC datasets: 18,422 accessions, 5,710,005 INFOTABLE rows, 98.43% of numeric group-reference tokens matched to accession-scoped groups, zero SummaryPage member-count mismatches; 39,258 numeric references remained unmatched and are not repaired.
- Added pure-Python group graph utility at research/phase696_sec_13f_sequence_group_graph.py and 16 offline tests at research/test_phase696_sec_13f_sequence_group_graph.py. It preserves member rows, scopes groups by accession + sequence number, keeps multi-member attribution at GROUP_ONLY, and preserves zero, nonnumeric, and unmatched-reference semantics. Invalid/duplicate member rows, invalid or mismatched SummaryPage counts, and unmatched numeric references force REVIEW.
- PR #269 merged on 2026-11-29 02:36:11 UTC as 06c87338c2802728d3b4873566e91efc4923ecc2. Phase 696 run 46216528293 passed compilation and 16/16 tests; the demo returned PASS_GROUP_STRUCTURE with signal_eligible=false. Artifact 15291524750, SHA-256 58068ee1a341be4837dc9fdb62bedd9d0188a2f1a6fae698ffa30e1a6b435b61.
- This utility is not yet wired to live 13F ingestion. Actual holdings XML and full-quarter TSV parser integration, acceptance/first-seen clock completeness, effective-dated F80 CUSIP/FIGI/ticker coverage, and holdings-change research remain open.
- No signal, alpha, OOS, bootstrap, LOO or holdout result. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen. No strategy, parameter, universe, exposure, cost, capital or holding-period change. Data spend USD 0.


---

## Phase 697 — SEC 13F official dataset schema compatibility and bounded-memory graph (2026-11-28)

- Preflight at 2026-11-28 19:59 America/Hermosillo: 8,439 Actions runs; latest 100 = 84 success / 12 failure / 4 cancelled; explicit active/queued filters = 0 / 0; 430 branches; 86 open PRs. Latest Phase 696 run [46216528293](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46216528293) passed 16/16 tests and uploaded artifact [15291524750](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46216528293/artifacts/15291524750).
- Primary-source schema check found a critical mismatch: SEC Form 13F Data Sets readme section 5.6 defines OTHERMANAGER2.tsv with exactly ACCESSION_NUMBER, SEQUENCENUMBER, CIK, FORM13FFILENUMBER and NAME. The Phase 696 helper incorrectly required CRDNUMBER and SEC_FILENUMBER, which are not in the official flat-file schema. The earlier Phase 609 full-quarter audit used the Phase 608 parser and did not validate the Phase 696 helper against the official five-column schema.
- Corrected Phase 696 helper on a clean Phase 697 branch: CRDNUMBER / SEC_FILENUMBER are optional enrichments; per-row INFOTABLE links are opt-in and default to bounded-memory counters/examples. This matters because the previously audited full-quarter files contain 1,879,731 and 3,830,274 INFOTABLE rows.
- Added four regressions: official five-column schema, optional extended fields, 10,000-row generator streaming without link retention, and bounded-memory default in the graph wrapper. Expected suite 20 tests; CI result pending at checkpoint.
- SEC 13F first-seen run [46084129349](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46084129349) succeeded for four feed pages, but current events still lack accepted-at timestamps and certified public-availability intervals; current first-seen observations remain signal-ineligible. Latest natural Form 144 [46193932626], Form 4 [46099559273] and CFTC [46105422375] captures completed successfully. SEC 13D/G [45988473657] skipped its live sample; Phase 616's 44-header sample remains a manual dispatch gate.
- No full-quarter download or live SEC request was started. No new signal, alpha, return/OOS, bootstrap, LOO or holdout test. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen; data spend USD 0.
- Report: [Phase 697](research/PHASE697_SEC_13F_OFFICIAL_SCHEMA_AND_BOUNDED_MEMORY_AUDIT_2026-11-28.md).


### Phase 697 post-merge verification (2026-11-29)
- PR #270 merged by squash on 2026-11-29 03:04:30 UTC as `9bc678c623b2fb0ae85886b1674e4fa7b63d8268`.
- Phase 696 official-schema/bounded-memory regression [46218628869](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46218628869) passed **20/20 tests**; artifact [15292992867](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46218628869/artifacts/15292992867), ZIP SHA-256 `72f2c50a41c835d6bd9b2b9cdd8655668a71bb25eee91bec13508a31028341b2`.
- Cross-line Form 4 regressions passed: Phase 460 [46218628895] 16/16; Phase 461 [46218628928] 21/21. All three runs were offline-only; no live SEC capture ran.


---

# Current Smart Money Research Snapshot — 2026-11-29 (Phase 700)

**Main HEAD:** `d8aa0461f7e823f41d85a9c6a1c41057fbaed669`. **Actions preflight:** 8,480 total runs; latest 100 = 81 success / 18 failure / 1 cancelled; 0 active / 0 queued. Branches 433; open PRs 86. The latest-window failure count includes an intermediate Phase 700 test run caused by a stale assertion during the option/special-issue stratification update; it was corrected before the final 8/8 regression and live archive run. No workflow remains active or queued.

## SEC 13F — Phases 695–700

- Phase 695: clean mainline integration of the as-of/amendment state machine. It distinguishes original filings, restatements, NEW HOLDINGS amendments and 13F-NT notices; it does not substitute a stale period when a later period is blocked.
- Phase 696/697: manager sequence-group graph, official five-column OTHERMANAGER2 compatibility and bounded-memory defaults.
- Phase 698: actual processing of 5,710,005 INFOTABLE rows across the 2018 Q1 and 2026 Jun–Aug SEC archives; SummaryPage structural controls passed in both datasets.
- Phase 699: filing-date-dependent value-unit regime and holdings-summary integrity audit. 359 large summary/value discrepancies remained (229 in 2018 Q1, 130 in 2026 Jun–Aug); they are not auto-corrected. The audit included primary-source cases demonstrating why restatements and NEW HOLDINGS amendments must be handled differently.
- Phase 700: ANSI X9.6 CUSIP check-digit audit across the same 5,710,005 rows. 5,665,222 matched; 44,307 mismatched; 476 had a non-digit check character; 23,134 had noncanonical case/whitespace. No missing CUSIPs, invalid lengths, invalid body alphabet or unjoined accession rows. Explicit option-marked rows account for 39,992 (90.26%) of mismatches; 345 fall in an unclassified issue-segment pattern (90–99 or 9A–9Y; no economic semantics inferred); 3,970 remain outside the explicit-option and issue-pattern buckets and require primary-source adjudication. The special/private issue bucket is not assumed to be options. No rows were dropped or repaired.
- Phase 700 PR #273 merged as `d8aa0461f7e823f41d85a9c6a1c41057fbaed669`. Live run [46231689110](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46231689110) completed successfully; offline regression 8/8; artifact [15298067791](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46231689110/artifacts/15298067791).
- The two archive snapshots are not a full historical panel. Holdings XML integration, effective-dated CUSIP-to-issuer/security-class/ticker mapping, actual first-public-availability intervals, historical F80 membership, and quarter-to-quarter holdings reconstruction remain incomplete. A valid check digit is not proof of issuer/class identity or PIT availability.

## Latest source-capture state

- **Form 144:** latest natural run [46219824418](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46219824418) succeeded. Crosswalk: 997 proposed-sale rows; 18 descriptive Form 144/Form 4 matches; 16 split-sale groups; seven sale accessions missing single-owner identity; two acceptance-clock rows unresolved; zero signal-eligible matches.
- **Form 4:** latest known natural run [46099559273](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46099559273) succeeded. One new metadata accession was observed; no raw transaction rows were persisted by that prospective poll and zero research/signal-eligible rows resulted. Structured purchase coverage and owner attribution remain incomplete.
- **CFTC TFF:** latest known run [46105422375](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46105422375) succeeded with 3,043 historical rows and zero signal-eligible historical rows; no new report/revision was identified in the prior audit.
- **FINRA Reg SHO:** latest known run [46105917821](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46105917821) succeeded with 327 static-335-symbol panel rows and one research-observation-eligible first-seen row, but zero signal-eligible rows. The separate rights/use hold remains in force; do not use or extend FINRA data predictively until rights are affirmatively cleared.
- **SEC 13F first-seen:** latest known run [46084129349](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46084129349) succeeded with four metadata observations, but zero holdings XML downloads and zero raw transaction rows persisted.
- **SEC 13D/G:** latest known Phase 616 run [45988473657](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45988473657) passed offline tests but skipped its live sample. The 44-header sample remains a manual dispatch gate; no live sample has been admitted.
- **Options:** no historical source has passed the combined rights, history, PIT timestamp, universe-coverage and reproducibility gates. No provider contacted or paid data acquired.

## Research disposition and next work

1. Adjudicate the 3,970 non-option-like CUSIP check-digit mismatches against raw filing XML and an independent security-identifier source; do not infer or overwrite identifiers.
2. Build the effective-dated CUSIP/issuer/security-class/ticker master, keeping option-marked rows and unclassified issue-segment patterns separate.
3. Reconstruct manager-period holdings across original/restatement/NEW HOLDINGS/13F-NT chains and join only after actual availability and historical F80 membership are established.
4. Complete the SEC 13D/G 44-header live sample when a human can dispatch the prepared workflow.
5. Keep FINRA predictive work paused pending rights clearance; continue other public sources only after their historical coverage and ex-ante availability are verified.

No new signal promoted, no incremental alpha demonstrated, no new OOS/return/bootstrap/LOO result, and no holdout use. No data spend. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen; no parameter, universe, exposure, cost, capital or holding-period change.


### Phase 701 post-merge taxonomy correction (2026-11-29)

- Review of ANSI X9.6 material supported the nine-character CUSIP structure and modulus-10 double-add-double check digit, but did not establish that the Phase 700 issue-segment pattern 90–99 / 9A–9Y represents private placements or options. The previous wording was too strong.
- Renamed the diagnostic bucket to `ISSUE_CODE_9X_UNCLASSIFIED`; no economic semantics are assigned. Phase 700 counts are unchanged: 39,992 explicit-option mismatches, 345 rows in the unclassified issue-segment pattern, and 3,970 outside both categories.
- PR #274 merged by squash as `23f332b0e7f4d402ceb279e952674913441b39b0`. Offline regression [46232104886](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46232104886) passed 8/8. No new SEC download was run; the Phase 700 live artifact remains the source of counts.
- Final post-correction state: no row deletion or repair, no signal, no backtest, no OOS/bootstrap/LOO or holdout use. Data spend USD 0. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.


---

# Current Smart Money Research Snapshot — 2026-11-29 (Phase 701)

**Main HEAD before this state-file commit:** `23f332b0e7f4d402ceb279e952674913441b39b0`. **Actions preflight:** 8,483 total runs; latest 100 = 82 success / 17 failure / 1 cancelled; 0 active / 0 queued. Branches 434; open PRs 86. The latest-window failures include two intermediate taxonomy/test assertion failures during Phase 700/701 iteration; the final Phase 700 live audit and Phase 701 offline suite both passed.

Phase 700 remains the latest full SEC 13F identifier audit: 5,710,005 rows, 44,307 check-digit mismatches and 476 non-digit check characters. 39,992 mismatches are explicitly option-marked; 345 fall in an unclassified two-character issue-segment pattern; 3,970 remain outside both diagnostic buckets. No private-placement or option semantics are inferred for the issue-segment pattern. See [Phase 700 report](research/PHASE700_SEC13F_CUSIP_CHECKDIGIT_INTEGRITY_AUDIT_2026-11-29.md) and [live artifact](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46231689110/artifacts/15298067791).

Phase 701 corrected that taxonomy without changing counts or rerunning the live archive audit. PR #274 merged as `23f332b0e7f4d402ceb279e952674913441b39b0`; the offline suite passed 8/8. No source values changed, no rows dropped, and no new signal/backtest was created.

The next data task is primary-source adjudication of the 3,970 non-option-like check-digit mismatches, followed by effective-dated CUSIP-to-issuer/security-class/ticker mapping and historical F80 membership. The latest Form 144, Form 4, CFTC, FINRA, SEC 13F and 13D/G capture states remain as listed in the Phase 700 snapshot above. FINRA rights hold and the manual SEC 13D/G live-sample dispatch gate remain unchanged.

No new signal promoted, no incremental alpha demonstrated, no new OOS/return/bootstrap/LOO result, and no holdout use. No data spend. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.


---

# Current Smart Money Research Snapshot — 2026-11-29 (Phase 702)

**Main HEAD before this state-file commit:** `566bac6ca0e10502e9103ac8ed95ff73669512e2`. **Actions preflight:** 8,491 total runs; latest 100 = 81 success / 18 failure / 1 cancelled; 0 active / 0 queued. Branches 435; open PRs 86. The latest-window failures include intermediate Phase 700/701/702 assertion failures during taxonomy/test iteration; the final Phase 700 live audit, Phase 701 correction suite, and Phase 702 offline/live jobs passed. No workflow remains active or queued.

## Phase 702 — primary-source adjudication of CUSIP mismatches

- Scanned both SEC 13F archives again: 1,879,731 rows (2018 Q1) and 3,830,274 rows (2026 Jun–Aug), zero unjoined accession rows.
- Fetched six independent SEC primary documents; all returned HTTP 200 and all required issuer/CUSIP tokens were present.
- Candidate pairs (not applied): 28176E109 → 28176E108 (one as-filed common row in 2018 Q1); 87612E109 → 87612E106 (one in 2018 Q1); 74251V109 → 74251V102 (one in 2026 Jun–Aug).
- Each as-filed row matched the expected issuer and common-like title with PUTCALL blank. The candidate CUSIPs appeared under the expected issuer in 1,193/2,194, 1,823/3,331, and 300/1,534 rows respectively across 2018/2026.
- No same-accession wrong/candidate overlap appeared in the two archive snapshots. A separate 2023 Edwards 13F XML contains both 28176E108 and 28176E109 under Edwards Lifesciences / COM, demonstrating a source-level conflict that must remain quarantined.
- These are candidate mappings only. No CUSIP was changed, no row dropped or deduplicated, and no security-master mapping, F80 membership or PIT availability was asserted.
- PR #275 merged by squash as `566bac6ca0e10502e9103ac8ed95ff73669512e2`. Live run [46232454305](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46232454305) completed successfully; offline regression 8/8; six SEC documents verified; artifact [15298173747](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46232454305/artifacts/15298173747).
- Full report: [Phase 702](research/PHASE702_SEC13F_CUSIP_MISMATCH_PRIMARY_SOURCE_ADJUDICATION_2026-11-29.md). Reproducible manifest: [Phase 702 JSON](research/phase702_sec13f_cusip_mismatch_primary_source_adjudication_2026-11-29.json).

## Next research work

1. Adjudicate the remaining 3,970 non-option-like check-digit mismatches, prioritizing repeated CUSIPs and issuer/class clusters; candidate mappings remain quarantined.
2. Build a provenance-backed, effective-dated CUSIP-to-issuer/security-class/ticker master and preserve corporate-action history.
3. Only then reconstruct manager-period holdings through 13F original/restatement/NEW HOLDINGS/13F-NT chains and join to historical F80 membership using conservative public-availability clocks.
4. Continue the SEC 13D/G live-sample manual dispatch gate and keep FINRA predictive work paused pending affirmative rights clearance.

No new signal promoted, no incremental alpha demonstrated, no new OOS/return/bootstrap/LOO result, and no holdout use. No data spend. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.


---

# Current Smart Money Research Snapshot — 2026-11-29 (Phase 704)

**Main HEAD before this branch:** `276b2331f2549ee84320250ef5ee84efdc77b93a`. **Phase 704 branch head before this state update:** `1b07e2d67107444427c30869a8bf524b64e025e4`. Live run [46242881276](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46242881276) completed successfully; offline regression 6/6; no active Phase 704 jobs remain.

Phase 704 joined the two SEC 13F archive snapshots to actual reporting-manager identity through `SUBMISSION.CIK`, rather than assuming the accession prefix is the manager. The audit covered 1,879,731 rows / 6,570 accessions in 2018 Q1 and 3,830,274 rows / 11,852 accessions in 2026 Jun–Aug. All INFOTABLE rows joined; zero non-option mismatch rows with missing filer CIK and zero duplicate SUBMISSION accessions.

The 2018 snapshot contains 1,270 non-option-like check-digit mismatch rows across 253 filer CIKs (top-1 share 19.13%, HHI 0.055782, effective filer count 17.927). The 2026 snapshot contains 2,700 such rows across 167 CIKs (top-1 share 68.07%, HHI 0.467855, effective filer count 2.137). Pacer Advisors, Inc. (CIK 0001616667) accounts for 1,838 rows (68.07%) across two accessions, 1,032 distinct as-filed CUSIPs and 1,038 issuer/class clusters. SEC filing-index pages identify its Q1 amendment accession 0000894189-26-017939 (filed 2026-06-18) and Q2 original 0000894189-26-022265 (filed 2026-08-13). The Q1 amendment has 868 mismatch rows/868 distinct CUSIPs; the Q2 original has 970/970. Their two filing-level sets share 806 CUSIP strings (78.10% Jaccard overlap). The raw information-table XMLs have not yet been compared row-for-row and the amendmentType has not been inspected; do not infer the cause or repair any CUSIP.

The accession prefix differs from actual filer CIK for 37.09% of 2018 mismatch rows and 81.07% of 2026 mismatch rows. This validates the need to use SUBMISSION.CIK for manager attribution. Cross-filer clusters account for only 1.26% of the 2018 mismatch cohort and 4.85% of the 2026 cohort. The 2026 archive contains two report periods and is not a continuous quarterly panel.

See [Phase 704 report](research/PHASE704_SEC13F_FILER_CIK_MISMATCH_CONCENTRATION_2026-11-29.md), [manifest](research/phase704_sec13f_filer_cik_mismatch_concentration_2026-11-29.json), and [live artifact](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46242881276/artifacts/15302269242).

Next: retrieve Pacer's two primary information-table XMLs and compare their row counts, mismatch counts and normalized row multisets to the SEC quarterly archive; confirm the Q1 amendment type; then extend filer attribution to the next-largest CIKs. No CUSIP repairs, security master, historical F80 membership, PIT availability, trading signal, alpha, return/OOS, bootstrap/LOO or holdout result. No data spend. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.


### Phase 704 accession-level rerun

The final accession-level live rerun [46242881276](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46242881276) passed both jobs and 6/6 offline tests. Artifact [15302269242](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46242881276/artifacts/15302269242). It confirms the two Pacer accessions exactly: 0000894189-26-017939 (13F-HR/A; report 2026-03-31; 868 mismatch rows and 868 distinct CUSIPs) and 0000894189-26-022265 (13F-HR; report 2026-06-30; 970 mismatch rows and 970 distinct CUSIPs). The two sets share 806 as-filed CUSIP strings (78.10% Jaccard overlap). This persistence is a reason to inspect the original XMLs; it is not proof of a particular data-generation fault or an investment signal.


---

# Current Smart Money Research Snapshot — 2026-11-29 (Phase 705)

Phase 705 resolved the Phase 704 raw-source gate. Both Pacer primary information-table XMLs were downloaded and compared against the SEC 2026 Jun–Aug quarterly archive. For each filing, raw-vs-bulk row counts, identity multisets and full-row multisets matched exactly across CUSIP, issuer, title, value, share/principal amount and type, put/call, investment discretion, other-manager and voting-authority fields.

- Q1 amendment 0000894189-26-017939: Pacer Advisors, Inc. (CIK 0001616667), 13F-HR/A, report 2026-03-31, accepted 2026-06-18 09:45:13 ET. The primary document confirms amendment no. 1 / RESTATEMENT. It has 2,354 rows, 956 total numeric check-digit mismatches and 868 non-option-like mismatches (36.87% of all rows).
- Q2 original 0000894189-26-022265: same filer, 13F-HR, report 2026-06-30, accepted 2026-08-13 13:46:55 ET. It has 2,626 rows, 1,072 total numeric check-digit mismatches and 970 non-option-like mismatches (36.94% of all rows).
- Thus the 1,838 non-option-like mismatch rows identified in Phase 704 are present in the original SEC filing XMLs, not introduced by the quarterly archive parser. Root cause and valid alternative identifiers remain unresolved.
- Phase 704 found 806 shared as-filed CUSIP strings across the two mismatch sets (78.10% Jaccard overlap). The exact raw-vs-bulk matches preserve this overlap in the primary-source rows.
- Q1 amendment is RESTATEMENT and must replace the original Q1 filing, not be added as NEW HOLDINGS. SEC EDGAR Filer Manual explains that restatements supersede originals while new-holdings amendments supplement them.
- Live run [46243222598](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46243222598) passed; four offline tests passed; artifact [15303055962](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46243222598/artifacts/15303055962).

See [Phase 705 report](research/PHASE705_PACER_13F_PRIMARY_XML_CROSSCHECK_2026-11-29.md), [manifest](research/phase705_pacer_13f_primary_xml_crosscheck_2026-11-29.json), and [Phase 704 concentration report](research/PHASE704_SEC13F_FILER_CIK_MISMATCH_CONCENTRATION_2026-11-29.md).

Next: extract the 1,032 Pacer mismatch CUSIPs and compare them with independent SEC 13F/N-PORT/13D/G records and a dated security master. Do not apply check-digit-only candidates without independent issuer/class evidence. No CUSIP corrections, no security master, no historical F80 membership, no PIT availability, no trading signal, no alpha, no return/OOS, no bootstrap/LOO and no holdout use. Data spend USD 0. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.


---

# Smart Money Research State Addendum — 2026-11-29 (Phase 706)

## Phase 706 — Pacer 13F cross-filer CUSIP corroboration

- The live scan tested all 1,032 distinct Pacer non-option-like check-digit mismatch CUSIPs / 1,038 issuer-class clusters across the 2018 Q1 and 2026 Jun–Aug SEC 13F archives.
- Target cohort: 868 rows in Q1 RESTATEMENT accession 0000894189-26-017939 and 970 rows in Q2 original accession 0000894189-26-022265; total 1,838.
- None of the 1,032 check-digit-only candidates appeared in other filers' non-option-like rows in either archive. Exact issuer/class/report-period candidate support: zero.
- Original as-filed values did recur: 118 unique CUSIPs / 119 clusters in 2026 and 77 / 78 in 2018. However, exact issuer/class support was zero. The occurrences were under same-issuer/different-class labels or different issuer labels.
- Decision: kill the blind check-digit-only repair/crosswalk hypothesis for this Pacer cohort. Preserve original values unchanged and quarantine identity. This is a negative data-quality result, not evidence that the entire 13F source or institutional-ownership hypothesis is invalid.
- Run 46249799008 passed offline 5/5 and live scan; artifact 15305980466 (SHA-256 39a979ba4f8124a95a59a920f28b05444ce21ea9b237c317a04ab24937be3f12). PR validation run 46249816393 passed offline 5/5 with live job skipped.
- Next: independent SEC N-PORT / 13D/G / issuer evidence, then effective-dated security identity and historical F80 membership. No current-ticker lookback or fuzzy alias mapping.

No CUSIP correction, security master, historical F80 membership, PIT availability, signal, return/OOS, bootstrap/LOO or holdout result. Data spend USD 0. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.


### Phase 706 mainline integration

PR #279 was squash-merged at 5c84c2521d80cf3723b0c5edd1b1d93af8f7c133 after the live and PR regression workflows passed. The final inventory was 8,532 Actions runs, 440 branches, 86 open PRs and 114 workflow files; no active or queued runs remained.

---

# Current Smart Money Research Snapshot — 2026-11-29 (Phase 716)

**Main HEAD before Phase 716:** `bca6bc6524e2533db4290bde6f56499e1e7930a3`. **Actions preflight before Phase 716:** 8,715 total runs; latest 100 = 88 success / 7 failure / 5 cancelled; 0 in progress / 0 queued. Branches: 445. Open PRs: 87. Latest Phase 715 PR-triggered run [46268544808](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46268544808) passed offline regression; its live sample was correctly skipped. Phase 715 push run [46268227076](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46268227076) passed both jobs and produced artifact [15312882281](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46268227076/artifacts/15312882281).

## SEC Form 4 historical source and PIT state

- **Phase 713:** six stratified SEC quarterly archives passed core-integrity checks. 42,944 original Form 4 Table-I P/A candidate rows; 22,943 original Form 4 accessions; 21,893 footnote references resolved. P-code includes open-market or private purchases and is not proof of exchange execution. Multi-owner attribution and PIT availability remained unresolved.
- **Phase 714:** all 83 SEC-listed quarterly archives from 2006Q1 through 2026Q3 downloaded once and passed ZIP/core-integrity checks; 930,565,342 archive bytes; 809,273 P/A candidate rows across 393,127 accession events; 37,982 multi-owner accessions (9.6615%); 355,718/355,718 footnote references resolved. Static 335-symbol overlap is not historical F80 membership.
- **Phase 715:** original EDGAR acceptance headers recovered and reconciled in 60/60 deterministic sample filings from six quarters, 47 unique symbols. Clock buckets: 40 after-hours, 18 regular-hours, 2 premarket. Acceptance is not asserted to equal exact first-public web receipt. Run [46268227076](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46268227076), artifact [15312882281](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46268227076/artifacts/15312882281).
- **Phase 716:** the frozen Phase 715 artifact was mapped to XNYS using pinned `exchange_calendars==4.13.1`; no new SEC requests. 3,496 sessions and 29 early closes in the Phase 612 audit interval; selected holiday, early-close, special-closure and DST checks passed. On the 60 filings, the event-only next open was on the same ET filing date for the two premarket filings; the other 58 mapped to a later session. For daily-bar-derived use, the next-open clock equaled the event-only open for 18 regular-hours filings and was one session later for the other 42. Median wait: 1,030.9 minutes to event-only next open; 2,468.775 minutes to daily-bar signal next open. Offline tests 12/12.
- Phase 716 report: [PHASE716_FORM4_XNYS_ACCEPTANCE_CLOCK_MAPPING_2026-11-29.md](research/PHASE716_FORM4_XNYS_ACCEPTANCE_CLOCK_MAPPING_2026-11-29.md); manifest: [phase716 JSON](research/phase716_form4_xnys_acceptance_clock_mapping_2026-11-29.json).

## PIT and eligibility guardrails

- EDGAR acceptance is not certified as exact first-public receipt. Prefer prospective collector first-seen/retrieval upper bounds when available; otherwise retain a conservative filing-date-end fallback. A scheduled XNYS open is not a fill guarantee.
- No transaction-to-owner attribution for multi-owner filings, no full footnote-based open-market/private classification, no effective-dated security master, and no historical F80 membership are certified.
- Do not promote P/A rows to a buy signal. Keep 10b5-1 absent/blank/false semantics distinct.
- The 13F Pacer residual identity cohort remains unresolved; PR #280 remains a draft and must not be merged while its residual 970 identifiers / 974 clusters / 1,724 rows remain unadjudicated.
- FINRA predictive use remains on hold pending affirmative rights clearance. SEC 13D/G 44-header live sample remains a manual dispatch gate. No historical options source has passed rights, coverage, PIT timestamp and reproducibility gates. CFTC TFF remains a limited-history candidate only.

## Research disposition

No new signal promoted; no incremental alpha demonstrated; no new returns, chronological OOS, bootstrap/LOO or holdout result. No paid data; spend USD 0. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen. No parameter, universe, exposure, cost, capital or holding-period change.

Next: reconcile Form 4 acceptance with prospective first-seen/retrieval clocks; resolve owner attribution and footnote semantics; build the effective-dated security master and historical F80 membership; only then test high-specificity insider features incrementally against frozen LTM/F80 with identical exposure/costs and chronological validation.


## Phase 716 final integration — 2026-11-29

- Phase 716 corrected live run [46271852921](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46271852921) passed both jobs and produced artifact [15314362581](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46271852921/artifacts/15314362581). Offline tests 12/12; all 60 Phase 715 sample mappings passed.
- Artifact ZIP SHA-256: `49c80679da7653eb1b5e6251d856b3db4b9c14291c5c3884aac01dc503fe018f`; artifact JSON SHA-256: `b436feea01c9e7061ca21911ce5545c4d9cdfb00932cf2ddc3737035e4dffe03`.
- PR #285 merged at 2026-11-29 14:17:38 UTC; merge commit / current main at integration: `2d81940e7a35453858cdad1d8f159a1b3233a242`. PR offline run [46271971687](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46271971687), Phase 460 run [46271971525](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46271971525), and Phase 461 run [46271971546](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46271971546) all passed.
- Initial Phase 716 live attempt [46271763539](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46271763539) failed only because the mapper referenced the wrong Phase 715 JSON key. The key was corrected and the final run passed; no SEC source or network failure occurred.
- Post-merge repository inventory: 8,720 Actions runs; latest 100 = 87 success / 8 failure / 5 cancelled; 0 active / 0 queued; 446 branches; 87 open PRs.



---

# Smart Money Research State Addendum — 2026-11-29 (Phase 717 complete)

## SEC Form 4 P/A footnote-semantics census

Phase 717 completed the full 83-quarter SEC Insider Transactions Data Sets census from 2006Q1 through 2026Q3. Live run [46290073873](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46290073873) passed the full live job and produced artifact [15322142080](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46290073873/artifacts/15322142080). PR regression [46290078932](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46290078932) passed 43/43 offline tests; the live job was correctly skipped on the PR event, avoiding a duplicate 83-archive download.

- 83/83 archive hashes exactly match the Phase 714 83-entry hash catalog; zero download failures, zero source hash drift, 930,565,342 bytes processed.
- Original Form 4 non-derivative Table-I P/A cohort: 809,273 rows across 393,127 quarter-summed accession events. Form 4/A P/A rows: 24,966 excluded from original-trade cohort; Form 5 and 5/A P/A rows: 7,605 and 383, excluded.
- Footnote integrity: 355,718/355,718 distinct accession/footnote pairs resolved; zero unresolved, ambiguous or blank-text pairs. No raw footnote text or transaction-level rows persisted.
- Row-level keyword mentions: open-market 11,333 (1.40%); private purchase/placement 2,464 (0.30%); Rule 10b5-1 66,544; trust 56,190; compensation/vesting 21,156; employee plan 16,349; option/exercise/cashless 13,421; tax/withholding 910; gift/donation 148. These categories overlap and are text mentions only, not evidence of execution venue, truth, intent or discretion.
- Mutually exclusive row buckets: 11,288 open-market mention only; 2,419 private mention only; 45 both; 151,888 other context; 263,114 referenced without target keyword; 380,519 with no footnote reference.
- Filing-level AFF10B5ONE: 724,243 absent-schema; 4,880 blank/unknown; 76,020 false; 4,130 true. Absent/blank are not false and the field is not transaction-level.
- 37,982 quarter-summed accessions have multiple reporting-owner rows, covering 148,229 candidate rows. No transaction-to-owner attribution is invented.
- Date-only diagnostics: 685,368 transaction dates before filing date; 123,658 same date; 247 after filing date (flagged, not dropped); zero unparseable after supporting SEC DD-MON-YYYY format. Filing date is not treated as exact public availability.
- Auxiliary `duplicate_primary_keys:OWNER_SIGNATURE` warning appears in all 83 quarterly audits; signer-level research remains quarantined. Core SUBMISSION/REPORTINGOWNER/NONDERIV_TRANS integrity passed with zero core issues.
- Artifact ZIP SHA-256: `5b8663179a51b8ad4f56a6f4f8c1eb2828109faa13e7411c1bfdcc58c41940c5`; artifact JSON SHA-256: `ccc99752cda54889944dbbfbccfc5fd76ccc2103a6b978107a2dd6cd96183d6d`.

See [Phase 717 report](research/PHASE717_FORM4_PURCHASE_FOOTNOTE_SEMANTICS_CENSUS_2026-11-29.md), [compact manifest](research/phase717_sec_form4_purchase_footnote_semantics_census_2026-11-29.json), and [Phase 714 hash catalog](research/phase714_sec_form4_archive_hash_catalog_2026-11-29.json).

**Disposition:** source-semantics census only; no high-specificity open-market label promoted. A footnote keyword may occur in any referenced field and is not necessarily a transaction-venue statement. Next gate: inspect a stratified sample of original filings from open-market, private, conflicting and no-target-keyword cohorts; adjudicate the 247 post-filing transaction-date rows; resolve multi-owner attribution; build effective-dated security identity and historical F80 membership; then test any defensible insider features against frozen LTM/F80 using conservative availability clocks and chronological OOS.

No returns/event study, alpha, OOS, bootstrap/LOO or holdout use. No signal promotion or strategy/production changes. No data spend. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.


# Smart Money Research State Addendum — 2026-11-29 (Phase 732)

## SEC Form 4 primary-source adjudication of PRE / HOS / ACON clusters

Phase 732 re-examined the three descriptive multi-reporting-person direct-purchase clusters from Phase 689 using the immutable main-branch Form 4 ledgers and original SEC submissions where retrieved.

- 12 non-derivative code-P/acquired/direct transaction rows across 7 accessions, 3 issuer clusters and 5 issuer-date clusters.
- ACON: two same-date filings by an officer and a director; both primary SEC footnotes state that common stock was purchased on the public market. This is one issuer-date observation, not two independent issuer events. Reported shares 10,596; shares × reported prices USD 13,284.84.
- HOS: two same-date filings; primary footnotes disclose weighted-average prices only and do not resolve venue. Reported shares 249,300; shares × reported prices USD 1,246,655.20.
- PRE: eight rows across three accessions and three trade dates; the committed footnote ledger has no transaction footnote references. Primary filing bodies were not independently reviewed in this phase. Reported shares 127,435; shares × reported prices USD 1,264,440.00.
- All three tickers are outside the static 335-symbol comparison file. That file is not historical F80 membership.
- SEC acceptance timestamps and collector first-seen intervals were retained separately. No exact public-availability certification was inferred from acceptance or first-seen upper bounds.
- All rows remain research-observation-ineligible and signal-ineligible. ACON is retained only as one broad-universe issuer-date candidate; HOS and PRE remain venue-unresolved.

The immutable source vintage is main commit `7a1bd51ce4690f75c22c26917e9124a6d36804b9`; the four input Git blob SHAs are recorded in `research/phase732_form4_primary_candidate_adjudication_2026-11-29.json`. The offline script reads that exact commit with `git show`, verifies all blob IDs and emits a reproducible manifest.

No prices or forward returns were read. No event study, alpha, chronological OOS, bootstrap/LOO or holdout test was performed. No signal promoted, no production or baseline change, no paid data; spend USD 0. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.

Next: expand a high-specificity, issuer-clustered insider cohort. Require explicit venue semantics, conservative availability, effective-dated security identity, historical universe eligibility, and sufficient independent issuers before any return test.


---

# Current Smart Money Research Snapshot — 2026-11-30 (Phase 735)

- Phase 735 SEC Investment Company Series/Class annual snapshot audit completed: 17/17 snapshots (2010–2026) retrieved, hashed and parsed; 133,564,515 bytes; 713,470 rows; 713,299 valid identity rows; 171 invalid rows excluded; zero unavailable years.
- The 28 current fund-class targets have all 28 Class IDs present in the 2026 snapshot; 27/28 full CIK/Series/Class/ticker tuples match. IEFA Class ID C000119715 has a persistent Series ID discrepancy (SEC annual snapshots S000038930 vs expected S000038931) from 2013–2026 and remains quarantined.
- Seven Class IDs have multiple ticker versions across snapshots (IGW→SOXX; four ARK blank-to-ticker observations; XLRE blank-to-ticker; BITO [NULL]-to-ticker). Annual snapshots are not row-level effective dates. Ticker-to-Class-ID multiplicity ranges 101–414 per snapshot.
- 2010, 2011, 2012 and 2022 publication dates are not displayed by SEC and remain unknown. The static 335-symbol file is not historical F80 membership; absence from this fund-class registry is UNKNOWN and does not imply inactivity or non-membership.
- Live run [46378837778](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46378837778) passed both jobs; PR regression [46378847450](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46378847450) passed 23/23 tests; aggregate artifact [15357069104](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46378837778/artifacts/15357069104). Artifact ZIP SHA-256 579d83c9ca85926b0118e39ce8101cf6618695e2bb5959fd6a09abf28f91355f; manifest SHA-256 b7b015710227c9cb9970ed7a468dd1451f816197dc49e178ee35de49207709b2.
- Decision: retain as dated fund-class identity observations only. No historical F80 membership, effective-date intervals, full CUSIP/ISIN continuity or exact public-availability clock is certified. No identifier repairs, prices/returns, event study, OOS, bootstrap/LOO, holdout or signal promotion. Data spend USD 0.
- Next: use primary SEC filings and independent issuer/exchange evidence to adjudicate the seven ticker-version histories and IEFA Series ID discrepancy; then continue effective-dated security identity and historical universe work before any Form 4/13F event test.


---

# Smart Money Research Snapshot — Phase 736 (2026-11-30)

- Corrected Phase 735's SEC 2022 Series/Class snapshot page date: official SEC page lists Updated 6/27/22 (lines 62–63). Only 2010, 2011 and 2012 dates remain undisplayed. The original Phase735 artifact is immutable; no CSV was re-downloaded and no source hashes or counts changed. Code now records 2022-06-27; two offline regression tests added.
- New source lead: SEC says Series/Class name, ticker and status updates are transmitted as SCUPDAT and filer notifications summarize changes. Public visibility is unproven. The public Submissions API is no-key, CIK-based and exposes recent plus older history files. Phase 737 will test SCUPDAT visibility for CIKs 0001100663, 0001579982, 0001064641 and 0001174610.
- No SCUPDAT queries, filing downloads, prices, returns, event studies, OOS, bootstrap/LOO or holdout tests were run in Phase736. No signal promoted; no identifiers repaired; no paid data. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.
- Phase 736 report: research/PHASE736_SEC_SERIES_CLASS_METADATA_AND_SCUPDAT_FEASIBILITY_2026-11-30.md; correction record: research/phase736_sec_series_class_snapshot_metadata_correction_2026-11-30.json.


---

# Smart Money Research Snapshot — Phase 737 (2026-11-30)

- Added a bounded audit for public visibility of SEC SCUPDAT transmissions. The SEC Series/Class guide says ticker/name/status updates are sent as SCUPDAT and filer notifications summarize changes, but public dissemination is unproven.
- The SEC public Submissions API is no-key, CIK-based and exposes recent history plus additional historical JSON files. Phase 737 targets four CIKs (0001100663, 0001579982, 0001064641, 0001174610) linked to seven Phase735 Class-ID ticker-version observations.
- Script, offline tests and workflow are prepared. Live job is explicitly gated and has not been dispatched. No SCUPDAT presence/absence result exists yet.
- No filing bodies, names/addresses, prices or returns downloaded; no event study, OOS, bootstrap/LOO or holdout; no signal promotion, identifier repair or production change. Data spend USD 0. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.


---

# Smart Money Research Snapshot — Phase 737 final result (2026-11-30)

- SEC public Submissions API audit completed for four CIKs linked to seven Phase735 Class-ID ticker-version observations. 21 requests; all 17/17 historical JSON files listed by the API fetched and validated; 37,400 public submissions across 1998–2026; 16,133 relevant registration/prospectus forms.
- SCUPDAT count: 0 across all four complete available histories. This is a bounded NO-GO for SCUPDAT as a public historical source through this endpoint for this cohort, not proof that filer-side EDGAR maintenance did not occur.
- CIK 0001064641: 1,232 submissions (1998-06-26–2026-11-25), 1/1 history file; CIK 0001100663: 26,796 (1999-12-16–2026-11-27), 12/12; CIK 0001174610: 8,727 (2002-06-05–2026-11-27), 4/4; CIK 0001579982: 645 (2013-06-25–2026-11-25), no additional history files.
- Form totals: 485APOS 807; 485BPOS 978; 485BXT 1,863; 497 2,123; 497J 515; 497K 9,840; N-14 3; N-1A 4. Public prospectus/registration filings remain a feasible fallback for document-level identity evidence.
- Final run [46382017654](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46382017654), artifact [15359665127](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46382017654/artifacts/15359665127). Artifact ZIP SHA-256 d28362d7705c006e5a54ec51fa43587e0447acaa49b6c624fb7b939246536; manifest SHA-256 51c3317e7be12607819b7fd385c9353c81579a2c0c9d4229050e1c932a590bd6. Offline tests 38/38.
- Next Phase 738: inspect public N-1A/485APOS/485BPOS/485BXT/497-family documents in the known transition windows (IGW/SOXX 2010–2011; ARK 2014–2015; XLRE 2015–2016; BITO 2022–2023) and the IEFA Series-ID discrepancy. Require explicit document-level support and preserve acceptance separately from first-seen; no effective date inferred from annual snapshots or filing counts.
- No prices/returns, event study, OOS, bootstrap/LOO or holdout. No signal promoted, no identifiers repaired, no production change, no paid data. Spend USD 0. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.


- Phase 738/739 primary-source correction: ARK accession 0001144204-14-059945 was accepted on the SEC clock 20141007165911; its header maps C000133119–122 to S000042975–978 and the filed R1.htm XBRL identifies ARKG/ARKQ/ARKK/ARKW. The prior note dated ARK to 2025-12-02 conflated a later snapshot with this 2014 filing; use the Phase 739 evidence report and versioned crosswalk overlay.


---

# Smart Money Research Snapshot — Phase 738/739 final result (2026-11-30)

- Phase 738 header-schema correction: SEC headers use OWNER-CIK and CLASS-CONTRACT-TICKER-SYMBOL; older accession headers can require the .hdr.sgml fallback. The corrected live run 46390628185 succeeded after the first attempt 46390141443 returned HTTP 404. Phase 738 report now records the correction and points to Phase 739 for exact submitted-document evidence.
- Phase 739 PR #305 merged (merge commit c5eec342f94e311e86078e5a868c19e1f85fcac6). Live run 46391422808 succeeded; artifact 15365070202. Artifact ZIP SHA-256 e381477d69aeb6eeb12bafec3fd32d6f3ab46e19c03be17a1ac9f53b1; manifest SHA-256 ff3cd3de232204224c82940f2b2c2b0634ab9dfdfc682d1c066d5373d11525c6. 12/12 accession headers matched; 2 SGML fallbacks, 10 HTML index headers; 13 exact submitted-document entries, 12 fetched and one 32,416,319-byte 2024 N-CSRS primary document skipped by the 8 MB cap. No index page is included in submitted-document text matches.
- Corrected IEFA/IXUS mapping: IEFA C000119715 → S000038930; IXUS C000119716 → S000038931. The 2024 N-CSRS header shows both pairs, the 2025 NPORT-P independently confirms IEFA, and a separate 2025 Form 497 accession 0001193125-25-237066 confirms both. Phase 735's prior expected IEFA Series ID S000038931 was the IXUS Series ID. Correction is a versioned overlay; Phase735's original artifact remains immutable. No effective-dated interval is inferred.
- IGW/SOXX: same Class C000012084 / Series S000004354; 2007 header and primary 485BPOS show IGW, 2010 Form 497 header and primary document show SOXX. The 2010 prospectus states the fund name changed on 2010-10-15; exact ticker-effective time is not inferred.
- ARK 2014: Class/Series pairs C000133119–122 / S000042975–978; SEC header ticker fields blank, but filed supplemental XBRL R1.htm explicitly identifies ARKG/ARKQ/ARKK/ARKW. Its DocumentEffectiveDate field is not treated as ticker effective date.
- XLRE 2015: July 24 485APOS prospectus disclosed XLRE while subject to completion and states 75 days after filing under Rule 485(a)(2); October 6 485BPOS and October 7 497 provide Class C000161049 / Series S000051152 / ticker XLRE. The 2015-09-25 annual snapshot predates the later definitive/effectiveness records; its blank ticker is not automatically an error.
- BITO: 2021 initial 485BPOS and 2021/2022 497K submitted documents explicitly identify BITO while SEC header ticker fields remain blank; 2023 497K header shows BITO. Missing header ticker is not evidence that the market did not know the symbol.
- Timing discipline: SEC acceptance is an offset-free submission clock, not first-seen/public dissemination. Prospectus disclosure, document effectiveness, exchange listing and first trade remain separate. No exact first-seen clock or historical F80 membership was created.
- Latest routine feeds: Form 4 first-seen run 46382919343 found zero new accessions; SEC 13F first-seen run 46386478706 found zero new accessions (14 and 17 feed candidates were already in the ledger). CFTC TFF's latest positions remain 2026-11-17; no new report was found in this run. PR #280 remains draft.
- New signals promoted: 0. Incremental alpha: none demonstrated. New OOS, bootstrap or LOO tests: 0. Holdout untouched. Paid data spend USD 0. No production or portfolio changes.
- Next: apply the IEFA/IXUS overlay to the historical security-master pilot, then audit effective-dated ticker/class/series identity and historical F80 membership without substituting SEC acceptance for first-seen or prospectus disclosure for trading-effective dates.

F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.


---

# Smart Money Research Snapshot — Phase 746/746B final result (2026-11-30)

## SEC Form 4 full-history probability sample

- PR #313 merged to MAIN at commit `a02e5c51b87b31dc5cce24b754a7db0484106380`.
- Live run [46478165613](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46478165613), artifact [15407438094](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46478165613/artifacts/15407438094). Artifact ZIP SHA-256: `4f0cc01e5e5e67f1c44f422815a793d84c46d6f03bac7b18dbdb7658e1a7a0ea`; manifest SHA-256: `722b7241aca21eb53f7ec4987318c31372955e40b6701a3d91e6e5134e92cb52`.
- 83/83 SEC Form 4 quarterly archives (2006Q1–2026Q3) matched the immutable Phase 714 hash catalog. Frame: 393,127 accession groups and 809,273 original Form 4 P/A rows.
- Frozen accession-level stratified probability sample: 620 filings (300 positive lexical, 120 buy-without-venue, 100 private-purchase, 100 mixed/ambiguous), four fixed time strata, committed seed hash `84902fd636bd025069d964f7ef9de14655bfef82b76268e5d2378b7be5afa2c9`.
- 620/620 original SEC submissions retrieved and parsed; 620/620 exact bulk/XML reconciliations; zero quarantines and zero fetch/parse failures. 437 distinct issuer CIKs; 183 repeated accession observations beyond the first occurrence of each issuer. Sampling unit remains accession; issuer repeats are intentionally retained.
- Positive lexical cohort: 277/300 sampled accessions have at least one P/A transaction row with a transaction-field-linked same-sentence purchase/open-market statement. Design-weighted population estimate 92.4324%; preregistered normal-approximation 95% interval 89.5253%–95.3395%. The filing-level context-label count is 275 because two MYOV accessions also contain separate conditional/future rows; both correctly count positive for the preregistered “any positive P/A row” accession-level outcome.
- Mixed/ambiguous controls: 5/100 positive; design-weighted estimate 5.1895%, normal-approximation interval 0.8368%–9.5422%. Buy-without-venue: 0/120. Private-purchase: 0/100. These are separate candidate buckets, not matched issuer-level controls or causal comparisons.
- Plan-context mentions: 28/300 positive lexical filings and 17/120 buy-without-venue controls; compensation-context mention: 1/300 positive lexical filings. These filing-level context flags are not transaction-owner attribution or evidence of discretion.

## Phase 746B — zero-event finite-population interval correction

- The preregistered plug-in normal interval degenerates to [0,0] when a complete binary sample has zero observed positives. That degenerate interval is not interpreted as evidence of zero population prevalence.
- A separate post-preregistration exact one-sided 95% stratified-hypergeometric sensitivity bound maximizes the zero-observation probability over all feasible positive allocations across strata:
  - Buy-without-venue: upper population count 1,806 / 68,404 = 2.6402%; probability at 1,806 = 0.0500289 and at 1,807 = 0.0499441.
  - Private-purchase: upper population count 38 / 1,199 = 3.1693%; probability at 38 = 0.0541086 and at 39 = 0.0499464.
- Code: [Phase 746B exact bound](research/phase746b_zero_event_exact_finite_population_bound.py); tests: [Phase 746B tests](research/test_phase746b_zero_event_exact_finite_population_bound.py); report: [Phase 746B report](research/PHASE746B_ZERO_EVENT_EXACT_FINITE_POPULATION_BOUND_2026-11-30.md); output: [Phase 746B JSON](research/phase746b_zero_event_exact_finite_population_bound_2026-11-30.json).
- Final-head offline regression [46488896752](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46488896752) and PR regression [46488907396](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46488907396) passed 100 tests. Phase 734 [46488907374](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46488907374) and Phase 717 [46488907405](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46488907405) regressions also passed.

## Interpretation and next gate

This is a source-semantic validation result only. It does not prove actual exchange execution, discretionary intent, informed status, or investment alpha. SEC acceptance/filing date is not treated as exact first-public-receipt; historical F80 membership and effective-dated security-class identity are not certified. No prices/returns, event study, incremental alpha, chronological OOS, bootstrap, LOO or holdout tests were run.

Next: reconcile the 277 high-specificity candidate accessions with conservative public-availability/first-seen clocks; resolve reporting-owner attribution and footnote semantics; complete effective-dated security identity and historical F80 membership. Only then consider a preregistered return test against frozen LTM/F80 with identical exposure and costs.

No signal promoted; no production or portfolio change; no paid data (USD 0). `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.

## 2026-11-30 — Phase 748 Cboe options-data feasibility (merged)

- Phase 748 merged as PR #315, squash commit `aab2e96ac8b1fb7fdfae92b28807d51557d8e966`.
- Best daily options-flow candidate found: Cboe Option Sentiment (history listed from 2012) with midpoint-classified directional premium/delta, OCC customer/firm/MM volume, OI, IV30/IV90, 25-delta skew, size/DTE buckets and multi-exchange volume fields. These are vendor classifications/proxies, not ground-truth institutional identity.
- Best skew/term-structure complement: Cboe Volatility Surfaces (history listed from Aug 2011), daily 9:40 and EOD model-derived delta-/price-relative surfaces.
- Both are paid; zero-dollar budget remains in force. No quote, subscription inquiry, sample order, trial, or purchase was initiated.
- Cboe Open-Close is venue-limited and has material historical OI/volume convention breaks. OPRA Trades/Quotes/EOD are paid; product pages say Jan 2012 while the general FAQ says Jan 2010, so Jan 2012 is the conservative coverage floor pending sample verification. CFE Futures Trades (2018+) and Options PITCH (2019+) are paid venue-specific secondary candidates. Free Cboe aggregate volume/P-C data are low-priority market-regime proxies, not Smart Money evidence.
- No feature, signal, backtest, OOS result, bootstrap/LOO result, or production change was created. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.

## Phase 747/747A — SEC Form 4 acceptance and XNYS clock extension (final)

- PR #314 contains the frozen Phase 746 620-accession sample extension. Initial full-sample run [46501266931](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46501266931) passed 619/620; accession `0001019687-14-004774` returned HTTP 502 after three attempts and was retained as a nonresponse in artifact [15419292850](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46501266931/artifacts/15419292850).
- Phase 747A run [46516620133](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46516620133) recovered **only that accession**, not the full sample. One HTTP 200 request matched the immutable Phase 746 SHA-256; the final artifact is [15425232734](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46516620133/artifacts/15425232734), ZIP SHA-256 `04329d02eb0913af222e978b04833491ee62fbddfb7b80cda1ca639d07916a0a`.
- Final coverage: 620/620 unique accessions, 620/620 source retrievals, 620/620 exact submission hashes, 620/620 same-date acceptance/header passes and 620/620 conservative XNYS daily-bar entry clocks. Sample roles remain 300/120/100/100. Acceptance buckets: 412 after-hours, 54 premarket, 154 regular-hours.
- XNYS audit PASS: 3,496 sessions (2013-01-01–2026-11-24), 29 13:00 ET early closes, selected official 2026/DST/historical emergency-closure checks passed. Calendar is third-party maintained and is not a guarantee of execution.
- Conservative daily-bar wait: median 2,419.367 minutes, p90 5,331.917, maximum 8,004.417. Acceptance is not exact first-public receipt; the XNYS mapping is a conservative execution floor, not proof of public availability or fill. No historical first-seen timestamp is imputed for these pre-2026-11-18 filings.
- The first Phase 747A attempt [46516445179](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46516445179) failed before any SEC request because of a workflow input-directory typo; corrected before the successful one-accession recovery.
- Final offline regression: 35/35 tests passed on push run [46516620133](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46516620133) and PR run [46516630497](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46516630497).
- No transaction-owner attribution, discretionary intent, exchange execution, effective-dated security identity or historical F80 membership is certified. No prices/returns, event study, alpha, OOS, bootstrap, LOO or holdout. No signal or production change; data spend USD 0. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.
- Next gate: transaction-owner/footnote attribution, effective-dated CUSIP/class/ticker identity and historical F80 membership before any preregistered return test against frozen LTM/F80.


---

# Smart Money Research Snapshot — Phase 749 SEC Form 4 owner-link XSD audit (2026-11-30)

- Official SEC Ownership v5.5 final package audited from the SEC Technical Specifications index. Eight XSDs were extracted from the nested schema ZIP, CRC-checked, SHA-256 inventoried and parsed with zero errors. Final run [46519873128](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46519873128), artifact [15426791798](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46519873128/artifacts/15426791798).
- v5.5: 58 owner-related declarations, seven reportingOwner paths, eight transaction paths; zero owner identifier/reference fields nested under transaction types, zero transaction IDREF/IDREFS and zero transaction-to-owner keyrefs. The only owner-related declarations within transaction complex types are eight ownershipNature fields, which describe direct/indirect nature, not owner identity. rptOwnerCik/rptOwnerName are under REPORTING_OWNER/REPORTING_ID outside transaction types.
- Draft v5.6 (not effective) also has eight XSDs and no owner link; seven XSD hashes match v5.5, one common XSD differs. The official v5.4 linked ZIP returned HTML; v5.4 and older historical schemas remain unaudited.
- Decision: NO-GO for schema-based transaction-to-owner assignment. No block-order, signature-order, proximity or role heuristics. Multi-owner lines remain quarantined for owner-specific signals. A single-owner filing is only a filing-grain proxy, not execution-account identity. This kills the hypothesis that current v5.5 contains a hidden schema-defined owner join key; it does not kill the broader insider-signal hypothesis.
- Phase749 report: research/PHASE749_FORM4_V55_OWNER_LINK_XSD_AUDIT_2026-11-30.md; PR #316. Offline regression: 12/12. No raw XML/schema ZIP, names or transaction rows persisted. No prices/returns, event study, alpha, OOS, bootstrap, LOO or holdout. No signal or production change; paid data spend USD 0. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.
- Next gate: obtain official v5.4 and older schema vintages if recoverable, then test whether primary Form 4 footnotes contain explicit transaction-to-owner references in a stratified multi-owner sample. Only explicit, independently verifiable links may be used; otherwise keep the line quarantined. Proceed to effective-dated security identity and historical F80 membership before any return study.


---

# Smart Money Research Snapshot — Phase 750 Form 4 owner-breadth and footnote-link probability audit (2026-11-30)

- Phase 750 final live run [46522132859](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46522132859) passed 14/14 offline tests and retrieved/hashed/parsed 100/100 nested probability-sample original SEC Form 4 submissions. Artifact [15427722782](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46522132859/artifacts/15427722782), ZIP SHA-256 233bcd0c857390483d8785778d53f89c04202b58ac4ebb6ba4b035d0a49c90c0; manifest SHA-256 a82f86ce088366b2fe6e98cf0489c1b32026b98283500eaa6f82a9445344fa45.
- The nested second-stage sample selected 25 of each original Phase 746 time stratum from the 4,458 positive-lexical accession population. 82/100 filings had one reporting-owner block; all 82 had exactly one nonblank unique reporting-owner CIK. 18/100 were multi-owner. Design-weighted single-owner filing-grain estimate 79.8941%, exact finite-population 95% Bonferroni interval 55.3163%–93.6070%. Joint Phase 746 semantic-positive and identified single-owner estimate 74.3993%, interval 48.5419%–91.4311%.
- A first-pass order-sensitive full-name/CIK footnote screen found 16 unique-candidate transaction lines across 11 filings and 10 ambiguous lines across six filings. These are screening hits, not owner assignments.
- Manual primary-document spot-checks found a name-order false-unique risk: accession 0001144692-12-000017 stores a reporting-owner name surname-first while a linked footnote uses given-name-first order. The screen therefore missed a second owner in the linked footnote. A second example, accession 0000899243-15-004270, identifies a direct holder in a linked footnote while remarks describe additional indirect ownership. This demonstrates that transaction actor, direct holder and deemed/indirect beneficial owner must be separate labels; row-wide footnote unions are too coarse. Multi-owner lines remain quarantined.
- Official SEC Ownership v5.4 archive recovered from the current technical-specification index: HTTP 200, 28 package files, eight XSDs, zero parse errors, SHA-256 a597c8a1dfa5cacdf519df55a61c06420b780123ddc3b5f19c862ab4dabafe2f. v5.4 and v5.5 share all eight XSD basenames; six hashes are identical, two differ (edgarSubmission.xsd.xml and ownershipDocumentCommon.xsd.xml). Neither has a schema-defined transaction-to-owner link.
- Phase 750 code, tests, report and summary: research/phase750_form4_owner_attribution_sample_audit.py; research/test_phase750_form4_owner_attribution_sample_audit.py; research/PHASE750_FORM4_OWNER_ATTRIBUTION_PROBABILITY_AUDIT_2026-11-30.md; research/phase750_form4_owner_attribution_probability_summary_2026-11-30.json.
- Decision: GO for a sole-reporting-owner filing-grain cohort, conditional on CIK identity, conservative PIT, effective-dated security identity and historical F80 membership. NO-GO for automatic multi-owner transaction-owner attribution from the current name matcher. Phase 751 should reprocess only the 18 multi-owner filings in this frozen sample with field-specific footnote references and order-invariant personal-name matching; this is a targeted diagnostic, not a new probability estimate.
- No prices/returns, event study, incremental alpha, chronological OOS, bootstrap, LOO or holdout. No signal promoted; no production/portfolio change; paid data spend USD 0. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.


---

# Smart Money Research Snapshot — Phase 751 field-specific Form 4 footnote diagnostic (2026-11-30)

- Final live run [46524181837](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46524181837) passed 16/16 offline tests and reprocessed all 18 multi-owner filings in the frozen Phase 750 sample. All 18/18 SEC complete submissions matched their Phase 746 source hashes and parsed; 32 transaction rows and zero unresolved transaction-footnote references. Artifact [15429012010](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46524181837/artifacts/15429012010), ZIP SHA-256 3d0e9142896b01f2f16f6ddf4256b791af319d23a1a27a91d8f13fa178e1c2b8; manifest SHA-256 5b8a47fc94b05275fe8f72b382e61c8e58c2f3b660569b5473a106252f9d21ec.
- Field-specific counts: 5 row-level exact-order false-unique cases; 4 unique transaction-actor candidate fields; 6 unique direct-holder candidate fields; 9 unique beneficial/indirect candidate fields; 15 ambiguous beneficial/indirect fields; 4 transaction rows with both a unique actor field and a unique beneficial/indirect field; zero unresolved footnote references. These are diagnostic counts from a targeted 18-filing census, not population estimates.
- The order-inversion case (accession 0001144692-12-000017) now separates transactionShares actor candidates from postTransactionAmounts beneficial/indirect candidates. The direct-holder case (accession 0000899243-15-004270) identifies a unique ownershipNature.natureOfOwnership direct-holder candidate, not a unique beneficial owner. Both fixed regression targets passed.
- Decision: GO for bounded manual semantic adjudication of field-specific candidates; NO-GO for automatic multi-owner owner assignment or signal eligibility from name/footnote matching alone. Keep transaction actor, direct holder, beneficial/indirect owner, plan context and price/quantity context separate. All multi-owner lines remain quarantined.
- Phase 751 code, tests, report and summary: research/phase751_form4_field_specific_footnote_owner_audit.py; research/test_phase751_form4_field_specific_footnote_owner_audit.py; research/PHASE751_FORM4_FIELD_SPECIFIC_FOOTNOTE_OWNER_AUDIT_2026-11-30.md; research/phase751_form4_field_specific_footnote_owner_summary_2026-11-30.json.
- No prices/returns, event study, incremental alpha, chronological OOS, bootstrap, LOO or holdout. No signal promoted; no production/portfolio change; paid data spend USD 0. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.


---

# Smart Money Research Snapshot — Phase 752 multi-owner Form 4 semantic triage (2026-11-30)

- PR #319 adds a fail-closed structured-only review packet builder for the 18 multi-owner filings and 32 transaction lines frozen in Phase 750. The first free-text artifact failed de-identification because issuer/organization names and accession identifiers remained; it was deleted by a one-time Actions cleanup run. No adjudication was performed from that artifact.
- The replacement emits only sentence index, within-filing candidate labels, allowlisted role phrases, context flags and explicit actor-slot candidates. It persists no source text, accession, filing date, source hash, owner/issuer/entity name or CIK. Independent scans of the final one-day artifact found no accession, 10-digit CIK, filing date, raw text field or sampled residual entity names.
- Final live run [46533684510](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46533684510) hash-matched and parsed 18/18 primary SEC submissions, 32 transaction lines, 86 field-specific footnote groups and zero unresolved footnote references. Artifact [15433208134](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46533684510/artifacts/15433208134).
- Fourteen sentence-level contexts carried a transaction-actor flag. Four transaction lines had one full owner name/exact CIK in the explicit `by <owner>` actor slot; these four lines came from two repeated footnote contexts in two filings. Ten actor contexts had no exact owner in that slot; zero had multiple candidates. This is a targeted 18-filing diagnostic, not a population estimate.
- Decision: GO for structured triage only; NO-GO for final multi-owner owner assignment or signal admission. The artifact marks manual adjudication and owner assignment false. The two footnote contexts require controlled primary-source confirmation; all other multi-owner lines remain quarantined.
- De-identification/actor-slot tests: 9/9 passed. PR check [46533704875](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46533704875) and final PR check [46533890830](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46533890830) succeeded. PR #319 remains research-only; no production changes.
- No prices/returns, event study, incremental alpha, chronological OOS, bootstrap, LOO or holdout. No signal promoted; no production/portfolio change; paid data spend USD 0. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.
