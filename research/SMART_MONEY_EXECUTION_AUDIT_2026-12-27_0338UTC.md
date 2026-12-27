# Smart Money Research execution audit — 2026-12-27 03:38 UTC

## Scope and repository state
- Read `research/SMART_MONEY_RESEARCH_CONTROL_CENTER.md` first and then `research/SMART_MONEY_RESEARCH_CROSS_CHAT_AUDIT_2026-12-01.md`.
- Reconciled the latest default-branch commit history (latest visible research commits: control-center/audit at 00:39 UTC and Form 144 append-only capture at 00:09 UTC), current open PR search (100 most recently updated), and two pages of branches (200 entries). No PR was merged or branch modified.
- The GitHub connector available in this run exposes per-commit workflow-run lookup, but not a repository-wide latest-runs listing. The latest 30-run inventory and coordinator dry-run evidence remain the last complete run-level inventory in the control center (00:08 UTC); this run's per-commit lookup for the latest control-center commit returned no associated push-event runs. Therefore I do not claim a fresh repository-wide queued/in-progress count or new job/artifact inspection.
- Short Flow was not run or duplicated; no new Short Flow evidence was integrated.

## Market History — exact universe-count gate confirmed
- Re-read the latest PR #356 conversation, including the 2026-12-27 02:40 UTC methodology comment, and checked the provider's current API reference and Exports guide on 2026-12-27.
- Phase 790's existing 20,866 rows remain a paginated catalogue/listing census. Its request omits `bars=1`, so it does not prove that all 20,866 instruments have daily bars in the specified interval. The manifest's stronger wording is unsupported by the request; preserve the captured evidence but do not promote it.
- Current provider docs confirm that `bars=1` is the exact per-instrument count mode: it filters out instruments with no bar in the requested window, returns each count and an export-cost estimate, and is limited to 1,000 instruments per page. Counting itself consumes no bars, but requires an authenticated account/key; without one the endpoint returns 401. Do not call a bars export or any billed data route.
- A corrected exact-count pass therefore requires the user-side free account/key and GitHub Actions secret `MARKET_HISTORY_KEY`. No account was created, no secret changed, no paid endpoint called, and no purchase made. PR #356 remains draft; no merge or rerun initiated.
- Official current references: [API reference](https://getmarkethistory.com/docs/api/reference), [Exports / universe semantics](https://getmarkethistory.com/docs/exports/), [Quickstart](https://getmarkethistory.com/docs/quickstart). Search results were retrieved 2026-12-27.

## ETFIQ Phase 787 code reconciliation
- Fetched the current `main` source `research/phase787_etfiq_flow_breadth.py` (blob SHA `d55484dd7d71d75d5af09199a9d4a867f14ca878`).
- The helper `latest_source_receipt_at()` and `run_live()` both include all four frozen input receipt clocks: flow, coverage index, SPY TRI and SH TRI. `signal_known_at` is computed from all four before selecting the first XNYS close strictly after receipt. This resolves the previously reported omission of `index_meta` on current main. The control center's prior note records the corresponding regression boundary test; no additional patch or duplicate workflow is warranted.
- This remains a prospective ETF-only pilot with too few independent completed outcomes for inference. No alpha or promotion.

## Research disposition
- Global evidence score remains **15.0%**. No source/PIT, statistical-edge, net-economic-edge or independent-OOS gate changed.
- Phase 499 remains the controlling MOM120 standalone rejection; Phase 426 is not a fresh holdout; F80 remains optional.
- Reuse existing Phase 785/789/790 work. Do not start another catalogue or source-engineering workflow. The only human prerequisite for the exact Market History universe count is provisioning a free API key and adding `MARKET_HISTORY_KEY` to repository Actions secrets.
- No strategy, production, capital, exposure or parameter change. Paid-data spend: USD 0.
