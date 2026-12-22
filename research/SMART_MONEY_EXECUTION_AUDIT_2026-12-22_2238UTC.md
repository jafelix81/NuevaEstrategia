# Smart Money Research execution audit — 2026-12-22 22:38 UTC

## Canonical state and GitHub inspection
Read the Control Center first (blob `68d3be4e445820e073617f71f7826538e2ea79bb`) and the 2026-12-01 cross-chat audit. Global maturity remains 15.0%; statistical edge, net economics and independent chronological OOS remain unpassed.

Verified known latest workflow runs, jobs, logs and artifacts:
- Phase 787 run [51002266728](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51002266728): both jobs successful; 17/17 tests. The live log confirms 986 valid stock ETF rows, signal ineligible for `INSUFFICIENT_DAILY_STOCK_ETF_COVERAGE`, SPY TRI last date Dec. 18, and no completed outcomes/cost results. Artifact 17522348218, 712,747 bytes, SHA-256 `400624da345064757ad2d3cac7dd15eeab0e272fe13dda7e576e9d3ab0a82d55`.
- Form 4 run [51148382993](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51148382993): both jobs successful. Live log confirms 81 new accession events; 14,123/14,123 Form 144 sale events reconciled; signal-eligible matches 0. Artifact 17585821297, 9,231 bytes, SHA-256 `ed7f3351a24f0a429408b38124057eb0d0b0b5ab831fbbf7f66514f8a85c86e3`.
- 13F run [51151367913](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51151367913): both jobs successful, 37/37 tests. Log confirms 24 new accession metadata observations (2 HR, 22 HR/A), no XML/holdings downloads, zero research-eligible and signal-eligible. Three prior feed watermarks found; 13F-NT/A prior watermark not found. All four polls completed, but continuity caveat remains for NT/A. Artifact 17587370215, 882 bytes, SHA-256 `1b1608e24f47fd0747ff233f0fe0c46993580c3912138f6f2f5d2abbd829b1d4`.
- Form 144 run [51120494614](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51120494614): both jobs successful; latest artifact inventory and job steps verified. No new signal eligibility.
- Coordinator [51099704606](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51099704606) succeeded in observational-only mode, no dispatches.

The connector does not expose a repository-wide latest-runs listing endpoint. These known runs were inspected directly; this audit does not claim a fresh exhaustive active/queued inventory. No workflow was dispatched. Phase 787 branch `phase787-etfiq-equity-flow-breadth-oos` exists. PR #351 is open/draft and its body is stale: it claims no scheduled main run exists, contradicted by Phase 787 run 51002266728 whose artifact metadata identifies head branch `main`. No PR/branch mutation.

## Fresh public ETFIQ correction
The current ETFIQ daily report, crawled Dec. 22 and explicitly reporting flow as-of Dec. 18, now states **+$29.7bn across 3,802 funds**. This supersedes the earlier +$23.0bn / 2,893-fund value repeated in the 19:45 and 20:38 records. The latter should not be treated as the current Dec. 18 daily report value. The aggregate page also reports +$29.7bn / 3,802 for its one-day window; the current daily report itself now matches that figure. Source: https://etfiq.com/flows/daily/ .

The current ETFIQ-computed coverage index remains as-of Dec. 18 and reports 1,320 daily Stocks funds out of 1,990, with 58.7% asset coverage; 4,105 funds overall have daily data. It is a category coverage count, not a row count from the daily payload. Source: https://etfiq.com/data/flows/index.json . The current parser still directly filters flow rows on `category == "Stocks"` and counts 986. No contemporaneous, first-seen category mapping join has yet established that the 334 difference consists of valid, unique, non-held daily Stocks funds. Keep the 1,000 threshold frozen; do not retroactively relabel or promote the Dec. 18 observation. A mapping fetched now cannot establish its ex-ante availability at the prior signal time.

ETFIQ methodology states daily flow is based on share-count changes times prior NAV, dated to the later count day; estimated and held rows have distinct timing/eligibility rules. Flow is fund demand, not investor identity or price performance. Source: https://etfiq.com/methodology/flows .

## Disposition
- Correct the earlier Dec. 18 daily headline in future summaries to +$29.7bn / 3,802; retain historical reports as vintages rather than silently overwriting prior snapshots.
- Keep Phase 787 frozen and ineligible. Next useful step remains an offline same-vintage exact-identity taxonomy reconciliation with hashes, receipt clocks, duplicate/missing/unmatched/held counts; only then consider a prospective preregistered correction.
- Keep NT/A watermark caveat in the latest 13F capture.
- No Short Flow file was downloaded or monitor work duplicated.
- No alpha, net economic edge or independent OOS evidence. Phase 499 remains the controlling MOM120 rejection; Phase 426 is not a fresh holdout; Phase 29 remains inadmissible until cost/PIT defects are corrected.
- No strategy, capital, exposure, production, PR or branch changes; no paid data or vendor contact.
