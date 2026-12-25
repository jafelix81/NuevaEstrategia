# Smart Money Research execution audit — 2026-12-24 22:38 UTC

## Required reads and repository check
Read the canonical Control Center first, then `SMART_MONEY_RESEARCH_CROSS_CHAT_AUDIT_2026-12-01.md` and the prior Phase 790 audit. Main checkout SHA observed in the latest scheduled capture: `1c289a770f84c66f5685277c26e11caa2325aca8`.

- Coordinator dry run [51669678759](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51669678759) completed successfully at 21:25 UTC. Its repository-wide queued/in-progress query returned zero other active/queued runs; no workflows were dispatched.
- Scheduled SEC 13F run [51670762880](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51670762880) completed both jobs successfully at 21:33 UTC. Offline regression: 37/37. Live capture: all four Atom feeds complete, 33 accession observations, zero cross-feed duplicates, zero new accessions, no holdings rows downloaded, no transaction rows persisted. HR feeds had six and 25 candidate entries but zero new accessions; both NT feeds were complete empty snapshots. Artifact [17801678809](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51670762880/artifacts/17801678809), 847 bytes, SHA-256 `c64ab7a8885107e85b1277b45a2c4c65f796a8d1918d1edf5b6c0f4352ede791`.
- No new filing, public-availability certification, research/signal eligibility, return, or alpha result.
- PRs #356/#354 remain source-discovery drafts; #348 remains no-key vintage feasibility; #339–#341 remain offline independent-alpha harness gates; #342 ETFIQ feasibility; #351 old scheduling proposal; #1 legacy Phase 29. No PR/branch changed. Branch listing is paginated (200 names observed across two pages; another cursor remains), so no exhaustive branch claim.
- Connector lacks repository-wide latest completed-run listing in this execution; current active/queued state was checked through the coordinator workflow, and the two latest known scheduled runs were inspected directly (jobs, steps, logs, artifacts).

## New public-source route: Market History free allowance
Official documentation checked on 2026-12-24:
- [Quickstart](https://getmarkethistory.com/docs/quickstart) and [pricing](https://getmarkethistory.com/) currently state a no-card free account allowance of **250,000 bars/month** for 1h-and-longer full-history bars. Verify the actual allowance in the account dashboard before making any query.
- [Historical stock guide](https://getmarkethistory.com/docs/guides/historical-stock-market-data) and [download guide](https://getmarkethistory.com/docs/guides/download-historical-price-data) confirm anonymous daily bars are limited to the last two years, while full-history/multi-ticker requests use the keyed route.
- [Terms](https://getmarkethistory.com/docs/terms) allow internal research/backtesting and derived signals, but prohibit republishing/redistributing raw Data as a feed, file dump, API or dataset. Do not commit raw licensed bars to a public repo or expose them in public Actions artifacts.
- This creates a potentially useful no-purchase route for a bounded historical daily panel, but not a complete universe: 250,000 rows/month can only cover a stratified subset of 20,866 catalogue names. Correction-vintage replay, first-receipt clocks, durable security identity, corporate actions, terminal delisting outcomes and provider catalogue completeness remain separate gates.
- No account/key created, no API query made, no vendor contacted, and no paid bars/plan purchased. Human action required: create the free no-card account and add its key as GitHub Actions secret `MARKET_HISTORY_KEY`. Do not send the key in chat. This does not authorize any paid purchase.

## Next executable gate after human action
1. Once the secret exists, perform a single bounded cost/row estimate and one small historical daily-bar sample; inspect response headers for actual billing and remaining allowance before any broader pull.
2. Freeze a stratified set sized to the confirmed free allowance. Preserve immutable raw bytes, response headers, UTC receipt intervals, hashes, correction sequence and `symbol_id`; keep raw licensed data private and out of public repo/artifacts.
3. Reconstruct point-in-time price vintages and terminal corporate-action/delisting outcomes before any stock return panel is admitted.
4. Until these gates pass, keep Phase 775 as a harness only. Phase 499 remains the controlling MOM120 rejection; Phase 426 is not a fresh holdout; 2024-01-01–2026-12-01 remains embargoed.

## Maturity and controls
Global maturity remains **15.0%**. The free allowance is an unaccessed source option, not evidence of a validated price panel or alpha. Statistical edge, net economic edge and independent chronological OOS remain zero. No Short Flow result integrated; no paid data, strategy/production/F80/capital/exposure change, or research workflow dispatch.
