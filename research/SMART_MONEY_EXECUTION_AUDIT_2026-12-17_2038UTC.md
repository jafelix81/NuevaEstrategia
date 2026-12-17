# Smart Money Research execution audit — 2026-12-17 20:38 UTC

## Control and repository inspection
- Read the canonical Control Center first, then the cross-chat audit.
- Default branch is `main`; latest observed main commit is `c27fc5482e5e28f168ed482cafdb35c61f9424cb`.
- Inspected the latest recorded Form 4, Form 144 and 13F runs by run ID, their jobs, logs and artifacts. All inspected jobs completed successfully. Form 4 run 50133662906: 92/92 offline tests; live capture job completed. Its artifact 17153071378 remains unexpired (8,629 bytes), and upload-log SHA-256 matches artifact digest `07477f28d7f97fa68814d02ac9b75a91c5afa0949984fa6867549663de9177d3`.
- Form 144 run 50107493000: both jobs succeeded; artifacts 17141552849, 17141437975, 17140812661, 17139873873, 17139604686, 17139539165 and 17138454854 remain listed/unexpired. Form 144 public-availability certification and signal eligibility remain zero.
- 13F run 50107293556: both jobs succeeded; artifact 17141780140 remains unexpired with SHA-256 `92b277f428298bad540bb5c63fe7cde523ee095547867bc1fb4c8162d7cbfb03`. The capture is metadata-only; no filing XML or holdings were downloaded.
- The GitHub connector in this execution exposes run-specific jobs/logs/artifacts and commit-associated runs, but no repository-wide Actions run-list/status endpoint. A push-run lookup for the latest documentation commit returned no associated runs. Therefore this audit does not claim a fresh exhaustive active/queued inventory; no workflow was dispatched.
- Open PR search returned the relevant current drafts. PR #348 remains open/draft, head `5ac8835f499256d444b71cf5ab1ef22743f33c57`, and compare against main is now 10 ahead / 27 behind, status `diverged`. The earlier 2/2 offline CI belongs to an older commit, not this head. Do not merge before reconciling and testing exact head.
- PRs #339–#342 remain draft/unmerged. PR #341's synthetic session-close fixtures still do not provide a versioned exchange calendar plus a source-publication/availability contract. No branches or PRs were modified.

## Market History — fresh documentation and code review
- Fresh public search (2026-12-17) shows the product page headline at 20.8K symbols / newest bars 2026-12-16, while the live coverage table now reports 21.3K US tickers overall, 21.2K one-minute instruments, and 14.6K daily instruments from 2017-05-15 through 2026-12-16. These are different product universes; none is a certified effective-dated PIT membership panel. The provider still says missed departed issuers are being added nightly.
- New material caveat: the 2026-12-14 changelog says the 2021-10-25 session was repaired for 414 of 847 normally active stocks using another vendor's records. Those bars are explicitly flagged `is_gap=true`, `gap_fill_method=4`, with no VWAP or trade_count; affected 1h/1d bars are re-derived and resampled bars inherit the gap flag. A backtest must preserve the correction vintage and either predefine a sensitivity/exclusion policy for these blended-source bars or prove they cannot affect features/labels. Treat them as non-native gap fills, not ordinary consolidated-tape observations.
- The free no-key daily preview remains one ticker per request, latest 100 rows or a date range within two years, one request per 30 seconds. It cannot supply the broad historical cross-section needed for the independent-alpha lab.
- Public corrections have a `published_at` clock for the correction, not the original first-publication time for every bar. Corporate actions are separate; fixed sample endpoints are not a complete bitemporal action ledger.
- Reviewed PR #348's collector and two offline tests. They verify exact-byte/hash/receipt metadata and overwrite refusal only. The collector still has no live response fixture/schema test; it writes raw bytes and metadata as separate filesystem operations (a process interruption can leave an orphan raw file); correction pagination is capped at the first 100 rows. These are pilot limitations, not source admission.
- Public raw API endpoints were inaccessible through this run's web retrieval path; no live payload, response headers, corrections or action bytes were captured. No paid endpoint, key, account or vendor contact was used.

## SEC and scientific disposition
- SEC's official 13F page currently lists coverage through November 2026 and the September–November ZIP (104.09 MB). Publication is confirmed; this run did not download or hash the ZIP or reconcile holdings. The filing deadline framework remains 45 days after quarter-end; do not treat report-quarter holdings as public at quarter-end.
- Form 4 remains prospective first-seen metadata, not certified public dissemination, transaction-line discretionary execution or a signal. Form 144/Form 4 crosswalk remains descriptive and quarantined where ownership is ambiguous.
- No Short Flow capture was performed or duplicated. Existing FINRA-labelled short-interest observations and proposed Rule 13f-2/Form SHO remain subordinate/future-source context, not new independent daily-position evidence.
- Phase 499 remains the controlling MOM120 standalone rejection; Phase 426 is not a fresh holdout. Phase 29 remains unrerun/unpromoted until costs are applied and the universe/returns are strict PIT. Phase 775–777 remain offline harness gates only.
- No statistical edge, net economic edge, bootstrap/LOO evidence or independent chronological OOS result was produced. Global maturity remains 15.0%.
- No paid data, API key, vendor purchase/contact, workflow dispatch, strategy, production, portfolio or capital change.

## Public sources checked 2026-12-17
- Market History US stock page: https://getmarkethistory.com/data/stocks/us/
- Market History coverage table: https://getmarkethistory.com/coverage/
- Market History historical data guide: https://getmarkethistory.com/docs/guides/historical-stock-market-data
- Market History changelog (2026-12-14 gap repair): https://getmarkethistory.com/docs/changelog
- Market History dataset documentation: https://getmarkethistory.com/docs/coverage
- SEC Form 13F data sets: https://www.sec.gov/data-research/sec-markets-data/form-13f-data-sets
