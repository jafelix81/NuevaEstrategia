# Smart Money Research — execution audit

**Timestamp:** 2026-12-26 1638 UTC  
**Repository:** `jafelix81/NuevaEstrategia`  
**Disposition:** no alpha/maturity-gate change; refreshed Market History documentation confirms Phase 790 is a listing-universe census, not an exact daily-bar count.

## 1. Coordination and repository state

- Read `research/SMART_MONEY_RESEARCH_CONTROL_CENTER.md` first and reviewed `research/SMART_MONEY_RESEARCH_CROSS_CHAT_AUDIT_2026-12-01.md`.
- Repository default branch is `main`. Latest observed mainline research commits were the 15:38 UTC audit pair; no later research commit was returned by the repository's recent-commit query at this check.
- Coordinator dry run [51966473833](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51966473833) completed successfully at 15:13 UTC. Its job log explicitly reports zero other queued/in-progress workflow runs and zero dispatches.
- Inspected jobs and available artifacts for coordinator [51966473833], ETFIQ [51915491805], Form 144 [51935874096], 13F [51885182806], CFTC [51883785551], and Phase 790 [51654814043]. All inspected jobs were completed successfully; listed artifacts remain unexpired. No workflow was duplicated.
- Open draft PR inventory's most recently updated relevant items: #356 Phase 790, #351 Phase 787 activation, #354 Phase 789, #339 Phase 775 and #785/786 source pilots. PR #357 is merged. Branch search returned a paginated inventory; first page inspected, not claimed exhaustive.
- No new Short Flow evidence was verified; did not run or duplicate its monitor.

## 2. Market History — refreshed public contract

Current documentation checked 2026-12-26:

- The API reference defines `GET /v1/universe` as listing instruments whose listed history meets the requested date window, including delisted companies and earlier holders of reused tickers.
- Without `bars=1`, the route returns the listing/universe rows and their whole-history `first`/`last` spans. With `bars=1`, it counts bars in the requested window, drops instruments with no bar in that window, and returns per-instrument/export billing counts. The exports documentation explicitly says `bars=1` requires an account/API key and returns 401 without one.
- Phase 790's code was inspected on branch `phase790-market-history-full-universe-census-r2`. It passes dataset, timeframe, start, end and limit, but **does not pass `bars=1`**. Thus its 20,866 rows establish a complete two-page response for the no-key listing-universe request; they do not prove that all 20,866 have one or more daily bars in the requested window.
- Provider pages still conflict: the product page advertises ~20.9K symbols with stored 1s/1m/1d, while the live coverage table reports ~14K instruments at 1d and ~18.2K at 1m. This discrepancy remains unresolved; do not admit the source as a broad daily panel.
- No-key daily bar preview is one ticker per address every 30 seconds, at most the last two years. A free account's monthly allowance covers 1h and longer (including daily); shorter intervals require purchased bars. Exact monthly free allowance was not independently confirmed in the current pages reviewed.
- The correction log gives publication timestamps and changed ranges/fields, but not previous values. Prospective raw-payload archival is necessary; pre-archive historical vintages cannot be reconstructed from the log alone.

Sources:
- API reference: https://getmarkethistory.com/docs/api/reference
- Universe semantics: https://getmarkethistory.com/docs/exports/
- Product page: https://getmarkethistory.com/data/stocks/us/
- Live coverage: https://getmarkethistory.com/docs/coverage/
- Quickstart: https://getmarkethistory.com/docs/quickstart
- Corrections: https://getmarkethistory.com/docs/reliability/

A dated clarification was added to [PR #356 comment 8098026647](https://github.com/jafelix81/NuevaEstrategia/pull/356#issuecomment-8098026647).

## 3. Latest research runs

- **Phase 787 / ETFIQ [51915491805]:** offline and live-capture jobs succeeded; 18/18 offline tests passed; artifact [17899805723](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51915491805/artifacts/17899805723) is unexpired. Two distinct prospective signals / one completed outcome. Completed signal's candidate and momentum comparator both selected SH; paired excess 0.00 bps. At 10 bps/side both net returns were -0.7587%. The second signal (SH candidate vs SPY momentum) remains scheduled for 2026-12-28 close to 2026-12-29 close; no outcome yet. n=1 is insufficient for inference; no tuning/promotion.
- **Form 144 [51935874096]:** both jobs succeeded; seven artifacts unexpired. Latest ledger remains 3,909 accessions / 14,777 sale events; 3,717 research-observation eligible; zero public-availability-certified and zero signal-eligible. No new accession event in this poll.
- **13F [51885182806]:** offline and live jobs succeeded; compact artifact [17887775343](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51885182806/artifacts/17887775343) unexpired; 33 accession observations, no new eligible signal.
- **CFTC [51883785551]:** prospective capture job succeeded; artifact [17886467393](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51883785551/artifacts/17886467393) unexpired; no new signal eligibility.
- **Phase 790 [51654814043]:** census job succeeded; artifact [17796585902](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51654814043/artifacts/17796585902) unexpired. Code inspection confirms no `bars=1` parameter.
- Latest verified Short Flow evidence remains the prior control-center record; no fresh finding integrated.

## 4. Decisions

- Keep Market History conditional. Exact daily-bar counts, source coverage, historical corrections and terminal delisting proceeds remain open.
- Do not create an account, API key, paid plan or purchase on the user's behalf. No paid data used; USD 0.
- Phase 775–777 remain offline harness validation, not economic tests. Phase 499 remains the controlling MOM120 rejection; Phase 426 is not a fresh holdout; F80 remains optional.
- **Global maturity remains 15.0%.** No statistical edge, net economic edge or independent chronological OOS gate changed. No strategy, production, capital or exposure changes.
