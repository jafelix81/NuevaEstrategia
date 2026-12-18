# Smart Money Research execution audit — 2026-12-18 14:38 UTC

## Preflight and Actions
Read the default-branch Control Center first, then `research/SMART_MONEY_RESEARCH_CROSS_CHAT_AUDIT_2026-12-01.md`. Current main is `523f31cc4d9228ae2e1bb8129253c3e1182facc0`.

Fetched the latest 30 repository Actions runs. All 30 are completed. Repository-wide `in_progress` and `queued` queries each returned zero. The newest runs are Form 144 [50315357625](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50315357625) and 13F [50314973872](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50314973872); both were inspected at job and log level. No workflow was dispatched. Open-PR and branch inventories returned first pages of 100; they are not claimed exhaustive.

## New SEC captures

### Form 144 — run 50315357625
Both `offline-regression` and `live-capture` succeeded. The post-capture Phase 665/727 joins reconciled all 3,527 event accessions with zero unresolved acceptance joins, zero upper-bound mismatches and zero duplicate event/reconciliation accessions. Cumulative state: 3,335 research-observation-eligible accessions; 1,434 with formal plan date and research-observation eligibility; 3,527 structured-detail accessions. Public availability certified = 0; signal eligible = 0. The crosswalk remains descriptive only: 32 proposed-sale rows, 29 matched Form 4 accessions, 13 multi-owner quarantines, five without single-owner identity and 10 ambiguous transaction-reuse quarantines. No signal was admitted.

Artifacts (all unexpired):
- [17235690106](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50315357625/artifacts/17235690106), SHA-256 `9921cff8934624845d4f2609c9362890d02be31644fe330b43fb00ed71d087d0`.
- [17235461343](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50315357625/artifacts/17235461343), SHA-256 `3921a8b40197035a5dc719c4765d7df2d615a66e137abbd254875db29d5c23a7`.
- [17235437291](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50315357625/artifacts/17235437291), SHA-256 `0adefc2d7edae47ae87faa81bfe3da59bf66ea6ea4e29b7e0a055a8312aae71d`.
The live capture pushed commit `523f31cc4d9228ae2e1bb8129253c3e1182facc0`.

### 13F — run 50314973872
Both jobs succeeded and all four feed snapshots were complete. Six new accession observations were found: four in 13F-HR and two in 13F-HR/A. Six metadata observations passed the feed-observation eligibility check, but research-observation eligible = 0 and signal eligible = 0. No holdings/XML were downloaded. The feed snapshots had no page errors and zero cross-feed duplicate occurrences.

Artifact [17235541467](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50314973872/artifacts/17235541467) is unexpired; SHA-256 `b3537cd20290e74a382fc02a5461e66fb0125c1a35a9f04d5d5d85c5c1ef5102`.

## CFTC source clock — fresh public lookup
At the 14:38 UTC audit cutoff, the CFTC's December 18 report was still not due: the official schedule sets release at 3:30 p.m. ET / 20:30 UTC. The official reports page still lists reports dated December 14; TFF_All remains last updated December 16. Do not treat the December 18 report as missed. Existing Phase 384 weekday polling owns capture; no manual poll or duplicate workflow.

Official sources:
- [CFTC release schedule](https://www.cftc.gov/MarketReports/CommitmentsofTraders/ReleaseSchedule/index.htm)
- [CFTC reports page](https://www.cftc.gov/MarketReports/CommitmentsofTraders/index.htm)
- [TFF_All dataset](https://publicreporting.cftc.gov/Commitments-of-Traders/TFF_All/udgc-27he)
- [CFTC semiweekly announcement, Dec. 14, 2026](https://www.cftc.gov/PressRoom/PressReleases/9336-26)

SEC's official 13F archive lists September–November 2026 (104.09 MB), but that ZIP has not been downloaded, hashed, parsed or reconciled in this run: [SEC Form 13F data sets](https://www.sec.gov/data-research/sec-markets-data/form-13f-data-sets).

## PR #349 / Phase 786
PR #349 remains open and Draft, with no submitted reviews. Current compare against main is diverged: eight commits ahead / 30 behind, merge base `d9bfa650ad25428fd51c8d3e5c37e1f44c329ba5`. The prior 8/8 exact-head CI is stale relative to current main. Do not merge before reconciliation and new exact-head CI. Existing source review still identifies historical submissions resolution beyond `filings.recent` and crash-safe/self-healing paired raw/metadata snapshots as unresolved. No live SEC CompanyFacts request was made.

## Scientific disposition
The new SEC captures improve prospective feed metadata only. They do not establish public availability, signal eligibility, predictive information or returns. No new Short Flow finding was independently verified; the subordinate monitor was not duplicated. Phase 499 remains the controlling MOM120 rejection; Phase 426 is not a fresh holdout; F80 remains optional. No lawful broad PIT price/security-master/delisted-return panel was newly admitted. **Global maturity remains 15.0%**; statistical edge, net economic edge and independent chronological OOS remain unproven. No paid data, vendor contact, strategy, production or capital change.
