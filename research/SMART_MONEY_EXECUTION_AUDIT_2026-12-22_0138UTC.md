# Smart Money Research execution audit — 2026-12-22 01:38 UTC

## Control and Actions
- Read the default-branch Control Center first and the 2026-12-01 cross-chat audit before work.
- Main HEAD at inspection: `1ad3c6282aae08e0eda6fbac853ceedcc7e56678`.
- Repository Actions API: 9,628 total runs; latest 30 completed; separate `in_progress` and `queued` queries empty.
- Latest coordinator [50943047603](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50943047603) succeeded. Its only job log confirms observational-only mode, zero research dispatches, zero vendor/data requests and zero other active/queued workflows.
- SEC Form 4 [50921060832](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50921060832): both jobs succeeded; offline suite 92/92. Live poll added 420 bounded accession events / 421 multi-entity occurrences, zero quarantined accessions; 10 accessions structured with 50 detail rows and 129 footnote references; eight filing-level single-owner sidecars. No public-availability or signal eligibility. Artifact [17488489626](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50921060832/artifacts/17488489626), unexpired to 2027-03-21, SHA-256 `c1f9718609f3b2df6bbfaf18feb6db00ffa6123dd9e4de5ff74aa11be95cc359`.
- SEC 13F [50923093399](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50923093399): both jobs succeeded; offline suite 37/37. Four complete feed snapshots, prior watermarks found where applicable, zero new accession observations; no filing XML/holdings, research eligibility or signal eligibility. Artifact [17489972125](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50923093399/artifacts/17489972125), unexpired to 2027-03-21, SHA-256 `d39b4fd8fccd3ed5b68a83e59d57f15ef045c191c149d903cf51f17ebd1e0ef7`.
- The latest Phase 787 run found in the 100-run inventory remains [50454912145](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50454912145), Dec. 19. Both jobs succeeded; 17/17 offline tests passed. Its live capture retained the Dec. 16 flow as-of snapshot, but no new independent eligible outcome. Artifact [17295954000](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50454912145/artifacts/17295954000) remains unexpired through 2027-03-19.
- The Phase 787 workflow in main specifies a Tue–Sat 01:30 UTC schedule. At 01:38 UTC on Dec. 22, no Dec. 22 Phase 787 run was present in the latest 100 Actions runs; no active/queued run was found. This may be schedule latency or a workflow scheduling issue. Do not manually dispatch or infer a failure; recheck a later run.

## Phase 787 evidence state
- Re-read `analysis.json`, `observations.jsonl` and `signals.jsonl` from main.
- Three observations remain: one eligible SH-vs-SH signal and two exclusions; zero completed independent outcomes and empty cost results.
- Frozen signal: ETFIQ flow as-of Dec. 16; breadth 20.368574% (210/1,031); SPY momentum20 −4.954686%; receipt 2026-12-18 19:07:04.399Z; entry Dec. 18 close, exit Dec. 21 close.
- The exit session has elapsed, but no verified exit TRI receipt/label is committed. No price substitution, cost calculation, criteria change or manual dispatch.

## Fresh public-source check
- ETFIQ daily report remains as-of Dec. 18, 2026: +$23.0bn across 2,893 funds; Dec. 17 is +$44.1bn across 3,534 funds. These are date-specific daily populations. [Daily report](https://etfiq.com/flows/daily/).
- The current ETFIQ aggregate page now shows a 1-week window +$111.5bn / 4,019 funds, a fixed 859-fund Dec. 14–18 comparison of +$86.6bn, and separately says the published week-to-Dec.18 report remains +$107.6bn. These are different population/window/vintage constructions and must not be collapsed or backfilled into Phase 787. [Aggregate flows](https://etfiq.com/flows/).
- ETFIQ methodology describes share-count change × prior-count NAV as the principal flow calculation, with some estimated observations explicitly labelled; this is fund creations/redemptions, not beneficial-owner identity. [Methodology](https://etfiq.com/methodology/flows).
- SEC 13F data sets cover July 2013–November 2026 and update quarterly. [SEC data sets](https://www.sec.gov/data-research/sec-markets-data/form-13f-data-sets).
- Cboe lists FINRA short-interest files through Dec. 18, 2026. Only listing metadata was checked; no file was downloaded or duplicated from the Short Flow monitor. [Cboe listing](https://www.cboe.com/markets/us/equities/market-statistics/short-interest/).

## Independent-alpha review
- PR #339 remains open/draft. Its review comment flags date-only daily returns being treated as UTC midnight and potentially admitted before session close.
- PR #341 adds `session_close_at` and tests for missing close clocks, known-before-close, pre-close exclusion and post-close availability; this is a code-contract repair, not proof of a real source's availability clock. Its report explicitly requires a documented versioned exchange calendar and source-specific knowledge rule before an economic test. PR #340/#341 remain draft/stacked; no new economic run or market data exists.
- PRs #339–#342 and #348–#349 remain open/draft in the inspected first-page inventory. No PR or branch was changed.

## Disposition
- No new verified Short Flow finding was integrated.
- Global maturity remains **15.0%**. Statistical edge, net economic edge and independent chronological OOS remain unproven. Phase 499 remains the controlling MOM120 rejection; Phase 426 is not a fresh holdout; Phase 29 remains inadmissible; F80 remains optional.
- No paid data, vendor contact, workflow dispatch, production/strategy/exposure/capital change.
