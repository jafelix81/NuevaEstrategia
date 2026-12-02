# Smart Money Research — live artifact reconciliation and ETFIQ freshness check

**Verified:** 2026-12-02 15:54 UTC  
**Default branch:** main  
**Disposition:** correction recorded; no new alpha evidence or promotion.

## 1. Actions, jobs, logs and artifacts

The repository reports **9,423 historical workflow runs**. The latest 100 contain **0 queued / 0 in-progress** runs. The latest completed runs are:

| Run | Work | Jobs / result |
|---|---|---|
| [46891939014](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46891939014) | Phase 777 independent-alpha PIT membership correction | 1 job, 38/38 deterministic tests passed; no artifact |
| [46870102791](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46870102791) | SEC 13F first-seen capture | Live + offline jobs passed; 37/37 tests |
| [46866383380](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46866383380) | SEC Form 4 first-seen capture | Live + offline jobs passed; 92/92 tests |
| [46778950488](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46778950488) attempt 2 | SEC Form 144 retry | Live + offline jobs passed; persistence succeeded |
| [46778743510](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46778743510) | ETFIQ Phase 779/780 regression | 16/16 offline tests; live job skipped |

Downloaded and inspected artifacts:
- Form 144 capture [15559720939](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46778950488/artifacts/15559720939) and acceptance reconciliation [15560070542](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46778950488/artifacts/15560070542).
- Form 4 [15596176005](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46866383380/artifacts/15596176005).
- 13F [15597128589](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46870102791/artifacts/15597128589).

Job logs confirm successful persistence and test execution. Phase 777 remains implementation-only: no market data or performance test.

## 2. Form 144 reconciliation-count correction

The Form 144 capture artifact `15559720939/summary.json` records:
- 316 new accessions, all XML-resolved and parsed;
- 351 feed-observation rows appended;
- 2,026 new structured detail rows;
- **316 acceptance-reconciliation rows added by this run**;
- zero parse errors, source-hash mismatches or unresolved new reconciliations.

The separate post-capture Phase 727 artifact `15560070542/phase727_post_capture_summary.json` reports **350 total event acceptance clocks recovered from reconciliation across the full 1,581-accession ledger**, not 350 newly added by this run. The full join has zero unresolved events, duplicate accessions, conflicts or timestamp mismatches.

The earlier Form 144 retry addendum and Control Center wording have been corrected to distinguish the 316 new rows from the 350 cumulative recoveries. This is a record correction only; it does not change research or signal eligibility.

## 3. Form 4 and 13F source status

**Form 4 — run 46866383380**
- 477 new bounded accessions.
- 1,017 accession/entity observations; four legitimate multi-entity accessions were split across pages.
- Exact duplicate entity-key groups = 0; exact duplicate entity-observation rows = 0; path/CIK mismatches = 0.
- The descriptive Form 144/Form 4 crosswalk has 20 proposed-sale matches across 18 Form 4 accessions; nine multi-owner accessions and 13 accessions without a single-owner identity remain excluded from signal use.
- Public availability certified = 0; research-observation eligible = 0; signal eligible = 0.

The artifact's 529 repeated reporting-entity occurrences are entity-grain occurrences across multi-entity filings, not 529 duplicate accessions; the exact duplicate audits are zero.

**13F — run 46870102791**
- 15 new bounded metadata accessions: nine 13F-HR and six 13F-HR/A.
- All four feeds completed; zero cross-feed or same-feed duplicate occurrences.
- Metadata-observation eligible = 15; filing XML/holdings rows downloaded = false.
- Research-observation eligible = 0; public availability certified = false; signal eligible = 0.

Neither capture provides return evidence or a signal.

## 4. Fresh public ETFIQ check

The current public endpoints now show `asOf=2026-11-30`, improved from the prior 2026-11-27 snapshot:
- Daily-flow aggregate: `total.funds=2,655`, net flow approximately USD 5.81bn, 274 funds in and 245 out, one held out.
- The flow index reports 2,951 daily funds and 57.9% asset coverage across a 5,160-fund universe. The index count exceeds the daily aggregate count by 296.
- The daily file reports `fundsPublished=4,829` and `fundsNotRead=2,166`; their difference is 2,663, eight above `total.funds`. The count definitions and residuals remain unreconciled.
- VOO and VNQ remain absent from the frozen 24-ETF pilot basket.
- At this audit, the last completed XNYS session is 2026-12-01, so the 2026-11-30 flow file is one completed session stale. The provider as-of date is not an exact first-public timestamp.

Sources: [ETFIQ daily flows](https://etfiq.com/data/flows/daily/latest.json), [coverage index](https://etfiq.com/data/flows/index.json), [methodology](https://etfiq.com/methodology/flows), [licence](https://etfiq.com/license/).

Disposition remains **conditional prospective ETF-only candidate, not signal-admitted**. The 24-ETF TRI snapshot remains warm-up only, not a historical PIT backtest. No new collector run, signal, backtest or purchase was initiated.

## 5. Repository, PR and Short Flow audit

- Open PRs: **106**; branches: **508**; workflow files: **149**.
- Sampled priority PR reviews: no submitted reviews on #339–#341, #335, #338 or #343.
- Current comparisons against main:
  - Independent-alpha #339/#340/#341: 11/16/22 commits ahead; each 63 behind.
  - ETFIQ #342: 17 ahead / 41 behind.
  - Observational coordinator #343: 2 ahead / 26 behind.
  - 13F #332/#333/#334/#335/#338: 12/27/49/84/20 ahead; each 104 behind.
  - Legacy Phase 29 PR #1: 5 ahead / 1,206 behind.
- All remain divergent; no merge, rebase, branch deletion or workflow dispatch was attempted.
- Short Flow was not duplicated. Its last verified report remains 2026-12-01, trade date 2026-11-27, 327/335 symbols, 28 duplicate row occurrences quarantined and zero signal-eligible observations. FINRA collection remains on rights hold.

The three owner-review artifacts remain unexpired:
- FINRA [12562171831](https://github.com/jafelix81/NuevaEstrategia/actions/runs/40098425254/artifacts/12562171831), 145,921,861 bytes, expires 2027-01-22.
- ETFIQ [15546194075](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46762170229/artifacts/15546194075), 1,127,478 bytes, and [15548033662](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46762297832/artifacts/15548033662), 1,127,486 bytes; both expire 2027-03-01. Their licence-boundary issue is documented in Phase 780. The available GitHub integration has no artifact-delete operation; owner removal/retention decision remains required.

## 6. Research disposition

- Global maturity remains **15.0%**; no evidence gate changed.
- Statistical edge, net economic edge, bootstrap/LOO promotion and independent chronological OOS remain unproven.
- Phase 499 remains the controlling MOM120 rejection; Phase 426 is not a fresh holdout.
- Phase 29 still records COST_BPS without applying it and uses a non-PIT static/Yahoo universe; do not rerun or promote it.
- F80 remains optional; production unchanged; paid-data spend USD 0.

No further data-engineering phase is justified until the ETFIQ flow feed is current and count-stable for a defined prospective ETF experiment, or a lawful PIT/delisted stock-price panel becomes available.
