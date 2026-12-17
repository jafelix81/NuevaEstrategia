# Smart Money Research execution audit — 2026-12-17 11:38 UTC

## Coordination and GitHub state
- Read `research/SMART_MONEY_RESEARCH_CONTROL_CENTER.md` first, then `research/SMART_MONEY_RESEARCH_CROSS_CHAT_AUDIT_2026-12-01.md`. Canonical global maturity remains **15.0%**; statistical edge, net economic edge and independent chronological OOS gates remain zero.
- Actions REST reports 9,545 total historical runs. Latest 30 were inspected; all are completed/successful. Repository-wide `in_progress` and `queued` queries both returned zero. No workflow dispatched.
- Latest Form 144 run [50033137838](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50033137838): both jobs succeeded. The poll completed, added **zero** new accessions/details, and the structured ledger remained **3,374 accessions / 21,728 rows**. Post-capture reconciliation covered all 3,374 accessions; research-observation eligible 3,182; formal plan-date accessions 1,434; both plan-date and research-observation eligible 1,364; public-availability-certified 0; signal-eligible 0. Jobs 154235787800 and 154235966458 and their logs were inspected. Seven artifacts are unexpired; uploaded ZIP digests were read from artifact metadata and checked against upload-log SHA-256 values.
- Latest 13F run [50032692085](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50032692085): both jobs succeeded. Four feed snapshots were complete, 10 feed accession observations were present, **zero new accessions** were found, and no filing XML/text or holdings rows were downloaded. Public availability, research-observation and signal eligibility remain zero. Jobs 154234262378 and 154234409261 and their logs were inspected. Artifact 17104328577 is unexpired; SHA-256 is `89990a5d96dedf44b27349ef0a1d31ddc227766ac546ab6143623d3edd00f0f2`.
- The 30-run sample includes the successful Phase 785 offline CI [49985610312](https://github.com/jafelix81/NuevaEstrategia/actions/runs/49985610312); that run validates only two offline snapshot-writer tests, not live API access.
- Open PR inventory returned 100 entries (not asserted complete). PR #348 is open Draft, 10 commits / 5 files, head `5ac8835f499256d444b71cf5ab1ef22743f33c57`; no PR merge or branch update. PRs #339–#342 and numerous older source audits remain open drafts; no consolidation/merge was attempted. First branch page returned 100 entries; targeted branch search confirms `phase785-market-history-free-pit-pilot`. No branch or PR was modified.
- Short Flow was not executed, duplicated or integrated.

## Phase 785 code review
- Inspected PR #348's workflow, collector, tests and documentation. The collector calls only no-key `/api/v1/` endpoints, stores raw response bytes plus headers/receipt time/SHA-256, refuses overwrites and sleeps 30 seconds between requests. Two offline tests cover byte/hash/receipt preservation and overwrite refusal.
- The current tests do not exercise HTTP/network integration, API response schemas, pagination, correction overlap, atomic two-file writes or a real receipt vintage. The corporate-action endpoint is a fixed sample; corrections are limited to 100 rows. These are explicit limitations, not reasons to broaden the collector yet.
- PR #348 remains an implementation-only draft. No API payloads were captured; no source admission or economic test is warranted.

## Fresh public-source check (2026-12-17)
- Market History status page snapshot checked at **02:18:57 UTC**: Query API operational; `stocks/us` green, last successful refresh **2026-12-16 15:13 UTC**. The snapshot is about nine hours old at this audit time, reports no SLA, and is not a guarantee of current service availability. [Status](https://getmarkethistory.com/status).
- Live dataset table distinguishes **14.6K daily instruments** from **21.2K one-minute instruments**, with daily history 2017-05-15 to 2026-12-15 and minute history from 2016-01-01. The marketing page's **20.8K symbols** is a broader symbol catalogue, not the daily-bar cohort; it explicitly says missed departed companies are still being added. [Live dataset coverage](https://getmarkethistory.com/docs/datasets-live) · [US stock page](https://getmarkethistory.com/data/stocks/us/).
- API docs confirm no-key daily access is one ticker per request, latest 100 rows by default or a date range within the last two years, one request per address every 30 seconds. Other timeframes/multi-ticker requests require the billed `/query/` route. Fixed product samples are capped at 100 rows. [API reference](https://getmarkethistory.com/docs/api/reference). No paid route/key was used.
- I attempted the AAPL daily bars, corporate-action sample and corrections endpoints with web open; all three returned an internal access error. No payloads, headers, receipt times or hashes were captured. This attempt failed in the retrieval tool; it does not establish that the provider itself is down.
- SEC's 13F dataset page lists July 2013–November 2026 and the Sep–Nov 2026 ZIP (104.09 MB), with the page last reviewed Nov 30. DERA's separate data-library table lists Form 13F last updated Dec 14, 2026. This supports current public listing/update metadata, but not local archive retrieval, ZIP hash or holdings reconciliation. [SEC 13F datasets](https://www.sec.gov/data-research/sec-markets-data/form-13f-data-sets) · [DERA data library](https://www.sec.gov/about/divisions-offices/division-economic-risk-analysis/dera-data-library).

## Disposition
- Keep global maturity at **15.0%**; no score change for repeated no-change polls, documentation, or offline harness tests.
- Phase 499 remains the controlling MOM120 standalone rejection; Phase 426 is not a fresh holdout. Phase 29/775–777 remain unpromoted harness work. F80 remains optional.
- Next useful action remains one controlled, no-key live capture in an environment able to retrieve the endpoints, followed by schema/byte/header/receipt/corporate-action/correction inspection. Do not expand the universe or run returns until instrument survival, terminal outcomes and first-public/receipt vintages are defensible.
- No paid data, API key, account, vendor purchase/contact, workflow dispatch, strategy/production/portfolio/capital change.

## Sources
- https://getmarkethistory.com/status
- https://getmarkethistory.com/docs/datasets-live
- https://getmarkethistory.com/data/stocks/us/
- https://getmarkethistory.com/docs/api/reference
- https://www.sec.gov/data-research/sec-markets-data/form-13f-data-sets
- https://www.sec.gov/about/divisions-offices/division-economic-risk-analysis/dera-data-library
