# Smart Money Research — Cross-chat audit
Date: 2026-12-01
Status: initial evidence-based reconciliation; historical chat attribution remains partially unresolved.

## Purpose and scope
Reconcile the two independently operated Smart Money Research conversations that reported incompatible global progress estimates (approximately 69% and 35%, with later variants of 70%, 45%, and 35% appearing in conversation history). The Short Flow monitor is a subordinate workstream, not a third independent global project. The repository and its reproducible evidence are the canonical source of truth.

This audit distinguishes (a) research maturity and infrastructure, (b) source/PIT feasibility, (c) predictive/statistical evidence, (d) economic edge after costs, (e) independent OOS validation, and (f) operational integration. A completed phase or passing parser test is not evidence of alpha.

## Key conclusion on the historical percentages
The 69%/70%, 45%, and 35% chat-local estimates were generated under different implicit rubrics and at different dates. They cannot be averaged, ranked, or used as a valid baseline. Conversation-history snapshots show that one estimate weighted infrastructure/PIT/source readiness heavily (e.g. infrastructure 90%, PIT 80%, sources 75%, predictive signals 40%, OOS alpha 30%, strategy integration 0%); another snapshot used a different category mix (infrastructure 85%, data 70%, SEC 65%, FINRA 45%, options 25%, MIDAS 35%, incremental validation 20%, strategy integration 10%). These are not comparable weighted measurements. The former 69% is withdrawn; the 35% is also not accepted as canonical. The rubric has since been scored from repository evidence: the single canonical global baseline is 15.0% as of 2026-12-01 (see the evidence inventory and Control Center).

## Cross-chat evidence recovered from conversation history
The older research history contains earlier work not reducible to the latest 13F phases:
- Phase 20A/20B/20C Short Flow historical research: initial exploratory rank correlations were small; the selected 20B `SHORT_EXEMPT_RATIO` had only six OOS dates and modest relative differences; Phase 20C walk-forward had 12 pseudo-OOS observations with mixed/weak outcomes (5D -0.50 pp, 10D -1.30 pp, 20D +1.65 pp; positive only 6/12). The same-day-close implementation was later classified NO-GO for look-ahead. Do not promote.
- Form 4 identity/source work: Phase 345 had 87.38% PIT identity (263/301) for 2023+ against a 95% admission threshold; older cohorts remained unresolved. Later Form 4 semantic work culminated in Phase 746/746B's 620/620 source-semantic adjudication, but no event study, returns, alpha, or signal eligibility.
- 13D/G: Phases 347–348 verified document/CUSIP mechanics (200/200 docs; 197 valid CUSIPs) but did not resolve ticker/price/universe continuity or demonstrate predictive value.
- Cboe TBT: Phase 351 found 113,018 records but 17.86% missing OPEN_CLOSE, 507 incomplete identities, 69 unknown SIDE, unresolved trading-segment discrepancy, and unproven 3% sample/PIT. Candidate only.
- Options/source research: Phase 373 ranked IvyDB TradeFlow as a conditional all-venue signed-flow candidate; Cboe Option Trades as independent OPRA-wide validation; Open-Close as venue complement; TBT as C1-only execution measurement; Options PITCH as separate order-book candidate. Later source/licensing audits (Phases 519, 528, 530, 547) found hard gates on terms, coverage, PIT and price. No purchases or sample acquisition authorized.
- MIDAS: Phase 548 rejected the interpretation of hidden volume as dark/off-exchange institutional accumulation. Retain only as a conditional public exchange-market-structure/liquidity-state source, subject to file-level coverage and prospective first-receipt validation.
- Earlier executive dispositions (2026-10-30): FINRA short flow/interest, standalone Form 4, CFTC, N-PORT and public Cboe options hypotheses were killed or blocked as then defined; 13F and Form 144 remained blocked; FTD, MIDAS and FINRA/ATS pending; Cboe Open-Close/TBT commercial potential only; 13D/G technical re-review only. These are historical dispositions and must be superseded only by explicit later evidence, not silently forgotten.
- MOM120 was a control, not promoted as a replacement signal.

