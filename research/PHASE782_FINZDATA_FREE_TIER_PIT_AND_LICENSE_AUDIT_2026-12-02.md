# Phase 782 — FinzData free-tier, PIT and licence feasibility audit

**Audit date:** 2026-12-02 14:31 UTC  
**Disposition:** NOT ADMITTED for the current independent-alpha stock panel; no account, key, data pull, vendor contact or purchase.

## Executive finding

FinzData is a newly identified candidate with materially broader advertised US-equity coverage than the earlier free-source screens: 16,000+ NYSE/Nasdaq names since 2000, including delisted securities, plus ETFs. However, the free tier does **not** expose the historical delisted panel needed here. Its public documentation limits free daily stock bars to the latest 12 months for active stocks; delisted histories and history beyond 12 months require a paid look-back or Institutional plan.

The free tier therefore cannot support the required long chronological discovery/validation/OOS design, and the paid route is not authorized. This is a source-feasibility finding, not an alpha result.

## Coverage and access

| Item | Publicly documented position | Research consequence |
|---|---|---|
| Full advertised equity history | 16,000+ NYSE/Nasdaq stocks since Jan 2000; 8,500+ delisted names | Potentially relevant only with paid look-back access; coverage and identity still require independent validation |
| Free daily prices | Latest 12 months; active stocks only | No historical delisted panel; too short for the preregistered multi-period discovery/validation/OOS design |
| Free 13F | Latest quarter only | Not a historical holdings panel |
| Free COT/macro/fundamentals | Limited to recent 12 months; point-in-time macro/fundamental vintages beyond the free window require a look-back bundle | Does not replace the existing long-history CFTC/SEC source work |
| Free API quota | 1,000 calls/day; account and valid email required | No key/account was created |
| Look-back | First 5 years $195, plus $19.95/month for daily updates; further years cost extra | Paid data not authorized |
| Institutional | $975 plus $59.95/month; commercial/internal business licence | Not authorized |

Primary vendor references:
- https://finzdata.com/historical-stock-data
- https://finzdata.com/pricing
- https://finzdata.com/guides/yfinance-alternative
- https://finzdata.com/docs

The vendor's own migration guide explicitly says delisted histories require a look-back or Institutional plan and that the free plan covers only the last 12 months of daily data for active stocks. This resolves the apparent ambiguity created by the homepage's broader “delisted included” claim.

## PIT and reproducibility review

The public API quickstart documents /v1/prices/daily with symbol/start parameters. It documents explicit as_of usage for fundamentals and macro, but the reviewed daily-price endpoint documentation does not establish an immutable first-seen/vintage query for each historical price observation. The free-tier guide also says no as_of or vintage parameter is needed for latest values. The sample-file specification states that split/dividend-adjusted history is restated after later corporate actions.

Accordingly:
- Do not treat the vendor's general “point-in-time” marketing claim as proof that daily price bars have bitemporal first-seen vintages.
- A future evaluation would need unadjusted as-traded bars, separately versioned corporate actions, immutable source/snapshot IDs, collector first-seen timestamps, explicit correction/supersession history, effective-dated security identity and complete delisted/terminal proceeds.
- The free plan's active-only 12-month price window fails the universe and horizon gates before any return test.

References:
- https://finzdata.com/docs
- https://finzdata.com/samples
- https://finzdata.com/guides/free-stock-data-api-python

## Licence boundary

Terms last updated 2026-10-27:
- Free and Look-back plans permit one individual's own personal research and trading only; use for or on behalf of a business, fund, firm or employer requires Institutional.
- Raw or substantially raw data may not be redistributed, resold, sublicensed or published.
- Derived analysis may be shared only where the underlying data cannot reasonably be extracted or reconstructed.
- Source credits for licensed third-party data must be retained.

The public GitHub repository must therefore not receive raw provider files or substantially raw derived tables under a personal plan. The terms also require an account, valid email and API key. No account or key was created, no personal data was supplied, and no data was queried.

Terms: https://finzdata.com/terms

## Independent-alpha and repository reconciliation

- The legacy Phase 29 source was re-read on branch phase29-independent-alpha-lab. It still sets COST_BPS=10.0 in metadata but never applies it to forward or portfolio returns. The Phase 480 adjudication correctly classifies its reported spreads as gross MOM120-family diagnostics, not incremental economic alpha; the Yahoo/static 335-name universe is not survivorship-free or strict PIT.
- PR #1 remains open/draft, has no submitted review, and is now 5 commits ahead / 1,201 behind main (diverged). Do not merge or revive it.
- The corrected Phase 775–777 harness does apply turnover-based costs and enforces bitemporal membership/return vintages and explicit timezone clocks. The exact Phase 777 head (62bba7c) passed 38/38 hosted deterministic tests in run 46891939014. This validates controls only; it contains no market data or performance result.
- PR #339/#340/#341 are 11/16/22 commits ahead and each 58 behind main; #342 is 17 ahead / 36 behind; #343 is 2 ahead / 21 behind. The sampled PRs have no submitted reviews. The 13F stack's representative branches #332/#335/#338 are 12/84/20 ahead and all 99 behind main. All are divergent; no blind merge/rebase was attempted.
- Latest 100 Actions runs: 0 queued/in progress; repository total 9,423. Newest run 46891939014 passed 38/38 tests and produced no artifact. Form 4 run 46866383380 passed 92 tests and produced artifact 15596176005; 13F run 46870102791 passed 37 tests and produced artifact 15597128589. Their live captures remain metadata/source work only: zero public-availability-certified and zero signal-eligible observations.
- Rechecked all 508 branches and both pages of open PR results: 106 open PRs. No branch or PR was deleted, rebased or merged.
- Short Flow was not duplicated. No newer verified Short Flow evidence was available for integration.

## Decision and next gate

**Reject FinzData Free as the current stock-alpha data solution.** It may be reconsidered only if a separately authorized evaluation can establish the actual paid-plan price/vintage schema and licence fit, or if a free plan later exposes the historical delisted panel and immutable price vintages. No purchase, vendor contact or account creation is authorized by this audit.

Do not add another data-engineering phase solely to test the provider's marketing claims. Keep the corrected Phase 775–777 harness as the implementation gate; use it only when an admissible price/terminal-return panel is available. Continue to keep 13F unresolved source/lineage rows quarantined.

**Global maturity remains 15.0%.** No statistical edge, net economic edge, bootstrap/LOO promotion or independent OOS result was added. Phase 499 remains the controlling MOM120 rejection; Phase 426 is not a fresh holdout. F80 remains optional, production unchanged, paid-data spend USD 0.


## Post-recording ref verification — 2026-12-02 14:34 UTC

The three documentation commits for this Phase 782 record moved main after the first comparison snapshot. Rechecking against the resulting main HEAD gives current divergence: PR #339/#340/#341 = 11/16/22 ahead and 61 behind; #342 = 17 ahead / 39 behind; #343 = 2 ahead / 24 behind. Representative 13F branches #332/#335/#338 = 12/84/20 ahead and 102 behind. Phase 29 PR #1 = 5 ahead / 1,204 behind. All remain diverged; no rebase or merge was attempted.
