# Smart Money Research — execution audit
Date: 2026-12-25 17:38 UTC

## Scope and control
- Read `research/SMART_MONEY_RESEARCH_CONTROL_CENTER.md` first and reread `research/SMART_MONEY_RESEARCH_CROSS_CHAT_AUDIT_2026-12-01.md`.
- Default branch observed at commit `6806821614d129586288a1535d79c84f453ffd6b` after the latest scheduled 13F capture committed its append-only metadata.
- Queried the latest 30 Actions runs; all returned runs were completed. Separate status queries returned 0 `in_progress` and 0 `queued`. Coordinator dry run [51814252125](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51814252125) independently observed zero other active/queued runs and dispatched nothing.
- No workflow was dispatched and no overlapping work was started.

## Latest evidence inspected
- **SEC 13F Phase 614 — [run 51817459831](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51817459831):** offline regression and live capture both succeeded. Four feeds completed full snapshots; 33 accession observations, zero cross-feed duplicates, zero new accessions, zero metadata-observation-eligible, zero research-eligible and zero signal-eligible rows. No holdings or transaction rows downloaded. The feed watermarks advanced to 2026-12-25 16:52:16Z. Artifact [17860696801](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51817459831/artifacts/17860696801), 843 bytes, unexpired. The bot commit `6806821` appended 33 accession-observation rows, four page-observation rows and advanced poll state; it did not add an eligible filing or signal.
- **Coordinator — [run 51814252125](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51814252125):** successful dry run, zero other active/queued workflows, zero dispatch.
- **Form 144 — [run 51775466418](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51775466418):** both jobs succeeded. 3,909 events reconciled, 350 acceptance timestamps recovered, zero unresolved acceptance clocks; 40-row descriptive Form 144/Form 4 crosswalk across 37 Form 4 accessions, 20 multi-owner accessions quarantined, zero public-availability-certified and zero signal-eligible matches.
- **Form 4 — [run 51772297482](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51772297482):** both jobs succeeded; 92 offline tests passed; ten bounded accessions parsed (24 transaction-detail rows appended), ten owner rows appended, 20 bounded owner accessions remain; zero research/signal eligibility.
- **ETFIQ Phase 787 — [run 51749829766](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51749829766):** both jobs succeeded and artifact [17834637496](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51749829766/artifacts/17834637496) remains unexpired. No newer Phase 787 run was present. The only completed outcome remains n=1, with candidate exactly matching the 20-session momentum comparator (paired excess 0.00 bps); latest flow vintage was stale and rejected. No inferential claim.
- **CFTC TFF — [run 51710945957](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51710945957):** successful; 3,067 historical rows, no new reports/revisions, zero historical signal-eligible rows; alpha test not authorized.

## Independent-alpha lab
- Current-main `research/phase775_independent_alpha_gate.py` applies per-side costs to realized turnover (`net_return = gross_return - turnover * cost_bps_per_side / 10000`), checks signal/feature/entry timestamps, bitemporal universe membership and delisted terminal-return coverage. This confirms the corrected harness code path only; no price panel or candidate return test ran.
- Phase 776/777 remain draft stacked PIT/vintage work; candidates remain NOT TESTED. Phase 499 remains the controlling MOM120 standalone rejection; Phase 426 is not a fresh holdout.
- Phase 787 remains a separate prospective ETF-flow breadth experiment, not a substitute for the stock-universe independent-alpha lab.

## Branches, PRs and Short Flow
- Open PR inventory first page reviewed. Relevant drafts remain unpromoted: #356/#354 Market History census/endpoint, #348 Market History PIT pilot, #339–#341 independent-alpha/PIT, #342 ETFIQ source pilot, #351 stale/diverged ETFIQ proposal (do not merge). No PR was modified or merged.
- Branch inventory returned 100 entries; this is a paginated first page, not an exhaustive branch census. No branch was changed.
- No new Short Flow monitor evidence was verified for master integration. Existing FINRA rights hold and NO-GO remain unchanged.

## Market History public-source recheck (2026-12-25)
- Current official pricing/docs advertise a free Google/GitHub account with 250,000 shared monthly bars for full-history 1h-and-longer requests, 10 requests/minute, and an API key; anonymous daily requests remain limited to the last two years. Sources: [pricing](https://getmarkethistory.com/), [limits](https://getmarkethistory.com/docs/limits), [quickstart](https://getmarkethistory.com/docs/quickstart), [historical stock guide](https://getmarkethistory.com/docs/guides/historical-stock-market-data).
- The stock guide says inactive tickers remain, but also explicitly says missed departed companies (including names not yet listed) are still being added through nightly backfills. Corporate actions begin in 2016 and raw bars may change through corrections. This is promising coverage, not a complete point-in-time universe/price-vintage or terminal-proceeds certificate. See [guide](https://getmarkethistory.com/docs/guides/historical-stock-market-data) and [coverage](https://getmarkethistory.com/).
- No API key was available to this execution, no account/query was created, and no paid access or purchase was made. The bounded pilot remains blocked on user-provisioned `MARKET_HISTORY_KEY`; even after access, PIT, universe completeness, corrections and terminal-return gates must pass.

## Disposition
- No new statistical alpha, net economic edge or independent OOS result.
- No change to strategy, F80, production, capital, exposure or global progress estimate.
- Canonical global maturity remains **15.0%**. Statistical edge, net economic edge and independent chronological OOS gates remain zero.
- Paid-data spend: USD 0.
