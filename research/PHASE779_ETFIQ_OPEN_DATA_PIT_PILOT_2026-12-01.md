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
- Uses only ETFIQ-computed flow arithmetic and ETFIQ labels from the daily flow file.
- Uses the issuer-published starting-AUM value only transiently to validate the NAV anchor and compute a project-derived round-trip-adjusted percentage; the AUM value and its source dates are not persisted.
- Does not copy issuer raw share-count files, issuer NAV source files, or other issuer-owned fields.
- Includes attribution and the source/as-of date in every derived output.

The flow methodology describes daily flow as issuer shares outstanding times NAV; roundTripUsd is reported separately while included in flowUsd. We preregister both raw flow and flowUsd minus roundTripUsd as separate feature variants. A missing round-trip value is unknown, not zero.

No account, email, API key, vendor contact, paid plan, purchase or data acquisition requiring a login was used.

## 3. Initial public-snapshot findings

The public daily flow snapshot currently identifies asOf=2026-11-27. On the 2026-12-01 audit date, the last completed XNYS session is 2026-11-30, so the flow file is stale by one completed session and must not generate a signal.

The public flow coverage index reports:
- 2,952 funds with daily flow coverage.
- 57.7% of ETF assets represented in the daily coverage.
- 5,162 funds in its stated universe.

The latest daily snapshot reports 2,845 funds in its total, 4,826 funds published and 1,971 not read. Two count differences require explicit reconciliation rather than interpretation:
- Index daily funds minus latest-snapshot funds: 2,952 - 2,845 = 107.
- Published minus not-read minus latest-snapshot funds: 4,826 - 1,971 - 2,845 = 10.

The snapshot's SPY row reports a $1.505bn flow against $762.991bn starting net assets (0.20% as published); QQQ reports 0.24%; SOXX reports -2.05%. These are descriptive source values only, not signals or evidence of predictive behavior.

The example SPY series identifies the TRI field as ETFIQ-computed and the close field as vendor-sourced. The live pilot must confirm the actual series schema, coverage and current as-of date for the frozen 24-ETF basket.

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
- .github/workflows/phase779_etfiq_open_data_pilot.yml runs offline regressions on PR changes and performs live capture only when the PR body contains [run-etfiq-live].

The live result will be appended to the PR branch. A stale flow snapshot is a successful source observation but remains ineligible for features/signals.

## 8. Strategic disposition

- ETFIQ: conditional candidate for a narrow prospective ETF-flow / ETF total-return study; not yet admitted.
- FinzData: remains conditional on explicit account/licence authorization; no account was created.
- Phase 475 stock/delisted price-source gate: unchanged.
- Phase 499 remains the controlling MOM120 standalone rejection; Phase 426 is not reused as holdout.
- F80 remains optional; no strategy, universe, portfolio or production change.
- Global maturity remains 15.0%; this source pilot does not yet change a scored evidence gate.
- Paid-data spend: USD 0.
