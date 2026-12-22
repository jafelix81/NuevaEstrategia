# Smart Money Research execution audit — 2026-12-22 19:45 UTC

## Preflight
Read `research/SMART_MONEY_RESEARCH_CONTROL_CENTER.md` first and then `research/SMART_MONEY_RESEARCH_CROSS_CHAT_AUDIT_2026-12-01.md`. Default branch is `main`. Repository-wide latest-30 Actions enumeration is not exposed by the connected GitHub action set in this run; inspected the latest new scheduled SEC runs surfaced by main's newest commits and their jobs, step summaries, logs and artifacts. Both completed. No manual dispatch. The most recent prior control-center audit reports no active/queued runs in its inspected window; this run does not extend that global claim.

## New SEC captures
- **Form 4 / Phase 476 run [51148382993](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51148382993):** both jobs successful; 92/92 offline tests. Scheduled capture 19:24:55–19:25:38 UTC. 81 new accession events, 83 multi-entity accessions, 85 repeated/same-feed occurrences; zero CIK/path mismatches and zero quarantined entity accessions. Phase 510/525 backfills ran; 550 structured accessions seen, 9 single-owner filing-level identities; transaction-line attribution remains unverified. Acceptance reconciliation covers 14,123/14,123 sale events, zero unresolved clocks, but public-availability-certified sale events and signal-eligible rows remain zero. Artifact [17585821297](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51148382993/artifacts/17585821297), 9,231 bytes, SHA-256 `ed7f3351a24f0a429408b38124057eb0d0b0b5ab831fbbf7f66514f8a85c86e3`.
- **13F / Phase 614 run [51151367913](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51151367913):** both jobs successful; 37/37 offline tests. Scheduled capture 19:38:53–19:38:57 UTC. Four feed-page observations, 24 new accession metadata observations, all four feeds reported successful/full snapshots; no XML/text or holdings rows downloaded, public availability certification false, research-eligible 0, signal-eligible 0. This is first-seen metadata only, not a holdings signal. Artifact [17587370215](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51151367913/artifacts/17587370215), 882 bytes, SHA-256 `1b1608e24f47fd0747ff233f0fe0c46993580c3912138f6f2f5d2abbd829b1d4`.
- Bot commits: Form 4 `a426476d563e15e1445420548e28f7c0a057e2c8`; 13F `13e02144bbda81971654b351d46714a142df7fc0`. Both append-only data updates on `main`.

## Material ETFIQ source-feasibility finding
Fresh public inspection found ETFIQ's open-data manifest says current files are as of **2026-12-21**, but its daily-flow endpoint and coverage index remain as of **2026-12-18**. The daily flow JSON reports 3,802 funds, +$29.718bn, with 16 held out; the separate coverage index reports 1,320 daily Stocks-category funds (1,990 Stocks funds total; 58.6% daily asset coverage). Phase 787's frozen parser selects only rows whose flow-row `category == "Stocks"`; direct inspection shows major equity ETFs including SPY, QQQ and COWZ can have `category: null` in the flow rows. This creates a material taxonomy/coverage reconciliation: the previous 986 "valid stock ETFs" is the count admitted by the explicit row-category filter, not yet proven to be the full 1,320-fund Stocks daily universe in the coverage index. Therefore the 986-vs-1,000 gate failure must not be interpreted as definitive ETFIQ stock-universe insufficiency until row-level taxonomy is reconciled.

Evidence:
- [ETFIQ open-data manifest](https://etfiq.com/data/) says files current as of Dec. 21 and lists stable JSON, including categories, screener, flow index and daily flow latest.
- [Daily flow JSON](https://etfiq.com/data/flows/daily/latest.json) explicitly says asOf 2026-12-18, total funds 3,802, flow +$29.718bn, and identifies the row-level fields.
- [Flow coverage index](https://etfiq.com/data/flows/index.json) as of Dec. 18 reports 1,320 daily Stocks funds.
- [ETFIQ methodology](https://etfiq.com/methodology/flows) explains issuer-specific count timing, estimated one-session lag, and held-out anomalous flows.

**Disposition:** do not change the frozen 1,000 threshold, signal, or historical sample. Do not retroactively relabel rows. Before the next Phase 787 admission decision, test whether ETFIQ's contemporaneous `categories.json` (same as-of vintage and first-receipt clock) provides a lawful, reproducible row-level category join for flow rows with null category. If so, create a separately preregistered revision/new sample; otherwise retain explicit-category-only eligibility and record the coverage-index mismatch. No alpha conclusion, no outcome completion and no strategy promotion.

## Phase 787 / independent alpha
Main contains `.github/workflows/phase787_etfiq_flow_breadth.yml` and `research/phase787_etfiq_flow_breadth.py`; workflow SHA is `5d0417d09ed0749d92f3d1d6fbe2c3868340866d`. PR #351 remains open/draft/non-mergeable; its body is stale and its diff reflects the older base. Do not merge it merely to activate a workflow already present on main. The latest Phase 787 result remains run 51002266728: no Dec. 21 exit TRI in the response payload, zero completed outcomes/cost results, and prior candidate/comparator both selected SH. No new Phase 787 run was surfaced in the newest commit-scoped run checks.
Phase 775–777 remain PIT/cost harness work without an admitted independent economic panel. Phase 29 remains inadmissible until costs and PIT/survivorship are corrected; Phase 499 remains the controlling MOM120 rejection; Phase 426 is not a fresh holdout.

## Public-source refresh
- ETFIQ daily flow data as-of Dec. 18, not Dec. 21, despite the broader open-data files manifest being Dec. 21.
- SEC 13F public data sets extend through November 2026. [SEC data sets](https://www.sec.gov/data-research/sec-markets-data/form-13f-data-sets).
- Cboe lists Short Interest through Dec. 21, 2026. Listing check only; no file downloaded and no Short Flow duplication. [Cboe](https://www.cboe.com/markets/us/equities/market-statistics/short-interest/).

## Decision
Global maturity remains **15.0%**: no statistical edge, net economic edge, or independent OOS gate changed. The ETFIQ taxonomy reconciliation is a concrete Phase 787 admission blocker, not evidence of alpha. No strategy, capital, exposure, production, branch or PR changes; no paid data or vendor contact.
