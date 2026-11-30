# Phase 746 — first live attempt and estimator hardening addendum

**Date:** 2026-11-30  
**Scope:** audit of the first live primary-source adjudication attempt and conservative statistical/diagnostic corrections. The preregistered sample, seed, population frame, role allocations and estimand are unchanged.

## First live attempt

- Push run [46443047271](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46443047271), commit `5999dcdd0e7f1e21ed1a9468aabb3c8b4b713f71`.
- The 83 quarterly archives passed the frozen Phase 714 hash and core-integrity checks.
- The preregistered accession-level sample contained 620 filings: 300 positive lexical candidates and 320 controls.
- Original SEC submissions were retrieved and parsed for all 620 sampled accessions; there were zero fetch/parse failures.
- Exact bulk/primary reconciliation succeeded for 617/620 filings. Three filings were quarantined, not silently relabeled:
  - `0001477932-22-004087`
  - `0001477932-23-002361`
  - `0000769993-13-000313`
- The run failed closed at `bulk_primary_mismatch_quarantine_present`. This is an acceptance failure, not evidence that the three discrepancies are source errors; component-level causes were not recorded in the first attempt.
- The workflow's upload step found no manifest because the program applied the acceptance validator before writing the completed result. Consequently, no artifact was produced. No sampled result was promoted or treated as a population estimate.

## Corrective changes

1. Added privacy-safe, component-level reconciliation flags for P/A row count, transaction-date set, transaction-field/footnote pairs, footnote hashes, row-bucket counts, filing bucket and issuer CIK. Quarantine logs now identify only the failed component names and accession, not raw text or owner information.
2. Changed the stratified finite-population variance bound. The previous implementation considered only the all-missing-negative and all-missing-positive endpoints. Because binary sample variance can be largest at an interior assignment, the revised calculation maximizes within-stratum variance over every feasible integer positive count between the observed-positive lower bound and the missing-positive upper bound. The 95% interval uses this maximum variance with the preregistered normal approximation and finite-population correction.
3. The complete metadata manifest is now written before acceptance validation. A failed acceptance gate therefore remains a failed run but can still preserve its auditable, metadata-only result artifact.
4. The zero-quarantine acceptance criterion remains unchanged. No mismatches are waived or force-corrected.

## Regression and live rerun status at addendum creation

- Phase 734 source-audit regression: [run 46456189444](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46456189444), success; 81 tests passed, including component-level reconciliation tests.
- Phase 746 live rerun: [run 46456174940](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46456174940), active at addendum creation; offline regression succeeded and live primary-source adjudication was running. This run checks out the code commit containing the diagnostic and estimator changes.
- Phase 746 PR regression for the final branch head is separately tracked; no merge is authorized until its checks and the live artifact are reviewed.

## Guardrails

This phase remains source-semantic validation only. No prices, returns, event study, OOS, bootstrap, LOO or holdout were accessed. No insider discretion, actual exchange execution, informed status or transaction-owner attribution is inferred. No paid data was purchased. Production and portfolio settings are unchanged. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.
