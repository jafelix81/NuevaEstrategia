# Smart Money Research state addendum — Phase 727

**Date:** 2026-11-30  
**Phase:** 727 — Form 144 acceptance-clock reconciliation sidecar audit  
**Status:** implementation on a draft branch; CI validation pending.

## Finding

The Form 144 event ledger contains 1,104 accessions. Its separate acceptance-reconciliation sidecar contains the same 1,104 accessions and 1,104 SEC filing-detail-index acceptance timestamps. However, 350 event-ledger rows have blank `submission_acceptance_utc` fields. All 350 are recoverable from the sidecar; the other 754 populated event-ledger values match exactly. No acceptance, feed-updated, or first-seen timestamp conflicts were found.

The previous Phase 525 committed-ledger crosswalk had 18 proposed-sale matches, two missing Form 144 acceptance clocks, and two unresolved acceptance-clock rows. The two clocks were already available in the reconciliation sidecar.

## Repair

Phase 525 now reads the acceptance-reconciliation sidecar as a separate derived input, validates duplicate/conflicting accessions, and records the acceptance source, reconciliation run ID, recovery flag, and public-availability certification in each crosswalk row. The raw append-only event ledger and the sidecar are not modified.

A new Phase 727 audit checks all 1,104 event/reconciliation pairs, source hashes, timezone-aware timestamps, first-seen upper bounds, and conservative flags. New events without a reconciliation record remain unresolved rather than being imputed.

## Timing caveat

Acceptance-to-first-seen upper-bound median is 4.79 hours across 1,104 records. The bounded-poll cohort has a 4.69-hour median and a 28.15-hour maximum. The overall 45.18-hour maximum is an initial-baseline row without a lower bound. These are collector receipt upper bounds, not SEC publication latency or exact public availability.

## Controls

- Public availability certified: 0.
- Signal eligible: 0.
- Alpha or return testing: not run.
- OOS / bootstrap / LOO: not run.
- Holdout: unopened.
- Vendor contact / data purchase: none; USD 0.
- `F80_TOP20_PARTIAL50_BASELINE_C20`: frozen.

Phase 727 is a data-integrity repair only. No insider signal is promoted.
