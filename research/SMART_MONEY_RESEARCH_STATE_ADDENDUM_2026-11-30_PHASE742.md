# Smart Money Research — Phase 742 addendum (2026-11-30)

**Status:** complete archive-integrity audit; no model test.  
**PR:** [#309](https://github.com/jafelix81/NuevaEstrategia/pull/309)  
**Run:** [46407303986](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46407303986)  
**Artifact:** [15373900703](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46407303986/artifacts/15373900703)

- 36 official TFF archives (18 Futures-Only, 18 Futures-and-Options-Combined) retrieved; 36/36 ZIP SHA-256 values verified. 87 columns per archive, two date-header schema variants.
- 119,342 row-level report-date/as-of-date cross-checks, zero conflicts. Zero invalid dates, missing CFTC market codes or duplicate (report date, CFTC market code) keys.
- Non-overlapping archive construction (2006–2016 aggregate + 2017–2026 annual): 47,517 Futures-Only rows and 47,571 Combined rows over 1,067 report dates, 2006-06-13 through 2026-11-17.
- Fourteen 2010–2016 aggregate/annual comparisons: raw positions and change fields matched exactly. Forty-four differences are confined to derived percentage-of-open-interest/concentration fields in 2015–2016. Do not treat those derived fields as invariant.
- Critical PIT restriction: CFTC began publishing TFF in July 2010; its December 3, 2010 announcement says historical TFF data back to June 2006 was published then. The 6,785 Futures-Only and 6,788 Combined rows dated 2006-06-13 to 2010-07-13 are backfill, not contemporaneous data; first usable no earlier than 2010-12-03, conservatively from a subsequent session.
- Ordinary Friday 15:30 ET publication is not a universal availability clock. Holiday changes, 2023 ION delays, 2025 shutdown catch-up and 2026 schedule changes require a release-date ledger.
- TFF is a broad market-regime hypothesis, not named institutional flow. No PIT panel, backtest, OOS, bootstrap, LOO or holdout test. No signal promoted; no paid data; baseline unchanged.

**Next:** Phase 743 — reconstruct actual publication dates and revision vintages before any CFTC feature engineering or backtest. Keep Futures-Only and Combined separate. Do not infer TFF's adoption of the 2026 semiweekly schedule until CFTC confirms it for this report.
