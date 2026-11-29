# Smart Money Research state addendum — Phase 697 (2026-11-28)

- Found and corrected an official-schema incompatibility in the Phase 696 SEC 13F group graph: SEC's published OTHERMANAGER2.tsv schema has five fields and does not include CRDNUMBER or SEC_FILENUMBER. These fields are now optional enrichments.
- Made per-row INFOTABLE link retention opt-in; default graph processing uses counters and bounded examples so full-quarter files can be streamed without materializing millions of link dictionaries.
- Added four regressions to the existing 16 Phase 696 tests. CI is pending; do not claim validation until the PR workflow completes.
- Preflight: 8,439 Actions runs; latest 100 = 84 success / 12 failure / 4 cancelled; 0 in-progress / 0 queued; 430 branches; 86 open PRs.
- SEC 13F feed polling run 46084129349 succeeded, but the current first-seen ledger still lacks accepted-at timestamps and certified public-availability intervals. All current observations remain signal-ineligible.
- Latest 13D/G live-sample job remains skipped; Phase 616's 44-header sample still needs a one-time workflow dispatch by a repository maintainer.
- No live SEC request, full-quarter download, paid data, signal, return/OOS, bootstrap, LOO or holdout test was run. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen; data spend USD 0.

## Post-merge verification

- PR #270 merged on 2026-11-29 03:04:30 UTC as `9bc678c623b2fb0ae85886b1674e4fa7b63d8268`.
- Phase 696 regression run 46218628869 passed 20/20; artifact 15292992867, ZIP SHA-256 `72f2c50a41c835d6bd9b2b9cdd8655668a71bb25eee91bec13508a31028341b2`.
- Phase 460 and Phase 461 regressions passed 16/16 and 21/21 respectively. All checks were offline-only.
