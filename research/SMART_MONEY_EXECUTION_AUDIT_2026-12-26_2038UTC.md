# Smart Money Research execution audit — 2026-12-26 20:38 UTC

## Scope and repository state
- Read the canonical `research/SMART_MONEY_RESEARCH_CONTROL_CENTER.md` first and reviewed `research/SMART_MONEY_RESEARCH_CROSS_CHAT_AUDIT_2026-12-01.md` before acting.
- Default branch is `main`. Latest observed main commits at audit start: Form 144 capture [e2e50cbb](https://github.com/jafelix81/NuevaEstrategia/commit/e2e50cbb4788d965240600aadda1629cf2e917ec), preceded by the 19:38 UTC control-center/audit commits.
- The latest scheduled workflow run tied to the current pre-capture main head was Form 144 [52004387901](https://github.com/jafelix81/NuevaEstrategia/actions/runs/52004387901), completed successfully. Both jobs passed: offline-regression and live-capture. Seven artifacts were uploaded and remain unexpired; the run committed append-only first-seen ledgers to main. Decoded live-capture and offline logs were inspected.
- The run inventory connector does not expose a repo-wide Actions list endpoint. Commit-scoped schedule/push lookups were used; no active/queued workflow was returned for the inspected current head. No workflow was dispatched or duplicated.
- Current open PR first page (100) and branch pages 1–2 (200 branch names) were inspected. Relevant open drafts: #356 Phase 790 catalogue census; #354 Phase 789 no-key endpoint pilot; #351 Phase 787 ETFIQ; #348 Phase 785 Market History; #339 Phase 775 independent-alpha gates. No PR or branch was merged, closed, or modified. Listings are paginated; the inventories are not represented as complete.
- Short Flow was not run or duplicated. No new Short Flow evidence was verified for integration.

## Fresh SEC Form 144 / Form 4 evidence
Run [52004387901](https://github.com/jafelix81/NuevaEstrategia/actions/runs/52004387901) completed on 2026-12-26 20:30 UTC:
- Form 144 event ledger and acceptance-reconciliation sidecar both contain 3,909 unique accessions; 3,909/3,909 join in both directions.
- 350 acceptance timestamps were recovered; zero remain unresolved. No event/reconciliation duplicates or timestamp conflicts were found.
- First-seen interval states: 3,717 bounded by successive successful polls; 142 initial-baseline rows have no lower bound; 50 rows retain a possible feed-window gap. These remain distinct; no missing lower bounds are imputed.
- Acceptance-to-first-seen upper-bound lag across 3,909 rows: median 4.265 hours; p25 1.912 hours; p75 6.596 hours; max 45.184 hours. This is a poll-receipt upper bound, not exact public dissemination.
- Form 144 ledger includes 14,777 sale events. Crosswalk: 44 proposed-sale rows matched across 41 Form 4 accessions; 21 multi-owner accessions and 10 transaction-reuse cases quarantined; 36 Form 4 accessions lack single-owner identity. No historical F80 membership is verified and intraday execution time is unknown.
- **Public availability certified = 0; signal-eligible accessions/matches = 0.** Form 144 is a notice of proposed sale, not execution confirmation. This remains descriptive lineage/clock work, not a predictive result.
- Artifacts: [Form 144 first-seen capture](https://github.com/jafelix81/NuevaEstrategia/actions/runs/52004387901/artifacts/17934011078), [Phase 727 post-capture acceptance reconciliation](https://github.com/jafelix81/NuevaEstrategia/actions/runs/52004387901/artifacts/17933457553), [Phase 687 offline crosswalk](https://github.com/jafelix81/NuevaEstrategia/actions/runs/52004387901/artifacts/17934165793). All artifacts expire 2027-03-26.

## ETFIQ Phase 787 latest confirmed observation
- Latest confirmed Phase 787 run inspected: [51749829766](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51749829766), with both jobs successful and artifact [17834637496](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51749829766/artifacts/17834637496).
- Flow as-of 2026-12-22 was two XNYS sessions old at capture (last completed session 2026-12-24), so the frozen one-session-age rule rejected it: `FLOW_ASOF_FUTURE_OR_OLDER_THAN_ONE_COMPLETED_SESSION`.
- 1,287 valid stock ETFs; positive-flow breadth 19.1919%; one total signal and one completed outcome. Analysis remains `INSUFFICIENT_INDEPENDENT_OBSERVATIONS`; no inference/promotion.
- Review of current `main` source confirms the earlier index-receipt clock defect has already been corrected in the committed code: `latest_source_receipt_at()` includes flow, coverage-index, SPY TRI and SH TRI receipt timestamps, and regression `test_signal_knowledge_clock_includes_late_index_receipt_across_close` checks an index receipt crossing the session close. This is verified in current `main`; no stale PR merge is needed to obtain that fix.
- Do not interpret the stale 2026-12-22 flow snapshot as a new eligible signal. No newer Phase 787 scheduled run was returned by the commit-scoped Actions lookup for the inspected head; this is not asserted as a permanent missed trigger.

## Current Market History feasibility disposition
Current official provider pages were rechecked on 2026-12-26:
- The detailed coverage page describes the normal `stocks/us` feed as consolidated-tape minute data, while a separate IEX feed has materially different coverage; it reports live stored-timeframe counts that conflict with the product headline. The US-stock guide/product page also contain different counts and describe departed-name backfill as ongoing. Preserve this as an unresolved source-documentation/census discrepancy; do not call Phase 790's 20,866 rows a completed daily-return universe.
- Inactive/delisted tickers are retained and reused symbols can be split into security-specific keys, but the provider says some departed names were still being added. This is promising coverage, not proof of a complete survivorship-free historical security master.
- Free no-key daily bars are limited to one ticker, last two years, one dated request per address every 30 seconds. A free account provides a monthly allowance for 1h and longer (including daily); bulk queries require a key. Corrections are published with `published_at`, but correction entries do not carry the superseded old values. Immutable raw captures plus correction IDs/receipt clocks can build prospective vintages only from our archive start.
- No account or API key was created, no billed query or paid data was used, and no purchase/vendor contact occurred.
- Sources: [API docs](https://getmarkethistory.com/docs), [dataset coverage](https://getmarkethistory.com/docs/coverage/), [US-stock history guide](https://getmarkethistory.com/docs/guides/historical-stock-market-data), [reliability/corrections](https://getmarkethistory.com/docs/reliability/), [product page](https://getmarkethistory.com/data/stocks/us/).

## Disposition
- Keep Form 144/Form 4 descriptive only; first-public availability, single-owner identity, historical security linkage and execution semantics remain unsatisfied.
- Keep ETFIQ Phase 787 as a tiny prospective hypothesis; the latest confirmed capture was stale and has only one completed outcome. No statistical edge or economic benefit is demonstrated.
- Keep Phase 790 as catalogue evidence only. Reuse Phase 785/789 evidence before any further Market History engineering; no new overlapping census.
- The corrected independent-alpha harness remains untested with admissible market data. Do not extend test-only phases without a concrete economic test.
- Global progress remains **15.0%**: no gate changed. Phase 499 remains the controlling MOM120 standalone rejection; Phase 426 is not a fresh holdout; F80 remains optional. No capital, strategy, production, exposure or parameter changes. Paid-data spend USD 0.
