# Smart Money Research state addendum — Phase 713 (2026-11-29)

## Scope
Phase 713 adds a clean-mainline, six-quarter sample audit for the SEC Insider Transactions bulk archives. It is separate from the older stacked PR #14 chain and does not import that branch.

## Source sample
2006Q1, 2012Q1, 2023Q1, 2023Q2, 2025Q3 and 2026Q3. The sample brackets the earliest archive, the Phase 271 reproduction anchors, the 2023-04-01 Form 4/5 checkbox compliance boundary, the July 2025 AFF10B5ONE archive update, and the latest SEC-listed quarter.

## Controls
- Only aggregate metadata, hashes and row counts are retained.
- No raw insider transactions, original filing XML or personal owner details are committed.
- No transaction-to-owner many-to-many join.
- P means open-market OR private purchase; no venue/intent assumption.
- Missing AFF10B5ONE remains unknown.
- Form 4/A is not treated as a new trade.
- Exact ticker overlap with the static 335 list is not historical F80 membership.
- No acceptance/first-public-receipt clock, security-class identity, returns, alpha, OOS, bootstrap, LOO or holdout admission.
- F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen; data spend USD 0.

## Repository integration gate
This work is on a clean branch based on current main. It must not be combined with PR #280's 43-commit/8-commit-diverged Phase 707–711 chain. PR #280 remains draft: Phase 712 has superseded its older-quarter report-period Official List gate for filing-date eligibility, but the residual Pacer identity cohort and cross-filer N-PORT evidence still require independent adjudication.

See the Phase 713 report and machine-readable Actions artifact for the live six-quarter result.
