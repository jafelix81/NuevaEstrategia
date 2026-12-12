# Phase 769 — CFTC TFF Russell first high-crowding feature observation

**Audit cutoff:** 2026-12-01 11:37:55 UTC  
**Status:** FEATURE OBSERVATION REPRODUCED; NO SIGNAL / NO OUTCOME TEST  
**Parent design:** [Phase 646 — Russell frozen-reference preregistration](PHASE646_CFTC_RUSSELL_FROZEN_ARCHIVE_REFERENCE_PREREGISTRATION_2026-11-26.md)  
**Capture:** [Phase 384 run 46632006978](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46632006978)

## Executive result

The latest natural CFTC TFF Futures-Only capture added the report dated **2026-11-24** for four index-futures contracts. Its first collector receipt was **2026-12-01 10:59:29 UTC** (05:59:29 ET), before the 2026-12-01 regular equity session. The report is therefore first usable under the project rule on the 2026-12-01 session, not on its 2026-11-24 position date.

The Russell E-mini observation is the **first high-crowding feature state** in the three prospective Russell observations processed by the unchanged Phase 646 fixed-reference pipeline:

- Leveraged Money net/OI: **−1.8312481%**.
- Fixed-reference mid-rank percentile: **388/480 = 80.8333333%**.
- Frozen threshold: **80th percentile**.
- Classification: **HIGH_LM_CROWDING = true**.

The prior two prospective Russell observations were 40.6250% and 45.4167%, both below threshold. This is a feature-state observation only. It is not a trading signal, does not demonstrate predictive value, and does not authorize any outcome or portfolio test.

## 1. Release and first-receipt clock

The CFTC's 2026 release schedule marks **Monday 2026-11-30** as a delayed COT release date; the CFTC states that reports are released at **3:30 p.m. Eastern**. The current CFTC reports page lists the TFF report dated **November 24, 2026**. The TFF Futures-Only DataHub reports a last update of November 30. These sources are consistent with the report becoming current on the scheduled November 30 release, but neither the schedule nor dataset-level update metadata is a row-level first-publication timestamp.

- Scheduled release: 2026-11-30 15:30 ET / 20:30 UTC.
- DataHub `rowsUpdatedAt`: 2026-11-30 20:30:30 UTC.
- Scheduled collector first receipt: 2026-12-01 10:59:29 UTC.
- First receipt was 14h 29m 29s after the scheduled release and 14h 28m 59s after the dataset-level update marker.
- Exact public publication time remains uncertified; the append-only collector receipt is the conservative project knowledge bound.

The workflow YAML at the run's head SHA specified a weekday poll at 22:25 UTC on November 30. The schedule-triggered run was created at 10:59:15 UTC on December 1, **12h 34m 15s after that configured slot**. The cause is unresolved. This is a workflow delivery-latency observation, not evidence of an earlier public-release timestamp. No manual dispatch or duplicate poll was made. Because the first receipt was still before the December 1 regular equity open, the conservative earliest-use session did not move.