## Current repository-grounded workstream dispositions (as of 2026-12-01)
| Workstream | Evidence state | Audit disposition |
|---|---|---|
| FINRA Short Flow | Historical negative/weak results; Phase 20C same-day-close NO-GO; Phase 372 next-open retest blocked by incomplete price history; no new prospective observations after 2026-11-27; direct-CDN polling paused under rights hold | KEEP negative findings; NO-GO current signal; retain monitor only; owner review required for legacy public artifact 12562171831 (1,382 raw CNMS files, 423,192,004 uncompressed bytes) |
| Form 4 | Phase 746/746B 620/620 semantic source adjudication; semantics do not establish execution, informed discretion, first-public availability or alpha | KEEP source-semantics evidence; do not promote to signal |
| Form 144 | Phase 403: 155 unique new accessions parsed; first-seen bounds available; public-availability certified 0; signal-eligible 0; crosswalk identity quarantines remain | KEEP infrastructure/negative findings; PIT/identity gates remain |
| SEC 13F | Phases 763–774 improve acceptance clocks, holdings vintages, parent links, amendment semantics, CUSIP/list eligibility, row hashes, aggregation diagnostics and source reconciliations; public availability certified 0; signal eligibility 0; seven structural quarantines and six cover/table mismatches remain | KEEP source/lineage work; CORRECT parser/hash defects in separate overlays; QUARANTINE unresolved rows; no predictive/economic claim |
| CFTC TFF | Phase 769 first Russell high-crowding feature state (80.8333%) from only three prospective observations; ES/NQ only three vs 52-observation training gate | KEEP prospective feature capture; PENDING sample maturation; no signal/alpha |
| 13D/G | Document/CUSIP validation succeeded in bounded cohorts, but no price/ticker/universe continuity or alpha | KEEP technical evidence; PENDING or close pending identity/coverage feasibility |
| Cboe TBT / options | Material missingness/identity issues and licensing/coverage/PIT gates; no authorized sample or purchase | KEEP feasibility findings; no data spend absent explicit authorization |
| MIDAS | Misinterpretation as dark/off-exchange accumulation rejected; conditional exchange-market-structure candidate only | CORRECT hypothesis; PENDING coverage and first-receipt audit |
| FINRA ATS / Short Interest / FTD | Historical priorities but access/identity/PIT/rights gates remain | PENDING; do not infer investor identity from venue concentration |
| F80 / MOM120 | F80 frozen historically; now explicitly optional benchmark; MOM120 control not promoted | KEEP as benchmark/control only; allow alternative strategies to replace them if robust evidence wins |

## Current 13F evidence stack and integration status
- PR #330 Phase 763 and PR #331 Phase 764 merged.
- PRs #322–#329 and #332–#337 are sequential source/feasibility or audit evidence, not independent alpha experiments. Review and integrate in dependency order; do not force merge. #329 depends on #328; #333 on #332; #334 on #333; #335 on #334. PR #280 was closed without merge as a highly divergent archival branch; its 710B/712 findings were preserved in canonical state.
- Phase 768 reconstructed 60 accession-order filer/report-period states across 34 CIKs and 15 report quarters: 53 clean final states (28,549 rows), seven quarantined groups. These remain signal-ineligible.
- Phase 771 found a legacy row-hash defect affecting 70,641 external-parent rows; a separate canonical hash overlay now covers 154,933 rows and 28,549 final positions. State transitions were unaffected.
- Phase 772 built research-only all-lines and exact-full-row sensitivity aggregates for NewEdge and Kilter; no rows deleted or promoted. The all-lines totals reconcile to SEC cover totals, but aggregation semantics and wider coverage remain pending.
- Phase 773 repaired Summary Page cover-total extraction; 61/61 parsed; 55 exact value matches and six mismatches.
- Phase 774 re-fetched all six SEC source pairs; 6/6 hashes and ordered row sets reproduced. All six remain quarantined for value-weight features; three exceed independent-rounding diagnostic bounds and three within-bound cases are not cleared by SEC-authorized tolerance.
- The 15-filing 13F pilot is not representative. Expand only after reportability, identity, amendment, and ex-ante availability gates are satisfied.

