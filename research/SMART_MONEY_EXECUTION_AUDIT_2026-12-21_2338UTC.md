# Smart Money Research execution audit — 2026-12-21 23:38 UTC

## Control and repository
- Read `research/SMART_MONEY_RESEARCH_CONTROL_CENTER.md` first and the required `SMART_MONEY_RESEARCH_CROSS_CHAT_AUDIT_2026-12-01.md` before acting.
- Current main HEAD after the latest verified source captures: `6253ef90ac6c0941e0b0eebbbbbd910b01d51f64`.
- Latest commits are SEC Form 4 capture run 50921060832 (`7c64fa2...`, 23:05 UTC) and SEC 13F capture run 50923093399 (`6253ef9...`, 23:16 UTC). Both were pushed to main.
- The current Smart Money scheduled execution is already in progress; no duplicate workflow or research run was started. The GitHub connector available here does not expose a repository-wide latest-run listing. Commit-scoped latest capture runs and their jobs/logs/artifacts were inspected directly.
- Branch search for Phase 787 found `phase787-etfiq-equity-flow-breadth-oos`; a broad branch query returned a continuation cursor, so the inventory remains partial. No branch or PR was changed.

## SEC Form 4 — run 50921060832
- Both jobs completed successfully; offline regression: 92/92.
- Live Form 4 and Form 4/A feed capture completed successfully with both feed continuity gates passing.
- 420 new bounded Form 4 accessions; 421 multi-entity accession occurrences; zero entity-quarantined accessions.
- Ten bounded accessions were processed in the structured transaction backfill. Filing-level owner sidecar records were added for eight single-owner accessions; the resulting crosswalk still reports 22 Form 4 accessions without single-owner identity and zero signal-eligible matches.
- Public availability certification remains false; raw transaction rows are not promoted to signals.
- Artifact [17488489626](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50921060832/artifacts/17488489626) is unexpired through 2027-03-21; SHA-256 `c1f9718609f3b2df6bbfaf18feb6db00ffa6123dd9e4de5ff74aa11be95cc359`.
- Capture commit: [7c64fa2](https://github.com/jafelix81/NuevaEstrategia/commit/7c64fa2b21ccdbcaf72d808c1178cec5d40873d6).

## SEC 13F — run 50923093399
- Both jobs completed successfully; offline regression: 37/37.
- All four live feeds completed with continuity gates passing. The live capture found zero new accession metadata observations; no XML/text or holdings rows were downloaded.
- Public availability certified = false; research-observation eligible = 0; signal eligible = 0.
- One artifact, [17489972125](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50923093399/artifacts/17489972125), is unexpired through 2027-03-21; SHA-256 `d39b4fd8fccd3ed5b68a83e59d57f15ef045c191c149d903cf51f17ebd1e0ef7`.
- Capture commit: [6253ef9](https://github.com/jafelix81/NuevaEstrategia/commit/6253ef90ac6c0941e0b0eebbbbbd910b01d51f64).
- Offline fixtures in the test log are not live-feed observations; only the scheduled live-capture summary is used above.

## Phase 787 — no premature label
- Re-read the frozen `analysis.json`, `observations.jsonl` and `signals.jsonl` on main and the Phase 787 branch. State remains three observations: one eligible SH-vs-SH signal and two exclusions. Flow as-of Dec. 16; breadth 20.368574% (210/1,031); SPY momentum20 −4.954686%; source receipt 2026-12-18 19:07:04.399Z; entry Dec. 18 close / exit Dec. 21 close.
- The Dec. 21 XNYS close has occurred, but no Phase 787 label has been committed and no verified exit TRI receipts are present. Completed independent outcomes = 0; cost results = 0. Do not substitute an unreceipted price series or compute a label from a different source.
- The scheduled Phase 787 workflow remains the next legitimate capture; no manual dispatch was made. Promotion policy remains 60 independent daily observations, both 30-observation cohorts positive net paired excess, positive LOO lower bound, and 95% block-bootstrap interval above zero at 10 bps/side; 20 bps/side is stress only.

## Fresh public-source check
- ETFIQ's newest daily report is Dec. 18, 2026: +$23.0bn net across 2,893 funds; stocks +$16.4bn. Its page reports 47% of US ETF assets covered and holds out 59 late-reporting funds. This is a newly public source observation, not a Phase 787 signal: no immutable first-receipt clock or archived payload/hash was captured here. [ETFIQ Dec. 18 daily report](https://etfiq.com/flows/daily/2026-12-18/).
- ETFIQ aggregate weekly page remains as-of Dec. 17: +$83.6bn across 3,620 funds; it is a different window/population and is not merged with the daily report. [ETFIQ flows](https://etfiq.com/flows/).
- SEC 13F datasets currently extend July 2013–November 2026. [SEC Form 13F Data Sets](https://www.sec.gov/data-research/sec-markets-data/form-13f-data-sets).
- Cboe currently lists short-interest files through Dec. 18, 2026. Only the publication listing was checked; no file was downloaded or reanalysed, preserving Short Flow ownership. [Cboe Short Interest](https://www.cboe.com/markets/us/equities/market-statistics/short-interest/).
- No new Short Flow finding was independently verified for integration.

## Disposition
No statistical/economic result or change in research maturity. Global maturity remains 15.0%; statistical edge, net economic edge and independent chronological OOS remain unproven. Phase 499 remains the controlling MOM120 rejection; Phase 426 is not a fresh holdout; Phase 29 remains inadmissible until cost/PIT/survivorship defects are corrected; F80 remains optional. No paid data, vendor contact, manual dispatch, merge, production, strategy, exposure or capital change.
