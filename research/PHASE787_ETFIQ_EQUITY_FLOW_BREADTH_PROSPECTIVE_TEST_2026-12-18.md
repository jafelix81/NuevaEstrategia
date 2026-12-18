# Phase 787 — ETF equity-flow breadth vs. momentum: prospective SPY/SH test

**Preregistration:** 2026-12-18  
**Status:** PREREGISTERED; first live signal captured; outcome pending  
**Purpose:** replace another broad data-feasibility phase with one narrow, executable economic hypothesis.

## 1. Decision and scope

The broad stock-selection panel remains blocked by historical security identity, delisted-return and point-in-time price coverage. Rather than continue expanding that infrastructure, this phase tests a separate, smaller question using a free, attributed, daily source:

> Does the breadth of positive net creations across daily-reporting US equity ETFs contain incremental one-session market-timing information beyond a simple 20-session price-momentum rule?

This is an ETF-level market-regime experiment, not a single-stock selection signal and not evidence that the flows belong to institutions or informed investors.

## 2. Source feasibility observed before preregistration

ETFIQ's public daily JSON is marked ETFIQ-computed and licensed free with attribution. The live public endpoint currently reports **as of 2026-12-16**:
- 3,173 funds in the daily snapshot;
- 4,000 funds with daily coverage in the coverage index, across 62.1% of covered ETF assets;
- the Stocks category has 1,316 daily funds and 57.9% daily asset coverage within that category;
- 87 funds are held out for review in the daily snapshot.

The snapshot's published-count, not-read-count, declared total and array-row counts are preserved separately. Their differences are not silently reconciled or used to infer missing flows. The feature uses only actual eligible rows.

Sources:
- https://etfiq.com/data/flows/daily/latest.json
- https://etfiq.com/data/flows/index.json
- https://etfiq.com/data/
- https://etfiq.com/methodology/flows
- https://etfiq.com/license/

The flow source is a current daily snapshot, not an immutable historical daily-flow archive. Therefore **no historical flow backtest is permitted**. All model observations begin with the first successful project receipt after this preregistration.

## 3. Frozen hypothesis and signal

### Feature

For each ETFIQ daily snapshot:
1. Select rows with category = Stocks, basis = daily, status = ok, held = false, a unique ticker and finite flowPctOfStartNetAssets.
2. Exclude duplicate tickers, held rows, non-OK rows and missing/invalid percentages. Do not impute zero.
3. Require at least **1,000 valid equity ETF rows**.
4. Compute positive_flow_breadth = positive-flow rows / valid rows.

The feature is ETFIQ's computed flowPctOfStartNetAssets sign. No issuer-published AUM, NAV date, share count or project-derived metric using those fields is read or stored.

### Candidate strategy

- If positive-flow breadth is at least 50%, hold **SPY**.
- Otherwise, hold **SH** (the inverse S&P 500 ETF).
- 100% of capital is allocated to one ETF for one XNYS close-to-close session; then the trade is closed. There is no leverage and no short sale.

### Comparator

A fixed 20-session SPY TRI momentum rule, measured strictly as of the same flow observation date:
- positive momentum: SPY;
- zero or negative momentum: SH.

Both strategies use the same observation dates, execution close, one-session holding period, 100% gross capital allocation, and cost scenarios. SPY buy-and-hold is reported as a descriptive reference, not the primary exposure-matched comparator.

## 4. Point-in-time and execution rules

- The source flow asOf date must be an XNYS session no more than **one completed XNYS session** behind the last completed session at capture. Future-dated and older observations are rejected.
- The SPY momentum calculation ends exactly on the same flow asOf date. Later TRI points in the same response are not used for the feature.
- Signal knowledge time is the latest first-receipt timestamp among flow, coverage-index, SPY TRI and SH TRI responses.
- Entry occurs at the first XNYS close strictly after all source responses have been received. Exit is the next XNYS close.
- Outcomes use the first-seen ETFIQ TRI value for entry and exit sessions. These are outcome labels, not signal inputs, so the first-seen value may be received after the session close; it is not used until the exit session has completed and both label points have been received. Later corrections are appended as new vintages and never overwrite the first-seen label value.
- A signal is emitted at most once per flow asOf date.
- No source asOf date is treated as the time the project knew the data. The project receipt timestamp is the conservative knowledge bound.

## 5. Costs, inference and decision gates

Cost scenarios: **5, 10 and 20 basis points per side**. Each one-session trade is charged a two-sided round trip. The same cost assumptions apply to candidate and comparator. Report candidate and comparator net returns, paired net excess, win rate, per-trade Sharpe, compound return and maximum drawdown.

