# Smart Money Research execution audit — 2026-12-22 21:38 UTC

## Canonical state
Read the Control Center first and the 2026-12-01 cross-chat audit. Global maturity remains 15.0%; statistical edge, net economic edge and independent chronological OOS remain unpassed.

## Current GitHub Actions inventory
Repository-wide Actions runs endpoint checked at 2026-12-22 21:38 UTC (latest 20). No run was active or queued. Latest:
- Coordinator run 51173109299 (schedule, main, 21:21:48Z): success; job `inspect-active-work` completed successfully. No artifacts.
- Form 4 run 51148382993 (19:24:25Z): offline-regression and live-capture both successful; all listed steps passed.
- 13F run 51151367913 (19:38:25Z): offline-regression and live-capture both successful; all listed steps passed.
- Form 144 run 51120494614 (17:16:06Z): offline-regression and live-capture successful; post-capture audit steps completed, final fail-after-persistence step skipped because no failure condition was met.
- Phase 787 latest known run remains 51002266728 (07:39:03Z): offline-regression and live-capture successful, including append-only evidence commit.
The coordinator is a dry-run inspector, not a research dispatch. No duplicate run was launched. The run inventory is a 20-run window, not a claim about all historical runs.

## ETFIQ public-source update
Fresh web checks on this run show:
- Dedicated daily report remains as-of Dec 18, 2026: +$23.0bn across 2,893 funds.
- Current aggregate flows page now reports +$92.1bn for Dec 14–18 across a fixed 858-fund cohort; this supersedes the earlier +$86.6bn cohort figure in the prior audit.
- The same aggregate page's window table reports 1-day +$29.7bn across 3,802 ETFs, 1-week +$117.9bn across 4,018, and 1-month +$148.2bn across 3,390. Its daily-total series separately displays Dec 18 +$30.2bn and notes that the latest day includes funds whose data span more than one day; do not conflate these measures.
- ETFIQ methodology says daily flow is derived from changes in shares outstanding times prior NAV; 4,105 ETFs have daily flows and 921 additional ETFs have monthly SEC-filed flows as of Dec 18. Flow is demand, not return or investor identity.
Sources checked: https://etfiq.com/flows/daily/ ; https://etfiq.com/flows/ ; https://etfiq.com/methodology/flows ; https://etfiq.com/notes/

These updated values reinforce that the ETFIQ aggregates use different eligible populations and conventions. They do not resolve the Phase 787 986-versus-1,320 category join. Do not change the frozen 1,000-row threshold or retrospectively relabel the Dec 18 observation. A same-vintage identity-level join of categories, coverage index and daily rows remains required.

## PRs and research disposition
Open PR inventory still includes #351 (Phase 787, draft), #349 (CompanyFacts feasibility), #348 (Market History pilot), #342 (ETFIQ pilot), #341/#340/#339 (PIT/cost harness chain), and older SEC drafts. #351 remains draft and its body is stale; Phase 787 is already scheduled on main. No PR was merged or branch modified.

No Short Flow files or Cboe data were fetched; that work remains assigned to its monitor. No paid data, strategy, capital, exposure or production changes.

## Next concrete work
1. Reconcile ETFIQ categories.json, flows/index.json and daily rows by exact stable fund identity and same vintage; account for null categories, duplicates, held/review rows and denominators. Do not infer that the 334-row difference is recoverable until proven.
2. Prioritize an actual admissible price/return panel for the corrected independent-alpha lab. Phase 29 remains invalid until costs are applied and PIT/survivorship defects are fixed; Phase 499 remains the controlling MOM120 rejection; Phase 426 is not a fresh holdout.

No candidate alpha, net-of-cost edge or independent OOS result. Global progress unchanged at 15.0%.
