# Smart Money execution audit — 2026-12-20 20:38 UTC

## Scope
Read the canonical Control Center first and the 2026-12-01 cross-chat audit. Checked recent main commits, relevant PRs, first 100 branch results, latest known coordinator/Form 144 runs, both Form 144 jobs and complete job logs, artifacts, and fresh public ETFIQ/SEC/Cboe pages.

## GitHub execution
- Newest main commit: `eaea8c09343d8f8a7edf0839d47d0d50fd83f56c`, created 2026-12-20 18:54:34Z by the Form 144 live-capture workflow. It follows Control Center commit `4093c961958866d60781576d7e9fc888f2d88f3e`.
- Form 144 run [50665962950](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50665962950) completed successfully at 18:54Z. Offline-regression job 156339063737 and live-capture job 156339201144 both succeeded; both job records and full logs were inspected. Seven artifacts are unexpired through 2027-03-20.
- Coordinator [50665012533](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50665012533) completed successfully at 18:45Z. Its complete job log confirms observational-only operation and zero other active/queued runs at that time, zero dispatches and zero vendor/data requests.
- The coordinator predates the Form 144 run and the available GitHub connector does not expose a repository-wide latest-run listing. Therefore this audit does not claim a current repository-wide zero-active/queued state after 18:45Z.
- The first 100 branch results were inspected; a continuation cursor remains. Open PR search shows #786, #785 and older draft research PRs. PR #350 (Phase 787) is merged; #339–#342 and #348–#349 remain open/draft. No branch or PR was changed.

## Form 144 capture
- Run 50665962950 appended 50 feed-observation rows and wrote zero events; no new Form 144 or Form 144/A accessions, XML resolutions or structured-detail parses.
- Form 144's previous latest accession was present and its poll interval was bounded. Form 144/A returned an empty page and its prior latest accession was absent, so that feed's interval remains unbounded; no new accession was inferred.
- Post-capture Phase 665 reports 3,651 structured-detail accessions, 3,459 research-observation-eligible accessions, 1,567 formal plan-date accessions, and 1,497 with both plan date and research-observation eligibility. Public availability certified = 0; signal eligible = 0; cross-ledger PIT mismatches = 0.
- Phase 727 reconciled all 3,651 event accessions: 3,301 acceptance clocks were already matching and 350 were recovered from the reconciliation sidecar; zero remain unresolved. Acceptance time is not exact public dissemination.
- Form 144/Form 4 crosswalk remains descriptive only: 32 proposed-sale rows, 13 multi-owner accessions quarantined, 10 Form 4 accessions without single-owner identity, zero signal-eligible matches.
- The workflow's append-only commit is `eaea8c09343d8f8a7edf0839d47d0d50fd83f56c`. Seven artifacts are listed on the run; primary capture artifact 17381389090 and post-capture reconciliation artifact 17382525030 are unexpired.

## Phase 787
- No new Phase 787 run or completed outcome was identified in the inspected current-main records. PR #350 is merged.
- The frozen prospective sample remains one SH-vs-SH signal: flow as-of 2026-12-16, breadth 20.3686% (210/1,031 valid equity ETF rows), SPY 20-session momentum −4.9547%, known 2026-12-18 19:07:04Z; entry at the Dec. 18 XNYS close and exit at the Dec. 21 close.
- Dec. 21 is still future at this audit time. Completed outcomes = 0; independent observations = 0; no cost result or inference is available. No public data was retrofitted and no parameters changed.

## Fresh public information
- ETFIQ daily page: latest daily report is Dec. 17, 2026, +$44.1bn across 3,534 funds; IVV +$23.0bn and SPY −$5.9bn. [Daily report](https://etfiq.com/flows/daily/)
- ETFIQ aggregate page as of Dec. 17: weekly +$83.6bn across 3,620 funds; stocks +$62.5bn, bonds +$12.9bn. [Fund flows](https://etfiq.com/flows/)
- Separate ETFIQ weekly report for Dec. 14–18: +$107.6bn across 3,909 funds, 1,662 partially counted; stocks +$85.3bn, bonds +$13.1bn, IVV +$30.8bn, SPY −$10.5bn. Keep this reporting window distinct from the daily/aggregate Dec. 17 pages. [Weekly report](https://etfiq.com/flows/weekly/2026-12-18/) · [Press summary](https://etfiq.com/press/).
- SEC 13F data page lists coverage July 2013–November 2026 and a 104.09 MB Sep–Nov 2026 ZIP. This does not establish accession-level first-public clocks or PIT security identity. [SEC 13F data sets](https://www.sec.gov/data-research/sec-markets-data/form-13f-data-sets).
- Cboe lists consolidated short-interest files through Dec. 18, 2026. Listing verified only; no file contents were downloaded or interpreted because Short Flow owns that work. [Cboe Short Interest](https://www.cboe.com/markets/us/equities/market-statistics/short-interest/).

## Scientific disposition
Global maturity remains **15.0%**. No candidate has demonstrated incremental statistical edge, net economic edge or independent chronological OOS validation. Phase 499 remains the controlling MOM120 rejection; Phase 426 is not a fresh holdout; F80 remains optional. Phase 787 remains pending its first completed outcome. No new verified Short Flow finding was integrated. No paid data, vendor contact, workflow dispatch, strategy, exposure, production or capital change.