Official references:
- [CFTC Release Schedule](https://www.cftc.gov/MarketReports/CommitmentsofTraders/ReleaseSchedule/index.htm)
- [CFTC current Commitments of Traders page](https://www.cftc.gov/MarketReports/CommitmentsofTraders/index.htm)
- [TFF Futures-Only DataHub](https://publicreporting.cftc.gov/Commitments-of-Traders/TFF-Futures-Only/gpe5-46if)
- [CFTC October 27, 2026 semiweekly announcement](https://www.cftc.gov/PressRoom/PressReleases/9316-26)

The last three observed TFF report dates (November 10, 17 and 24) are seven days apart. No TFF Futures-Only semiweekly transition is evidenced in this cohort. The CFTC's October announcement is a plan for COT publication, not proof that this TFF series has transitioned. Phase 387 and Phase 646 cadence rules remain unchanged.

## 2. Capture integrity

Run [46632006978](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46632006978) completed successfully:

- 17/17 offline regression tests passed.
- 3,047 current rows reconcile to 3,035 frozen historical archive rows plus 12 prospective contract observations (three report dates × four contracts).
- Each of the four 2026-11-24 rows is an append-only `new_report` event with `research_observation_eligible=true`, `signal_eligible=false`, and `trade_signal_generated=false`.
- Raw source rows are preserved; no historical archive-derived features are embedded in the event.
- The four contracts are one capture batch and correlated index-market observations, not four independent statistical samples.

The event JSON blob is `c62d1877617a5e4fb113689afaf08ac25e17e1e6`; the Russell raw row SHA-256 is `7fccb53c006986afab2703f6b6a969a663c4a6180bf9aec53b87ffba61c7be09`.

## 3. Russell fixed-reference feature

The Phase 646 rule is unchanged. It uses only the 480-row Russell E-mini reference distribution from the frozen archive snapshot persisted before prospective capture. The archive is a feature reference only; it is not a historical PIT signal, training set, or return sample.

| Observation | Report date | First seen UTC | Reference percentile | High state |
|---|---|---|---:|---|
| 1 | 2026-11-10 | 2026-11-18 03:44:57 | 40.6250% | No |
| 2 | 2026-11-17 | 2026-11-21 03:17:36 | 45.4167% | No |
| 3 | 2026-11-24 | 2026-12-01 10:59:29 | **80.8333%** | **Yes** |

For the latest row:
- Open interest: 466,294.
- Leveraged Money long / short: 117,381 / 125,920.
- `LM_NET_OI = (long − short) / open_interest = −0.0183124809669436`.
- 388 of 480 reference values are lower; zero ties.
- Asset Manager net/OI (+4.2883%), Dealer net/OI (−2.8336%) and Leveraged Money minus Asset Manager (−6.1195 percentage points) are descriptive only; they are not separately searched or promoted.

The existing Phase 648 pipeline recomputes this feature from the immutable reference and prospective event files. Phase 769 adds a regression assertion for the 2026-11-24 event, exact first-seen time, raw row hash, 388/480 percentile and high-state classification.

## 4. ES/NQ and other contracts

The same capture adds one report-date observation for E-mini S&P 500 (13874A), Nasdaq Mini (209742), DJIA x $5 (124603), and Russell E-mini (239742).

Phase 387's ES/NQ primary rank requires **52 prior prospectively first-seen weekly observations** for the same contract. Only three report dates are currently captured per contract. Historical archive rows cannot fill the prospective reference, so no ES/NQ percentile or crowding state is computed. DJIA has no admitted preregistered primary hypothesis in this workstream.

The three weekly report dates remain one time series per contract; the four correlated contracts in each batch must not be treated as independent observations.

## 5. Decision and next gates

- Record the Russell observation as the first high-crowding feature state under the frozen Phase 646 rule.
- Continue natural prospective capture; do not backdate the 2026-11-24 report to its position date.
- Keep Phase 387 ES/NQ in warm-up until 52 prior prospective weekly observations exist; do not relax its gate.
- Keep Phase 646's training and evaluation event-count gates unchanged.
- Do not inspect forward prices/outcomes until a permitted, reproducible adjusted Russell-proxy OHLC and VIX source is frozen.
- Do not infer informed trading from TFF's aggregate trader classifications; they are broad business-purpose categories, not named beneficial owners.
- Keep the weekly hypothesis separate if a TFF-specific semiweekly cadence is later evidenced; no cadence stitching or annualization.
- No production or F80 change; no paid data spend.

## Frozen controls

- Feature states observed: 3; high states: 1.
- Signals admitted: **0**.
- Price/outcome data accessed: **no**.
- Alpha, chronological OOS, bootstrap and LOO: **not run**.
- Holdout: sealed.
- F80 and production: unchanged.
- Paid data spend: **USD 0**.

## Audit trail

- [Draft PR — Phase 769](https://github.com/jafelix81/NuevaEstrategia/pull/336)
- [Capture run 46632006978](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46632006978)
- [Phase 648 reproducible feature pipeline](phase648_cftc_russell_feature_pipeline.py)
- [Phase 646 preregistration](PHASE646_CFTC_RUSSELL_FROZEN_ARCHIVE_REFERENCE_PREREGISTRATION_2026-11-26.md)
- [Phase 769 JSON evidence](phase769_cftc_russell_first_high_crowding_observation_2026-12-01.json)
