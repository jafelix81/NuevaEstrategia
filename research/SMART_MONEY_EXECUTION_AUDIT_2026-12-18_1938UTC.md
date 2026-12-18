# Smart Money Research execution audit — 2026-12-18 19:38 UTC

## Canonical preflight and repository state
Read the Control Center first and then `SMART_MONEY_RESEARCH_CROSS_CHAT_AUDIT_2026-12-01.md`. Canonical global maturity remains 15.0%; no chat-local percentage adopted. The latest main commit sequence includes Phase 787 and subsequent append-only SEC feed metadata commits. PR [#350](https://github.com/jafelix81/NuevaEstrategia/pull/350) was merged on 2026-12-18 at 19:10:36 UTC. Its research branch is `phase787-etfiq-equity-flow-breadth-oos`.

The available GitHub connector in this run does not expose a repository-wide latest-runs or global queued/in-progress inventory. Commit-scoped run lookup for the initial Phase 787 code commit returned no push-triggered run; run-specific inspections were used for the known Phase 787 and current SEC captures. Therefore this audit does not claim an exhaustive latest-30 or global active/queued status. Open-PR search returned the first 100 updated results only; branch search returned a paginated result. No unrelated workflow was dispatched and the Short Flow monitor was not duplicated.

## Phase 787 — first independent economic test
The priority reset from source expansion to a bounded prospective experiment is now implemented and merged:
- PR [#350](https://github.com/jafelix81/NuevaEstrategia/pull/350) merged at 19:10:36 UTC on Dec. 18. It introduces the frozen ETFIQ positive-flow breadth vs. 20-session SPY TRI momentum comparison, long SPY/SH, one XNYS session, matched 100% exposure and 5/10/20 bps per-side round-trip cost scenarios.
- First capture run [50367601677](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50367601677): 18/18 offline tests passed; live capture and artifact upload succeeded. One prospective signal: flow as-of 2026-12-16; 1,031 valid Stocks ETFs, 210 positive, breadth 20.368574%; SPY 20-session TRI momentum −4.954686%; candidate and comparator both selected SH. Signal known 2026-12-18 19:07:04.399 UTC; entry at the Dec. 18 XNYS close; exit at Dec. 21 close. One signal, zero completed outcomes.
- A subsequent run [50367775044](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50367775044) passed offline tests and live fetch/artifact upload but failed at the append-only commit step. The workflow was corrected to commit before rebase.
- Corrected run [50368086836](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50368086836) completed both jobs successfully: 17/17 offline tests passed; live capture succeeded; duplicate signal suppression worked; sanitized snapshots were committed after a successful rebase/push. Artifact [17257852946](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50368086836/artifacts/17257852946) remains unexpired, SHA-256 `6a13297b9bc6e1be2a286995aaaef04f11a9055b42b481d4d43ff6961b0b984d`.
- The committed analysis file reports `INSUFFICIENT_INDEPENDENT_OBSERVATIONS`, zero independent completed observations, and no cost-result estimates. No alpha, statistical inference, net economic edge, or independent OOS validation is demonstrated. The first outcome is not yet available; the Dec. 21 exit must complete and first-seen TRI labels must be received before it can be scored.
- The nightly post-close collector is now on main through the merged PR. No duplicate/manual capture was started in this audit.

The hypothesis remains narrowly defined: ETF market-regime breadth, not institutional identity or single-stock selection. No historical flow backtest is allowed because ETFIQ does not provide an immutable historical daily-flow PIT archive. Keep the 50% threshold, 20-session comparator, SPY/SH pair, one-session horizon, execution and cost schedule frozen. Do not tune this prospective sample.

## Other current Actions inspected
- SEC 13F run [50369546674](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50369546674): offline-regression and live-capture jobs both completed successfully; four-feed first-seen metadata capture/commit completed.
- SEC Form 144/Form 4 run [50369900858](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50369900858): both jobs completed successfully; post-capture joins, reconciliations, audits and append-only commit completed.
These are source-capture/metadata results, not economic evidence. No further SEC engineering was initiated.

## Branches, PRs and cross-chat ownership
- PR #350 is merged; no reviews or inline threads were recorded.
- The previously documented Phase 786 PR #349 remains a separate unresolved integration/feasibility branch; no merge or stale-CI promotion was attempted.
- Short Flow remains subordinate. No Short Flow findings were newly verified or integrated in this run.
- The connector did not provide a complete repository-wide workflow inventory or exhaustive branch/PR pagination in this pass. No claim is made that every historical branch or PR was reviewed.

## Scientific disposition and progress
Phase 787 is a material execution milestone, not a project-maturity gate pass. Infrastructure readiness improved from a frozen protocol and first signal to merged, nightly-operable capture with successful regression and append-only evidence. Statistical edge, net economic edge after costs/risk and independent chronological OOS remain unpassed. The global maturity estimate therefore remains **15.0%**; do not raise it for this launch or its test suite.

Phase 499 remains the controlling MOM120 standalone rejection; Phase 426 is not a fresh holdout; F80 remains optional. Phase 29 remains inadmissible until its cost and survivorship/PIT defects are corrected. No paid data, vendor contact, strategy/production/capital change, or holdout reuse.
