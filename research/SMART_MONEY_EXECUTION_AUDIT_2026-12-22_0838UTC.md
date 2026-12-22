# Smart Money Research — execution audit
Date: 2026-12-22 08:38 UTC

## Phase 787 — scheduled capture verified

Run [51002266728](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51002266728) completed successfully on `main` (schedule event), 07:39:03–07:40:20 UTC. Both jobs passed:
- `offline-regression`: success; pinned XNYS calendar installed and Phase 787 regression suite completed.
- `live-capture`: success; source capture, sanitized evidence upload, and append-only commit completed.

Artifact: [17522348218](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51002266728/artifacts/17522348218), 712,747 bytes, SHA-256 `400624da345064757ad2d3cac7dd15eeab0e272fe13dda7e576e9d3ab0a82d55`, expires 2027-03-22.

The live capture appended one new observation with flow/index as-of 2026-12-18:
- Stocks rows seen: 1,044; valid: 986; positive: 197; breadth: 19.9797%.
- Coverage index: 1,348 daily Stocks funds; 59.2% daily asset coverage.
- The frozen minimum is 1,000 valid Stocks ETF rows. The observation is therefore **ineligible** (`INSUFFICIENT_DAILY_STOCK_ETF_COVERAGE`); no signal was emitted.
- Source receipt: 2026-12-22 07:40:13.289666 UTC. Last completed XNYS session at capture: 2026-12-21.
- Flow and coverage snapshots retain SHA-256 identities in the append-only ledger.

The prior 2026-12-16 flow observation remains the only eligible signal. Candidate and momentum comparator both selected SH; entry 2026-12-18, exit 2026-12-21. The ledger currently contains first-seen TRI points for 2026-12-18 only (SPY 3035.324; SH 9.405265), received 2026-12-22 07:40:12–13 UTC. **No first-seen 2026-12-21 exit TRI is recorded yet**, so the paired outcome remains incomplete. No return, excess return, or cost result is calculated.

Current Phase 787 analysis remains `INSUFFICIENT_INDEPENDENT_OBSERVATIONS`, with zero completed independent outcomes. No thresholds, costs, cohort rules, or promotion criteria were changed.

## Workflow / PR reconciliation

The workflow file is present on `main` and the scheduled run above proves the default-branch workflow is operating. The prior claim that PR #351 must be merged to activate Phase 787 is incorrect.

PR [#351](https://github.com/jafelix81/NuevaEstrategia/pull/351) remains draft/open, with no submitted reviews or inline review comments. It is non-mergeable (`dirty`); its branch is 18 commits ahead and 120 behind the current comparison base. Do not merge this divergent branch merely to activate a workflow already running on `main`. No PR mutation was made.

The 30-minute coordinator run [51004638806](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51004638806) also completed successfully; its single job only inspected active work and dispatched nothing. The latest 40-run inventory showed no active or queued run at inspection.

## Public-source refresh (2026-12-22)

- ETFIQ Daily still identifies 2026-12-18 as its latest daily report: +$23.0bn across 2,893 funds. The daily report and coverage-index populations differ; do not substitute aggregate weekly values into the Phase 787 daily feature. [Daily report](https://etfiq.com/flows/daily/).
- ETFIQ's weekly page reports +$111.5bn for the week to Dec 18 across 4,019 funds, while its same-fixed-cohort series reports +$86.6bn across 859 funds. These are distinct cohorts/definitions, not interchangeable totals. [Weekly report](https://etfiq.com/flows/).
- ETFIQ methodology states daily flows are generally derived from changes in shares outstanding and prior-day NAV, with some separately labelled estimates; it is not an identified beneficial-owner or institutional-flow measure. [Methodology](https://etfiq.com/methodology/flows).
- SEC Form 13F public data sets currently cover July 2013–November 2026. [SEC data sets](https://www.sec.gov/data-research/sec-markets-data/form-13f-data-sets).
- Cboe lists consolidated Short Interest files through 2026-12-21. This is a publication check only; no Short Flow data were downloaded or duplicated. [Cboe reports](https://www.cboe.com/markets/us/equities/market-statistics/short-interest/).

## Disposition

- Keep Phase 787 running on its existing schedule; do not manually duplicate the capture.
- Await first-seen TRI for the 2026-12-21 exit before computing the existing signal outcome.
- Retain the new 2026-12-18 flow observation as an ineligible coverage observation; do not lower the 1,000-row threshold.
- Do not change the global maturity score: 15.0% remains the evidence-based Control Center estimate. Statistical alpha, net economic edge, and independent chronological OOS remain unproven.
- No Short Flow result was independently verified for master-state integration in this run.
- No capital, exposure, strategy, F80, or production change; no paid data purchased.
