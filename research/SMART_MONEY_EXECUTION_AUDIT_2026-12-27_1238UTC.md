# Smart Money Research execution audit — 2026-12-27 12:38 UTC

## Scope and governance

Read `research/SMART_MONEY_RESEARCH_CONTROL_CENTER.md` and `research/SMART_MONEY_RESEARCH_CROSS_CHAT_AUDIT_2026-12-01.md` before inspection. This run used the GitHub connector for repository state and the current Market History documentation for source-contract verification. No Short Flow workflow was dispatched or duplicated; no unverified Short Flow result was integrated.

## GitHub Actions

- Queried the latest 100 repository workflow runs: 95 completed successfully and five failed; no queued, waiting, requested, or in-progress runs were present at inspection.
- Latest coordinator dry run [52105158487](https://github.com/jafelix81/NuevaEstrategia/actions/runs/52105158487), created 2026-12-27 11:59:30Z, completed successfully. Its sole job `inspect-active-work` passed and explicitly observed zero other active/queued runs; it dispatched zero research workflows and made zero vendor/data requests.
- Latest Form 144 capture [52070007941](https://github.com/jafelix81/NuevaEstrategia/actions/runs/52070007941) completed both offline-regression and live-capture jobs successfully and retained seven unexpired artifacts. It appended 52 feed observations (50 Form 144, two Form 144/A), with no new accessions, structured rows, or eligible signals. Cumulative ledger remains 3,909 accessions / 25,756 detail rows; acceptance reconciliation remains complete with 350 acceptance clocks recovered cumulatively and zero unresolved/conflicts; 44 proposed-sale crosswalk rows across 41 Form 4 accessions remain descriptive only; 21 multi-owner accessions are quarantined; public-availability-certified and signal-eligible remain zero.
- Latest available Form 4 [51888017916](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51888017916), 13F [51885182806](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51885182806), and CFTC TFF [51883785551](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51883785551) remain the latest observed captures for those streams; their successful results and zero eligible signal states remain as previously recorded.
- ETFIQ latest prospective capture remains [51915491805](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51915491805). The second candidate signal (SH) versus momentum comparator (SPY) has a scheduled entry on 2026-12-28 and exit on 2026-12-29; this is not yet a completed outcome. Only one paired outcome is completed, with 0.00 bps excess at 10 bps/side. No alpha inference.
- Phase 790 failures in the latest 100 runs: [52096316763](https://github.com/jafelix81/NuevaEstrategia/actions/runs/52096316763), [52096385921](https://github.com/jafelix81/NuevaEstrategia/actions/runs/52096385921), and [52096395838](https://github.com/jafelix81/NuevaEstrategia/actions/runs/52096395838), plus the earlier initial attempt [51654643508](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51654643508). The latest run's job log was inspected: `MARKET_HISTORY_KEY` is blank and the collector raises before opening an HTTP request. No request, bars, or billing occurred; the run produced zero artifacts. The fifth failure among the latest 100 was the earlier Phase 789 live no-key capture [51626732202](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51626732202); thus four failures were Phase 790 attempts (three current plus one initial) and one was Phase 789.

## Market History source-contract reconciliation

Current provider documentation was searched again on 2026-12-27:
- The [API reference](https://getmarkethistory.com/docs/api/reference) describes `/api/v1/universe` as a free catalogue endpoint; with `bars=1`, it returns exact per-instrument bar counts, drops instruments with no bars in the selected window, and caps counted pages at 1,000.
- The [Exports documentation](https://getmarkethistory.com/docs/exports/) explicitly says `bars=1` count requires an authenticated account/API key and returns HTTP 401 without one. The count consumes no bars.
- The [Quickstart](https://getmarkethistory.com/docs/quickstart) says account creation/sign-in can use Google or GitHub and does not require a card; a key is created in the dashboard. The billed `/query/v1/exports` path is not required for this count.

Thus the correct distinction is: catalogue-only `/api/v1/universe` can be queried without a key; exact `bars=1` counts require authentication but are unbilled. The earlier Phase 790 branch's PR description incorrectly described the exact-count query as no-key. This was corrected in [PR #356](https://github.com/jafelix81/NuevaEstrategia/pull/356) to reflect the documented contract and the observed missing-secret failure. Its code still correctly uses `bars=1`, 1,000-row pages, immutable raw responses/hashes, request/receipt clocks and structural fail-closed checks.

Phase 790 remains blocked solely on a human configuration step: add a free provider API key as GitHub Actions secret `MARKET_HISTORY_KEY`. Do not rerun until present. No paid export, bar download, subscription, or purchase is authorized. The prior catalogue-only census (20,866 identities) must not be called an exact daily-bar coverage census.

## PRs, branches, research state

- 107 open PRs were inspected across two pages (100 + 7). PR #356 remains draft, five commits ahead and 113 behind `main` (diverged); do not merge. PR #351 remains stale/draft and is not merged. No PR was merged.
- 200 branch records were inspected across two pages; this is a partial listing, not a claim that the repository has only 200 branches. No branch was changed.
- The latest 100 Actions runs contain no active workflow. No new Phase 787 outcome, Short Flow finding, 13F source-lineage closure, or independent-alpha economic result was verified.
- Phase 775–777 remains an offline harness only. No admitted strict-PIT price/terminal-return panel has enabled an economic candidate test. Phase 29 remains inadmissible because its cost accounting and universe/PIT defects are not corrected in the legacy branch. Phase 499 remains the controlling MOM120 standalone rejection; Phase 426 is not a fresh holdout; F80 is optional.

## Disposition

- Human action needed: configure `MARKET_HISTORY_KEY` in repository Settings → Secrets and variables → Actions. Use the free Market History account/key flow; do not buy bars or exports.
- No progress-score change: global maturity remains **15.0%**. Statistical edge, net economic edge and independent chronological OOS gates remain unpassed.
- No strategy, production, capital, exposure, or parameter changes. Paid-data spend: USD 0.
