# Phase 744 — CFTC TFF release-exception and revision ledger

**Audit cutoff:** 2026-11-30 11:41:05 UTC  
**Status:** COMPLETE_DOCUMENTED_EXCEPTION_AND_REVISION_LEDGER; MERGED  
**Parent:** [Phase 743 — DataHub metadata/PIT feasibility](PHASE743_CFTC_TFF_DATAHUB_METADATA_PIT_FEASIBILITY_2026-11-30.md)

## Executive decision

The official CFTC record documents numerous schedule exceptions, corrections and structural changes. It does **not** provide a complete per-report first-publication timestamp or row-level as-published vintage history. Historical TFF point-in-time use remains **NO-GO**. Prospective first-seen capture remains the only admissible availability clock for new observations.

## 1. Repository and Actions preflight

Before authoring this phase, checked the latest 100 repository Actions runs (9,023 total), open PRs, branch heads, recent commits, main research state, relevant jobs, step summaries, logs and artifacts.

- Latest 100 Actions runs: no queued, in-progress, waiting or requested run.
- Latest main post-merge run: [46403329324](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46403329324), Phase 740, success; offline regression and artifact upload succeeded. Artifact [15370602461](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46403329324/artifacts/15370602461).
- Phase 742 live archive audit: [46407303986](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46407303986), success; the cftc-archive-audit job passed parser/overlap tests and downloaded/audited all 36 official archives. Artifact [15373900703](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46407303986/artifacts/15373900703), 21,069,692 bytes.
- Phase 743 PR regression runs [46408110521](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46408110521) and [46408110409](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46408110409) succeeded; 21 and 16 tests passed. Phase 743 was documentation/manifest-only and produced no standalone artifact.
- Phase 742 logs confirm successful downloads, tests and artifact upload. Phase 743 logs confirm all 21/16 regression tests passed.
- MAIN before this phase: 4c13eed9c26b7d6b948eaf94a0e322b8e2a2d12d.
- Only open PR found: [#280](https://github.com/jafelix81/NuevaEstrategia/pull/280), still draft and intentionally retained. Its branch remains divergent; no rebase or merge was attempted.
- No existing Phase 744 branch or workflow was present. No existing workflow was active or duplicated.

The current CFTC schedule lists a delayed November 30, 2026 report at 15:30 ET. At the audit cutoff, 11:41:05 UTC (06:41:05 ET), that scheduled time had not occurred. No manual dispatch or duplicate poll was made; the natural prospective collector remains authoritative.

## 2. Official sources reviewed

1. [COT Historical Special Announcements](https://www.cftc.gov/MarketReports/CommitmentsofTraders/HistoricalSpecialAnnouncements/index.htm) — dated notices from 2008–2026.
2. [COT Release Schedule](https://www.cftc.gov/MarketReports/CommitmentsofTraders/ReleaseSchedule/index.htm) — tentative normal schedule: 15:30 ET, usually Friday, positions from the prior Tuesday; holidays may delay one or two days.
3. [CFTC delayed-report schedule, Jan. 29, 2019](https://www.cftc.gov/PressRoom/PressReleases/7864-19) — 2018 shutdown catch-up.
4. [CFTC Nov. 18, 2025 catch-up announcement](https://www.cftc.gov/PressRoom/PressReleases/9138-25) and [Dec. 9, 2025 acceleration](https://www.cftc.gov/PressRoom/PressReleases/9147-25).
5. [CFTC ION impact statement, Feb. 10, 2023](https://www.cftc.gov/PressRoom/PressReleases/8655-23) and [Feb. 16 postponement](https://www.cftc.gov/PressRoom/PressReleases/8662-23).
6. [CFTC semiweekly COT plan, Oct. 27, 2026](https://www.cftc.gov/PressRoom/PressReleases/9316-26).

Evidence limitation: no raw HTML snapshot or source-page hash was captured. The manifest is a curated structured evidence register with official URLs and explicit scope labels, not a byte-for-byte source archive.

## 3. Findings

The manifest contains 29 dated events or event groups. It deliberately distinguishes:

- TFF-explicit notices;
- generic COT notices whose TFF applicability is unverified;
- market-specific candidates whose report-family coverage is unverified;
- explicitly non-TFF corrections;
- notices explicitly saying TFF was unaffected.

Confirmed TFF-specific facts:
- Historical TFF backfill to June 2006 was published on 2010-12-03. Never backdate those observations.
- The TFF Futures-and-Options-Combined report for 2014-04-22 was announced available on 2014-04-28.
- CBOE Bitcoin futures were added to TFF in December 2017, a structural coverage break.

Important exceptions:
- 2011 MF Global account transfers and market-level reporting gaps.
- 2012 VIX report labeled Oct. 30 but reflecting Oct. 26 positions.
- 2012 account-classification updates.
- 2013 PG&E Citygate Financial Basis omissions/corrections.
- 2014 premature generic COT publication.
- 2015 file-format revision and premature/incomplete publication.
- 2018–2019 shutdown and catch-up.
- 2023 ION delays and later open-interest adjustments.
- 2025 appropriations-lapse catch-up schedule.
- 2026 holiday schedule and announced semiweekly COT plan.

A key negative control: the March 2014 soybean-options correction listed Legacy, Index Supplement and Disaggregated report families, not TFF. Another: in September 2018 CFTC said Legacy concentration ratios were wrong but TFF ratios were accurate. These must not be propagated into TFF.

## 4. Point-in-time disposition

### Pre-launch backfill

TFF publication began in July 2010. CFTC's Dec. 3, 2010 notice states that historical TFF data back to June 2006 were then published.

For report dates 2006-06-13 through 2010-07-13:
- First documented historical publication date: **2010-12-03**.
- Exact intraday publication timestamp: **not established**.
- Conservative earliest use: next regular session, **2010-12-06**.
- Use on original report dates: prohibited.

### Normal schedule is not actual publication evidence

The usual Friday 15:30 ET schedule is a planning convention, not a certified historical receipt timestamp. The CFTC record includes early publication, incomplete publication, delayed/corrected reports, shutdown catch-up, ION delays, and holiday shifts. Report date plus three calendar days must not be used as an actual PIT timestamp.

### Revision-vintage evidence remains incomplete

The special-announcement page is an exception log, not a complete weekly release calendar or row-level revision ledger. Phase 743 found no per-row first-publication timestamp or archived changelog in TFF_All. Current annual compressed archives are not immutable as-published snapshots.

The Phase 744 ledger identifies documented exceptions and forbids unsafe assumptions; it cannot reconstruct every original weekly publication or every revised vintage.

### Semiweekly plan

The Oct. 27, 2026 announcement describes Monday data on Wednesday and Wednesday data on Friday at 15:30 ET. It does not establish a TFF Futures-Only implementation date. Keep weekly preregistrations separate. Do not stitch weekly and semiweekly observations or shorten maturity windows without TFF-specific reports, first-seen receipts and a separate preregistration.

## 5. Research decision

**Historical TFF PIT: NO-GO.** The exception ledger is not a complete actual-publication calendar, exact first-publication clock or full revision-vintage archive.

**Prospective TFF capture: CONTINUE.** Use the Phase 384 scheduled collector's UTC first_seen_utc upper bound and the next eligible XNYS session. Keep raw rows and revisions append-only; do not backdate. The Nov. 30 scheduled release was not yet due at the audit cutoff.

Phase 646 Russell and Phase 387 ES/NQ preregistrations remain unchanged. The Phase 646 fixed archive reference is permitted only as a pre-sample distribution persisted before prospective observations; it is not a historical signal or return sample. Phase 420's rolling-rank dependence correction supersedes Phase 419's independent-binomial planning.

No historical prices/outcomes were accessed. No backtest, OOS, bootstrap, LOO or holdout test was run. No signal was promoted.

## 6. Validation and controls

The offline validator checks:
- unique event IDs and valid ISO dates;
- official CFTC source URLs;
- pre-launch backfill and conservative-use rules;
- seven 2023 ION catch-up vintages;
- all 13 rows of the 2025 revised schedule without falsely labeling announced dates as observed publication;
- explicit TFF vs generic COT vs non-TFF scope;
- the Legacy-only 2018 concentration correction exclusion;
- no assumed 2026 TFF semiweekly transition;
- no signal/PIT promotion and frozen-baseline guardrails.

It makes no network requests and does not mutate raw source data, historical backfill, prospective events or production files.

## Integration\n\n- [PR #311](https://github.com/jafelix81/NuevaEstrategia/pull/311) merged to main at `aa9157fcc7c9d35c157cf51067bd03d4bf57275f`.\n- Final PR workflow: [46412723855](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46412723855), success; artifact [15376160992](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46412723855/artifacts/15376160992).\n- Cross-phase regression checks: [Phase 460 run 46412723837](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46412723837) and [Phase 461 run 46412723888](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46412723888), both success.\n\n## Frozen controls

- Signals promoted: **0**.
- Historical TFF PIT panel: not created.
- Historical TFF backtest: not allowed.
- New OOS / bootstrap / LOO: **0**.
- Holdout: untouched.
- Paid data spend: **USD 0**.
- Production, universe, capital, exposure, costs, parameters and holding-period policy: unchanged.
- F80_TOP20_PARTIAL50_BASELINE_C20: **FROZEN**.

Next: continue natural prospective TFF capture. If TFF-specific semiweekly transition occurs, prove it from reports and first-seen receipts before preregistering a separate cadence-specific study. In parallel, return to SEC effective-dated identity, historical F80 membership and the unresolved 13F/N-PORT cohort.