## Consolidated decisions
1. Retain reproducible data engineering and source/lineage artifacts, including negative findings.
2. Integrate cross-chat work into the canonical repository only after checking whether equivalent evidence already exists.
3. Correct identified parser/hash defects using immutable raw inputs and separate overlays; never rewrite raw filing data.
4. Consolidate duplicate reports/workflows/experiments; do not count sequential data-quality phases as independent experiments.
5. Discard or keep NO-GO any hypothesis whose timing is look-ahead contaminated, whose source is not authorized, or whose historical result fails robustness.
6. Keep unresolved identity, PIT, licensing and coverage issues quarantined/pending; do not infer missing data as zero.
7. No paid data, vendor contact, purchase, subscription, production or portfolio change without explicit user authorization.

## Unified progress rubric — scored baseline (2026-12-01)

The first evidence-backed baseline is **15.0% project maturity**, calculated from the gate inventory in [SMART_MONEY_RESEARCH_EVIDENCE_INVENTORY_2026-12-01.md](SMART_MONEY_RESEARCH_EVIDENCE_INVENTORY_2026-12-01.md) and recorded in the canonical Control Center.

| Gate | Weight | Score / 5 | Contribution |
|---|---:|---:|---:|
| Data/infrastructure reliability | 15% | 3 | 9.0 pp |
| Source feasibility, identity and PIT integrity | 20% | 1 | 4.0 pp |
| Demonstrated incremental statistical edge | 25% | 0 | 0.0 pp |
| Net economic edge after costs/risk | 20% | 0 | 0.0 pp |
| Independent chronological OOS/holdout | 15% | 0 | 0.0 pp |
| Integration and operability | 5% | 2 | 2.0 pp |
| **Total** | **100%** |  | **15.0%** |

Scores are 0–5: 0 absent/failed; 1 exploratory; 2 partial; 3 passed bounded pilot; 4 replicated across cohorts; 5 independent robust validation. The result is project maturity, not probability of success, work-completion percentage, or evidence of alpha.

Rationale:
- Data/infrastructure = 3: bounded SEC Form 4/Form 144/13F and CFTC captures/parsers passed live runs; this does not supply a complete price/terminal-return panel.
- Source/PIT = 1: partial identity, filing and first-seen clocks exist, but public availability certified remains zero for Form 4, Form 144 and 13F; CFTC row-level availability is uncertified; no lawful PIT/delisted price source is admitted; Short Flow remains under rights hold.
- Statistical edge = 0: no candidate passed a valid incremental test; Short Flow is weak/NO-GO and MOM120 remains rejected.
- Net economic edge = 0: no robust net strategy result; Phase 499 MOM120 excess is small, statistically inconclusive and failed strict PIT.
- Independent OOS = 0: no untouched independent holdout result; Phase 499 has only eight rebalance dates and Phase 426 is not fresh.
- Integration/operability = 2: scheduled capture, append-only ledgers and CI work in bounded form, but no signal is eligible and no strategy is integrated into production.

Anti-double-counting: sequential SEC 13F phases are one source/lineage evidence cluster; Phase 775–777 are one deterministic lab-correction cluster, not three strategy experiments; Short Flow is subordinate and contributes no independent global percentage. The full evidence mapping and run references are in the inventory file.

Re-score only for material changes to a gate. Repeated test-only runs, parser refinements, or documentation do not by themselves raise maturity.
 
## Remaining audit limitations
- Conversation-history retrieval exposes selected summaries and prior outputs, not a complete export of every message, file, code artifact or task from both chats. The repository audit is therefore authoritative for reproducible project artifacts, while exact attribution of every phase to a specific chat remains incomplete.
- This initial reconciliation does not claim that every branch, PR, historical workflow artifact, or unmerged chat-only code fragment has been inspected. The next pass must enumerate all historical PRs/branches/workflows and identify chat-only work before closing the audit.
- The two scheduled automations remain separate: hourly Smart Money Research execution and daily Short Flow monitor. This audit does not change their schedules or ownership.

## Next audit actions
1. Enumerate all branches, open/closed PRs and workflow files; classify duplicates, dependencies, stale work and divergent branches.
2. Inspect historical research reports for each candidate line (especially Phase 20C/372, Form 4/144, CFTC, MIDAS, FTD, ATS, options, 13D/G and 13F) and map each artifact to the gate rubric.
3. Recover any chat-only code/decisions not represented in GitHub and add them only after reproducibility review.
4. Build a scored evidence inventory with explicit weights and no double-counting; only then publish a defensible global progress percentage.


## High-priority independent-alpha and MOM120 reconciliation (2026-12-01)
This is the most consequential cross-chat reconciliation found so far.

