# Smart Money Research execution audit — 2026-12-24 13:38 UTC

## Scope and repository state
- Re-read `research/SMART_MONEY_RESEARCH_CONTROL_CENTER.md` first and reviewed the required 2026-12-01 cross-chat audit.
- Default branch: `main`, HEAD `9fc142ac4e0b431ac76e1af9351ddbf452032a69` at the time of branch inspection.
- Queried the latest 100 GitHub Actions runs: 100 returned, zero queued/in-progress/waiting/requested. No workflow was dispatched or duplicated.
- Relevant open drafts remain: PR #339 (Phase 775; 12 ahead / 608 behind main), PR #348 (Phase 785 Market History; 10 ahead / 307 behind), PR #351 (Phase 787 ETFIQ; 18 ahead / 239 behind). All remain unmerged. The old #339 branch is not the canonical implementation; the current Phase 775 gate module and test file are present on main.
- No new Short Flow evidence was verified in this run; the stream remains owned by its separate monitor and no independent progress measure was created.

## Latest verified Actions evidence
- **Form 144 — run 51570450748:** both live-capture and offline-regression jobs succeeded; 125 tests passed. The Form 144 feed added zero entries; Form 144/A added one feed entry but no new unique accession. The event/structured ledger remains 3,909 / 3,909; 3,717 research-observation eligible; 1,682 with formal plan dates; 1,612 both plan-date and research-observation eligible. Public availability certified = 0; signal eligible = 0. Acceptance reconciliation covers all 3,909 events with zero unresolved clocks. Descriptive Form 144/Form 4 crosswalk: 38 proposed-sale matches; 16 multi-owner and 10 transaction-reuse cases remain quarantined. Artifacts were inspected: 7 compact artifacts, all retained/unexpired at capture.
- **Form 4 — run 51566488069:** both jobs succeeded; 92 offline tests passed. Five new feed accessions were captured; ten accessions were parsed with zero parse errors. Research-observation eligible = 0; signal eligible = 0; public availability certified = 0. Artifact 17759508145 (9,400 bytes) retained.
- **13F — run 51539937274:** both jobs succeeded; 37 offline tests passed. All four feed snapshots completed; zero new accessions and no holdings download or signal.
- **CFTC TFF — run 51494294014:** prospective capture succeeded and uploaded its audit summary. No new economic result was reported.
- **ETFIQ Phase 787 — run 51536804026:** both jobs succeeded; 17/17 offline tests passed; immutable evidence artifact 17747233347 (1,104,381 bytes) retained. It captured 1,241 valid daily stock ETFs and positive-flow breadth 0.1353747. Flow as-of 2026-12-21 was two completed XNYS sessions old at capture (last completed session 2026-12-23), so the signal was correctly rejected. SPY/SH TRI was current through 2026-12-22. Only one paired outcome is complete; the strategy and momentum comparator both held SH, paired net excess 0.00 bps. Sample remains insufficient.

## Fresh Market History source re-check (public documentation, 2026-12-24)
- Current public dataset page reports 20.9K US stock/ETF symbols, first bar 2016-01-01 and newest bar 2026-12-23; inactive/delisted names are included, but departed companies missed by the catalogue are still being added in nightly backfills. This improves the source's potential breadth but does not certify complete historical universe coverage.
- The no-key route offers newest 100 daily bars or a requested daily range within the last two years, one request per address every 30 seconds. A free account can receive a monthly allowance for 1h-and-longer bars over full history; multi-ticker/bulk historical queries require an API key. No account, key, paid query, vendor contact or purchase was made.
- The free universe endpoint can list every instrument with listed history intersecting a requested window, including delisted companies and reused-ticker predecessors. However, the provider's ongoing departed-name backfill means a current universe response is not yet a certified complete historical snapshot. Counting export bars with `bars=1` requires an account; the uncounted universe list is free.
- The corrections log is machine-readable and includes `published_at`, affected ticker/range, change type and changed fields. Its documentation explicitly says bars may be added/replaced after first publication and recommends overlapping polls. This provides a useful prospective revision clock if the project captures first receipt, immutable response hashes and each correction vintage; it does not reconstruct historical first-seen values for dates before the collector began.
- The public changelog and coverage pages confirm the latest corrections and catalogue/backfill limitations. Market History remains **conditional for a narrow prospective pilot**, not admitted for retrospective broad-stock alpha or a survivor-free historical holdout. No data was fetched or admitted in this run.
- Important methodology note for the preregistered volatility-target candidate: current `assert_matched_exposure` requires identical gross/net exposure on every date. That is stricter than a conventional volatility-target versus constant-weight market benchmark and would make the intended strategy comparison degenerate or impossible. Before any economic run, preregister a valid comparison (same dates, risk/leverage cap, per-side cost schedule and turnover accounting; candidate versus constant-weight benchmark normalized to the same average gross/net exposure) and add explicit tests. Do not silently weaken the existing gate or run an unregistered comparison.

## Disposition
- Current-main Phase 775 implementation is present, including bitemporal return vintages and explicit session-close/known-at/supersession/source-hash controls. No new CI run for the current main head and no market-data/economic test was performed. The latest exact historical Phase 777 result remains 38/38 at its then-current head; do not misstate it as a new current-main run.
- Phase 785 remains draft and implementation-only; no live source capture. Phase 787 is already operating from main; its stale PR need not be merged.
- Phase 499 remains the controlling MOM120 standalone rejection; Phase 426 is not a fresh holdout. Phase 29 remains inadmissible. No candidate has demonstrated incremental statistical alpha, net economic edge, bootstrap/LOO promotion or independent chronological OOS.
- No strategy, F80, universe, production, portfolio, capital or exposure change. Paid-data spend USD 0.
- Global maturity remains **15.0%**; no gate score changed. The fresh Market History review improves prospective source feasibility only and is not an economic milestone.

## Sources checked
- Market History coverage: https://getmarkethistory.com/data/stocks/us/
- Market History free historical daily limits: https://getmarkethistory.com/docs/guides/historical-stock-market-data/
- Market History free universe route and account-dependent bar counting: https://getmarkethistory.com/docs/exports/
- Market History correction vintages: https://getmarkethistory.com/docs/reliability/
- Market History current changelog: https://getmarkethistory.com/docs/changelog
