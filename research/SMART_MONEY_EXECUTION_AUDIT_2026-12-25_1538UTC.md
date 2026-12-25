# Smart Money Research execution audit — 2026-12-25 15:38 UTC

## Required reads and repository inspection
- Read `research/SMART_MONEY_RESEARCH_CONTROL_CENTER.md` first and `research/SMART_MONEY_RESEARCH_CROSS_CHAT_AUDIT_2026-12-01.md` before acting.
- Default branch head at inspection: `937c9e4a349d38774c2cce4f5c346d80bd78c28f` (Control Center update dated 14:38 UTC).
- Inspected latest 30 Actions runs: 30/30 completed; zero queued/in-progress. No workflow dispatched and no duplicate work started.
- Inspected latest relevant jobs, step summaries, decoded logs and artifact metadata for Form 144, Form 4, 13F, ETFIQ Phase 787 and CFTC. All artifacts found in these runs are unexpired.
- First page of open PR inventory contains 100 open PRs; branch endpoint returned 100 entries. Both collections are paginated, so no exhaustive totals are asserted. Relevant drafts remain unpromoted: #356/#354/#348 Market History, #339–#341 independent-alpha/PIT, #342 ETFIQ source pilot, #351 stale ETFIQ proposal (do not merge). No PR or branch modified.

## Latest Actions evidence
- Form 144 [run 51775466418](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51775466418): offline and live jobs succeeded. Reconciliation covers 3,909 accessions, zero unresolved acceptance clocks; refreshed Form 144/Form 4 crosswalk has 40 descriptive proposed-sale rows across 37 Form 4 accessions, 20 multi-owner accessions quarantined, and zero signal-eligible matches. No new accessions in either feed; structured detail appended 0 rows. Artifacts unexpired.
- Form 4 [run 51772297482](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51772297482): offline and live jobs succeeded; 92 offline tests passed. Ten bounded accessions were parsed and ten owner rows appended; 20 bounded accessions remain. Zero signal-eligible rows; acceptance reconciliation has zero unresolved clocks. Artifact [17842588329](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51772297482/artifacts/17842588329) unexpired.
- 13F [run 51763365698](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51763365698): both jobs succeeded; four feed watermarks/continuity gates passed; 33 accession observations, zero new accessions, zero metadata/research/signal eligibility; no holdings or transaction rows downloaded. Artifact [17840215526](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51763365698/artifacts/17840215526) unexpired.
- ETFIQ Phase 787 [run 51749829766](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51749829766): both jobs succeeded; latest flow as-of 2026-12-22 is ineligible against the latest completed XNYS session (2026-12-24), reason `FLOW_ASOF_FUTURE_OR_OLDER_THAN_ONE_COMPLETED_SESSION`; 1,287 valid stock ETFs and positive-flow breadth 19.1919%. The one prior completed outcome remains n=1, candidate equals momentum comparator (0.00 bps paired excess), descriptive only. No second eligible outcome.
- CFTC [run 51710945957](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51710945957): 17 tests passed; no new reports/revisions, 3,067 historical rows, zero historical signal-eligible rows; alpha test not authorized.

## Fresh public-source recheck: Market History
Official pages were rechecked on 2026-12-25:
- Pricing now advertises 250,000 monthly bars for a free Google/GitHub account at 1h and longer, 10 requests/minute, and one-off bar purchases starting at $5; no account/key was created and no purchase was made. [Pricing](https://getmarkethistory.com/) · [Quickstart](https://getmarkethistory.com/docs/quickstart) · [Limits](https://getmarkethistory.com/docs/limits).
- Current coverage page lists 21.3K US tickers / 14.7M daily bars (daily coverage starts 2017-05-15), but explicitly says departed companies missed by the universe are still being added in nightly updates. Home page advertises 7,234 delisted tickers; this is not a completeness certificate. [Coverage](https://getmarkethistory.com/coverage).
- The corrections endpoint is free and lists later additions/replacements/withdrawals with `published_at`; documentation confirms published bars can be corrected after initial service. It does not establish an immutable per-bar initial-publication ledger for all unchanged bars. Ticker-reuse re-keying is separately described and is not itself a correction entry. Thus a current historical pull plus correction log does not yet prove strict point-in-time reconstruction. [Reliability](https://getmarkethistory.com/docs/reliability) · [Corrections/API reference](https://getmarkethistory.com/docs/api/reference) · [Changelog](https://getmarkethistory.com/docs/changelog).
- Corporate actions are separate from raw bars; historical guide says the actions table starts in 2016. Terminal delisting/merger proceeds and historical security identity still require independent reconciliation. [Historical US stock data guide](https://getmarkethistory.com/docs/guides/historical-stock-market-data/).
- Disposition unchanged: Market History is a conditional candidate, not an admitted strict-PIT/delisted/terminal-return panel. The bounded authenticated pilot still requires user-provisioned `MARKET_HISTORY_KEY`; this run has no key. No paid data or vendor purchase authorized.

## Decisions
- No new Short Flow evidence independently verified; no Short Flow finding integrated.
- Phase 499 remains the controlling MOM120 standalone rejection; Phase 426 is not a fresh holdout.
- No new statistical alpha, net economic edge, or independent chronological OOS result.
- No change to F80, strategy, production, capital, exposure, or global maturity. **Global maturity remains 15.0%.** Paid-data spend USD 0.
