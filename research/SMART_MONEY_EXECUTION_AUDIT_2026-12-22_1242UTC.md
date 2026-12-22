# Smart Money Research execution audit — 2026-12-22 12:42 UTC

## Preflight and GitHub state
Read the canonical Control Center first, then the cross-chat audit. Default branch: `main`; latest HEAD before this audit: `27d4de6e1a4f911903e1e52974da00d463516251`. Inspected the latest 20 Actions runs (all completed; none queued/in progress), jobs, logs and artifacts for the latest SEC Form 4 and 13F runs, open PRs and branch inventory. Repository has 9,637 total Actions runs. No workflow was dispatched manually and Short Flow was not run or duplicated.

## Latest SEC runs
- **13F run 51053196009** on main: offline-regression and live-capture succeeded. Artifact 17545110858, 855 bytes, SHA-256 `2e3ed39590ccd8931abc45b76813a964a0325ad89ad877e1e3015e25d1020d3f`. Live log confirms four page observations, zero new accession observations, zero research-eligible and zero signal-eligible. 13F-HR, HR/A and NT prior watermarks found; NT/A prior watermark not found. All four feed snapshots report complete. Preserve this one continuity caveat; no holdings/XML downloaded and no new economic evidence.
- **Form 4 run 51048604708** on main: offline and live jobs succeeded; 92/92 tests passed. Artifact 17542542500, 9,056 bytes; artifact ZIP SHA-256 `a4b91326be24617a96044b385bf74a912eee37636e2d82bc6cb106401bdaf737`. All Form 4/Form 4-A watermark and continuity gates passed. This is capture/lineage evidence only, not signal eligibility or alpha.
- Other recent runs in the inspected window include Form 144 51023887394, coordinator 51004638806, and Phase 787 51002266728; all completed successfully. No overlapping active run was found.

## Phase 787 exact current repository state
The ledger contains four observations. The latest is flow as-of 2026-12-18, received 2026-12-22 07:40:12Z. It has 986 valid stock ETFs, positive-flow breadth 19.979716%, 59.2% daily-assets coverage and fails the frozen 1,000-ETF minimum. It is not signal-eligible. SPY and SH TRI HTTP snapshots were received on Dec 22, but their actual last data date is Dec 18; the file names and receipt timestamps do not mean a Dec 21 TRI exists. `tri_points.jsonl` still contains only Dec 18 SPY/SH values. The earlier eligible signal chose SH, as did the 20-session momentum comparator. `analysis.json` reports zero completed outcomes, zero independent observations and no cost results. Do not substitute retrospective prices or count the SH-vs-SH signal as incremental selection alpha.

## PR/branch state
PR #351 remains open and draft. Its body says no scheduled Phase 787 run exists, contradicted by successful scheduled run 51002266728 on main. It is not needed to activate the workflow; do not merge stale/divergent branch content. The branch inventory is large and paginated; no broad cleanup or force-update was attempted.

## Fresh public-source check
- ETFIQ daily report remains through Dec 18: +$23.0bn across 2,893 funds. The aggregate page reports +$111.5bn weekly across 4,019 funds and +$86.6bn in a fixed 859-fund cohort. It notes late issuer revisions: aggregate weekly headline was revised to $111.5bn while the published weekly edition remains $107.6bn. This is a concrete warning that the live page is mutable and not an immutable historical PIT archive. [Daily](https://etfiq.com/flows/daily/) · [Aggregate](https://etfiq.com/flows/).
- SEC 13F datasets currently list July 2013–November 2026, including the Sep–Nov 2026 ZIP. [SEC dataset](https://www.sec.gov/data-research/sec-markets-data/form-13f-data-sets).
- Cboe lists Short Interest dated Dec 21, 2026. Listing check only; no file downloaded and no Short Flow work duplicated. [Cboe](https://www.cboe.com/markets/us/equities/market-statistics/short-interest).

## Decision
Global maturity remains **15.0%**. Infrastructure capture continues, but no candidate has demonstrated incremental statistical edge, net economics after costs/risk, or independent chronological OOS. No strategy, capital, exposure, production or paid-data changes.
