# Smart Money Research — repository and 13F branch audit

**Audit cutoff:** 2026-12-02 08:08 UTC  
**Default branch HEAD:** `d86d59426ebc16f389799e2c73366177b88b4b59`

## Actions and current execution state

- GitHub Actions reports 9,420 total workflow runs. The latest 100-run page contains **0 queued / 0 in-progress** runs. Newest run [46778950488](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46778950488), attempt 2, completed successfully.
- Form 144 run 46778950488: `live-capture` and `offline-regression` both passed. The capture appended 351 feed observations, including 316 new bounded Form 144 accessions; all 316 XML documents parsed with zero parse/hash failures. It added 2,026 structured sale-detail rows and 350 acceptance reconciliations. The ledger totals 1,581 accessions and 10,044 structured detail rows. Public availability certified = 0; signal eligible = 0. Artifacts 15559720939 and 15560070542 are retained.
- Phase 780 final run [46778743510](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46778743510): offline regression passed 16/16; live-source-pilot was intentionally skipped. No fresh ETFIQ capture or market-price test occurred.
- Phase 774 / 13F run [46695947207](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46695947207): two offline regression jobs and the live six-filing source reconciliation succeeded. All six source hashes and ordered row sets reproduced, but exact cover/table value matches = 0 and value-weight promotions = 0. Artifact 15512903449 retained.
- Phase 768 / 13F run [46673559257](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46673559257): offline regression, 154,933-row canonical content-hash audit, 28,549/28,549 final-position join, seven-quarantine review, and sole-discretion aggregation all passed. The two aggregation views represent 3,495 raw lines as 3,436 exact keys. No raw rows were deleted or promoted; public availability and signal eligibility remain zero. Artifacts 15502151406 and 15501876887 retained.
- Phase 777 final independent-alpha harness [46726063952](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46726063952) passed its 37 deterministic offline tests. No market data or backtest was involved.

## PR and branch integrity

- Open PR search reports **106** open PRs. The first 100 PR records were inspected; no merge or closure was made.
- The first five branch-list pages (500 branch names) were inspected. One literal placeholder branch named `${GITHUB_REF_NAME}` exists; it was left untouched. No branch pruning was attempted.
- The repository contains 149 workflow files under `.github/workflows`.
- The 13F stack is materially stale relative to main (82 commits behind) and is not safe to merge as-is. GitHub compare results against main:
  - PR #332 / Phase 765: 12 ahead, 82 behind; mergeability unknown.
  - PR #333 / Phase 766: 27 ahead, 82 behind; mergeable state unstable.
  - PR #334 / Phase 767: 49 ahead, 82 behind; mergeable state unstable.
  - PR #335 / Phase 768–772: 84 ahead, 82 behind; mergeable state unstable.
  - PR #338 / Phase 774: 20 ahead, 82 behind; mergeable state unstable.
- PRs #332–#338 have no submitted reviews. PRs #339–#341 remain draft independent-alpha code gates; #342 remains draft and its latest offline suite passed 16/16; #343 remains a two-file draft observational coordinator with read-only `actions` / `contents` permissions, no dispatch capability, no vendor requests and no review. PR #343 has not been run and is not a second research worker.
- No rebase, branch update, merge, force-push, workflow dispatch or branch deletion was attempted. The 13F stack must be refreshed and retested in dependency order before any integration; the six value-weight cases remain quarantined.

## Short Flow and retention

- The latest Short Flow report remains dated 2026-12-01: last prospective trade date 2026-11-27, 327/335 symbols, duplicate BCPC/TPC groups quarantined, zero signal-eligible observations. FINRA direct-CDN collection remains paused under the rights hold. No new Short Flow evidence was integrated.
- Legacy artifacts remain unexpired: FINRA Phase 20C artifact 12562171831 (145,921,861 bytes; expiry 2027-01-22) and ETFIQ artifacts 15546194075 / 15548033662 (about 1.13 MB each; expiry 2027-03-01). Their prior retention/rights review remains an owner action; no delete-artifact operation is available through the current GitHub connection.

## Disposition

- Do not merge the stale 13F stack until it is refreshed, dependency order is preserved, conflicts are resolved, and tests are rerun on the refreshed heads.
- No new admissible price/terminal-return panel, alpha test, net economic edge, bootstrap/LOO result or independent OOS evidence was found.
- Phase 499 remains the controlling MOM120 rejection; Phase 426 is not reused as a fresh holdout. F80 remains optional; production and portfolio are unchanged. Paid-data spend remains USD 0.
- The single global maturity score remains **15.0%**. This repository audit does not change any scored evidence gate.
