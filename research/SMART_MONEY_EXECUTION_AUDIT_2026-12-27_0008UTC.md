# Smart Money Research execution audit — 2026-12-27 00:08 UTC

## Scope and coordination
- Read the canonical Control Center first, then the 2026-12-01 cross-chat audit.
- Inspected the latest 30 Actions runs. All 30 were completed; no queued/in-progress run appeared in that window. The coordinator dry run [52025271192](https://github.com/jafelix81/NuevaEstrategia/actions/runs/52025271192) independently queried all pages for `in_progress` and `queued`: zero other active/queued runs, zero dispatches, zero vendor/data requests.
- Latest Form 144 run [52029394956](https://github.com/jafelix81/NuevaEstrategia/actions/runs/52029394956) completed successfully after the prior 23:38 UTC audit. Both offline-regression and live-capture jobs passed; all seven artifacts remain unexpired. The live capture committed append-only updates to `main` (commit `1421ec268e9d7c95d66437bacd2bfbead69386f2`). No workflow was dispatched or duplicated; Short Flow was not run or duplicated.

## Latest Form 144 / Form 4 evidence
- Event ledger and acceptance sidecar reconcile 3,909/3,909 accessions and 14,777/14,777 sale-event rows. This capture recovered 1,393 event-level acceptance timestamps (cumulative sidecar reconciliation); unresolved acceptance-clock rows = 0 and integrity conflicts = 0.
- Acceptance is not exact public dissemination. Public-availability-certified sale events = 0; signal-eligible accessions = 0.
- Descriptive Form 144/Form 4 crosswalk remains 44 proposed-sale rows across 41 Form 4 accessions. It is explicitly `DESCRIPTIVE_CROSSWALK_ONLY_NO_SIGNAL`; 21 multi-owner accessions, 36 accessions without single-owner identity, and 10 transaction-reuse cases remain quarantined. Intraday execution time is unknown; historical F80 membership is unverified; alpha test is not authorized.
- The latest jobs/logs confirm the source ledgers remain append-only and unreconciled events are not imputed. Seven artifacts (including the Phase 403 capture, Phase 665 PIT join, Phase 727 acceptance reconciliation and Phase 687 crosswalk) are retained for 90 days.

## Other Actions / repository inspection
- ETFIQ Phase 787 [51915491805]: offline regression and live capture passed; artifact 17899805723 remains unexpired. Existing evidence remains two prospective signals / one completed paired outcome; no independent inference or alpha promotion.
- SEC 13F [51885182806]: both jobs passed; artifact 17887775343 remains unexpired; no new eligible signal in the prior evidence state.
- Coordinator [52025271192]: observational-only dry run; zero active/queued workflows, zero dispatches, zero vendor requests or production/strategy changes.
- Inspected 100 open PRs plus the second page (remaining open PRs), and 200 branch entries across the first two pages. No PR/branch was merged, deleted or modified.
- Current Market History PR comparisons against main: #356 is 2 commits ahead / 88 behind; #354 is 3 ahead / 92 behind; #348 is 10 ahead / 409 behind. All are diverged drafts; do not merge blindly. Their bounded pilot/census evidence should be reconciled from existing branches rather than re-running or creating duplicate workflows.
- No new Short Flow evidence was inspected or integrated; ownership remains with its separate monitor.

## Public data-source documentation correction — Market History
The current official documentation clarifies an earlier conflicting interpretation:
- The US equities guide describes `stocks/us` as one-minute OHLCV from the US consolidated tape (all US exchanges together), since January 2016; daily bars are coarser bars derived from that stored source. The separate IEX feed is not the source of the default consolidated `stocks/us` dataset.
- The bars schema states native-feed bars have `is_gap=false` / `gap_fill_method=0`; vendor-reconstructed bars are flagged `is_gap=true` / `gap_fill_method=4`. The current docs say this has so far affected stocks/us on 2021-10-25, and resampled bars containing such observations inherit the flag. Thus the earlier broad statement that 414/847 names had such gaps is not the current documented general state; keep the flags in any capture and test the actual current dataset.
- The guide still reports 15,760 tickers as of 2026-11-10 and says departed names missed from the catalogue were still being added as of 2026-11-26. Coverage completeness and historical membership therefore remain unproven. The no-key daily preview is one ticker per address every 30 seconds, limited to two years; bulk and multi-ticker queries require a key.
- Corrections/publication clocks do not provide superseded prior values. Strict point-in-time price vintages still require our own immutable prospective raw snapshots, response headers, receipt clocks, hashes and correction IDs.
- Official references checked 2026-12-27: [US-equity guide](https://getmarkethistory.com/docs/guides/historical-stock-market-data), [Bars schema](https://getmarkethistory.com/docs/bars/), [API reference](https://getmarkethistory.com/docs/api/reference), [Quickstart](https://getmarkethistory.com/docs/quickstart).

## Disposition
- The Market History consolidated-tape description improves source feasibility but does not certify complete survivor-free historical universe membership or strict PIT vintages. Do not admit it as a backtest panel yet.
- Reuse and reconcile Phase 785/789/790 evidence; no new source-engineering workflow.
- Phase 775–777 remain deterministic harness corrections, not market-data backtest evidence.
- Phase 499 remains the controlling MOM120 standalone rejection; Phase 426 is not a fresh holdout; F80 remains optional.
- Global maturity remains **15.0%**. No statistical alpha, net economic edge, or independent chronological OOS gate changed.
- No strategy, production, capital or exposure change; no paid data, key provisioning, vendor contact or purchase. Paid-data spend USD 0.
