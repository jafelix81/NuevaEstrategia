# Smart Money Research execution audit — 2026-12-22 05:38 UTC

## Canonical state and repository check

Read `research/SMART_MONEY_RESEARCH_CONTROL_CENTER.md` first and reviewed `research/SMART_MONEY_RESEARCH_CROSS_CHAT_AUDIT_2026-12-01.md`. Main HEAD advanced during the audited source workflows to `74a8b3dad14150185100b2b7fc68c650a39dc96f`.

Repository Actions API: 9,632 total runs; latest 30 all completed; separate in-progress and queued queries both returned zero. Branch and open-PR inventories were queried (first 100/page; do not treat as exhaustive). No workflow was dispatched and no active run was duplicated.

## New scheduled source captures

- **Form 4, run [50967608837](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50967608837):** both jobs succeeded. Offline regression passed (92/92). Live capture completed four pages with the prior watermark found; 185 new bounded Form 4 accessions and 412 entity-observation rows, zero duplicate entity-key groups, zero CIK/path mismatches, zero quarantined entity accessions and zero incomplete-poll candidates suppressed. Form 4/A had zero new accessions. Artifact [17507989707](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50967608837/artifacts/17507989707), SHA-256 `58b9242d02fc6a12cf6f978b67a89bb806bbd1cde0972303f9aab878356df628`, expires 2027-03-22. Phase 510 processed 10 accessions, appended 28 transaction-detail rows and 59 footnote-reference rows; no signal eligibility. Phase 525 produced 10 filing-level single-owner identities, but transaction-line attribution remains unverified. Public availability certified = 0; signal-eligible = 0.
- **13F, run [50970217280](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50970217280):** both jobs succeeded; offline regression passed 37/37. Four live feeds completed with continuity/watermark gates passing. Zero new accessions, 19 existing accession observations and four page observations; zero public-availability-certified, research-observation-eligible or signal-eligible records. No XML, holdings or transaction rows were downloaded. Artifact [17510682020](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50970217280/artifacts/17510682020), SHA-256 `b8f9a208f1e5eff70e59334c4388f8e9b7e9e3198e1f40f2477b1ee19494d84d`, expires 2027-03-22.
- **CFTC TFF, run [50962547243](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50962547243):** successful scheduled capture, 17/17 tests, 3,063 archive rows; no new reports or revisions, and zero historically signal-eligible rows. Artifact [17505924528](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50962547243/artifacts/17505924528), SHA-256 `5d04e13e27d3588df7336b23110e39bd529aa60ae8fdb62477fd28020a626a7d`.

## Phase 787 and PR #351 — corrected finding

Main still has three observations: one eligible signal (ETFIQ flow as-of 2026-12-16; breadth 20.368574%, 210/1,031; SPY momentum20 −4.954686%; candidate and comparator both SH; entry Dec 18 close, exit Dec 21 close), one duplicate-date exclusion, and one stale-flow exclusion. `analysis.json` remains at zero completed independent outcomes and empty cost results. No verified exit TRI label is committed; no prices were substituted.

The last scheduled Phase 787 run remains [50454912145](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50454912145), created 2026-12-19 06:32:54 UTC. Both jobs succeeded; offline tests passed 17/17. Its live capture rejected the stale Dec 16 flow (two completed sessions old at receipt), leaving the existing signal as the only eligible signal. The workflow is present and **active on main**. Its workflow blob SHA is identical on main and PR #351 head (`5d0417d09ed0749d92f3d1d6fbe2c3868340866d`); the Phase 787 Python module, tests and signal ledger also have identical blob SHAs on both refs.

This supersedes the earlier claim that PR #351 must be merged to put the workflow on main. PR #351 remains draft/open, has no reviews, reports mergeable=false/dirty, and its branch is 18 commits ahead / 117 behind main. I left it unmerged and posted a factual clarification comment [7938657731](https://github.com/jafelix81/NuevaEstrategia/pull/351#issuecomment-7938657731).

No Dec 22 scheduled Phase 787 run appeared in the Actions inventory by 05:38 UTC. The previous scheduled run was delayed by about five hours relative to its 01:30 UTC cron, so the current absence is not yet proof of a missed trigger. Do not manually dispatch; recheck after the prior observed delay window. The workflow's active state and main-branch presence are verified.

## Fresh public-source check

- ETFIQ Daily currently reports data as of **Dec 18, 2026**: +$23.0bn across 2,893 funds. Its aggregate page reports +$111.5bn for a one-week window across 4,019 funds; these populations/windows differ and are not injected into the frozen Phase 787 sample. [Daily](https://etfiq.com/flows/daily/) · [Aggregate](https://etfiq.com/flows/) · [methodology](https://etfiq.com/methodology/flows).
- SEC Form 13F datasets currently extend through **November 2026**. [SEC](https://www.sec.gov/data-research/sec-markets-data/form-13f-data-sets).
- Cboe's public Short Interest page now lists a file dated **Dec 21, 2026**. This is a publication-listing observation only; no Short Flow file was downloaded or duplicated, and no Short Flow finding was integrated. [Cboe](https://www.cboe.com/markets/us/equities/market-statistics/short-interest).

## Disposition

Global maturity remains **15.0%**. Infrastructure capture improved, but no statistical alpha, net economic edge or independent chronological OOS gate passed. Phase 499 remains the controlling MOM120 rejection; Phase 426 is not a fresh holdout; Phase 29 remains inadmissible until costs and strict PIT/universe defects are fixed; F80 remains optional.

No paid data, vendor contact, manual dispatch, production, capital, exposure or strategy change.
