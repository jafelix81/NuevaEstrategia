# Phase 697 — SEC 13F official dataset schema compatibility and bounded-memory graph audit

**Audit cutoff:** 2026-11-28 19:59 America/Hermosillo (2026-11-29 02:59 UTC)  
**Base:** `main` at `c918178c22b0dcb7b1917a0e5bb41115442af198`  
**Status:** code correction prepared on a clean branch; offline PR regression pending.

## Executive finding

The Phase 696 group-graph helper was tested with an extended synthetic OTHERMANAGER2 header containing `CRDNUMBER` and `SEC_FILENUMBER`. Those two fields are **not part of the official SEC Form 13F Data Sets OTHERMANAGER2.tsv schema**. The SEC data dictionary lists only:

- `ACCESSION_NUMBER`
- `SEQUENCENUMBER`
- `CIK`
- `FORM13FFILENUMBER`
- `NAME`

The Phase 696 helper required all seven fields and would therefore reject the official five-column table. The earlier Phase 609 full-quarter audit does not disprove this finding: it used the Phase 608 parser on its old stacked branch, not the Phase 696 clean-mainline helper.

A second integration risk was memory use. The Phase 696 attachment routine accumulated a Python dictionary for every INFOTABLE group-reference token. The already audited SEC files contain 1,879,731 and 3,830,274 INFOTABLE rows respectively. Retaining every link is unnecessary for structural coverage and is unsuitable as the default for full-quarter streaming.

Primary schema source: [SEC Form 13F Data Sets — readme / table definitions](https://www.sec.gov/files/form_13f.pdf), sections 5.6–5.7. Dataset scope and quarterly publication notes: [SEC Form 13F Data Sets](https://www.sec.gov/data-research/sec-markets-data/form-13f-data-sets).

## Changes prepared

1. Treat CRD and SEC file-number columns as optional enrichment fields. The official five-column OTHERMANAGER2 schema is now the required contract; extended XML-derived fixtures still preserve optional values when present.
2. Change per-row INFOTABLE link retention to opt-in. Both `attach_infotable_rows` and `build_group_aware_graph` now default to bounded-memory counters and bounded examples; callers can explicitly set `retain_links=True` for small diagnostics.
3. Keep group identity accession-scoped and preserve all member rows. Multi-member groups remain `GROUP_ONLY`; no beneficial-owner or decision-maker attribution is inferred.
4. Keep all outputs `signal_eligible=false`. This phase does not normalize VALUE units, map CUSIP to ticker, reconstruct manager-period holdings, or infer trades.

## Preflight: Actions, branches, PRs, source runs

- Repository Actions total: 8,439 runs. The latest 100 at cutoff contained 84 success, 12 failure and 4 cancelled runs.
- Explicit Actions filters: 0 in-progress and 0 queued runs.
- Branch inventory: 430 branches (100 + 100 + 100 + 30 across four pages).
- Open pull requests: 86.
- Latest overall run: [Phase 696 run 46216528293](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46216528293), successful. Its single `offline-regression` job compiled the helper, ran 16/16 tests, built the deterministic demo and uploaded artifact [15291524750](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46216528293/artifacts/15291524750). No live SEC request occurred in that job.
- Latest natural Form 144 capture: [46193932626](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46193932626), both offline and live-capture jobs successful; artifact [15283215263](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46193932626/artifacts/15283215263). Its post-capture audit still reports 18 proposed-sale rows and 2 unresolved acceptance-clock rows.
- Latest natural Form 4 capture available in the inspected run list: [46099559273](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46099559273), both jobs successful; artifact [15244348107](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46099559273/artifacts/15244348107). The decoded live-job log ends with both Form 4 / Form 4-A watermark and continuity gates passing.
- Latest CFTC TFF prospective capture inspected: [46105422375](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46105422375), successful, artifact [15246818963](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46105422375/artifacts/15246818963). This is not evidence of a new predictive observation.
- Latest SEC 13F first-seen poll inspected: [46084129349](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46084129349), both jobs successful, artifact [15237828087](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46084129349/artifacts/15237828087). Four feed pages passed transport/continuity checks.
- Latest SEC 13D/G run inspected: [45988473657](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45988473657); the live-sample job was skipped. The 44-header Phase 616 sample has not been executed.

The first-seen 13F ledger is still not a usable PIT signal clock. Its captured accession rows show `acceptance_datetime_utc` empty, `acceptance_clock_status=NOT_RETRIEVED_FEED_UPDATED_IS_UNVERIFIED`, `first_seen_interval_status=NO_PRIOR_SUCCESSFUL_POLL` for the initial baseline, and `public_availability_certified=false`. Successful feed polling is not equivalent to a certified public-availability timestamp.

## Regression scope

The existing 16 Phase 696 tests are retained. Four additional tests cover:

- exact official five-column OTHERMANAGER2 compatibility;
- preservation of optional CRD / SEC file number fields when supplied by an extended fixture;
- 10,000-row generator-based INFOTABLE audit with no retained per-row links;
- bounded-memory default behavior through `build_group_aware_graph`.

Expected total after CI: 20 tests. CI result is pending at report creation; no pass is claimed before the Actions result is observed.

## Research disposition and next gates

- No full-quarter download or live SEC request was started; the already completed Phase 609 source audit is reused as structural evidence only.
- No SEC holdings XML or TSV is newly stored in the public repository.
- The next parser integration must use the official five-column OTHERMANAGER2 contract, stream INFOTABLE, retain source ZIP hash/provenance, reconcile SUBMISSION/COVERPAGE/SUMMARYPAGE, and join group graph + amendment state without assigning multi-member positions to individual managers.
- Before any feature test, join each accession to a conservative first-seen / accepted-at knowledge clock and a date-effective CUSIP/FIGI/ticker-to-historical-F80 crosswalk. Current 13F first-seen data do not yet pass that gate.
- Any later holdings-change feature must distinguish filing-level snapshots from trades, price-driven value changes, additive amendments, restatements, notice-only filings and unresolved manager groups.

**Quantitative status:** 0 new signals promoted; no incremental alpha result; no return/OOS/bootstrap/LOO run; holdout untouched. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen. No changes to production, universe, parameters, exposure, costs, capital or holding period. Data spend: USD 0.


## Post-merge verification

- PR [#270](https://github.com/jafelix81/NuevaEstrategia/pull/270) was marked ready after all checks passed and merged by squash on 2026-11-29 03:04:30 UTC.
- Merge commit: `9bc678c623b2fb0ae85886b1674e4fa7b63d8268`.
- Phase 696 workflow [46218628869](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46218628869): success; **20/20 tests**. The log reports `Ran 20 tests` and `OK`. Artifact [15292992867](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46218628869/artifacts/15292992867), uploaded ZIP SHA-256 `72f2c50a41c835d6bd9b2b9cdd8655668a71bb25eee91bec13508a31028341b2`.
- Cross-line regressions also passed: Phase 460 run [46218628895](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46218628895), 16/16; Phase 461 run [46218628928](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46218628928), 21/21.
- All three runs were PR-only offline checks; no SEC network request or live capture ran.
