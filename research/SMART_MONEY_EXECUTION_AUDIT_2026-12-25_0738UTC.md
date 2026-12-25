# Smart Money Research execution audit — 2026-12-25 07:38 UTC

## Required reads and repository state
- Read research/SMART_MONEY_RESEARCH_CONTROL_CENTER.md first, then research/SMART_MONEY_RESEARCH_CROSS_CHAT_AUDIT_2026-12-01.md.
- Current Actions status queries: 0 in progress, 0 queued.
- Coordinator dry run [51703447774](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51703447774) completed successfully; its job log confirms zero other queued/in-progress runs and zero dispatches.

## Latest scheduled workflows inspected
| Run | Jobs / result | Relevant log findings | Artifacts |
|---|---|---|---|
| [Form 144 — 51716735409](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51716735409) | Offline regression + live capture successful | 3,909 reconciliation rows; 0 unresolved acceptance clocks; 40 proposed-sale crosswalk matches (37 Form 4 accessions); 20 multi-owner accessions quarantined; 36 Form 4 sale accessions without single-owner identity; public-availability-certified events 0; signal-eligible matches 0. | Seven unexpired artifacts; principal artifact 17821811621 (19,323 bytes; SHA-256 7fc72acbfb902833285a545f97b5486d28af846d58ea1314c0a3a804247c21ee). |
| [Form 4 — 51714942066](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51714942066) | Offline regression + live capture successful | Live poll: 0 new accessions/events; public availability certified 0; research-observation eligible 0; signal eligible 0. Offline fixtures with synthetic new-event examples are not live evidence. | One unexpired artifact 17820901194 (9,631 bytes). |
| [CFTC TFF — 51710945957](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51710945957) | Capture successful; 17 deterministic tests passed | 3,067 historical rows; historical signal-eligible rows 0; alpha test not authorized. | One unexpired compact audit artifact 17818398514 (1,108 bytes). |
| [13F — 51704606737](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51704606737) | Offline regression + live capture successful | Four feed snapshots complete; live new accessions 0; metadata-observation eligible 0; research-observation eligible 0; signal eligible 0; holdings not downloaded. | One unexpired compact artifact 17816322282 (845 bytes). |
| [Coordinator — 51703447774](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51703447774) | Dry run successful | Explicit log: 0 other queued/in-progress workflows; 0 research workflows dispatched. | No artifact expected. |

Job steps, logs, and artifact registries (names, sizes, IDs, expiry status) were inspected. Artifacts remain available; no raw SEC/CFTC payload was newly promoted into research or signal eligibility.

## Branches, PRs and research-code review
- Open PR inventory reviewed. Material open drafts include #356 (Market History universe census), #354 (no-key endpoint smoke test), #348 (Market History PIT/vintage pilot), #339–#341 (independent-alpha and PIT gates), #342 (ETFIQ source feasibility), #351 (stale ETFIQ scheduling proposal), and legacy SEC/13F source-lineage drafts. No PR was merged, closed, or modified.
- Branch search returned a paginated first page (100 branches; cursor present); no exhaustive branch count is claimed.
- Re-read Phase 775 implementation/tests and Phase 777 addendum. Current-main Phase 775 module contains explicit turnover-based cost application: cost_return = turnover * cost_bps_per_side / 10000, deducted from gross return to produce net return. Synthetic tests cover one-way turnover, matched per-side costs and invalid inputs. Phase 775 PR branch file/blob hashes differ from main, so its divergent draft is not treated as a clean promotion; PR #339 remains draft. Phase 776/777 branches remain stacked drafts. No market data or economic experiment was run.
- Phase 499 remains the controlling MOM120 standalone rejection; Phase 426 is not a fresh holdout. No Short Flow finding was independently verified for integration.

## Public source check — Market History (2026-12-25)
- Official pricing page still lists a $0 account with 250,000 bars/month, full history at 1h and longer, and 10 requests/minute; free account requires Google/GitHub sign-in and an API key. See https://getmarkethistory.com/ and https://getmarkethistory.com/docs/quickstart.
- The 250K allowance is shared across tickers/datasets, not per ticker. Daily anonymous preview remains limited to two years; finer-than-hourly data requires bought bars. See https://getmarkethistory.com/docs/limits and https://getmarkethistory.com/docs/bars/.
- Terms permit internal research/backtesting and derived outputs, but prohibit raw-data redistribution. See https://getmarkethistory.com/docs/terms and https://getmarkethistory.com/docs/can-i.
- No API key is available to this execution context; no authenticated request, account creation, purchase, vendor contact or paid access occurred. Even with a free key, allowance size and incomplete correction-vintage / departed-name / terminal-return lineage remain admission gates. The next pilot remains blocked until the user configures MARKET_HISTORY_KEY as a GitHub Actions secret; the key must not be sent in chat. No paid spend is authorized.

## Decision
- No new signal eligibility, statistical alpha, net economic edge, or independent chronological OOS evidence.
- Form 144 descriptive crosswalk increased to 40 matches, but remains descriptive only; this is not a predictive result.
- Do not start more data-engineering phases or dispatch overlapping workflows. Wait for the required free API key before a single bounded, preregistered cohort cost/coverage pilot; stop if vintage and terminal-return gates fail.
- Keep all Phase 775 candidate hypotheses NOT TESTED. Phase 499 rejection and 2024-01-01–2026-12-01 embargo remain unchanged.
- Global maturity remains 15.0%; statistical edge, net economics and independent OOS remain at zero. No F80, strategy, production, capital or exposure change. Paid-data spend USD 0.