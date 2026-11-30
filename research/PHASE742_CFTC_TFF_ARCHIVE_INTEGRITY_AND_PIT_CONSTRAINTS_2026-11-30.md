# Phase 742 — CFTC TFF full historical archive integrity and PIT constraints

**Date:** 2026-11-30  
**Status:** COMPLETE_ARCHIVE_INTEGRITY_AUDIT  
**PR:** [#309](https://github.com/jafelix81/NuevaEstrategia/pull/309)  
**Workflow:** [Run 46407303986](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46407303986)  
**Artifact:** [15373900703 — 36 source ZIPs + summary](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46407303986/artifacts/15373900703)

## Executive result

The public CFTC Traders in Financial Futures (TFF) archive set is technically retrievable and internally consistent enough to justify a point-in-time publication-calendar and revision-vintage phase. It is **not yet eligible for historical model use**.

We audited all 36 archive files exposed by the official index: 18 Futures-Only and 18 Futures-and-Options-Combined. All 36 ZIP SHA-256 values were independently checked against the downloaded artifact. No raw rows were committed to the repository.

## Archive coverage and integrity

The catalog contains, for each report type:
- the 2006–2016 aggregate archive;
- the archive beginning July 20, 2010;
- annual archives for 2011–2026.

| Metric | Futures-Only | Futures-and-Options-Combined |
|---|---:|---:|
| 2006–2016 aggregate rows | 18,911 | 18,916 |
| 2006–2016 report dates | 551 | 551 |
| 2017–2026 annual rows | 28,606 | 28,655 |
| 2017–2026 report dates | 516 | 516 |
| Non-overlapping 2006–2026 rows* | 47,517 | 47,571 |
| Non-overlapping report dates* | 1,067 | 1,067 |
| Earliest report date | 2006-06-13 | 2006-06-13 |
| Latest report date | 2026-11-17 | 2026-11-17 |

*The non-overlapping count uses the 2006–2016 aggregate plus 2017–2026 annual files. It deliberately does not add annual 2010–2016 files again.*

Every archive has 87 columns. There are two header-schema hashes: six 2010–2012 annual/start files use the header Report_Date_as_MM_DD_YYYY; the other 30 use Report_Date_as_YYYY-MM-DD. The parser selects the explicit report-date field and cross-checks it against As_of_Date_In_Form_YYMMDD when both exist.

- 119,342 row-level date cross-checks; zero mismatches.
- Zero invalid report dates.
- Zero missing CFTC contract market codes.
- Zero duplicate (report date, CFTC contract market code) keys.
- 36/36 ZIP hashes verified against the artifact.
- Futures-Only and Futures-and-Options-Combined remain separate products.

The 2026 annual files contain 46 report dates and stop at 2026-11-17 at capture time. The CFTC's 2026 release schedule listed a delayed November 30 release; the next report was not yet present in this archive snapshot.

## Aggregate-versus-annual overlap

We compared the 2006–2016 aggregate with each annual/start archive for 2010–2016: 14 format/year comparisons.

- All 14 have identical report-date/market-code key sets.
- All 14 exactly match the 17 raw position fields (including open interest).
- All 14 exactly match the 17 reported change-in-position fields.
- Zero raw-position mismatch cells; zero change-field mismatch cells.
- 10/14 comparisons match every compared column.
- The four non-exact comparisons are 2015 and 2016 in both formats. Their 44 mismatching cells are limited to derived percentage-of-open-interest and concentration fields. There are zero mismatches in other fields.

**Disposition:** use raw positions and open interest as the candidate source fields; recompute simple percentages from those raw counts. Do not consume published percentage/concentration fields as invariant without a separate reconciliation. Concentration ratios cannot be reconstructed from the aggregate position buckets alone and should be excluded or pinned to a single explicitly identified source vintage. This overlap test does not prove full historical revision-vintage stability.

## Point-in-time availability: critical restriction

CFTC's FY2010 performance report says TFF publication began in July 2010. The CFTC's historical special-announcement page states that on **December 3, 2010** it published historical TFF-COT data back to June 2006.

The downloaded 2006–2016 aggregate contains the following pre-launch/backfilled observations dated before July 20, 2010:

| Format | Rows | Report dates | Market codes | Date span |
|---|---:|---:|---:|---|
| Futures-Only | 6,785 | 214 | 47 | 2006-06-13 to 2010-07-13 |
| Futures-and-Options-Combined | 6,788 | 214 | 47 | 2006-06-13 to 2010-07-13 |

Those observations were not available contemporaneously on their report dates. For a PIT backtest, they must be treated as a historical backfill first known no earlier than **2010-12-03** (and, absent an exact intraday timestamp, only usable from a conservative subsequent session). They must never be backdated into 2006–2010.

The normal COT schedule is Friday at 3:30 p.m. ET for positions as of the prior Tuesday, but the CFTC documents holiday shifts and operational delays. Examples include the 2023 ION reporting incident and the 2025 appropriations lapse, when reports were published later in chronological catch-up batches. A fixed report-date-plus-three-days clock is therefore not acceptable.

The October 27, 2026 announcement of a planned move to semiweekly COT publication by year-end is a watch item; TFF-specific implementation and an effective date have not been verified, so no cadence change is assumed.

## Research interpretation

TFF categories (Dealer/Intermediary, Asset Manager/Institutional, Leveraged Funds and Other Reportables) are broad business-activity classifications, not named beneficial owners and not proof of informed trading. This is a possible **macro risk-regime** input, not single-stock institutional flow.

Candidate future tests, only after PIT and revision controls:
1. S&P 500 / Nasdaq futures net positions and changes scaled by open interest.
2. Positioning extremes and 1–4 week changes, with a separate Futures-Only vs Combined robustness comparison.
3. Residual positioning changes after controlling for recent market returns and volatility, to distinguish predictive information from trend chasing.
4. Incremental value over the frozen LTM/F80 risk regime, using identical exposure and costs.

Avoid double counting standard, E-mini and consolidated stock-index contracts. The CFTC notes that consolidated S&P/Nasdaq markets combine fungible contracts and adjust mini positions to standard-contract size; the consolidated series should not be added to its constituents.

## Gate decision and next phase

**Conditional GO:** build a point-in-time release calendar and revision ledger.  
**NO-GO:** backtest, signal promotion or production use until actual publication dates, historical backfill treatment, corrections and source-vintage rules are encoded.

Phase 743 should reconstruct actual publication availability from the CFTC release schedule and historical special announcements, including 2010 backfill, 2011 account/reporting issues, 2014–2015 early/incomplete releases, 2023 ION delays, 2025 shutdown catch-up and 2026 holiday/schedule changes. Only then build an effective PIT panel.

No backtest, OOS, bootstrap, LOO or holdout test was run. No signal was promoted. Paid data spend: USD 0. Production and universe were not changed. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.

## Primary sources

- [CFTC Historical Compressed archive index](https://www.cftc.gov/MarketReports/CommitmentsofTraders/HistoricalCompressed/index.htm)
- [CFTC COT Release Schedule](https://www.cftc.gov/MarketReports/CommitmentsofTraders/ReleaseSchedule/index.htm)
- [CFTC COT Historical Special Announcements](https://www.cftc.gov/MarketReports/CommitmentsofTraders/HistoricalSpecialAnnouncements/index.htm)
- [CFTC FY2010 Performance Report — TFF began in July 2010](https://www.cftc.gov/sites/default/files/reports/summary/2010/2010summary0402.html)
- [CFTC November 18, 2025 catch-up publication press release](https://www.cftc.gov/PressRoom/PressReleases/9138-25)
- [CFTC October 27, 2026 semiweekly COT announcement](https://www.cftc.gov/PressRoom/PressReleases/9316-26)
