# Smart Money execution audit — 2026-12-20 04:38 UTC

## Scope
Read the canonical Control Center first, then the 2026-12-01 cross-chat audit. Inspected the latest 15 Actions runs, repository-wide active/queued run queries, latest coordinator and Form 144 jobs/logs/artifacts, Phase 787 jobs/log/artifact and main ledgers, relevant open PRs, branch/artifact inventories, and fresh public flow/market reporting.

## GitHub execution
- Actions reports **9,607 total runs**. The latest 15-run listing was inspected. Repository-wide `in_progress` = **0** and `queued` = **0**.
- Latest run is coordinator dry-run **50566728901**, created 2026-12-20 01:46:45Z, completed successfully. Job **156029214494** log confirms observational-only mode, zero dispatches, zero vendor/data requests and zero strategy/production changes; it observed zero other active/queued workflows.
- Latest Form 144 run **50565053738** (01:28:21Z) completed successfully. Offline-regression job **156024057198** and live-capture job **156024238879** both succeeded. Both jobs/steps and the live-capture log were inspected. Seven artifacts are unexpired; primary capture **17340658822** (17,942 bytes; SHA-256 `34d8949b5ab686e832cdacc16aa59269ef24ef2d072ad0b8e85d41afa8d45e85`), acceptance reconciliation **17341110404**, post-capture reconciliation **17340872027**, plus four supporting artifacts.
- Form 144 appended 50 feed-observation rows but **zero new accessions**, zero new parsed accessions and zero new detail rows. The structured ledger remains **3,651 accessions / 23,635 rows**. The 13,457-event sale ledger has zero unresolved acceptance joins, but public-availability-certified events = **0** and signal-eligible matches = **0**. The 32-row Form 144/Form 4 crosswalk remains descriptive only; execution intraday time is unknown and historical F80 membership is unverified. Form 144/A remains unbounded due to the historical prior-poll gap.
- Current main head is **63c4d9dc950863aa83b30c310e70b35d155fb007**. The latest append-only Form 144 capture commit **2a1b6a96dc3fd02471136538b7e55d1830a57d24** is included in the subsequent Control Center commit.
- The first 100 open PRs and first 200 branch entries were inspected (inventories are page-limited); the repository reports **4,480** Actions artifacts and the first 100 artifact entries were inspected. Relevant open drafts #349, #348, #342 and #339–#341 remain open/unmerged. No branch or PR was changed.

## Phase 787 — prospective outcome remains pending
- Re-read `analysis.json`, `observations.jsonl`, `signals.jsonl` and the preregistration. Latest Phase 787 run remains **50454912145**; both jobs passed, 17/17 offline tests passed, and artifact **17295954000** is unexpired (539,524 bytes; SHA-256 `871a59434100cc39d69406e79959454aebd4b9ce6cacd986acf71a2924651b3a`). The live-capture log was inspected.
- There is exactly one eligible signal: candidate SH versus momentum comparator SH; flow as-of 2026-12-16; momentum20 = −4.9547%; positive-flow breadth = 20.3686% across 1,031 valid Stocks ETFs; known at 2026-12-18 19:07:04Z; entry 2026-12-18 close and exit 2026-12-21 close.
- The 2026-12-19 capture retained the Dec. 16 flow snapshot (two completed XNYS sessions old) and TRI only through Dec. 17, so its proposed new observation was correctly rejected. Completed outcomes = **0**, independent observations = **0**, cost results empty. The Dec. 21 exit is still future at this audit; do not calculate/backdate a label or retrofit later public data into the frozen signal.

## Independent-alpha and source disposition
- Phase 499 remains the controlling MOM120 standalone rejection; only eight OOS rebalance dates, bootstrap intervals include zero, sign-test p = 0.214, and strict PIT failed. Phase 426 is not a fresh holdout.
- Phase 29 remains non-promotable: its recorded COST_BPS was not applied, and Yahoo/static universe data do not establish a survivorship-free strict-PIT panel. Phase 785 PR #348 remains a single-ticker feasibility pilot with no live market-data payload; Phase 786 PR #349 remains a CompanyFacts clock pilot with unresolved historical listing/security identity. Neither unlocks a valid independent-alpha price/universe test. PRs #339–#341 remain infrastructure gates, not economic results.
- No new Short Flow evidence was independently verified; no work was duplicated.

## Fresh public information (not injected into frozen experiment)
- ETFIQ's latest daily edition remains **2026-12-17**: +$44.1bn across 3,534 funds; IVV +$23.0bn and SPY −$5.9bn. Its weekly view reports +$83.6bn across 3,620 funds, including Stocks +$62.5bn (999), Bonds +$12.9bn (502), Commodities −$2.1bn (48). The 21-trading-day view is +$120.4bn across 3,357 funds. Different windows and coverage populations are not interchangeable. The clean daily total excludes 185 multi-session observations (+$7.8bn); six extreme fund-days remain held. ETFIQ states flows are computed from changes in shares outstanding and NAV, not beneficial-owner identity or returns.
- ICI's 2026-12-16 release estimates ETF net issuance of +$57.624bn for the week ended Dec. 9, including +$48.129bn equity ETF issuance; its combined long-term mutual-fund plus ETF series is −$11.15bn because mutual-fund outflows were larger. These are distinct estimates/series and are not substituted for ETFIQ.
- Reuters reported on 2026-12-18 that US equity fund outflows eased to $8.1bn in the week to Dec. 16, while technology funds attracted $8.39bn. This is a different fund-flow population/measurement from ETFIQ and is context only, not a Phase 787 observation or alpha evidence.

Sources:
- https://etfiq.com/flows/daily/2026-12-17/
- https://etfiq.com/flows/
- https://etfiq.com/methodology/flows
- https://www.ici.org/research/stats/combined_flows
- https://www.ici.org/research/stats/etf_flows
- https://www.reuters.com/business/finance/bargain-hunting-beaten-down-technology-funds-eases-us-equity-fund-outflows-week-2026-12-18/

## Decision
Global maturity remains **15.0%**. Source/operational readiness has not changed a scored evidence gate; statistical edge, net economic edge and independent chronological OOS remain unproven. No paid data, vendor contact, manual dispatch, strategy, exposure, production or capital change.

## Next gate
Wait for the 2026-12-21 Phase 787 exit session and first-seen TRI label availability for both entry and exit. Do not manually dispatch or retrofit the frozen observation. Continue corrected independent-alpha work only when a concrete, admissible PIT price/universe input is available.