### Phase 29 — Independent Alpha Lab (PR #1, still open)
The protocol is valuable in intent: fixed factor families, discovery-only selection (2017–2020), hard validation gate (2021–2023), final period from 2024, monthly-ish 21-session spacing, next-open entry, 20/60-session horizons, block bootstrap, and explicit warning that Yahoo's static universe is not point-in-time/survivorship-free. It explicitly does not assume Smart Money or F80 is the source of alpha.

However, source-code inspection found a material implementation issue: `COST_BPS=10.0` is recorded in the protocol/report but is not applied to forward returns or portfolio returns in the Phase 29 code. Therefore Phase 29 cross-sectional return spreads are gross, not net-of-cost. The script's Yahoo adjusted-price panel also does not establish a point-in-time historical universe or survivorship-free delisted-security outcomes. The workflow artifact for run 40105752275 is no longer listed by GitHub, although the later Phase 499 adjudication records its artifact hash as verified at the time. **Disposition: KEEP as an independent discovery framework, CORRECT cost accounting and PIT universe gates before any new run; do not merge/promote the old branch result as investable alpha.** PR #1 remains open and must not be confused with a completed strategy.

### MOM120 — corrected economic adjudication (Phase 499 / PR #155)
The later audit is decisive for the standalone MOM120 replacement question:
- Phase 30 OOS covered 2024-01-02 to 2026-10-23, 706 daily observations, but only eight observed OOS trade/rebalance dates.
- Six ledgers passed accounting and exposure constraints.
- MOM120 minus LTM mean daily excess was only about +0.70 to +0.73 bps across 10/20/50 bps per-side cost cases.
- 20/80/160-session block-bootstrap 95% intervals included zero at all cost levels; C20 sign-test p=0.214 and paired daily t-test p=0.750.
- Strict PIT was not passed: static 335-name universe, no effective-dated historical membership or certified delisted returns.
- Phase 499 explicitly rejected MOM120 standalone promotion; the broader momentum hypothesis remains open because LTM already contains overlapping long-term momentum information.

### Phase 426 — positive historical diagnostic is not an independent holdout
Phase 426 reported a positive exposure-matched common-gross diagnostic for MOM120 vs LTM: C20 paired excess 5.169 bps/day, block-80 interval 2.463 to 7.922, HAC lag-80 t=3.79. But the same report states that 2024+ had already been examined in Phases 29/30, the current 335-name universe is not PIT/survivorship-free, and only nine OOS 80-session refreshes existed. It is therefore not a fresh holdout. The later Phase 499 artifact adjudication explicitly rejects standalone MOM120 promotion after the corrected bounded Top-20 ledger comparison. Preserve Phase 426 as a historical diagnostic, but use Phase 499 as the controlling economic disposition.

### Strategic consequence
Do not spend the next research cycle merely extending SEC 13F engineering. In parallel, prioritize a corrected independent-alpha/momentum lab using:
1. a frozen, reproducible universe with effective-dated membership and delisted securities, or an explicitly limited current-universe research question;
2. ex-ante signal timestamps and next-session execution;
3. gross and net returns with explicit commissions, spread/slippage and turnover assumptions;
4. matched exposure, leverage, rebalance calendar and portfolio constraints;
5. discovery/validation/final holdout with no reuse of 2024–2026 as a "fresh" holdout;
6. enough independent rebalance observations for block bootstrap/HAC and leave-one-out;
7. comparison against LTM, F80, broad-market and simple momentum/quality/liquidity controls;
8. no strategy promotion unless the net incremental edge is robust and independent OOS.

The Phase 29 protocol is a useful starting scaffold, but its present cost omission and universe limitations must be fixed before its results are treated as economic evidence.


## Follow-up — Phase 775 independent-alpha lab correction (2026-12-01)

The cross-chat priority has been executed in draft PR #339. The new offline-only harness applies costs to absolute turnover, enforces bitemporal universe/identity and feature availability, requires delisted terminal returns, matches candidate/baseline exposures and rebalance calendars, and provides paired net-return LOO/block-bootstrap inference. It also implements fixed feature builders for residual low-volatility, volatility-targeted market beta and first-public-time-gated insider clusters. 23/23 deterministic tests pass (run 46703523757). No market data was fetched and no strategy performance was tested.

