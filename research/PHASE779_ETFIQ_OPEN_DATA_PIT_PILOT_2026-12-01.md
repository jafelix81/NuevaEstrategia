# Phase 779 — ETFIQ public ETF-flow and total-return source pilot

**Date:** 2026-12-01  
**Disposition before live capture:** **CONDITIONAL PROSPECTIVE SOURCE CANDIDATE — NOT ADMITTED.** This is a narrow ETF research route, not a replacement for the 335-stock PIT/delisted panel.

## 1. Why this source matters

ETFIQ publishes stable, unauthenticated JSON files and expressly licenses the fields it computes for free use, including commercial use, with attribution. Its open-data index says files are rebuilt each trading night. The flow dataset covers a broad ETF cross-section and provides daily flow as a percentage of starting net assets. A separate per-fund series file publishes an ETFIQ-computed total-return index (TRI) with distributions reinvested on the ex-date.

Public references:
- Open-data manifest: https://etfiq.com/data/
- Daily flow snapshot: https://etfiq.com/data/flows/daily/latest.json
- Daily flow coverage index: https://etfiq.com/data/flows/index.json
- Example total-return series: https://etfiq.com/data/series/spy.json
- Licence: https://etfiq.com/license/
- Standards and sources: https://etfiq.com/standards/
- Flow methodology: https://etfiq.com/methodology/flows

## 2. Licence boundary and allowed fields

The ETFIQ licence permits reuse of figures ETFIQ computes with attribution. The series JSON explicitly classifies TRI as ETFIQ-computed and close as a vendor field sourced from Tiingo. This pilot therefore:
- Retains only TRI from each price-series response.
- Never persists, exports or uses the vendor close field.
- Uses ETFIQ-computed `flowUsd`, `roundTripUsd`, `flowPctOfStartNetAssets` and ETFIQ labels from the daily flow file.
- The initial pilot also read issuer-published starting-AUM and NAV-date fields transiently to validate an anchor and compute a project-derived adjusted percentage. Those derived outputs were not raw issuer values, but their licence status was not explicit; Phase 780 removes the dependency and excludes both derived fields from future output.
- Does not copy issuer raw share-count files, issuer NAV source files, or other issuer-owned fields.
- Includes attribution and the source/as-of date in every derived output.

The flow methodology describes daily flow as issuer shares outstanding times NAV; `roundTripUsd` is reported separately while included in `flowUsd`. The retained round-trip-excluded USD sensitivity is computed only as `flowUsd - roundTripUsd`, using ETFIQ-computed fields. A missing round-trip value is unknown, not zero. The issuer-based NAV-anchor flag and round-trip-adjusted percentage were removed in Phase 780.

No account, email, API key, vendor contact, paid plan, purchase or data acquisition requiring a login was used.

## 3. Live public-snapshot findings

The one-time live capture completed at 2026-12-01 22:41:33–22:41:39 UTC. The XNYS calendar correctly identified 2026-12-01 as the last completed session at capture time.

**Daily flow file**
- Provider as-of: 2026-11-27; stale by two completed XNYS sessions (Nov 30 and Dec 1). No row was feature-eligible and no signal was generated.
- HTTP 200; 1,287,048 bytes; SHA-256 21d32dffd2a14dbdda5d6c5cf9e1a8a3d4c501509fbd744db5dabadb07d88f33.
- Last-Modified: 2026-12-01 06:34:07 UTC, well before the Dec 1 session close; first project receipt: 2026-12-01 22:41:34 UTC.
- 22 of the frozen 24 tickers had one valid daily-flow row. VOO and VNQ were absent; neither was assigned zero. No target row was quarantined.
- SPY flow was +0.20% of starting assets, QQQ +0.24%, IWM -0.47%, HYG +1.08%, LQD +1.29%, and XLP +2.14%. Descriptive only; no predictive interpretation.

**Flow-count reconciliation**
- The latest file contains 2,855 array rows, while its aggregate total declares 2,845 funds: a 10-row difference.
- 4,826 funds published minus 1,971 not read equals 2,855, exactly the array length.
- The coverage index reports 2,952 daily-flow funds: 97 more than the array length, or 107 more than the declared aggregate total.
- Daily coverage is reported as 57.7% of assets across a stated universe of 5,162 funds.
- The 10-row aggregate/array difference and the 97-row index/array difference remain unexplained. The pilot records both and does not infer which count is authoritative.

