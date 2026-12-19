# Smart Money Research execution audit — 2026-12-19 02:38 UTC

## Scope and sequence
Read `research/SMART_MONEY_RESEARCH_CONTROL_CENTER.md` first, then `research/SMART_MONEY_RESEARCH_CROSS_CHAT_AUDIT_2026-12-01.md` and the prior execution audit dated 2026-12-19 00:38 UTC. Reviewed the latest 30 repository Actions runs, repository-wide in-progress and queued queries, run jobs/steps/logs/artifacts for the latest CFTC capture, latest Form 4 capture and Phase 787 baseline run, open PRs (first page, 100), branches (first page, 100), and the Phase 787 workflow definition. PR/branch inventories are not claimed exhaustive because the returned page was capped at 100.

## Latest Actions state
- Latest 30-run listing is headed by Phase 384 run **50425035326** (scheduled, completed/success; 2026-12-19 01:24:50–01:25:29 UTC), followed by Form 4 run 50419382372 and the previous coordinator/SEC runs.
- Repository-wide `status=in_progress` and `status=queued` queries each returned **0**.
- Phase 384 run 50425035326: job 155584389891 completed successfully. Its log confirms **17/17 tests passed**, scheduled capture mode, append-only commit **b2a899b**, and artifact **17283801242** uploaded successfully (1,148 bytes; SHA-256 `76dd9d71d045d546ce9c9963a6fe6f81a079f985b23815c0c1fe8d39373b134f`; unexpired through 2027-03-19).
- The committed CFTC event is `research/data/cftc_tff_prospective/events/20261219T012525Z_run50425035326.json`. It records report date **2026-12-16**, first seen **2026-12-19 01:25:25 UTC**, and new reports for ES (13874A), Nasdaq Mini (209742), DJIA x $5 (124603), and Russell E-mini (239742). All four are research-observation eligible, but **all four are signal-ineligible** and no trade signal was generated. The capture ledger totals 3,063 rows; no historical rows are signal-eligible. This is prospective source evidence, not a predictive or economic result.
- Form 4 run **50419382372**: offline-regression and live-capture jobs both succeeded; artifact **17280757220** is unexpired. No Form 4 signal eligibility is inferred from the successful capture.
- Phase 787 baseline run **50368086836**: offline regression and live capture both succeeded; 17/17 tests and capture/append steps passed; artifact **17257852946** remains unexpired.
- Open PR first page shows #349, #348, #342, #341, #340, #339 and the older source stack; #350 is already merged. No PR was changed. The 100-item branch/PR page caps prevent an exhaustive inventory claim.

## Phase 787 schedule and outcome status
The main-branch workflow `.github/workflows/phase787_etfiq_flow_breadth.yml` is active and schedules `30 1 * * 2-6` UTC, with concurrency group `phase787-etfiq-flow-breadth` and `cancel-in-progress: false`. At this audit cutoff, the Dec. 19 01:30 UTC scheduled slot had passed, but no Phase 787 run appeared in the latest 30 runs or in the schedule-triggered runs associated with the current main commit. This may be scheduler delay/omission; it is not treated as a failed capture. **No manual dispatch was made**, avoiding a duplicate or altered observation. The existing Dec. 18 signal remains one signal, zero completed outcomes; its exit is still scheduled for the Dec. 21 close. No label is available yet and no return inference is made.

## Public ETFIQ cross-check
Fresh public lookup confirms the latest displayed daily edition is **Dec. 16, 2026**. Its dated report lists **3,173 funds with daily data** and the Stocks category at **1,044 of 1,984 funds**, with **+$23.0bn** net category flow. The overall ETF total is +$27.4bn. The report says daily totals exclude 16 funds whose share-count interval spans more than one session and 87 with flow at least 90% of net assets; flow is computed from issuer daily share counts times prior-day NAV. This supports the previously reported public count of 1,044 and leaves the Phase 787 discrepancy unresolved: 1,063 raw Stocks-category rows / 1,031 locally valid versus 1,044 public category funds. Definitions or capture universes may differ; no forced reconciliation, imputation, or strategy change is justified.

## Disposition
- Keep Phase 787 frozen. Await its scheduled collection and the Dec. 21 exit label; do not tune or dispatch manually.
- Keep the four CFTC observations as prospective first-seen source records only. Do not derive historical features from backfilled rows or promote a signal; the existing semiweekly cadence suppression and 52-observation warm-up constraints remain.
- No verified Short Flow finding was integrated; that stream was not duplicated.
- Global maturity remains **15.0%**. Infrastructure/source capture improved, but no candidate has demonstrated incremental statistical edge, net economic edge, or independent chronological OOS validation. Phase 499 remains the controlling MOM120 rejection; Phase 426 is not a fresh holdout; F80 remains optional.
- No paid data, vendor contact, production/strategy/capital change, or workflow dispatch.

## Sources
- ETFIQ dated report: https://etfiq.com/flows/daily/2026-12-16/
- ETFIQ methodology: https://etfiq.com/methodology/flows
- Phase 384 run: https://github.com/jafelix81/NuevaEstrategia/actions/runs/50425035326
- Form 4 run: https://github.com/jafelix81/NuevaEstrategia/actions/runs/50419382372
- Phase 787 baseline run: https://github.com/jafelix81/NuevaEstrategia/actions/runs/50368086836
