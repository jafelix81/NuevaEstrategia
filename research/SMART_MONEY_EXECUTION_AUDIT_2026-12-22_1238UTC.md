# Smart Money Research execution audit — 2026-12-22 05:38 local / 12:38 UTC

## Scope and preflight
Read `research/SMART_MONEY_RESEARCH_CONTROL_CENTER.md` first, then `research/SMART_MONEY_RESEARCH_CROSS_CHAT_AUDIT_2026-12-01.md`. Default branch is `main`; observed HEAD after the latest scheduled capture is `faf4c98ab4fccf4eba298da82c6235e2f0829459`. Latest 30 Actions runs inspected: all completed; no queued or in-progress run in that window. The latest 13F run is 51053196009. No workflow was dispatched manually and no Short Flow monitor was run or duplicated.

## Phase 787 — exact state
Scheduled run [51002266728](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51002266728) on `main`: both jobs succeeded; all 17 offline tests passed. Artifact [17522348218](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51002266728/artifacts/17522348218), 712,747 bytes, SHA-256 `400624da345064757ad2d3cac7dd15eeab0e272fe13dda7e576e9d3ab0a82d55`.

Live capture summary: flow as-of 2026-12-18; 986 valid daily Stocks ETFs; positive-flow breadth 19.979716%; coverage fails the frozen 1,000-ETF minimum. `analysis.json` reports `INSUFFICIENT_INDEPENDENT_OBSERVATIONS`, `completed_outcomes=0`, no cost results, and no signal eligibility. The TRI ledger has only 2026-12-18 first-seen SPY 3035.324 and SH 9.405265, received at 07:40:12.883436Z and 07:40:13.289666Z. Thus there is no 2026-12-21 exit TRI in the committed first-seen ledger. The prior eligible signal selected SH while the 20-session momentum comparator also selected SH; even a later exit label would not show incremental asset-selection value for that date. Do not call this a failed return observation or infer performance: the signal was not eligible and no independent outcome was completed. Do not replace it with retrospectively fetched prices.

The run committed its evidence as `c5a01a97` after the earlier 11:38 audit. This explains why the Control Center's 11:38 entry was stale at this run.

## SEC prospective capture
- Form 4 scheduled run [51048604708](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51048604708): offline suite 92/92; live capture succeeded. Latest capture added four bounded accession observations; public-availability certification and signal eligibility remain zero. No event is admitted to an alpha test.
- 13F scheduled run [51053196009](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51053196009): offline suite 37/37; live capture succeeded. Four page observations; zero new accession observations; zero research-eligible and zero signal-eligible rows; no XML or holdings were downloaded. All feeds reported successful snapshot completion, but one feed's prior-watermark field was false; preserve this as a continuity caveat and do not interpret the successful run as new holdings evidence. Artifact [17545110858](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51053196009/artifacts/17545110858), 855 bytes, SHA-256 `2e3ed39590ccd8931abc45b76813a964a0325ad89ad877e1e3015e25d1020d3f`.
- Form 144 [51023887394](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51023887394) remains the latest run in the inspected 30-run window: 50 new feed observations, one new accession structured, 3,768 accession ledger, zero signal eligibility.

## Independent-alpha lab and PRs
Phase 775 remains an offline deterministic gate harness, not a market-data experiment. Its documented candidate families (residual low-volatility, volatility-targeted beta, verified insider clusters) remain untested because no lawful source currently satisfies immutable PIT return-vintage, effective-dated universe/security identity and delisting-terminal-return requirements. Phase 776 closes a return-vintage implementation gap but supplies no price panel. Phase 29 remains inadmissible: recorded COST_BPS was not applied, Yahoo/static universe is not survivorship-free/strict PIT, and MOM120 is already a baseline-family confirmation. Phase 499 remains the controlling standalone MOM120 rejection; Phase 426 is not a fresh holdout. Do not rerun or promote either.

PR #351 is still open/draft and non-mergeable; its body is stale and claims no scheduled Phase 787 run existed, but run 51002266728 proves the workflow already runs on main. The PR is not required for the scheduled workflow's operation and should not be merged without reconciling its old base/head and misleading description. Other relevant open drafts: #339, #340, #348, #349. No PR or branch was modified.

## Fresh public-source check (2026-12-22)
- ETFIQ daily page now lists daily reports through Dec. 18: Dec. 18 +$23.0bn (2,893 funds), Dec. 17 +$44.1bn (3,534), Dec. 16 +$27.4bn (3,173), Dec. 15 +$9.3bn (3,535), Dec. 14 -$1.6bn (3,533). This is public context only, not an immutable historical PIT archive. [Daily report](https://etfiq.com/flows/daily/).
- ETFIQ aggregate page: Dec. 14–18 weekly total +$111.5bn across 4,019 funds; fixed 859-fund cohort +$86.6bn. The windows and populations differ; do not merge them. [Aggregate](https://etfiq.com/flows/).
- ETFIQ methodology says daily flows are share-count changes times prior NAV, dated to the later count day; some issuer-specific and estimated rows have different conventions/lag. Keep source as-of and first-receipt clocks distinct. [Methodology](https://etfiq.com/methodology/flows).
- SEC 13F data sets currently cover July 2013–November 2026. [SEC data sets](https://www.sec.gov/data-research/sec-markets-data/form-13f-data-sets).
- Cboe lists a consolidated Short Interest file dated Dec. 21, 2026. This was a publication-listing check only; no Short Flow file was downloaded and no substream finding was integrated. [Cboe publication list](https://www.cboe.com/markets/us/equities/market-statistics/short-interest).

## Decision
Global maturity remains **15.0%**. No candidate has passed incremental statistical edge, net economic edge or independent chronological OOS. Data capture reliability improved, but that does not change scientific maturity. No capital, exposure, production or strategy change; no paid data or vendor contact.