- At fewer than 30 completed independent observations: descriptive only; no inference.
- At 30 observations: preliminary prospective OOS inference using a 5-observation circular block bootstrap (10,000 replications), two-sided exact sign test and leave-one-out range. No tuning or parameter changes.
- At 60 observations: show the first 30 and next 30 separately as initial and confirmation cohorts. Do not promote unless both cohorts have positive paired net excess at 10 bps/side, the combined 95% block-bootstrap interval is above zero, the leave-one-out lower bound is positive, and the 20 bps/side stress remains economically acceptable.
- Any negative or unstable result is archived as a failed hypothesis. Thresholds, universe, horizon and execution cannot be adjusted in response to this sample. A changed design requires a new preregistration and a new untouched sample.

These are minimum decision gates, not a claim that 60 observations guarantee statistical power or independent replication.

## 6. Data rights and retained evidence

ETFIQ permits reuse of its computed figures with attribution. The collector retains:
- ETFIQ-computed flow fields and ETFIQ labels only;
- ETFIQ-computed TRI values only;
- response URL, request/receipt timestamps, HTTP metadata, response byte count and SHA-256;
- sanitized snapshots that exclude issuer-owned starting net assets/NAV/share-count values and vendor-sourced close.

The raw HTTP bodies are **not** retained because they include fields outside the stated ETFIQ-computed licence boundary. The response hash and metadata preserve the identity of the fetched response without retaining those excluded fields. Attribution is attached to every snapshot and derived record.

No API key, account, vendor contact, paid data, purchase or production credential is used. ETFIQ's data files are rebuilt nightly; the collector runs once after the US session close and caches each dated response.

## 7. Implementation and current state

- research/phase787_etfiq_flow_breadth.py: public-source capture, license-boundary sanitization, as-of checks, feature construction, first-seen TRI ledger, label builder and paired inference.
- research/test_phase787_etfiq_flow_breadth.py: offline regression tests for PIT, data rights, missing/duplicate rows, fixed thresholds, costs, first-seen vintages and inference gates.
- .github/workflows/phase787_etfiq_flow_breadth.yml: offline tests, one live capture on branch push, nightly scheduled capture after close, immutable artifacts and append-only repository evidence.

The first successful live capture is the start of the prospective sample. No alpha, historical performance, OOS result or strategy promotion is claimed at preregistration.

## 8. Strategic disposition

This experiment does not replace the 335-stock/delisted panel, CFTC work or 13F lineage. It is a bounded alternative designed to produce a falsifiable economic answer without waiting for those broader datasets. If it fails net of costs, archive it and move to the next independent hypothesis; do not keep extending its data pipeline.

Global maturity remains unchanged until an actual statistical/economic evidence gate is passed. Phase 499 remains the controlling MOM120 standalone rejection; Phase 426 is not a fresh holdout; F80 is optional.


## 9. First live capture — 2026-12-18 19:07 UTC

Run 50367601677 completed successfully: 18/18 offline tests passed, the public-source capture succeeded, and artifact 17256899600 was uploaded (SHA-256 of artifact ZIP: 9b2e6e27ee287ff48f5e80391a2edc8c4c13eaa63e9a5c68e87743ef0085005e).

Observed first receipt:
- Flow as-of: 2026-12-16; last completed XNYS session at receipt: 2026-12-17; age: one session.
- 1,063 Stocks-category rows appeared in the flow array; 1,031 passed the frozen eligibility rules; 210 had positive flow; positive-flow breadth = **20.3686%**; median flow percentage = 0.0.
- Coverage index reported 1,316 daily Stocks funds and 57.9% daily asset coverage. The 1,063 snapshot rows and 1,316 index count are kept separate; the 253-row difference is not imputed or reconciled.
- Declared daily total = 3,173 funds; actual array rows = 3,276; published count = 5,149; not-read count = 1,873. These source counts remain separately recorded.
- SPY 20-session TRI momentum as of the flow date = **−4.9547%**.
- Candidate selected **SH**; momentum comparator also selected **SH**.
- Signal was first known at 19:07:04.399 UTC; entry is the 2026-12-18 XNYS close and exit is the 2026-12-21 close.

This is **one prospective signal, not an outcome and not evidence of alpha**. Candidate and comparator agree, and zero forward outcomes were complete at capture. No performance conclusion is possible.

Run 50367775044 validated the updated first-seen label logic: offline tests passed and the live source fetch succeeded, but the repository commit step failed because it attempted to pull while generated evidence files were unstaged. The workflow commit sequence was corrected in commit fc5cb9e6a1f6ea9caba646dd973476bc2bcd40b0; a clean rerun is pending. The initial capture remains preserved in the branch and artifact.