**Total-return series**
- All 24 of 24 frozen ETF series endpoints returned valid JSON and passed TRI schema/metadata checks.
- 153,918 ETFIQ-computed TRI observations were captured; every series' declared count matched its parsed point count.
- Series provider as-of and last point date were 2026-11-30, one completed session stale at capture.
- The series span from SPY's first point on 1993-01-29 to SMH's first point on 2011-12-20; each series is retained as a first-seen vintage with UTC receipt time and source SHA-256.
- The vendor close field was excluded from every retained output.

The live result confirms a technically accessible and licensed narrow ETF TRI/flow source, but the flow freshness and count discrepancies block source admission for signals. The 24-ETF series snapshot may be used only as a frozen warm-up for a prospective test; it is not a historical PIT backtest panel.

## 4. Conservative knowledge clock

Each HTTP response records:
- Request and first-successful-receipt timestamps in UTC.
- HTTP status, ETag and Last-Modified where supplied.
- Response byte count and SHA-256.
- Publisher as-of date and last completed XNYS session.

The collector's first receipt is a conservative project knowledge bound, not proof of the publisher's exact first-public time. A daily flow observation is feature-eligible only when its as-of date equals the last completed XNYS session. Stale or future-dated files are recorded but blocked. Execution must occur no earlier than the next XNYS session after first receipt.

Each TRI point is stored as a bitemporal vintage with the response first-seen time, source hash and provider as-of date. Later corrections are new vintages; prior signal inputs are never silently rewritten. Missing tickers, missing sessions, held rows and invalid NAV anchors are not zero-imputed.

## 5. Preregistered economic question

**Hypothesis:** among a frozen, liquid ETF basket, cross-sectional daily ETF capital-flow intensity may contain incremental information about subsequent ETF total returns.

Frozen pilot basket (24 ETFs): SPY, QQQ, IWM, DIA, IVV, VOO, EFA, EEM, TLT, IEF, HYG, LQD, GLD, XLF, XLK, XLE, XLI, XLV, XLY, XLP, XLU, XLB, VNQ and SMH.

Candidate features:
1. One-day flow / starting net assets.
2. One-day flow excluding the separately reported round-trip component.
3. Five-session cumulative flow / starting net assets, only after five valid prospective daily observations exist.

Labels: forward 5- and 20-session ETFIQ TRI returns, measured from the next eligible session after the signal became known. The 2024-01-01 through 2026-12-01 embargo is not reused as a fresh holdout; historical TRI is only a frozen warm-up snapshot for a prospective test.

Comparisons:
- Equal-weight basket and buy-and-hold.
- Lagged 20/60-session momentum and realized-volatility controls.
- Asset-class/category controls.
- Identical gross/net exposure, rebalance dates and per-side transaction-cost scenarios (5/10/20 bps); each portfolio pays costs on its own turnover.
- Weekly rebalance is the initial design; fewer than 30 independent rebalance dates cannot produce a promotion-grade bootstrap interval. More observations may be required by power analysis.

ETF flows do not identify the investor type. The hypothesis is aggregate ETF capital-flow information, not proof of institutional or informed trading. No feature or horizon may be selected using the prospective holdout.

## 6. Admission gates and current limitations

Before the source is admitted for a prospective ETF-flow experiment:
1. Live retrieval must confirm schema and per-ticker TRI availability for the frozen basket.
2. Flow as-of freshness and the 107/10 count differences must be reported on every capture.
3. The publisher's computed-field licence and attribution must remain attached to all outputs.
4. Only ETFIQ-computed fields may be persisted; Tiingo vendor close is excluded.
5. A first-seen collector must capture daily versions and preserve later revisions as new vintages.
6. Any ETF termination, ticker reuse or missing terminal value must be quarantined; the pilot cannot silently drop closed funds.
7. The flow feed must provide enough complete prospective observations to support chronological inference.

This pilot cannot satisfy Phase 475's broad 335-stock/delisted coverage. It can only support a separate prospective ETF-universe question. No strategy signal, backtest, alpha, OOS result or production change is claimed.

## 7. Repository implementation

- research/phase779_etfiq_open_data_pilot.py fetches the public flow/index/series JSON, records response metadata and hashes, extracts only the licensed ETFIQ TRI field, and writes selected computed-flow rows plus a compressed TRI vintage file.
- research/test_phase779_etfiq_open_data_pilot.py tests stale/future as-of gates, missing/duplicate/held rows, round-trip handling, flow coverage, TRI extraction and vendor-close exclusion.
- The first live run's offline tests passed 14/14; a subsequent test adds explicit coverage for array-row versus declared-total counts.
- .github/workflows/phase779_etfiq_open_data_pilot.yml runs offline regressions on PR changes and performs live capture only when the PR body contains [run-etfiq-live].

