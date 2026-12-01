# Smart Money Research state addendum — Phase 775 (2026-12-01)

## Completed: corrected independent-alpha lab gates

- Read the canonical Control Center and the 2026-12-01 cross-chat audit before work. The audit's independent-alpha priority was executed in parallel with the existing 13F source/lineage stack; no duplicate Short Flow work was started.
- Inspected Phase 29 source, PR #1, Phase 480 adjudication, Phase 499 code/report/PR #155, Phase 475 delisted-price feasibility, latest Actions runs/jobs/logs/artifacts, branches and open PRs.
- Confirmed Phase 29 stores COST_BPS but never deducts turnover-based costs from returns. Its Yahoo/static 335-name universe is not effective-dated PIT and has no certified delisted terminal-return panel.
- Implemented actual per-side transaction costs as absolute weight turnover multiplied by bps/10,000; buys and sells both count.
- Implemented bitemporal universe membership (effective_from/effective_to plus known_at/superseded_at), verified identity gating, feature-known-at-signal and next-session execution checks.
- Added terminal delisting-return coverage checks, candidate/baseline date and rebalance-calendar alignment, and identical gross/net exposure checks.
- Added candidate feature builders: 60-session market/sector-residual low-volatility using a bitemporal sector map, 20-session lagged volatility targeting, and 20-calendar-day distinct-owner insider-cluster buying gated by first-public timestamp, verified transaction execution semantics and verified identity. Added a helper that applies the same per-side cost scenario to candidate and baseline while charging each book for its own turnover.
- Added paired net-return inference with leave-one-rebalance-out sensitivity and circular block bootstrap. The harness withholds bootstrap intervals below 30 independent rebalance observations; this is a floor for screening, not proof of adequate power.
- Embargoed 2024-01-01 through 2026-12-01 because that period was already inspected. Earliest new untouched holdout boundary is 2026-12-02; no observations from that future holdout exist yet.
- Initial offline validation passed 23/23 tests in [run 46703523757](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46703523757); after adding bitemporal sector mapping, verified execution semantics and matched-cost helper coverage, the final suite passed 25/25 in [run 46704037424](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46704037424).

## Candidate hypotheses — not tested

1. RESIDUAL_LOW_VOL: lower idiosyncratic residual volatility after PIT market/sector controls.
2. VOL_TARGETED_MARKET_BETA: scale broad-market exposure using lagged realized volatility; compare with buy-and-hold and exposure-matched controls.
3. INSIDER_CLUSTER_BUYING: multiple distinct, verified insiders' non-derivative open-market purchases, counted only after first-public availability.

Synthetic tests validate feature-clock behavior only. No market data was loaded; no strategy was backtested, ranked, selected or promoted.

## Controlling decisions and limitations

- Phase 499 remains the controlling MOM120 standalone rejection: only eight OOS rebalance dates and no statistically reliable incremental net edge over LTM.
- Phase 426 is not a fresh holdout and was not reused.
- Phase 475 admits no price source. Massive Advanced and Sharadar SEP remain conditional candidates; CRSP remains the preferred terminal-return benchmark if legitimate access exists. No sample, trial, vendor contact or purchase was made.
- Seven inactive names in the fixed 335-name stock panel still lack certified final-trading/terminal-return coverage. No strict PIT stock-universe test is currently admissible.
- SEC/Form 4 public availability and signal eligibility remain zero for the current event stream.
- PR #339 is open as draft; no merge or production change.
- No F80 change; paid-data spend USD 0.

## Next concrete gate

Admit either (a) a lawful, reproducible PIT security-master/price/terminal-return panel or (b) a fixed pre-existing instrument universe with a reproducible total-return source and defensible availability clock. Then freeze discovery/validation and candidate definitions before any new economic test. If no source passes without paid access, do not run a survivor-only stock backtest.
