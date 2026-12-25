# Smart Money Research execution audit — 2026-12-25 05:38 UTC

## Required reads and repository state
- Read `research/SMART_MONEY_RESEARCH_CONTROL_CENTER.md` first, then `research/SMART_MONEY_RESEARCH_CROSS_CHAT_AUDIT_2026-12-01.md`.
- Default branch `main` observed at `e77768bd5c216c974f1ae6c3bded59dac7614c9e`.
- Current GitHub Actions status queries: **0 in progress, 0 queued**.
- Latest coordinator dry run [51703447774](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51703447774) completed successfully; job log explicitly says it observed zero other queued/in-progress runs and dispatched zero workflows.
- No duplicate research workflow was started.

## Latest scheduled runs inspected
| Run | Result | Evidence |
|---|---|---|
| [Phase 403 Form 144 — 51716735409](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51716735409) | Both offline and live jobs succeeded | 3,909 accession rows reconciled; 350 acceptance timestamps recovered; unresolved acceptance clocks 0; **0 new accessions**, public-availability certified 0, signal-eligible 0. |
| [Phase 476 Form 4 — 51714942066](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51714942066) | Both jobs succeeded; 92 offline tests passed | Both Form 4 feeds successful; **0 new accessions/events**; research-observation and signal-eligible rows 0. |
| [Phase 384 CFTC TFF — 51710945957](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51710945957) | Capture job succeeded | Artifact uploaded; this run produced no independently verified new alpha result. |
| [Phase 614 SEC 13F — 51704606737](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51704606737) | Offline and live jobs succeeded | Four feed snapshots complete; **0 new accessions**, 0 metadata-observation eligible, 0 research-observation eligible, 0 signal eligible; no filing XML or holdings downloaded. |

Job steps and decoded logs were inspected. Artifact registries were checked: Phase 403 artifacts include IDs 17821811621 (19,323 bytes; SHA-256 `7fc72acbfb902833285a545f97b5486d28af846d58ea1314c0a3a804247c21ee`), 17821776581, 17821487868, 17821413048, 17821157688, 17820579419 and 17820499449. Phase 476 artifact 17820901194; CFTC artifact 17818398514; 13F artifact 17816322282. All were listed as unexpired. Coordinator dry-run had no artifact.

## PRs, branches and relevant research
- Open PR first page reviewed: #356 (Phase 790 universe census), #354 (Phase 789 no-key capture), #348 (Phase 785 Market History PIT pilot), #339–#341 (independent-alpha/PIT harness), #342 (ETFIQ feasibility), #351 (stale scheduling proposal), plus legacy SEC/13F drafts. No PR was merged or modified.
- Branch first page reviewed, including `main`, Market History branches, Phase 775/776/777 integration branches and legacy research branches. Listing is paginated; no exhaustive branch-count claim is made.
- Re-read Phase 775/776/777, Phase 783, Market History vintage-semantics and PIT-source audits, and the prior 2026-12-24 22:38 UTC execution audit.
- Phase 775 remains a deterministic harness, not a market-data result. Phase 776/777 add material vintage-clock and strict PIT fixes; no candidate is tested or selected. Phase 499 remains the controlling MOM120 standalone rejection; Phase 426 is not a fresh holdout.
- No Short Flow evidence was independently verified in this run; none was integrated.

## Market History free allowance — corrected scope
Official docs checked 2026-12-25:
- Pricing/quickstart: a free account (Google/GitHub sign-in; no card) receives **250,000 bars per month**, for full-history requests at **1h and longer**, with a 10-requests/minute limit. It requires an API key; anonymous daily preview remains limited to the latest two years. See [pricing](https://getmarkethistory.com/), [quickstart](https://getmarkethistory.com/docs/quickstart), [limits](https://getmarkethistory.com/docs/limits), and [bars guide](https://getmarkethistory.com/docs/bars/).
- The allowance is a shared bar budget, not 250,000 bars per ticker. At daily frequency, 250,000 rows correspond to at most about 992 ticker-years at 252 sessions/year, before overlap/retries/corporate-action and correction capture. It cannot provide a complete ~20,866-instrument historical daily panel; any future free-account test must be a preregistered, stratified cohort.
- Terms allow internal research/backtesting and derived results, but raw data may not be redistributed. Do not put raw licensed bars in this public repository or public Actions artifacts. See [terms](https://getmarkethistory.com/docs/terms) and [data-use summary](https://getmarkethistory.com/docs/can-i).
- The source still does not provide a complete immutable historical first-publication ledger, complete departed-name coverage, or terminal delisting proceeds. A present-day price response plus correction log is not automatically a reconstructible PIT panel.
- No account/key, API request, vendor contact, or paid data was used. No paid spend is authorized. An authenticated pilot is blocked until the user creates a free account and configures `MARKET_HISTORY_KEY` as a GitHub Actions secret. Do not send the key in chat. This human action does not authorize any paid plan or purchase.

## Decision and next gate
- No alpha/economic/OOS result, no source admission, no signal eligibility, no F80/strategy/production/capital/exposure change.
- Do not create more data-engineering phases for their own sake. Once the free key is configured, first run a single bounded allowance/row-cost estimate and a tiny stratified cohort pilot; preserve licensed raw data privately with immutable hashes/receipt clocks. Stop if the correction-vintage and terminal-return gates cannot be met.
- Keep the preregistered Phase 775 candidates NOT TESTED until a lawful PIT panel exists.
- **Global maturity remains 15.0%**. Statistical edge, net economic edge and independent chronological OOS remain 0. No progress-score change is justified.
- Paid-data spend: USD 0.
