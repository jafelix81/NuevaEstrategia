# Phase 741 — CFTC TFF historical archive and point-in-time feasibility audit

**Audit date:** 2026-11-30  
**Status:** CONDITIONAL GO for archive/release-calendar reconstruction; NO-GO for historical model use pending vintage and availability validation  
**Scope:** public-source feasibility only; no trading feature or return test

## 1. Executive finding

CFTC Traders in Financial Futures (TFF) is a materially more feasible historical source than the earlier checkpoint implied:

- The CFTC FAQ states that TFF historical data are available back to 2006-06-13.
- The CFTC Historical Compressed page exposes annual TFF Futures-Only and Futures-and-Options-Combined files from 2009 onward, plus a 2006–2016 combined historical file and an earlier TFF file beginning July 20, 2010.
- TFF is a broad financial-futures positioning source, not a single-stock flow feed. Its most plausible role is a market/risk-regime feature for index, rates, currency and volatility exposures, not a direct stock-selection signal.

Historical coverage is sufficient to justify a dedicated archive-integrity and publication-calendar audit. It is **not yet sufficient for a historical backtest**, because the report date is not the public-availability date and historical revision/vintage stability has not been demonstrated.

## 2. Historical coverage and fields

Official CFTC sources:
- [COT FAQ / historical coverage](https://www.cftc.gov/MarketReports/CommitmentsofTraders/index.htm): states TFF and Disaggregated reports are available back to 2006-06-13.
- [Historical Compressed archive index](https://www.cftc.gov/MarketReports/CommitmentsofTraders/HistoricalCompressed/index.htm): lists annual TFF Futures-Only and Futures-and-Options-Combined files from 2009 onward, plus a 2006–2016 historical file.
- [TFF Futures-Only Data Hub](https://publicreportinghub.cftc.gov/Commitments-of-Traders/TFF-Futures-Only/gpe5-46if): public OData export; last updated 2026-11-20 at this checkpoint.
- [TFF Combined Data Hub](https://publicreportinghub.cftc.gov/Commitments-of-Traders/TFF-Combined/yw9f-hn96): separate futures-and-options-combined view.
- [TFF_All](https://publicreportinghub.cftc.gov/Commitments-of-Traders/TFF_All/udgc-27he): consolidated TFF dataset, containing both futures-only and combined rows.

The report's positions are as-of Tuesday and include five published categories in the current TFF schema: Dealer/Intermediary, Asset Manager/Institutional, Leveraged Funds, Other Reportables and Non-Reportables. The TFF report covers financial contracts such as currencies, Treasury securities, stock-index and VIX futures, not individual equity transactions.

## 3. Availability clock: the central PIT issue

The CFTC states that weekly COT/TFF reports ordinarily reflect Tuesday positions and are released Friday at 3:30 p.m. Eastern. The release schedule is tentative; federal holidays can delay publication by one or two days.

This is not a theoretical edge case:
- The 2026 release schedule marks 2026-11-30 as a delayed release date. At the time of this audit, the current TFF page still showed positions as of 2026-11-17 and the TFF Futures-Only Data Hub was last updated 2026-11-20. The scheduled 2026-11-30 release had not yet occurred.
- The CFTC's historical special-announcements page documents the 2025 appropriations lapse: reports originally scheduled from 2025-10-03 through 2025-11-14 were delayed and republished on a catch-up schedule beginning 2025-11-19. The actual publication dates differed materially from the nominal Friday calendar.

Therefore:
- The report-date field is a position measurement date, not an availability timestamp.
- A generic Tuesday-plus-three-days rule is unsafe around holidays, closures and operational disruptions.
- The Data Hub's Last Updated timestamp is a dataset refresh marker, not a row-level historical first-publication timestamp.
- The current annual compressed file or Data Hub can be revised after initial publication; revision/vintage stability is not yet established.

A defensible historical PIT panel must use actual release dates, including special announcements, and preserve the earliest verifiable publication time. Unresolved weeks must be delayed conservatively or excluded.

## 4. Classification is not beneficial-owner identity

CFTC explanatory material states that TFF trader categories are based on a trader's predominant business purpose, self-reported on Form 40 and reviewed by CFTC staff for reasonableness. The CFTC does not publish individual trader identities or know the specific reasons for a trader's positions.

Accordingly:
- Asset Manager/Institutional is not a verified beneficial-owner list.
- Leveraged Funds is not synonymous with informed hedge funds.
- Dealer positioning can reflect client facilitation and hedging.
- Aggregate net-position changes are hypotheses about positioning/crowding, not proof of informed directional bets.

Any eventual feature must be described as category-level positioning, not "smart money trades."

## 5. Semiweekly publication announcement — scope not assumed

On 2026-10-27, the CFTC announced a plan to increase COT publication from once to twice weekly by the end of 2026: Monday data on Wednesday and Wednesday data on Friday, both at 3:30 p.m. ET.

The announcement frames the initiative around improving transparency in agricultural markets. It does not explicitly establish that the TFF financial-futures report will move to the same semiweekly schedule. The current TFF page and release schedule remain weekly at this checkpoint. Do not change the TFF collector cadence or availability rules until a TFF-specific schedule/schema is actually published and observed.

## 6. Feasibility disposition

| Gate | Assessment | Reason |
|---|---|---|
| Historical coverage | **Pass for audit** | Official FAQ back to 2006-06-13; annual archives and 2006–2016 file listed |
| Public access / cost | **Pass** | Official CFTC static archives and public OData |
| Stable schema | **Conditional** | Futures-only and combined are separate; schema/version breaks and row grain still need validation |
| Exact PIT availability | **Conditional / unresolved** | Weekly release schedule exists, but holidays and special delays require actual release calendar |
| Historical revision vintages | **Unresolved** | Current annual files/Data Hub may not preserve the original as-published version |
| Universe relevance | **Pass only as macro regime** | Financial futures, not single-stock flow; mapping to QQQ/rates/FX/VIX must be explicit |
| Beneficial-owner interpretation | **Fail** | Published categories are broad classifications, not named owners or intent |
| Signal eligibility | **No-go** | Archive integrity, revision stability and actual release clocks not yet audited |

**Decision:** conditional GO for a bounded, free-data archive and release-calendar audit. NO-GO for historical feature construction, backtesting or model use until all PIT and revision gates pass.

## 7. Next phase

Phase 742 should:
1. retrieve and hash the official TFF Futures-Only and Combined annual archives for 2006–2016 and 2017–2026;
2. record file sizes, hashes, row counts, date ranges, duplicate grain, market-code coverage and schema versions;
3. compare overlapping annual archive rows with the current Data Hub to identify revisions or corrections;
4. reconstruct the actual weekly publication calendar from the CFTC release schedule and historical special announcements, including the 2025 interruption and holiday delays;
5. spot-check archived weekly reports against the annual files and verify whether the archive preserves the original as-published values;
6. keep Futures-Only and Combined separate to prevent double counting; and
7. retain TFF only as a broad risk-regime hypothesis, then test incrementally against frozen LTM/F80 with identical exposure/costs and chronological OOS only if the source gates pass.

No CFTC files were downloaded in Phase 741; no source hashes or row counts are claimed. No prices/returns, event study, backtest, OOS, bootstrap, LOO or holdout test. No signal promoted. No vendor contact or paid data; spend USD 0. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.


## Integration and repository validation

- PR [#308](https://github.com/jafelix81/NuevaEstrategia/pull/308) merged on 2026-11-30 10:51:31 UTC; merge commit c249235cf53bd7c0e376c51c6df124ed386ae804.
- Phase 460 regression [Run 46403870408](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46403870408) and Phase 461 regression [Run 46403870348](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46403870348) both succeeded. No Phase 741 code or external-data workflow was added because this phase is a source-feasibility document only.
- Post-merge check found no active or queued Actions runs.