The holdout period 2024-01-01–2026-12-01 is embargoed; earliest fresh boundary is 2026-12-02. Phase 499 remains the MOM120 rejection and Phase 426 is not reused. Phase 475 still has no admitted price/PIT source, so no stock-universe economic test is yet valid. PR #339 remains draft, F80/production unchanged, and paid-data spend is USD 0. See the [Phase 775 addendum](SMART_MONEY_RESEARCH_STATE_ADDENDUM_2026-12-01_PHASE775.md).


## Phase 775 final gate refinement (2026-12-01)

The final harness now also requires a bitemporal sector map for residual-low-volatility, explicit verified transaction-execution semantics for insider-cluster events, and a helper applying the same per-side cost scenario to candidate and baseline. The expanded offline suite passed 25/25 tests in [run 46704037424](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46704037424). This remains implementation validation only: no market-data test, alpha result or OOS claim. PR #339 remains draft.


## Phase 776 — independent-alpha return-vintage correction (2026-12-01)

The Phase 775 draft had corrected bitemporal universe and sector membership but still allowed date-indexed latest-value market/asset/sector return panels into the residual-low-volatility and volatility-target feature builders. Those inputs did not prove when each historical value was first seen or when a later correction superseded it. Phase 776 closes this gap with long-form return vintages carrying observation date, first-seen timestamp, supersession timestamp, source ID and immutable source SHA-256. The feature builders reconstruct each series as known at the signal and fail closed on date-only clocks, overlapping active versions, missing provenance and non-finite values.

