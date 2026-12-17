# Smart Money Research execution audit — 2026-12-17 21:38 UTC

## Coordination and repository state

- Read `research/SMART_MONEY_RESEARCH_CONTROL_CENTER.md` first, then `research/SMART_MONEY_RESEARCH_CROSS_CHAT_AUDIT_2026-12-01.md`.
- Main HEAD after scheduled capture persistence: `177b7132e2bf6f0aee9c68d477c26cad58930668`.
- Latest 30 Actions runs were all completed. Explicit repository-wide `in_progress` and `queued` queries both returned zero.
- Coordinator dry run [50143639660](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50143639660) completed at 19:54 UTC; its log explicitly observed zero other active/queued runs and dispatched zero workflows.
- Latest Form 144 [50162359450](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50162359450): both jobs succeeded. Offline regression and committed-ledger crosswalk passed; live capture, post-capture ledger audit, acceptance reconciliation and PIT joins passed. The structured ledger contains 3,427 accessions / 22,049 rows; 43 accessions were parsed in the run with zero parse errors. Current post-capture PIT counts: 3,235 research-observation-eligible accessions, 1,454 with formal plan dates, 1,384 meeting both conditions. Public availability certified = 0; signal eligible = 0. Acceptance reconciliation covers 3,427 accessions, recovered 350 timestamps and leaves zero unresolved. The descriptive Form 144/Form 4 crosswalk has 31 proposed-sale matches, 13 multi-owner accessions quarantined, 10 Form 4 sale accessions without a single-owner identity, and 10 ambiguous transaction-reuse quarantines; signal-eligible matches = 0. Seven artifacts are unexpired; artifact ZIP digests match their upload logs, including Form 144 artifact 17164974036 (SHA-256 `53f7de2d1aa016108032262c3e23375e0e9c3983d0eafdf89be41eb8bde26bf4`) and post-capture acceptance artifact 17165282915 (SHA-256 `e201282a3b983d0fec2df089627c4140b5d089fb1188578239bf25e69acd6d4a`).
- Latest 13F [50162194994](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50162194994): both jobs succeeded; all four feed snapshots completed with prior watermark checks passing. Seven new accession metadata rows were observed (one 13F-HR and six 13F-HR/A); metadata-observation eligible = 7, research-observation eligible = 0, public availability certified = false, signal eligible = 0. No filing XML/text, holdings rows or raw transaction rows were downloaded. Artifact 17165303682 remains unexpired; SHA-256 `a8c83f4746ca885ef223c3f1173206be4b4939ba7bcc5fde90a836aa733867a9` matches the upload log.
- Latest Form 4 remains [50133662906](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50133662906), successful with 92 offline tests; no newer Form 4 run appeared in the latest 30.
- Open PR inventory first page returned 100 PRs; first branch page returned 100 branches. This is not claimed as a complete repository inventory. PR #348 remains Draft/open, 10 commits ahead and 31 behind main, compare status `diverged`; its exact head `5ac8835f499256d444b71cf5ab1ef22743f33c57` has zero pull_request workflow runs. Do not merge before reconciling and running CI on that exact head.
- Short Flow was not run or duplicated.

## Fresh public-source lookup

### Market History

As checked 2026-12-17, the live coverage page reports 21.3K US tickers overall, with 14.6K daily instruments / 14.6M daily bars from 2017-05-15 through 2026-12-16. The broader 20.8K catalogue count is not the daily-bar cohort. The provider says inactive/delisted/renamed tickers retain history, but also says departed companies missed by its universe are still being added; therefore completeness of the survivor universe is not certified. No-key daily access is only one ticker at a time, latest 100 rows or a date range in the last two years, with one request per address every 30 seconds. Corporate actions are separate; the corrections feed records changes with `published_at`, but current docs do not give every historical bar an immutable original first-publication timestamp. Raw bars, correction vintages and action vintages must be retained. The free route remains a bounded prospective/schema diagnostic, not an admitted historical cross-sectional PIT panel.

Sources: [coverage](https://getmarkethistory.com/coverage/), [historical data guide](https://getmarkethistory.com/docs/guides/historical-stock-market-data), [API reference](https://getmarkethistory.com/docs/api/reference), [reliability/corrections](https://getmarkethistory.com/docs/reliability).

### New independent fundamentals route: SEC CompanyFacts

A live public SEC CompanyFacts JSON response for Apple was opened at `data.sec.gov/api/xbrl/companyfacts/CIK0000320193.json`. The returned standard-taxonomy facts include the raw value, period end, accession number, form, fiscal period and filing date; repeated values across original and amended accessions remain visible. The SEC says its submissions and XBRL APIs require no API key and are updated as filings are disseminated. This is a credible free source candidate for a **separate fundamentals-based independent-alpha hypothesis**, not a demonstrated panel or signal.

PIT reconstruction should join each XBRL fact's accession to the SEC submissions/filing metadata and use the accession's acceptance/dissemination clock; do not use the accounting period end as the knowledge date. Preserve original and amended facts rather than taking the latest current value. Coverage limitations include standard SEC taxonomies (company extensions are not in CompanyFacts), issuer/security identity and effective-dated listing universe. A single AAPL response does not prove cross-sectional coverage or survivorship-free security mapping. The Market History vendor's own financials endpoint is documented as **not live yet** and returns 404 until publication; do not build against that endpoint. Use SEC's official API directly for a bounded feasibility pilot.

Sources: [SEC EDGAR APIs](https://www.sec.gov/search-filings/edgar-application-programming-interfaces), [SEC developer resources](https://www.sec.gov/about/developer-resources), [live CompanyFacts sample](https://data.sec.gov/api/xbrl/companyfacts/CIK0000320193.json), [Market History financials status](https://getmarkethistory.com/docs/financials).

### 13F and short-position rules

SEC's 13F dataset page currently lists July 2013–November 2026 and the September–November 2026 ZIP (104.09 MB). Listing confirms public availability of the archive, not successful local retrieval or holdings reconciliation. [SEC 13F datasets](https://www.sec.gov/data-research/sec-markets-data/form-13f-data-sets).

The SEC's Dec 11, 2026 proposal S7-2026-43 would amend Rule 13f-2 and rescind Form SHO, replacing manager reporting with twice-monthly broker-dealer reporting to an RNSA and aggregated twice-monthly publication. Existing compliance was delayed until Jan 2, 2028; this proposal is not an available feed today. [SEC proposal](https://www.sec.gov/rules-regulations/2026/12/s7-2026-43), [SEC release](https://www.sec.gov/newsroom/press-releases/2026-131-sec-proposes-amendments-reduce-burdens-streamline-reporting-securities-loans-short-positions), [release PDF](https://www.sec.gov/files/rules/proposed/2026/34-107135.pdf).

## Scientific disposition

- Keep the single global maturity score at **15.0%**. The new SEC metadata captures improve source observation and reconciliation only; they do not establish public availability for signal timing, predictive information, returns, net economics or OOS validation.
- Phase 499 remains the controlling MOM120 standalone rejection; Phase 426 is not a fresh holdout. F80 remains optional.
- Do not increase maturity for repeated SEC metadata captures. The SEC CompanyFacts route merits a bounded, no-key source-feasibility pilot with accession-level filing clocks and issuer identity controls; it does not authorize an alpha claim or a new holdout.
- No Short Flow execution, paid data, keys, vendor purchase/contact, workflow dispatch, production/portfolio/capital change. No new economic backtest was run.
