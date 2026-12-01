# Smart Money Research — Cross-chat audit
Date: 2026-12-01
Status: initial evidence-based reconciliation; historical chat attribution remains partially unresolved.

## Purpose and scope
Reconcile the two independently operated Smart Money Research conversations that reported incompatible global progress estimates (approximately 69% and 35%, with later variants of 70%, 45%, and 35% appearing in conversation history). The Short Flow monitor is a subordinate workstream, not a third independent global project. The repository and its reproducible evidence are the canonical source of truth.

This audit distinguishes (a) research maturity and infrastructure, (b) source/PIT feasibility, (c) predictive/statistical evidence, (d) economic edge after costs, (e) independent OOS validation, and (f) operational integration. A completed phase or passing parser test is not evidence of alpha.

## Key conclusion on the historical percentages
The 69%/70%, 45%, and 35% chat-local estimates were generated under different implicit rubrics and at different dates. They cannot be averaged, ranked, or used as a valid baseline. Conversation-history snapshots show that one estimate weighted infrastructure/PIT/source readiness heavily (e.g. infrastructure 90%, PIT 80%, sources 75%, predictive signals 40%, OOS alpha 30%, strategy integration 0%); another snapshot used a different category mix (infrastructure 85%, data 70%, SEC 65%, FINRA 45%, options 25%, MIDAS 35%, incremental validation 20%, strategy integration 10%). These are not comparable weighted measurements. The former 69% is withdrawn; the 35% is also not accepted as canonical. Global progress remains pending a documented, evidence-backed rubric.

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

## Unified progress rubric — proposed, not yet scored
Do not publish a single percentage until the underlying gate inventory is scored with evidence. Proposed weights:
- Data and infrastructure reliability: 15%
- Source feasibility, identity and PIT integrity: 20%
- Demonstrated incremental statistical edge: 25%
- Net economic edge after costs and risk: 20%
- Independent chronological OOS / bootstrap / LOO / holdout: 15%
- Integration and operability: 5%

Scoring rule: each gate receives 0–5 based on explicit evidence (0 absent/failed, 1 exploratory, 2 partial, 3 passed bounded pilot, 4 replicated across cohorts, 5 independent robust validation). Weighted progress = sum(weight × score/5). Statistical/economic edge and independent OOS are separate gates; source/engineering progress cannot substitute for them. Do not assign scores from chat assertions alone. Before publishing a percentage, build a phase-to-gate evidence inventory and resolve overlap/double-counting. The score is project maturity, not probability of eventual success.

## Remaining audit limitations
- Conversation-history retrieval exposes selected summaries and prior outputs, not a complete export of every message, file, code artifact or task from both chats. The repository audit is therefore authoritative for reproducible project artifacts, while exact attribution of every phase to a specific chat remains incomplete.
- This initial reconciliation does not claim that every branch, PR, historical workflow artifact, or unmerged chat-only code fragment has been inspected. The next pass must enumerate all historical PRs/branches/workflows and identify chat-only work before closing the audit.
- The two scheduled automations remain separate: hourly Smart Money Research execution and daily Short Flow monitor. This audit does not change their schedules or ownership.

## Next audit actions
1. Enumerate all branches, open/closed PRs and workflow files; classify duplicates, dependencies, stale work and divergent branches.
2. Inspect historical research reports for each candidate line (especially Phase 20C/372, Form 4/144, CFTC, MIDAS, FTD, ATS, options, 13D/G and 13F) and map each artifact to the gate rubric.
3. Recover any chat-only code/decisions not represented in GitHub and add them only after reproducibility review.
4. Build a scored evidence inventory with explicit weights and no double-counting; only then publish a defensible global progress percentage.
