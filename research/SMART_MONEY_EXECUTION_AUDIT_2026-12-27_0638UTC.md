# Smart Money Research — Execution audit

**Checked:** 2026-12-27 06:38 UTC  
**Repository:** jafelix81/NuevaEstrategia  
**Disposition:** no strategy or source-admission change; no paid data.

## Repository state

- Read the Control Center first, then the 2026-12-01 cross-chat audit.
- Latest inspected Actions list: 15 runs. Newest Form 144 run [52070007941](https://github.com/jafelix81/NuevaEstrategia/actions/runs/52070007941) is still in progress. Offline-regression passed; live-capture was queued at inspection. Four artifacts were present: Phase 560, 665, 727 and 687. Coordinator dry run [52062618888](https://github.com/jafelix81/NuevaEstrategia/actions/runs/52062618888) succeeded.
- Inspected 50 open PR results and the first 100 branches. #356 and #348 remain open drafts; no PR or branch changed or merged. Job step/artifact metadata inspected; connector did not expose job-log downloads.

## Market History documentation adjudication

- /api/v1/universe without bars=1 is the anonymous/no-key catalogue traversal. It returns instrument identities and listed-history spans, not exact bar counts or proof of a daily bar in the requested window.
- Adding bars=1 performs exact per-instrument counts, pages up to 1,000, and drops instruments without bars in-window. The count consumes no bars but requires a signed-in account/API key; without authentication it returns 401.
- Therefore the API reference's “Free” descriptor means no bar balance is consumed, not anonymous access. Quickstart confirms account/key creation and the free-account allowance; no paid plan is needed for a bounded pilot.

Sources checked: [API reference](https://getmarkethistory.com/docs/api/reference), [Exports](https://getmarkethistory.com/docs/exports), [Quickstart](https://getmarkethistory.com/docs/quickstart), [Changelog](https://getmarkethistory.com/docs/changelog). No direct endpoint request, account creation, key provisioning, export, or billed query was made.

**Disposition:** Phase 790's 20,866 rows remain catalogue-only. Exact daily-bar count still requires authenticated bars=1 pagination, followed by reconciliation to symbol IDs, bar/correction vintages, effective-dated universe membership and terminal delisting outcomes. Market History is not admitted as a complete strict-PIT panel.

## Research evidence

- Form 144 latest offline regression passed; live capture remained queued, so no new live-capture result is claimed.
- ETFIQ Phase 787 still has two prospective signals and one completed outcome. First paired outcome was zero excess because both rules selected SH; the second SH-vs-SPY comparison remains prospective.
- No verified Short Flow finding integrated. Phase 775–777 remains offline harness validation only. Phase 499 remains controlling MOM120 rejection; Phase 426 is not a fresh holdout.

## Progress and controls

**Global project maturity: 15.0% (unchanged).** No source/PIT admission, statistical alpha, net economic edge or independent chronological OOS gate changed. No strategy/production/capital/exposure change. Paid-data spend: USD 0.
