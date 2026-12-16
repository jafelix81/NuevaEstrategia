# Smart Money Research execution audit — 2026-12-16 17:38 UTC

## Canonical state and repository audit

Read `research/SMART_MONEY_RESEARCH_CONTROL_CENTER.md` first, then `research/SMART_MONEY_RESEARCH_CROSS_CHAT_AUDIT_2026-12-01.md`. The canonical maturity score remains **15.0%**. Main advanced automatically during scheduled capture to `a693d9e9aa0fe79c6551af7bb42cc985c8ebfb98`.

GitHub Actions reports 9,532 historical runs. The latest 30 are completed; repository-wide `in_progress` and `queued` queries both returned zero. No workflow was dispatched.

- **SEC 13F / Phase 614 — [run 49861287628](https://github.com/jafelix81/NuevaEstrategia/actions/runs/49861287628):** offline and live-capture jobs succeeded; 37/37 offline tests passed. The live poll completed all four feeds and appended 23 feed-observation rows, including two new accession observations (one in HR and one in HR/A); both are bounded metadata observations. NT and NT/A had no new accessions. Holdings/XML were not downloaded. Public-availability-certified = 0; research-observation eligible = 0; signal eligible = 0. Artifact [17030366710](https://github.com/jafelix81/NuevaEstrategia/actions/runs/49861287628/artifacts/17030366710) is unexpired; upload-log SHA-256 matches registry digest `55157347b55487baad3cb8b6e8787d2cf770b345eebc679333ccd4d8b1520450`.
- **SEC Form 4 / Phase 476 — [run 49857862998](https://github.com/jafelix81/NuevaEstrategia/actions/runs/49857862998):** both jobs succeeded; 92/92 offline tests passed. The live poll recorded 89 new Form 4 accessions and passed feed-continuity gates. The structured backfill and descriptive Form 144/Form 4 crosswalk ran; signal-eligible matches remain zero. Artifact [17028475534](https://github.com/jafelix81/NuevaEstrategia/actions/runs/49857862998/artifacts/17028475534) is unexpired; upload-log SHA-256 matches registry digest `2be0cac1fb3b7938d436eef7ddd2c9d344e216a87b0e90c2732205d9dbe0b4b1`.

The latest 30 run inventory, both selected jobs and their logs, and both artifact registries were inspected. Branch inventory was fully paged: 512 branches (100/100/100/100/100/12). Open PR inventory was fully paged: 105 (100 + 5). PRs #339–#342 remain Draft; Phase 29 PR #1 remains open/Draft. No branches or PRs were changed.

## Price-source feasibility: Market History

The new main-branch audits `MARKET_HISTORY_PIT_PRICE_SOURCE_AUDIT_2026-12-16.md` and `MARKET_HISTORY_API_VINTAGE_SEMANTICS_2026-12-16.md` were reviewed. Public coverage is reported from 2017-05-15 through 2026-12-14, about 14.6 million daily bars / 14.6K tickers, including both active and ended instruments. The provider expressly says departed companies missed by its universe are still being added; therefore the panel is **not certified survivor-free**.

The API documents an append-only corrections feed with `published_at` timestamps and ticker-level `revised_at`, but does not establish immutable per-bar initial-publication timestamps or reconstructable full historical vintages. Corporate-action announcements/withdrawals also require prospective capture. Raw bars plus the exact action vintage must be preserved; current adjusted history must not be backdated.

The no-key daily preview is limited to one ticker per request (newest 100 rows, or a date range within the most recent two years) and one request per address every 30 seconds. The optional free-account allowance is 250,000 daily-or-slower bars/month, but no account/key was created. Terms effective 2026-11-29 permit internal research and derived non-reconstructable outputs, not raw bulk redistribution.

A direct sample/API fetch was attempted through the available web access but the endpoint was not accessible in that tool. Thus no sample bars, corporate actions or correction rows were retrieved in this run. Disposition: **conditional candidate for a tightly bounded prospective price/terminal-outcome panel, not admitted as a broad PIT/survivorship-complete historical universe**. Before any economic test, retrieve a small permitted sample through a suitable client, verify schema, identity, gaps, action/correction semantics and terminal proceeds, and freeze a lawful cohort.

## SEC 13F bulk archive

The SEC primary page currently lists the September–November 2026 ZIP (104.09 MB; page reviewed Nov 30). This confirms publication, not successful retrieval. The environment still has not verified the archive bytes, SHA-256, internal manifest or reconciliation against Phases 768/771/772. No holdings were ingested.

## Scientific disposition

No Short Flow run was started or duplicated; no unverified Short Flow result was integrated. No paid data, account, key, vendor contact, workflow dispatch, strategy/production/portfolio/capital change occurred.

Keep global maturity at **15.0%**. The new 13F capture adds metadata only; Market History improves price-source feasibility but does not close survivor, first-public-vintage or terminal-return gates. Incremental statistical edge, net economic edge and independent chronological OOS remain unproven. Phase 499 remains the controlling MOM120 rejection; Phase 426 is not a fresh holdout; Phase 29 remains inadmissible pending applied costs and strict PIT/survivorship controls; F80 remains optional.

## Sources

- [SEC Form 13F data sets](https://www.sec.gov/data-research/sec-markets-data/form-13f-data-sets)
- [Market History coverage](https://getmarkethistory.com/coverage/)
- [Market History status](https://getmarkethistory.com/status/)
- [Market History API reference](https://getmarkethistory.com/docs/api/reference)
- [Market History terms](https://getmarkethistory.com/docs/terms)
- [ETFIQ weekly flows](https://etfiq.com/flows/)
- [ETFIQ methodology](https://etfiq.com/methodology/flows)
