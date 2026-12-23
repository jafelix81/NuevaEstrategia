# Smart Money Research execution audit — 2026-12-23 00:38 UTC

## Canonical state and scope
Read the Control Center first and the 2026-12-01 cross-chat audit. Default branch `main` advanced during this run to `76d0c5e` via the scheduled Form 4 capture. Global maturity remains 15.0%; statistical edge, net economic edge and independent chronological OOS remain unpassed.

## Current GitHub Actions inventory
Fetched the repository-wide latest 30 workflow runs at 2026-12-23 00:38 UTC. All 30 returned runs were completed; no queued or in-progress run appears in this window. The newest runs:
- Form 4 [51209083355](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51209083355), created 00:31:52Z: offline-regression and live-capture both successful. Offline suite: 92/92 tests. The run appended commit `76d0c5e` to main. Artifact [17609809748](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51209083355/artifacts/17609809748), 9,286 bytes, SHA-256 `17a03fca5bec8777763da067f445520b17c82bd07a07891abd758197b1ce307a`.
- 13F [51203047282](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51203047282), created 23:57:53Z: offline-regression and live-capture both successful; 37/37 tests. Four feed-page observations and two new accession metadata observations; no filing XML or holdings downloaded; research-observation eligibility and signal eligibility both zero. The NT/A feed had no prior watermark (empty feed snapshot); keep continuity unproven and do not interpret it as a complete interval. Artifact [17608636357](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51203047282/artifacts/17608636357), 874 bytes, SHA-256 `158a1d1e2285c15562a9a7bcd5bb4de28aaa202d8cdcbceafe91481943a121ef`.
- Form 144 [51186813907](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51186813907) and coordinator [51173109299](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51173109299) remain the latest prior runs; Form 144 passed both jobs/125 tests and has zero public-availability-certified and signal-eligible accessions; coordinator dry-run dispatched nothing.
- Phase 787 [51002266728](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51002266728) was not rerun. Its frozen outcome/price-label and ETFIQ taxonomy limitations remain.

The latest 30-run window is not a full historical enumeration. Branch and PR listings were inspected (first 100 each). Main is at `76d0c5e`. PR #351, #349, #348, #342, #339–#341 and the older source/lineage drafts remain open/draft; #351 is stale because Phase 787 already runs on main. No PR or branch was changed. No workflow was dispatched. Short Flow was not downloaded or duplicated.

## Fresh public ETFIQ verification — 2026-12-23
Freshly searched ETFIQ pages still show flow data as-of 2026-12-18:
- Daily report: +$29.7bn on Dec 18 across 3,802 funds; the daily series lists +$44.1bn Dec 17, +$27.4bn Dec 16, +$9.3bn Dec 15 and -$1.6bn Dec 14.
- Aggregate page: one-week +$117.9bn across 4,018 funds; same 858-fund cohort +$92.1bn for Dec 14–18 versus a four-week average +$3.0bn.
- Crucially, the currently rendered category panel now says Stocks 1,219 of 1,990, not the previously recorded 1,320. The 1,320 figure was from a prior coverage-index vintage. The current public page therefore changes the apparent difference versus Phase 787's 986 direct-row-category admissions from 334 to 233, but it does not reconcile the exact same-vintage row universe, identity joins, exclusions or first-seen taxonomy. Preserve the prior value as a prior source vintage; do not overwrite historical observations, lower the 1,000 gate, or retroactively relabel Phase 787.
- ETFIQ methodology states daily flows derive from changes in shares outstanding times the prior NAV, with issuer-specific timing conventions; some estimates are one trading day behind and labelled estimated. Flow is fund demand, not investor identity or price performance. Do not treat current mutable pages as immutable historical PIT snapshots.

Sources checked:
- https://etfiq.com/flows/daily/
- https://etfiq.com/flows/
- https://etfiq.com/methodology/flows

## Scientific disposition and next work
The ETFIQ category-count change is a source-vintage/reconciliation warning, not an alpha finding. The next useful task is a same-vintage exact identity join among daily flow rows, category mapping and coverage index, recording first-received timestamps, null/held/excluded rows, duplicates and hashes. If the original first-seen mapping was not captured contemporaneously, it cannot be used to backfill prospective eligibility. Do not launch a Phase 787 rerun until this reconciliation is specified and does not alter the frozen sample.

SEC capture continues to improve append-only metadata and test coverage but does not yet certify public availability or admit signals. Form 4's 92 tests and 13F's 37 tests validate capture/ledger controls, not alpha. Keep the 13F NT/A watermark caveat explicit.

Phase 29 remains inadmissible until actual costs and strict PIT/survivorship defects are fixed. Phase 499 remains the controlling MOM120 standalone rejection; Phase 426 is not a fresh holdout. The corrected independent-alpha lab remains the priority once a lawful, effective-dated return panel is available; do not extend data engineering absent a concrete economic test.

Global maturity remains **15.0%**. No statistical edge, net economic edge, bootstrap/LOO result or independent OOS validation. No strategy, capital, exposure, production or paid-data changes.
