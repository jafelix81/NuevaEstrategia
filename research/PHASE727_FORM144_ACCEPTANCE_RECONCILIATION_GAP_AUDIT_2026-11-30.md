# Phase 727 — Form 144 acceptance-clock reconciliation sidecar audit

**Date:** 2026-11-30  
**Base:** `main` at `90570c11c471d2da0159331c1dbfd2a3c09c90e9`  
**Disposition:** completed and CI-validated data-integrity repair; no signal admitted.

## 1. Preflight and no-duplication check

Before editing, checked the latest Actions runs, active/queued jobs, relevant artifacts, open PRs, branch state, and current research files.

- No workflow was in progress or queued.
- PR #292 / Phase 726 was merged into `main`; no Phase 727 branch or PR existed.
- Latest relevant scheduled Form 144 capture: [Run 46309474492](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46309474492), created 2026-11-29 20:58:22 UTC; both offline and live jobs succeeded.
- That capture observed 52 feed rows, found no new accessions, and parsed no new accessions. It did not justify another live capture.
- Its live artifact and logs were reviewed before starting this bounded, offline-only reconciliation repair.

## 2. Defect found

The Form 144 append-only event ledger and the separate acceptance-reconciliation sidecar were not consistently joined by the downstream Form 144 / Form 4 crosswalk.

Current committed files:

- `research/data/sec_form144_first_seen/events.csv`: 1,104 unique accessions.
- `research/data/sec_form144_first_seen/acceptance_reconciliation.csv`: 1,104 unique accessions.

The event ledger has 350 blank `submission_acceptance_utc` values. All 350 are present in the separate reconciliation sidecar. The other 754 event-ledger acceptance values match the sidecar exactly.

| Check | Result |
|---|---:|
| Event accessions | 1,104 |
| Reconciliation accessions | 1,104 |
| Event acceptance values missing before join | 350 |
| Missing values recoverable from sidecar | 350 |
| Prepopulated values matching sidecar | 754 |
| Acceptance conflicts | 0 |
| Feed-updated timestamp mismatches | 0 |
| First-seen upper-bound mismatches | 0 |
| Acceptance later than first-seen upper bound | 0 |
| Reconciliation accessions without event | 0 |
| Event accessions without reconciliation | 0 |
| Public availability certified | 0 |
| Signal eligible | 0 |

All 1,104 sidecar rows identify `SEC_filing_detail_index` as the acceptance source. The sidecar is a derived metadata source; it is not a claim of exact public dissemination.

## 3. First-seen timing is not publication latency

The reconciliation allows acceptance-to-first-seen-upper-bound timing to be recomputed across the complete 1,104-row cohort.

| First-seen interval status | N | Median hours | P75 hours | Maximum hours |
|---|---:|---:|---:|---:|
| Bounded by successive successful polls | 912 | 4.69 | 5.71 | 28.15 |
| Initial baseline, no lower bound | 142 | 5.65 | 22.81 | 45.18 |
| Possible feed-window gap | 50 | 0.32 | 0.60 | 1.65 |
| All reconciled rows | 1,104 | 4.79 | 5.74 | 45.18 |

These are **acceptance-to-poll-receipt upper-bound intervals**, not SEC publication latency. The 45.18-hour maximum is an initial-baseline observation with no lower bound; it must not be interpreted as a measured 45-hour polling interval. Even among bounded observations, the maximum is 28.15 hours, so conservative next-session logic remains necessary.

## 4. Crosswalk impact

Before this repair, the latest committed-ledger Phase 525 crosswalk reported:

- 18 proposed-sale matches.
- 2 Form 144 acceptance-clock rows missing.
- 0 Form 4 acceptance-clock rows missing.
- 2 unresolved acceptance-clock rows.
- 0 signal-eligible matches.

Both missing Form 144 acceptance values already existed in the sidecar:

- `0001921094-26-001212`: acceptance `2026-11-18T21:05:14Z`; first-seen upper bound `2026-11-19T02:50:36Z`.
- `0001959173-26-008140`: acceptance `2026-11-18T20:20:11Z`; first-seen upper bound `2026-11-18T20:56:09Z`.

Phase 525 now accepts the reconciliation sidecar as a separate input, validates duplicate/conflicting accession clocks, and fills missing derived acceptance fields without modifying either source ledger. The crosswalk output preserves the acceptance source, reconciliation run ID, whether the value was recovered from the sidecar, and the public-availability certification flag.

The completed run confirms zero unresolved acceptance clocks among the 18 matched proposed-sale rows. Of the 3,786 Form 144 sale-detail rows processed by Phase 525, 1,031 acceptance values were recovered from the sidecar; the two previously unresolved matched proposed-sale rows are among those recovered. The crosswalk now records:

- `public_availability_certified = false`
- `signal_eligible = false`
- `historical_f80_membership_verified = false`
- `alpha_test_authorized = false`

The filing-acceptance timestamp remains distinct from exact public availability and from execution time.

## 5. Reproducibility and controls

New module:

- `research/phase727_form144_acceptance_reconciliation.py`
- `research/test_phase727_form144_acceptance_reconciliation.py`

Updated:

- `research/phase525_form144_form4_crosswalk.py`
- `research/test_phase525_form144_form4_crosswalk.py`
- `.github/workflows/phase403_sec_form144_first_seen_capture.yml`

The audit records SHA-256 hashes for both source ledgers, enforces one row per accession in the reconciliation sidecar, checks timezone-aware acceptance timestamps, reconciles feed-updated and first-seen fields, rejects conflicting clocks, and reports unreconciled new events without imputing them. It does not alter the append-only event ledger or the reconciliation sidecar.

## 6. CI results and reproducible artifacts

- [Phase 403 PR validation — Run 46337634019](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46337634019): success; 125 offline tests passed; offline crosswalk assertions passed; no live SEC capture ran on the PR event.
- [Phase 476 PR regression — Run 46337633930](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46337633930): success.
- Phase 727 audit artifact: [15341181005](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46337634019/artifacts/15341181005).
- Updated Phase 525 crosswalk artifact: [15340851788](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46337634019/artifacts/15340851788).

Phase 727 source SHA-256 values recorded by the artifact:

- `events.csv`: `bf85616e964e81cda377c44e1c4211afdcc187461e9c09d6e4278765f23fc439`
- `acceptance_reconciliation.csv`: `102d65a1e66cfcf55851db38c29ec4caaa36b15b890007f79698128120afafc8`

The updated crosswalk reports 18 proposed-sale matches, zero missing Form 144 acceptance clocks, zero missing Form 4 acceptance clocks, zero unresolved acceptance-clock rows, and zero signal-eligible matches. The 1,031 recoveries are sale-detail rows, not unique accessions. Seven Form 4 sale accessions still lack a verified single-owner sidecar; three transaction-reuse groups remain quarantined.

## 7. Research disposition



- New signals promoted: 0.
- Incremental alpha demonstrated: none.
- Returns or price data inspected: no.
- New event study / OOS / bootstrap / LOO: 0.
- Holdout used: no.
- Baseline, universe, parameters, exposure, or costs changed: no.
- FINRA rights hold: unchanged.
- Vendor contact or data purchase: no.
- Data budget: USD 0.

`F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.

## Integration

PR [#293](https://github.com/jafelix81/NuevaEstrategia/pull/293) was merged into `main` on 2026-11-30. Merge commit: `4c8f4b5cae3d7beb0b453af90f7e9fc10c93761e`. The main research snapshot now points to Phase 727.
