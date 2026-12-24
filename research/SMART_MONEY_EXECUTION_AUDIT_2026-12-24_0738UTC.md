# Smart Money Research execution audit — 2026-12-24 07:38 UTC

## Material update: Phase 787 schedule is now running on main

The prior 06:38 UTC control-center note that no Phase 787 run had appeared is superseded. Repository-wide Actions API returned latest run **51536804026**, workflow run #11, event `schedule`, branch `main`, created 2026-12-24 07:32:33 UTC and completed successfully at 07:33:26 UTC. This directly resolves the earlier repeated-missed-schedule observation for this run; no manual dispatch was used.

- Jobs: `offline-regression` and `live-capture`, both completed/success.
- Offline regression: 17/17 tests passed.
- Live capture: successful; sanitized artifact [17747233347](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51536804026/artifacts/17747233347), 1,104,381 bytes, SHA-256 `c10383a3a604b2d1627402248a0bca1d1271e1bcfcb2f8f3eda918067e3cae57`.
- Append-only evidence committed directly to main as [3a6c3d3](https://github.com/jafelix81/NuevaEstrategia/commit/3a6c3d3b6ad603f1d2162f1d42027e5238f0479b).

## Phase 787 observation and disposition

The main-branch ledger now contains five capture records, but still only **one eligible independent signal and one completed paired outcome**. The new Dec 23 flow vintage (first receipt 2026-12-24 07:33:20–21 UTC) is dated 2026-12-21 while the last completed XNYS session was Dec 23: age two sessions, so it is correctly rejected by the frozen one-session freshness rule. It has 1,241 eligible stock ETF rows, breadth 13.5375%, and 64.2% ETF asset coverage overall / 60.5% for Stocks; coverage is sufficient, freshness is not. No second signal or outcome was manufactured.

The sole completed trade is the Dec 18 close to Dec 21 close. Candidate and 20-session momentum both selected SH. Gross return is -55.866 bps. At 5/10/20 bps per side, net return is -65.866/-75.866/-95.866 bps respectively; paired net excess is exactly 0.00 bps in all cases. With n=1, inference fields remain null and status remains `INSUFFICIENT_INDEPENDENT_OBSERVATIONS`. No tuning, promotion, F80 or production change.

## PR and branch reconciliation

PR [#351](https://github.com/jafelix81/NuevaEstrategia/pull/351) remains open/draft, with no submitted reviews or inline review threads. Compare against current main: 18 commits ahead / 225 behind (diverged). Its PR description's claim that there are no scheduled Phase 787 runs on main is now stale: a scheduled main run is directly verified above. Do not merge the divergent branch merely to activate scheduling; main is already executing the workflow and append-only ledger. The branch's older evidence ledger is not authoritative over main.

The latest 100-branch page is only a partial inventory; do not claim a complete branch census. Current main head after the scheduled append-only commit is `3a6c3d3b6ad603f1d2162f1d42027e5238f0479b`.

## Current public ETFIQ context

ETFIQ's public daily page is as of Dec 21, 2026: +$15.4bn across 3,768 funds. Its methodology says flows are derived from changes in shares outstanding valued at prior NAV, and do not identify who bought or sold. This public summary is context only; it is not a Phase 787 first-receipt observation or evidence of informed institutional activity. [Daily report](https://etfiq.com/flows/daily/) · [Methodology](https://etfiq.com/methodology/flows).

## Independent-alpha/PIT disposition

The latest main-branch market-history source audits (Dec 16) still classify the source as conditional for price outcomes, not a complete PIT/survivorship-free universe. Corrections have publication timestamps, but per-bar historical first-publication vintages and complete delisted coverage are not proven. No broad stock alpha backtest is admissible yet. Phase 775–777 remains an offline harness, not economic evidence. Phase 499 remains the controlling MOM120 rejection; Phase 426 is not a fresh holdout; Phase 29 remains inadmissible until costs are actually applied and PIT/survivorship defects are corrected.

## Global maturity

**15.0%, unchanged.** Infrastructure/scheduling reliability improved for Phase 787, but the evidence rubric's statistical edge, net economic edge and independent chronological OOS gates remain at zero. One signal/outcome with zero paired excess does not justify a score change.

No Short Flow task was duplicated or integrated; no paid data/vendor contact, manual workflow dispatch, PR merge, strategy/capital/exposure/F80/production change.