The live result was committed to the PR branch by run 46762297832. The final-head offline regression [46762667212](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46762667212) passed 15/15 tests after adding explicit array/aggregate count diagnostics. Runs 46762583760 and 46762619063 also passed offline checks on intermediate heads; the live job was skipped after the one-time capture. Run 46762446386 ended action_required with no jobs or artifacts and is not a failed validation. A stale flow snapshot is a successful source observation but remains ineligible for features/signals.

## 8. Strategic disposition

- ETFIQ: conditional candidate for a narrow prospective ETF-flow / ETF total-return study; not yet admitted.
- FinzData: remains conditional on explicit account/licence authorization; no account was created.
- Phase 475 stock/delisted price-source gate: unchanged.
- Phase 499 remains the controlling MOM120 standalone rejection; Phase 426 is not reused as holdout.
- F80 remains optional; no strategy, universe, portfolio or production change.
- Global maturity remains 15.0%; this source pilot does not yet change a scored evidence gate.
- Paid-data spend: USD 0.

## 9. Superseded pre-boundary artifact

An earlier intermediate run, [46762170229](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46762170229), left artifact 15546194075. A forensic re-download of that exact ZIP on 2026-12-02 found the same three-file layout and the same raw flow-response SHA-256 as final artifact 15548033662. Neither artifact contains raw `startNetAssetsUsd`, `startNetAssetsDate`, `navDate`, issuer share-count values or Tiingo vendor close. The earlier report claim that artifact 15546194075 contained raw issuer AUM fields was incorrect. However, both artifacts contain `nav_anchor_valid` and `flow_ex_round_trip_pct_of_start_aum`, which were derived using issuer-published AUM/NAV-date fields. ETFIQ's licence dated 2026-11-30 covers ETFIQ-computed fields and explicitly leaves issuer-published net assets, NAV and shares under their owners' terms; it does not clearly address these project-derived outputs. The committed PR snapshot is being sanitized and future code no longer reads or persists these fields. Because the two public Actions artifacts cannot be edited in place, manually delete artifacts [15546194075](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46762170229/artifacts/15546194075) and [15548033662](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46762297832/artifacts/15548033662) from the Actions UI unless a clear rights interpretation permits retention. The available GitHub connector can inspect/download but not delete workflow artifacts.


## 10. Phase 780 post-capture forensic audit (2026-12-02)

- Exact artifact ZIPs 15546194075 and 15548033662 were downloaded and inspected. Both contain only the flow snapshot JSON, manifest JSON and compressed ETFIQ TRI vintages. Their raw ETFIQ flow-response SHA-256 is identical (`21d32dffd2a14dbdda5d6c5cf9e1a8a3d4c501509fbd744db5dabadb07d88f33`). Neither contains raw issuer AUM/NAV/share-count values or Tiingo close. The prior claim that the older artifact contained raw AUM was incorrect.
- Both artifacts do contain the project-derived `flow_ex_round_trip_pct_of_start_aum` and `nav_anchor_valid` fields, which depend on issuer-published AUM/NAV-date inputs. ETFIQ's current licence covers ETFIQ-computed fields but leaves issuer-published net assets, NAV and shares under owners' terms. The scope of those derived fields is unclear. Phase 780 removes those fields and the underlying issuer-field reads from the collector; the committed flow snapshot is sanitized. The two existing Actions artifacts require manual deletion unless a clear rights interpretation permits retention.
- The 22 valid target flow rows all had `round_trip_usd = 0`; therefore `flow_ex_round_trip_usd` equals raw `flow_usd` for every observed target. The round-trip variant adds no cross-sectional information in this snapshot. No flow signal is eligible: provider as-of remains 2026-11-27 versus last completed XNYS session 2026-12-01; VOO and VNQ remain absent.
- TRI artifact QA: 153,918 observations across 24 tickers; zero duplicate ticker/date pairs and zero null TRI, first-seen timestamp or source hash. The installed XNYS calendar shows no missing sessions for any series from 2006-12-04 through 2026-11-30. Earlier pre-2006 calendar completeness was not certified because the calendar's supported range begins 2006-12-04. This validates the frozen warm-up's post-2006 session continuity only; it does not make historical TRI a PIT backtest panel.
- A fresh public read of the flow and coverage JSON still reports `asOf = 2026-11-27`; the index still reports 2,952 daily funds and 57.7% asset coverage. The 2,855/2,845/2,952 count discrepancies remain unresolved. No return labels, backtest, alpha, OOS or production test was run.
- The 15.0% global maturity score is unchanged. Phase 499 remains the controlling MOM120 rejection; Phase 426 is not reused. F80 remains optional; paid-data spend remains USD 0.