The regression suite now passes 30/30 in [run 46719913666](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46719913666). [PR #340](https://github.com/jafelix81/NuevaEstrategia/pull/340) is draft and stacked on #339. This is implementation validation only: no market data, backtest, alpha, or OOS result. Phase 475 still admits no price source; no paid data or vendor contact was used. The 2024-01-01–2026-12-01 embargo remains; 2026-12-02 is only a future holdout boundary. Phase 499 remains the MOM120 rejection and Phase 426 is not reused.


## Phase 777 — strict PIT clock and active-universe correction (2026-12-01)

The independent-alpha code review found that Phase 775/776 still accepted naive/date-only values in several knowledge/signal clocks because pandas `to_datetime(..., utc=True)` localizes them to UTC. This could manufacture a timestamp rather than reject an unproven clock. The residual-low-volatility builder also iterated all series IDs in the return-vintage file instead of only securities active in the PIT sector/universe map, causing future-only/out-of-universe rows to fail the whole feature.

Draft PR #341 corrects these gaps:
- Explicit timezone required for membership/sector known_at and superseded_at, signal/feature/entry, terminal-return/label-cutoff and insider first-public clocks.
- Naive signal timestamps are rejected rather than assumed UTC.
- Residual-volatility scores are built only for active PIT security IDs; missing history for an active member remains fail-closed.
- Seven regression tests added; [run 46725902016](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46725902016) passed **37/37** deterministic offline tests.

PR #341 remains draft and stacked on #340; no market data, backtest, alpha or OOS result. Phase 475 still admits no price source under USD 0/no-vendor-contact authorization, and Phase 649's FRED/Cboe rights restriction remains in force. Do not continue adding harness-only phases unless a lawful source enables a concrete economic test. Phase 499 remains the controlling MOM120 rejection; Phase 426 is not reused as holdout. At the time of the Phase 777 note the score was pending; the subsequent evidence-backed baseline is 15.0%. No alpha or independent OOS evidence is claimed.


## Phase 779 — ETFIQ public computed-data pilot (2026-12-01)

A no-account/no-key public source candidate was tested in [PR #342](https://github.com/jafelix81/NuevaEstrategia/pull/342) and documented in the [Phase 779 report](https://github.com/jafelix81/NuevaEstrategia/blob/phase779-etfiq-public-etf-flow-pit-pilot/research/PHASE779_ETFIQ_OPEN_DATA_PIT_PILOT_2026-12-01.md). ETFIQ's licence permits ETFIQ-computed fields with attribution. Phase 780 removes two project-derived outputs based on issuer-owned AUM/NAV-date inputs; the collector now retains only ETFIQ-computed daily flow fields/labels and the ETFIQ-computed TRI field. No purchase, account, API key, vendor contact or paid data was used.

[Final live run 46762297832](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46762297832) passed offline tests and live capture. The 24-ETF TRI basket validated 24/24 endpoints and 153,918 observations with matching declared counts. The daily flow file covered 22/24 frozen symbols (VOO and VNQ missing) but was stale: as-of 2026-11-27 versus last completed XNYS session 2026-12-01. TRI files were as-of 2026-11-30, one session stale. No signals were eligible.

The flow feed's array contains 2,855 rows while its aggregate total says 2,845; 4,826 published minus 1,971 not-read equals 2,855. The coverage index reports 2,952 daily funds, 97 above the array and 107 above the aggregate total. Daily asset coverage is 57.7%. These count differences remain unresolved and must be reported on future captures.

This is a conditional prospective ETF-only research route, not a substitute for the 335-stock/delisted PIT panel. It tests aggregate ETF capital-flow intensity, not investor identity. Historical TRI is only a frozen warm-up snapshot; it is not a retrospective PIT backtest or fresh holdout. The source remains blocked from signals until the flow as-of date is current and count/coverage reconciliation is stable.

Exact ZIP re-download of [15546194075](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46762170229/artifacts/15546194075) and [15548033662](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46762297832/artifacts/15548033662) found neither contains raw issuer AUM/NAV/share-count values or Tiingo close; the earlier raw-AUM claim was incorrect. Both do contain nav_anchor_valid and flow_ex_round_trip_pct_of_start_aum, derived from issuer-owned AUM/NAV-date inputs. Their licence coverage is unclear. Phase 780 removes these outputs and underlying reads from the collector and sanitizes the committed snapshot. Both Actions artifacts should be manually deleted unless a clear rights interpretation permits retention; the available connector cannot delete workflow artifacts.

PR #342 remains draft/unmerged with no reviews. Its final report-head offline run [46762902940](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46762902940) passed 15/15 tests (the preceding code-head run [46762667212](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46762667212) also passed); live capture run [46762297832](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46762297832) succeeded. Run 46762446386 had action_required with no jobs/artifacts, not a failed test. The latest 100 Actions runs are all completed. At least 400 branches and 105 open PRs were enumerated; no pruning was performed. The control-center maturity score stays 15.0%; no statistical/economic edge or independent OOS evidence has been demonstrated. Phase 499 remains the controlling MOM120 rejection; Phase 426 is not reused. F80 remains optional, and paid-data spend remains USD 0.


## Phase 780 — ETFIQ licence-boundary and artifact forensic audit (2026-12-02)

The exact artifacts were inspected, not inferred from their names or the failed workflow status. Neither ZIP contains raw issuer AUM/NAV/share-count fields or Tiingo close. Both contain the two derived fields described above, which are not explicitly covered by the public ETFIQ licence. The initial Phase 780 code patch was first placed under a misspelled, unused module path; run 46778407398 failed 3 tests. Commit 4a1961e moved the fix to the imported module and removed the duplicate path; [run 46778743510](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46778743510) passed 16/16 tests. PR #342 remains draft and unmerged.

The 22 valid flow rows all have roundTripUsd=0, so the round-trip-excluded USD variant is identical to raw flow in this snapshot. Flow as-of remains 2026-11-27, stale versus 2026-12-01; VOO/VNQ remain absent and count differences remain unresolved. TRI QA shows 153,918 observations/24 ETFs, no duplicate ticker/date pairs or null TRI/first-seen/hash values, and no missing XNYS sessions from 2006-12-04 through 2026-11-30; pre-2006 continuity is not certified. Historical TRI remains a warm-up only, not a PIT backtest panel.

**Human action required:** delete Actions artifacts 15546194075 and 15548033662 unless written rights clarification permits retention. No alpha, backtest, OOS or production change. The global 15.0% score is unchanged. No new Short Flow finding was integrated; no paid data was purchased.


## Follow-up execution reconciliation — Form 144 retry (2026-12-02 01:16 UTC)

The previously reported persistence retry has completed. Run [46778950488](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46778950488), attempt 2, passed both live capture and offline regression and committed the append-only ledgers to main as [`a37ba3046c69ee464a4ce629c9cc415926de51a9`](https://github.com/jafelix81/NuevaEstrategia/commit/a37ba3046c69ee464a4ce629c9cc415926de51a9). It captured 316 new bounded Form 144 accessions (all XML resolved/parsed; zero parse/hash errors), appended 2,026 detail rows, and added 350 acceptance reconciliations. The ledger now contains 1,581 event accessions and 1,543 structured-detail accessions / 10,044 rows; 38 event accessions remain without structured details. Research-observation eligible = 1,389; public availability certified = 0; signal eligible = 0. The Form 144/A poll returned only the previous latest entry, with no new accession; its interval remains unbounded due to the prior-poll gap. No returns, alpha, OOS or production test was performed. Global maturity remains 15.0%. Full auditable details: [Form 144 retry addendum](SMART_MONEY_RESEARCH_STATE_ADDENDUM_2026-12-02_FORM144_RETRY_46778950488.md).


## Phase 781 — public price-source and PIT feasibility (2026-12-02 09:10 UTC)

A fresh source audit screened three additional public routes and rechecked ETFIQ. No candidate was admitted for retrospective stock-alpha research:

- `Johnbrick123/sp500-data` advertises a free S&P 500 dataset, but the public repository has no root LICENSE file; its membership construction uses historical components/Wikipedia revisions without bitemporal first-known timestamps; its own bundled backtest example discloses substantial missing-name survivorship, missing terminal returns, same-close look-ahead and no costs. No parquet was downloaded.
- OHLC.io free is six fixed tickers/five years/personal use; broad US stocks are on a paid Developer tier. Its documented historical `as_of` replay includes corrections published since the queried date, so it is not a frozen historical first-seen vintage. No account/API key was created.
- HistoricalData.net free sample is four securities over 127 sessions; the full daily archive is USD 190 and updates USD 38/month. Its documentation says the archive does not supply historical index constituents, delisting reasons, acquisition terms or complete terminal proceeds; adjusted values can be revised by later corporate actions/corrections. No purchase or archive download occurred.

Fresh public ETFIQ endpoints still report daily flow as-of 2026-11-27, 2,845 declared rows, 2,855 actual array rows and 2,952 in the coverage index (57.7% of assets). No signal is eligible.

Repository reconciliation against current main found the 13F stack (#332/#333/#334/#335/#338) 84 commits behind; independent-alpha #339–#341 43 behind; ETFIQ #342 21 behind; coordinator #343 6 behind. PR metadata's `mergeable=true` conflicts with compare's divergence counts. Do not merge blindly. All 508 branch names were enumerated; no branch or PR was changed. The last full 100-run inventory at 08:08 UTC had zero active/queued runs; the current connector did not expose a repo-wide run-list endpoint, and the latest documentation commit had no PR-triggered workflow run. Form 144 and Phase 780 latest known jobs/logs were rechecked; no new economic result exists.

No data was downloaded, no account/API key created, no vendor contacted, no purchase, workflow dispatch, strategy or production change was made. Phase 499 remains the controlling MOM120 rejection; Phase 426 is not a fresh holdout; F80 remains optional. The global maturity score stays 15.0%.


## Follow-up — Phase 782 FinzData free-tier/PIT/licence screen (2026-12-02 14:31 UTC)

FinzData was screened as a new broad-source candidate. Its public pages advertise 16,000+ US stocks including delisted names since 2000, but its own free-tier guide says free daily stock bars cover only the latest 12 months for active stocks; delisted history and older prices require a paid look-back or Institutional plan. The free plan is one-person personal research/trading only, prohibits raw-data redistribution, and does not permit use for a business/fund/firm/employer; Institutional is required for that use. The public price endpoint docs reviewed do not establish immutable first-seen price vintages, while adjusted history is explicitly restated after corporate actions. No account, key, data query, vendor contact or purchase was made. Disposition: **NOT ADMITTED** for the current stock-alpha panel. See [Phase 782 report](PHASE782_FINZDATA_FREE_TIER_PIT_AND_LICENSE_AUDIT_2026-12-02.md).

The Phase 29 branch remains open/draft and is 1,201 commits behind main; its COST_BPS=10.0 remains unapplied. Do not merge or rerun. Corrected Phase 775–777 controls passed 38/38 hosted tests at the exact Phase 777 head, but no market data or alpha was tested. The global evidence score remains 15.0%; statistical edge, net economics and independent OOS remain zero.
