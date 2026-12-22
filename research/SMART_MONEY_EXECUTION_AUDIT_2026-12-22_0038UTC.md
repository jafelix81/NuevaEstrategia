# Smart Money Research execution audit — 2026-12-22 00:38 UTC

## Control and repository
- Read `research/SMART_MONEY_RESEARCH_CONTROL_CENTER.md` first and `research/SMART_MONEY_RESEARCH_CROSS_CHAT_AUDIT_2026-12-01.md` before acting.
- Latest verified main control-center commit: `9db653bde1a7a8bbacc31cafb0ae230c76479361`; its preceding audit is `3460ae571863d14ff3a3af3502713aeaf71f5caf`.
- Current run is the existing Smart Money execution; no duplicate research workflow was dispatched.
- GitHub connector does not expose a repository-wide Actions run-list in this execution. The two newest source captures identified in main were inspected directly, including both jobs and full logs, artifact listings and expirations. No claim is made about all other active/queued runs.
- Open PR search returned the current draft set, including #339–#342 and #348–#349; no PR or branch was changed. The broad branch inventory remains paginated.

## Latest SEC captures
- Form 4 run [50921060832](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50921060832): offline-regression and live-capture both succeeded; 92/92 offline tests passed. Live capture added 420 bounded accession events (421 entity occurrences), zero entity-quarantined accessions. Ten bounded accessions were structured; filing-level single-owner sidecars were added for eight. Crosswalk still has 22 accessions without single-owner identity and zero signal-eligible matches. Artifact [17488489626](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50921060832/artifacts/17488489626) is unexpired through 2027-03-21; SHA-256 `c1f9718609f3b2df6bbfaf18feb6db00ffa6123dd9e4de5ff74aa11be95cc359`.
- 13F run [50923093399](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50923093399): both jobs succeeded; 37/37 offline tests passed. All four live feeds completed with continuity gates; zero new accession observations, no filing XML/text or holdings downloaded, research-observation eligible = 0 and signal eligible = 0. Artifact [17489972125](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50923093399/artifacts/17489972125) is unexpired through 2027-03-21; SHA-256 `d39b4fd8fccd3ed5b68a83e59d57f15ef045c191c149d903cf51f17ebd1e0ef7`.
- Offline fixture output in the 13F test log is not live-feed evidence; only the live-capture summary is used.

## Phase 787 — keep outcome pending
- Re-read main's `analysis.json`, `observations.jsonl` and `signals.jsonl`. The ledger remains three observations: one eligible SH-vs-SH signal and two exclusions.
- Frozen signal: ETFIQ flow as-of Dec. 16; breadth 20.368574% (210/1,031); SPY momentum20 −4.954686%; source receipt 2026-12-18 19:07:04.399Z; entry Dec. 18 close, exit Dec. 21 close.
- Dec. 21 close has occurred, but no verified exit TRI receipt/label is committed. Completed independent outcomes = 0; cost results = 0. No substitute prices, manual dispatch, or criteria changes.
- Scheduled Phase 787 capture remains Dec. 22 at 01:30 UTC. At this audit it is still future; inspect its actual run after it completes.

## Fresh public-source check
- ETFIQ daily report, Dec. 18, 2026: +$23.0bn across 2,893 funds. Its daily page also reports +$44.1bn on Dec. 17 across 3,534 funds. The daily population varies by date. [Daily report](https://etfiq.com/flows/daily/).
- ETFIQ's current aggregate page now reports a one-week window of +$111.5bn across 4,019 funds, and +$86.6bn for Dec. 14–18 on a fixed 859-fund comparison set. It separately says the weekly report for the week to Dec. 18 remains +$107.6bn as published. These figures have different windows, vintages and/or populations and must not be collapsed into one flow series. [Flows and window definitions](https://etfiq.com/flows/).
- ETFIQ methodology says flows are derived primarily from changes in shares outstanding times the prior count day's NAV; some no-share-count observations are estimated from net assets and returns and labelled estimated. This is fund creation/redemption activity, not beneficial-owner identity. [Methodology](https://etfiq.com/methodology/flows).
- SEC 13F datasets currently extend July 2013–November 2026. [SEC dataset page](https://www.sec.gov/data-research/sec-markets-data/form-13f-data-sets).
- Cboe lists short-interest files through Dec. 18, 2026. Publication listing only was checked; no file was downloaded or reanalysed, preserving Short Flow ownership. [Cboe listing](https://www.cboe.com/markets/us/equities/market-statistics/short-interest/).
- No new Short Flow evidence was independently verified for master integration.

## Disposition
- ETFIQ's refreshed aggregate figures are a source-vintage/population clarification only; no values were added to Phase 787 and no immutable first-receipt snapshot was captured here.
- Global maturity remains 15.0%. Statistical edge, net economic edge and independent chronological OOS remain unproven. Phase 499 remains the controlling MOM120 rejection; Phase 426 is not a fresh holdout; F80 remains optional.
- No paid data, vendor contact, workflow dispatch, production, strategy, exposure or capital change.
