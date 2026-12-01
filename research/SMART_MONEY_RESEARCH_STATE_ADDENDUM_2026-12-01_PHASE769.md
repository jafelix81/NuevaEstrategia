# Smart Money Research state addendum — Phase 769

**Date:** 2026-12-01  
**Disposition:** prospective CFTC feature observation reproduced; no signal or outcome test  
**Capture:** [Phase 384 run 46632006978](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46632006978)  
**Feature regression:** [Phase 648 workflow run 46639212514](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46639212514), 11/11 tests passed; artifact [15484595199](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46639212514/artifacts/15484595199).  
**Review:** [Draft PR #336](https://github.com/jafelix81/NuevaEstrategia/pull/336).

## Verified observation

The CFTC TFF Futures-Only capture recorded the report dated 2026-11-24 for four contracts in one correlated batch: E-mini S&P 500 (13874A), Nasdaq Mini (209742), DJIA x $5 (124603), and Russell E-mini (239742). Each is a raw append-only `new_report` event with research-observation eligibility true and signal eligibility/trade-signal generation false.

The CFTC 2026 release schedule marks 2026-11-30 as a delayed release date at 15:30 ET. The current CFTC report page lists TFF reports dated November 24. The TFF Futures-Only DataHub dataset-level `rowsUpdatedAt` value is 2026-11-30 20:30:30 UTC. The collector's first receipt is 2026-12-01 10:59:29 UTC (05:59:29 ET), 14h29m29s after the scheduled release and 14h28m59s after the dataset-level update marker. Exact row-level public availability remains uncertified; first-seen is the conservative project knowledge bound. The earliest regular equity session strictly after receipt is 2026-12-01.

Operational note: the schedule-triggered Actions run was created 2026-12-01 10:59:15 UTC, 12h34m15s after the workflow's configured 2026-11-30 22:25 UTC poll slot. The cause is unresolved. The receipt still occurred before the December 1 regular equity open. No manual dispatch or duplicate poll was made.

Official sources:
- [CFTC Release Schedule](https://www.cftc.gov/MarketReports/CommitmentsofTraders/ReleaseSchedule/index.htm)
- [CFTC current Commitments of Traders page](https://www.cftc.gov/MarketReports/CommitmentsofTraders/index.htm)
- [TFF Futures-Only DataHub](https://publicreporting.cftc.gov/Commitments-of-Traders/TFF-Futures-Only/gpe5-46if)
- [CFTC semiweekly COT plan, October 27, 2026](https://www.cftc.gov/PressRoom/PressReleases/9316-26)

## Russell Phase 646 feature result

The unchanged Phase 648 pipeline used the immutable 480-observation Russell reference (2017-08-15 through 2026-11-03; exclusions 2018-09-25 and 2019-12-24; historical archive remains non-PIT and signal-ineligible).

| Report date | First seen UTC | Fixed-reference percentile | High state |
|---|---|---:|---|
| 2026-11-10 | 2026-11-18 03:44:57 | 40.6250% | No |
| 2026-11-17 | 2026-11-21 03:17:36 | 45.4167% | No |
| 2026-11-24 | 2026-12-01 10:59:29 | **80.8333%** | **Yes** |

Latest raw values:
- Open interest: 466,294.
- Leveraged Money long/short: 117,381 / 125,920.
- LM net/OI: −1.8312481%.
- 388/480 reference values lower, zero ties; fixed threshold remains 80%.
- Asset Manager net/OI: +4.2883%; Dealer net/OI: −2.8336%; LM minus AM: −6.1195 percentage points. These are descriptive only.

This is the first high-crowding feature state in three prospective Russell observations. It is not a trading signal, a return forecast, or evidence of predictive value.

## ES/NQ, cadence and sample gates

Phase 387's ES/NQ primary rolling rank requires 52 prior prospectively first-seen weekly observations for each contract. Only three report dates (November 10, 17, 24) are currently present; no ES/NQ percentile is computed. Historical archive rows cannot fill the prospective reference. DJIA has no admitted primary hypothesis in this workstream.

The last three TFF report dates are seven days apart. No TFF Futures-Only semiweekly transition is evidenced. The October 27 CFTC announcement is a plan, not proof of implementation for this series.

## Controls and next gates

- Phase 646 training gate remains at least 52 matured prospective observations, including at least 20 high and 40 non-high; evaluation gate remains at least 150 observations, including at least 30 high and 100 non-high.
- Phase 387 ES/NQ 52-prior prospective warm-up remains unchanged.
- Continue natural first-seen capture; never backdate report dates or seed prospective features with archive-derived history.
- Freeze a permitted, reproducible adjusted Russell-proxy OHLC and VIX source before inspecting forward outcomes.
- Monitor the observed 12h34m15s workflow schedule delay and actual TFF cadence; do not infer publication time from the Actions schedule event.
- No prices/outcomes, alpha, OOS, bootstrap, LOO or holdout tests were performed. Signals admitted = 0. F80/production unchanged. Paid data spend USD 0.

## Evidence files

- [Phase 769 report on PR branch](https://github.com/jafelix81/NuevaEstrategia/blob/phase769-cftc-russell-first-high-crowding-observation/research/PHASE769_CFTC_RUSSELL_FIRST_HIGH_CROWDING_FEATURE_OBSERVATION_2026-12-01.md)
- [Phase 769 JSON evidence on PR branch](https://github.com/jafelix81/NuevaEstrategia/blob/phase769-cftc-russell-first-high-crowding-observation/research/phase769_cftc_russell_first_high_crowding_observation_2026-12-01.json)
- [Phase 384 capture event](https://github.com/jafelix81/NuevaEstrategia/blob/main/research/data/cftc_tff_prospective/events/20261201T105929Z_run46632006978.json)
- Frozen reference Git blob: `4711abbaeeb6107d1cb8f50a7c2e3627373b6d29`.
