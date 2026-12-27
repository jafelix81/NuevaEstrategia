# Smart Money Research execution audit — 2026-12-27 09:38 UTC

## Scope and method
Read `research/SMART_MONEY_RESEARCH_CONTROL_CENTER.md` first and then `research/SMART_MONEY_RESEARCH_CROSS_CHAT_AUDIT_2026-12-01.md`. Inspected the latest 100 repository Actions runs, jobs/logs/artifact metadata for the latest relevant SEC/CFTC/ETFIQ runs, current open PR pages, branch pages, current main research tree, Phase 775–777 lab files, Phase 787 committed state, Phase 790 source/workflow/PR comments, and current Market History API documentation.

## Repository / automation state
- Latest 100 Actions runs: 0 queued or in-progress.
- Latest relevant runs:
  - Form 144 #52070007941: offline and live jobs successful; seven artifacts, all unexpired.
  - Coordinator dry run #52062618888: successful; no artifact.
  - ETFIQ #51915491805: offline and live jobs successful; artifact 17899805723.
  - Form 4 #51888017916: offline and live jobs successful; artifact 17888089957.
  - 13F #51885182806: offline and live jobs successful; artifact 17887775343.
  - CFTC TFF #51883785551: prospective capture successful; artifact 17886467393.
- Open PRs: 107 across two pages. Branches: 423 across pages. No branch or PR was modified, merged, rebased, or deleted.

## SEC / CFTC latest evidence
- Form 144 #52070007941: 52 feed observations appended (50 Form 144, 2 Form 144/A); no new accession, no new XML/detail rows, no eligible signal. Cumulative structured ledger 3,909 accessions / 25,756 rows. Acceptance join: 3,909 events, 350 acceptance clocks recovered, zero unresolved/conflicts. Crosswalk: 44 proposed-sale rows / 41 Form 4 accessions; 21 multi-owner accessions quarantined; zero public-availability-certified and zero signal-eligible.
- Form 4 #51888017916: both jobs successful; zero new accessions; structured/footnote/owner outputs remain descriptive and non-signal.
- 13F #51885182806: both jobs successful; four feed snapshots complete; zero new accessions and zero signal eligibility.
- CFTC TFF #51883785551: prospective capture job successful; no newly verified economic or eligible signal result.

## Phase 787 — ETFIQ correction and current state
The prior 08:38 Control Center note incorrectly identified #51749829766 as the latest ETFIQ run. The actual newer run #51915491805 (2026-12-26 07:27 UTC) passed both jobs and committed a new observation.
- Latest signal: flow as-of 2026-12-23; first receipt 2026-12-26 07:28:28.758601Z; one completed XNYS session age; 1,166 valid stock ETFs; positive-flow breadth 18.782%; 20-session SPY momentum +2.507%.
- Candidate selects SH; 20-session SPY momentum comparator selects SPY.
- Entry is scheduled for 2026-12-28, exit 2026-12-29. No outcome exists yet as of 2026-12-27 09:38 UTC.
- One earlier completed observation (2026-12-18 to 2026-12-21) had both candidate and comparator selecting SH. Net return at 10 bps/side was -0.7587%; paired excess was 0 bps.
- Analysis remains `INSUFFICIENT_INDEPENDENT_OBSERVATIONS`, n=1. No statistical or economic alpha claim. No manual dispatch.

## Market History Phase 790
PR #356's current collector calls `/api/v1/universe` with `timeframe=1d` but omits `bars=1`, uses a 20,000-row page and no authentication. Its 20,866 rows are catalogue/listing identity evidence only, not exact daily-bar coverage. Current docs confirm exact count mode requires `bars=1`, authenticated free account/key, and `limit<=1000`; counting itself consumes no bars. The no-key endpoint still supports catalogue listing and free single-ticker daily previews, but not exact bulk counts. Exact-count rerun is blocked only by the free API key; no paid data route is needed or authorized. PR #356 is 2 commits ahead / 105 behind main and should not be merged as-is.

## Independent Alpha
Phase 775–777 corrected cost, bitemporal membership, return-vintage, timezone-clock and active-universe gates and their tests/reports are present on main. These are code-level gates only. No lawful, reproducible PIT stock-price/terminal-delisting-return panel has been admitted; no candidate economic backtest or untouched OOS result exists. Phase 29 remains inadmissible because of its uncharged COST_BPS and non-PIT Yahoo/static universe. Phase 499 remains the controlling MOM120 rejection; Phase 426 is not a fresh holdout.

## Short Flow
No newer verified Short Flow evidence file was present in the current main research tree. No Short Flow workflow or monitor was duplicated.

## Decision
Global maturity remains **15.0%**. No statistical edge, net economic edge, or independent chronological OOS gate changed. No production/portfolio/capital changes. Paid-data spend: USD 0.
