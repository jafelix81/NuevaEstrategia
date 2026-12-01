# Smart Money Research State Addendum — Phase 777

**Date:** 2026-12-01  
**Status:** Draft implementation correction validated offline; PR #341 remains open/draft and stacked on PR #340.

## Verified finding

A source-level review of the Phase 775/776 independent-alpha harness found that several PIT clock validators still used pandas parsing with `utc=True`, which accepts date-only/naive timestamps and silently treats them as UTC. The affected paths included universe/sector knowledge clocks, signal/feature/entry timestamps, terminal-return knowledge and label cutoff, and insider first-public time.

The residual-low-volatility builder also enumerated every series_id in the return-vintage panel, including future-only/out-of-universe securities, instead of iterating the active point-in-time sector/universe map. This was fail-closed rather than a look-ahead inclusion, but prevented a realistic multi-period panel from being used.

## Phase 777 correction

- Require explicit timezone-bearing known_at/superseded_at clocks for universe and sector vintages.
- Require explicit timezone-bearing signal, feature-known, entry, terminal-return, label-cutoff and insider first-public clocks; economic effective dates and transaction dates remain date-grain where appropriate.
- Require timezone-aware signal timestamps rather than silently localizing naive values to UTC.
- Restrict residual-volatility scoring to the active point-in-time security/sector map; missing return history for an active security still fails closed.
- Add seven deterministic regressions.

## Validation

- [Workflow 46725902016](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46725902016) completed successfully: **37/37** deterministic offline tests. The test-only workflow produced no artifact.
- [PR #341](https://github.com/jafelix81/NuevaEstrategia/pull/341) remains draft and stacked on [PR #340](https://github.com/jafelix81/NuevaEstrategia/pull/340). No reviews have been submitted.
- No market data were fetched and no economic/backtest result was generated.
- Phase 475 still admits no price source under the USD 0 / no-vendor-contact constraint. Phase 649 continues to block FRED-hosted Cboe VIX/RVX and direct Cboe content absent explicit rights; IWM daily total-return history remains unverified.
- Phase 499 remains the controlling MOM120 standalone rejection; Phase 426 is not reused as holdout.
- F80, portfolio and production unchanged; paid-data spend USD 0.

**Decision:** this closes the identified code-level timestamp/universe-scope gap only. Do not add further harness engineering unless a lawful, reproducible source is available for a concrete economic test. At the time of this Phase 777 decision the score was pending re-baseline; the subsequent evidence-backed global baseline is 15.0%. No alpha or independent OOS evidence is claimed.


## Final-head verification — 2026-12-01 19:57 UTC

- After the Phase 777 validation record was committed, the latest PR check [46726063952](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46726063952) ran against final head `45e2030fd20e2f9e8fe3282396ef29cc2c8b5237` and passed the same **37/37** deterministic tests. One `offline-gates` job completed; no artifact was expected.
- The immediately preceding run [46725631142](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46725631142) failed only because one test still expected the old `missing_pit_sector_mapping` error after the implementation correctly returned `empty_pit_security_universe`; the assertion was updated. Runs [46725902016](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46725902016) and 46726063952 passed 37/37.
- This confirms the deterministic code gate on the final branch head only. No market data, backtest, strategy performance, alpha or OOS result was produced.
