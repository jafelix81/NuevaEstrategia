# Smart Money Research — Form 144 capture retry addendum

**Verified:** 2026-12-02 01:16 UTC  
**Workflow:** [Run 46778950488](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46778950488), attempt 2 — completed successfully  
**Starting head:** `9fa047a8f423a934291c550b0412f652e6fe23a9`  
**Persistence commit:** `a37ba3046c69ee464a4ce629c9cc415926de51a9`

## Result

The retry completed the live Form 144 capture, all post-capture audits, and the offline regression job. It successfully pushed the append-only ledgers to `main`, resolving the earlier non-fast-forward persistence failure. No new workflow was started by this audit.

- Poll interval: 2026-12-02 01:14:01–01:15:22 UTC.
- Form 144 feed: 350 entries observed; **316 new accessions**, bounded by the previous successful poll start at 2026-12-01 05:13:14 UTC. All 316 XML documents were resolved and parsed; zero parse errors and zero source-hash mismatches.
- Form 144/A feed: one prior entry observed; prior latest accession was present and no new accession was identified. Its interval lower bound remains null because the prior-poll interval is unbounded; no new 144/A event is claimed from this poll.
- Feed observations appended: 351.
- New structured details: 2,026 rows across 316 accessions. Ten older accessions were backfilled with 106 rows; 38 event accessions still lack structured details.
- Structured ledger total: 1,543 accessions / 10,044 detail rows. Event ledger: 1,581 unique accessions.
- Research-observation eligible: 1,389. Formal plan-date accessions: 684; both formal-plan-date and research-observation eligible: 623.
- Acceptance reconciliation: 316 rows added by this run; 1,581 total. The post-capture Phase 727 join recovered 350 previously missing event acceptance clocks across the full ledger. Zero unresolved rows, duplicate accessions, conflicts, timestamp mismatches or first-seen mismatches.
- Public-availability certified: **0**. Signal-eligible: **0**.
- Crosswalk remains descriptive only: 19 proposed-sale matches across 17 Form 4 accessions; multi-owner and missing-single-owner identity cases remain quarantined.

## Artifacts and verification

- [Live-capture job](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46778950488)
- [Offline-regression job](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46778950488)
- [Capture artifact 15559720939](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46778950488/artifacts/15559720939) — downloaded and inspected; contains capture and post-capture audit summaries.
- [Acceptance-reconciliation artifact 15560070542](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46778950488/artifacts/15560070542)
- [Persistence commit](https://github.com/jafelix81/NuevaEstrategia/commit/a37ba3046c69ee464a4ce629c9cc415926de51a9)

The commit modified the append-only event, feed-observation, structured-sale-detail, state and acceptance-reconciliation ledgers. The capture is now persisted on `main`.

## Disposition

This is a successful prospective data capture and persistence recovery—not evidence of predictive value. No return data, event study, backtest, alpha, bootstrap, LOO, independent OOS or strategy test was run. No signal, universe, portfolio, F80 or production state changed. Paid-data spend remains USD 0.

Global project maturity remains **15.0%**. Phase 499 continues to control the MOM120 rejection; Phase 426 is not reused as a fresh holdout. Short Flow was not duplicated and no unverified Short Flow finding was integrated.


## Artifact-level count clarification — 2026-12-02 15:54 UTC

The exact capture ZIP [15559720939](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46778950488/artifacts/15559720939), `summary.json`, records `acceptance_reconciliations_added=316`. The separate Phase 727 post-capture ZIP [15560070542](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46778950488/artifacts/15560070542) records `event_acceptance_recovered_from_reconciliation=350` across the 1,581-event ledger. Therefore 316 is the number newly appended by this capture; 350 is the cumulative number of previously missing event acceptance clocks recovered by the full post-capture join. The earlier wording has been corrected.
