# Smart Money Research execution audit — 2026-12-22 20:38 UTC

## Canonical state and scope
Read `research/SMART_MONEY_RESEARCH_CONTROL_CENTER.md` first (blob ddca86e82716b95f73d2127cb6f8e6f2a0f01f30) and `research/SMART_MONEY_RESEARCH_CROSS_CHAT_AUDIT_2026-12-01.md` (blob 44db95239dcedbedbe4dc4183afba1e85707fab5). The single global maturity score remains 15.0%; no statistical edge, net economic edge or independent chronological OOS gate has passed.

## New public ETFIQ evidence — material taxonomy clarification, not alpha
ETFIQ's open-data page now says files are as of Dec 21, 2026 and exposes separate machine-readable files for:
- `categories.json`: ETFIQ-computed category mapping (Stocks/Bonds/Commodities/Allocation and specialist category);
- `flows/index.json`: coverage index;
- `flows/daily/latest.json`: daily flow rows, with category fields and review-held rows.

The directly opened `flows/index.json` is explicitly ETFIQ-computed, as-of 2026-12-18, and reports 1,320 daily Stocks funds out of 1,990 Stocks funds (58.7% of assets), while 4,105 funds have daily flows overall. This independently confirms the 1,320 number is a coverage count for the Stocks category, not a row count from the flow file itself. ETFIQ's open-data page identifies `categories.json` as the computed category source, while the daily-flow page identifies the daily file as the row-level source. Sources: https://etfiq.com/data/ ; https://etfiq.com/data/flows/index.json ; https://etfiq.com/data/flows/daily/latest.json .

Phase 787's prior audit reports only 986 flow rows pass the direct `category == "Stocks"` filter, with known null-category examples. This is a real taxonomy/join discrepancy worth resolving, but it does **not** establish that 334 additional rows are missing: the category mapping, daily-flow universe, as-of dates, held/review rows, and exact ticker identity must be reconciled 1:1. Do not alter the frozen 1,000-row gate, retroactively relabel the existing signal, or promote the current observation. A defensible repair is an offline, immutable, same-vintage left join of ETFIQ-computed `categories.json` onto daily flow rows by exact stable fund identity, with explicit duplicate/missing/unmatched/held-row accounting and raw SHA-256/receipt clocks. If a contemporaneous mapping is not available in the original first-seen snapshot, it cannot be used to backfill the prospective observation; it can only inform a future preregistered run.

The new aggregate ETFIQ page now reports Dec 18 1-day +$29.7bn across 3,802 ETFs, whereas the dedicated daily report reports +$23.0bn across 2,893 funds. These are different universes/eligibility rules and must not be substituted for one another. The same aggregate page reports +$117.9bn 1-week across 4,018 funds and +$148.2bn 1-month across 3,390 funds. The dedicated daily page's +$23.0bn remains the correct number for that report. ETFIQ methodology says daily flow is derived from share-count changes times prior NAV and distinguishes issuer-specific count conventions; flow is demand, not performance. Do not infer investor identity or signal quality from aggregate inflows.

## Repository and workflow checks
- Confirmed PR #351 remains open/draft and has no submitted reviews. Its body still contains the superseded assertion that scheduled capture does not exist on main; Control Center already documents the contrary scheduled run 51002266728. No merge or branch mutation performed.
- Phase 787 branch search was queried; no branch-name result was returned by the connector in this call.
- The GitHub connector available in this run exposed per-commit workflow-run lookup, job/log/artifact lookup by known run ID, and PR search/review tools, but no repository-wide latest-runs endpoint. A per-commit push-event query for previously recorded main inspection SHA 93078a8b6738ec0a6d84fd0a5396bf8b2ffbc6fa returned zero runs; this is not a repository-wide run inventory and is not interpreted as zero current runs. No new workflow was dispatched. The last fully recorded repository-wide run inventory remains the 19:45 UTC entry in the Control Center.
- The open PR search shows #351, #349, #348, #342, #341, #340, #339 and older stacked drafts. #349 CompanyFacts and #348 Market History are feasibility pilots only; #339–#341 remain deterministic PIT/cost harness work without admitted market data or candidate results. Do not conflate passing tests with economic evidence.
- No Short Flow files were downloaded or monitor work duplicated. No paid data/vendor contact, capital, exposure, strategy, or production changes.

## Disposition / next concrete test
Keep Phase 787 frozen. The next useful work is a taxonomy reconciliation specification/test, not another live poll: preserve source files and first-seen clocks; join categories only when both snapshots are contemporaneous and licence-permitted; report category conflicts and denominator differences; reconcile all 1,320 index-counted Stocks funds against daily rows and review-held exclusions. If the mapping cannot be proven to have been available ex ante, mark that observation unusable for the 1,000 gate and start a fresh prospective sample only after a preregistered code change. Independently, prioritize an actual admitted price/return panel for Phase 775; current drafts do not supply one.

No score change: **15.0%**. No candidate alpha, net-of-cost edge or independent OOS result.
