# Phase 775 — corrected independent-alpha lab gates

**Date:** 2026-12-01  
**Disposition:** cost/PIT/exposure/holdout defects corrected in a deterministic research harness; no market-data run and no strategy result.

## Why this phase exists

The cross-chat audit made the independent-alpha lab the priority in parallel with bounded SEC 13F lineage closure. Phase 29 is a useful discovery scaffold, but its source code records COST_BPS without applying it to returns. Its Yahoo/static 335-name universe is not survivorship-free and does not contain an effective-dated point-in-time security master or certified delisted outcomes. Phase 499 is the controlling economic rejection of MOM120 standalone promotion; its eight OOS rebalance dates and confidence intervals including zero are not overridden here. Phase 426 is not a fresh holdout.

This phase does not rerun Phase 29, repeat its ten-factor selection, inspect the 2024–2026 period as a new holdout, or promote MOM120.

## Corrections implemented

The new deterministic module and regression suite enforce:

1. **Actual transaction-cost accounting:** per-side bps are multiplied by realized absolute weight turnover. Buys and sells both count. A 100% long entry has turnover 1.0; a 100% long plus 100% short entry has turnover 2.0. Costs are deducted from gross returns to produce net returns.
2. **Bitemporal membership:** security membership must have effective dates plus known/superseded timestamps. Only records both economically effective and known at the signal time enter the universe. Unverified active identities and overlapping active vintages fail closed.
3. **Signal/execution clock:** every feature must be known no later than the signal timestamp, and execution must occur strictly after the signal.
4. **Delisting outcome coverage:** a held security that delists before the portfolio exit must have a finite terminal return known by the outcome-label cutoff. Missing delisting outcomes fail closed.
5. **Matched comparison:** candidate and baseline must have identical dates, rebalance flags, gross exposure and net exposure before paired incremental returns are evaluated. Paired net-return inference uses independent rebalance observations, leave-one-rebalance-out sensitivity and circular block bootstrap; fewer than 30 rebalance observations is explicitly insufficient for bootstrap promotion intervals.
6. **Untouched holdout:** 2024-01-01 through 2026-12-01 is embargoed because earlier research inspected that interval. A new final holdout cannot begin before 2026-12-02. This date is a future boundary, not an available OOS sample.

## Independent candidate hypotheses — preregistered, not tested

| Candidate | Hypothesis | Minimum evidence gate |
|---|---|---|
| Residual low-volatility | Lower idiosyncratic residual volatility may improve risk-adjusted cross-sectional returns beyond market beta, liquidity and F80/LTM | PIT membership, stable security identity, delisted outcomes, PIT market/sector controls |
| Volatility-targeted market beta | Scaling broad-market exposure by lagged realized volatility may improve return per unit of risk versus buy-and-hold at matched exposure/costs | Reproducible total-return index, immutable source snapshots, lagged features and next-session execution |
| Insider-cluster buying | Multiple distinct insiders' verified open-market purchases may contain incremental event information | Form 4 semantics plus first-public availability, owner/issuer identity, and PIT security/return linkage |

Deterministic feature builders now implement the fixed 60-session residual-volatility score, 20-session realized-volatility target weight, and 20-calendar-day distinct-owner insider-cluster count. Synthetic tests verify no post-signal data enters these features. Paired incremental inference is also implemented: it withholds bootstrap intervals below 30 independent rebalance observations (so an eight-date result like Phase 499 cannot be mistaken for a large OOS sample). These are feature/inference implementations only: the hypotheses are not ranked by performance, no market data was loaded, and no parameter search has occurred. Residual low-volatility was not a selected Phase 29 candidate; volume/price momentum variants and MOM120 are not being recycled as new alpha.

## Source feasibility and current blockers

Phase 475's documented source audit found no admitted price provider and no authorized sample. Massive Advanced and Sharadar SEP were only conditional candidates; CRSP was the preferred terminal-return benchmark if legitimate access exists. No key, trial, sample, vendor contact or purchase was made. Seven inactive names in the frozen 335-symbol panel still lack certified final-trading/terminal-return histories. Therefore the old 335-name Yahoo panel cannot pass the strict PIT gate.

The current SEC/Form 4 work does not solve the event strategy's first-public availability or PIT owner/security identity gates. The latest cross-chat control center records public availability certified = 0 and signal eligibility = 0 for these SEC streams.

No free source currently documented in the repository passes all required security-master, delisted-return, immutable-vintage and rights checks. Paid data remains unauthorized. The lab therefore fails closed rather than silently switching to a current-survivor universe.

## Chronology and holdout policy

- Discovery history may be used only for preregistered candidate construction and development.
- Validation must be a later, untouched chronological segment and may only accept/reject fixed candidates, not re-rank them.
- 2024-01-01 through 2026-12-01 is embargoed for new candidate selection and cannot be described as a fresh holdout.
- The new final holdout boundary is 2026-12-02 or later. It has no observations yet as of this report.
- No strategy will be promoted from daily-row counts when the independent decision/rebalance count is inadequate.

## Validation

The offline tests cover turnover-based costs, invalid cost inputs, bitemporal membership, future-known membership exclusion, unresolved identities, overlapping vintages, feature-known timestamps, next-session execution, delisting terminal returns, matched exposure/rebalance calendars, untouched holdout boundaries, and deterministic feature builders for residual low-volatility, volatility targeting and first-public-time- and execution-verified insider clusters. Synthetic tests explicitly perturb post-signal observations and verify that the scores do not change.

The workflow performs no network requests and downloads no market data. Passing these tests validates the gate implementation only; it does not validate a data source, strategy, statistical edge or economic return.

## Decision

- Phase 29 remains a discovery scaffold only; old outputs remain gross descriptive diagnostics.
- Phase 499 remains the controlling MOM120 standalone rejection.
- Phase 426 remains a historical diagnostic, not a new holdout.
- No candidate has been tested or selected.
- No public availability, signal eligibility, statistical edge, net economic edge or independent OOS result is claimed.
- No F80, portfolio, production, universe or parameter change.
- Paid-data spend: USD 0.

**Next concrete gate:** obtain a lawful, reproducible PIT price/security-master panel (or define a fixed pre-existing instrument universe with a source that passes equivalent clock/rights checks), then execute only the preregistered candidate families with identical exposure and turnover-based costs. If the source gate cannot be passed without paid access, do not run a misleading survivor-only stock test.


## Independent review follow-up — daily close availability (2026-12-24)

A code review found that the daily return feature builders normalized date-only observations to UTC midnight and included the signal session for intraday and post-close signals. The source interface carried no certified per-row close/availability timestamp, so this was not a valid PIT assumption.

The implementation now conservatively excludes the entire signal session from asset, market, sector and realized-volatility inputs. New regressions perturb the signal-session daily return and verify that both intraday and post-close feature values remain unchanged. This is a code-level correction only; no market data or economic test is performed. The PR workflow must pass before the correction is considered validated.
