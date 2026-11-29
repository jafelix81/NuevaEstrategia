# Phase 699 — SEC 13F filing-date value regime and holdings integrity audit

**Date:** 2026-11-29  
**Disposition:** completed with source-level exceptions; no signal eligible  
**PR:** [#272](https://github.com/jafelix81/NuevaEstrategia/pull/272)

## Executive result

The first full economic-field audit of the two already-feasible SEC 13F quarterly archives processed **5,710,005 Information Table rows** across **18,422 filings**. The archive structure and CUSIP fields are strong enough to justify continuing the 13F feasibility work, but the filings are not uniformly self-consistent. The audit therefore does **not** admit a holdings-change signal.

The main technical correction is to distinguish the filing-date value-unit rule from retrospective price-ratio candidates. SEC guidance changed the required value rounding on **2023-01-03**: pre-cutoff filings use nearest thousand dollars; filings from the cutoff onward use nearest U.S. dollar. Do not apply the old VALUE (x$1000) description indiscriminately to post-2023 filings. See [SEC Form 13F FAQ Q36](https://www.sec.gov/rules-regulations/staff-guidance/frequently-asked-questions-about-form-13f).

No values were normalized, rescaled, repaired, or promoted.

## 1. Full-quarter archive audit

| Metric | 2018 Q1 | 2026 Jun–Aug |
|---|---:|---:|
| SUBMISSION filings | 6,570 | 11,852 |
| 13F-HR / HR-A holdings filings | 4,998 | 9,900 |
| 13F-NT / NT-A notices | 1,572 | 1,952 |
| INFOTABLE rows | 1,879,731 | 3,830,274 |
| CUSIP present and 9 characters | 100% | 100% |
| FIGI nonblank | 0 | 447,779 (11.69%) |
| CALL rows | 44,045 | 64,778 |
| PUT rows | 44,446 | 58,305 |
| Duplicate accession/line keys | 0 | 0 |
| Orphan INFOTABLE rows | 0 | 0 |
| Missing line keys | 0 | 0 |

The 2026 archive has FIGI populated on only 11.69% of rows; the 2018 archive has no populated FIGI values. CUSIP is the only consistently complete security identifier in these samples. A historical CUSIP-to-issuer/security-class crosswalk is therefore a prerequisite, not an optional enhancement.

The 13F PUTCALL field contains 88,491 put/call rows in the 2018 sample and 123,083 in the 2026 sample. These are not complete option exposures: the SEC says long puts/calls may be reported, but written options are not reported. Short equity positions are also excluded and are not netted against longs. See [SEC FAQ Q41 and Q43](https://www.sec.gov/rules-regulations/staff-guidance/frequently-asked-questions-about-form-13f).

## 2. Amendment- and confidentiality-aware reconciliation

The comparison excludes (a) NEW HOLDINGS amendments, which are additive rather than full portfolio snapshots, and (b) filings whose Summary Page marks confidentially omitted holdings. A missing Summary Page is also left unresolved. For comparable filings, entry counts must match exactly. Value totals are screened using a conservative per-row rounding bound; that bound only separates small rounding drift from large discrepancies and never authorizes a rescale.

| Reconciliation | 2018 Q1 | 2026 Jun–Aug |
|---|---:|---:|
| Full-table comparable filings | 4,758 | 9,674 |
| Entry totals matching | 4,513 (94.85%) | 9,525 (98.46%) |
| Entry-count mismatches | 245 | 149 |
| Value totals exact | 3,762 | 9,397 |
| Value totals within rounding bound | 767 | 147 |
| Large value-total mismatches | 229 (4.81%) | 130 (1.34%) |
| Confidential-omission filings excluded | 134 | 84 |
| NEW HOLDINGS amendments excluded from full-table comparison | 105 | 142 |
| Missing Summary Page rows | 1 | 0 |

Amendment roles were parsed from COVERPAGE: 2018 had 4,712 originals, 181 restatements, 105 NEW HOLDINGS amendments and 1,572 notices; 2026 had 9,500 originals, 258 restatements, 142 NEW HOLDINGS amendments and 1,952 notices.

These exceptions are not all proven SEC extraction defects. At least one is confirmed in the original filing XML itself (see Ascentis below). Other large mismatches remain candidates for primary-source adjudication. Do not fill, scale, or infer missing rows from the Summary Page.

**Important distinction:** Phase 698's earlier SummaryPage checks validated OTHERMANAGER2/group-count consistency. They did not reconcile TABLEENTRYTOTAL and TABLEVALUETOTAL against actual INFOTABLE holdings rows. Phase 699 is the first audit in this chain to do that.

## 3. Four raw EDGAR XML/index adjudications

The audit downloaded the raw primary_doc.xml, information-table XML and SEC filing index for four cases. SHA-256 hashes and byte counts are in the JSON manifest and live artifact. The SEC index displays acceptance timestamps but does not label a timezone; the exact strings are preserved without UTC inference.

| Case | SEC index Accepted (as displayed) | Raw information table | Cover-page result |
|---|---|---:|---|
| AMS Q3 2026 original | 2026-11-27 14:32:31 | 15 rows; raw value sum 289,276 | 15 entries / 289,276; exact internal match |
| Ascentis Q2 2026 original | 2026-07-30 11:33:18 | 1,917 rows; raw value sum 37,141,506 | 67,453 entries / 1,714,726,809; mismatch |
| Ascentis Q2 2026 restatement | 2026-08-04 09:15:39 | 1,917 rows; raw value sum 37,141,506 | Same 67,453 / 1,714,726,809 mismatch |
| BSN Q1 2026 NEW HOLDINGS amendment | 2026-06-30 10:15:47 | 14 rows; raw value sum 1,803,547,507 | 1 entry / 0; additive amendment, not a full-table comparison |

### AMS — post-2023 1,000x candidate

The 15 raw information-table values sum exactly to the cover-page total of 289,276. Phase 680's retrospective secondary-price screen found a 1,000x price-ratio candidate across the 15 rows. However, the filing date is 2026-11-27, so the required regime is nearest U.S. dollar, not legacy thousands. The correct classification is POST_2023_AS_FILED_1000X_ANOMALY_CANDIDATE, not “legacy thousands.” The raw values remain untouched and the case is quarantined. The price screen is retrospective and secondary-source-based, not a production price panel.

### Ascentis — accepted restatement did not repair the cover/table inconsistency

The original and restatement information-table XML files have the same SHA-256 and the same 1,917 rows / 37,141,506 raw value sum. The restatement cover page still says 67,453 entries and 1,714,726,809 total value. The restatement is therefore not a clean replacement for a trustworthy holdings panel; quarantine the manager-period until the source inconsistency is resolved. The SEC explicitly states that EDGAR acceptance confirms receipt, not substantive accuracy or correctness (FAQ Q30).

### BSN — NEW HOLDINGS is additive

The raw cover page explicitly marks this as a NEW HOLDINGS amendment. Its 14 information-table rows must be appended under the Phase 48 amendment state machine if they pass overlap and sequence checks; comparing those rows with a full-portfolio Summary Page total is invalid. Do not convert the cover-page 1 / 0 into a zero portfolio.

## 4. Additional as-filed mismatch examples requiring raw adjudication

These are examples, not a complete ranked list:

- 2018 accession 0000859872-18-000002: Summary Page value 2,717,391,000 versus INFOTABLE row sum 2,717,381 (approximately 1,000x).
- 2026 accession 0001806226-26-000003: Summary Page value 214,513,499 versus row sum 214,514 (approximately 1,000x).
- 2026 accession 0001846236-26-000005: Summary Page value 1,729,351,315 versus row sum 21,801,556.
- 2018 accession 0001690370-18-000001: Summary Page value 7,992,653 versus row sum 875,062.

The first two are unit-scale candidates, not proven corrections. The latter two are large source inconsistencies. Primary XML adjudication is required before any of these rows can enter a feature panel.

## 5. Economic and PIT limitations

- Form 13F is a delayed quarterly snapshot, not an order-flow tape. The SEC filing deadline is generally within 45 days after quarter-end (FAQ Q25). A position is not a fresh purchase at the report date.
- The bulk data set contains filing dates, not a complete exact public-availability clock for every accession. Four sample SEC index acceptance timestamps were retrieved, but they are not a universe-wide first-seen clock and the index does not label a timezone.
- Form 13F does not report short equity positions or written options. It cannot measure net institutional exposure.
- NEW HOLDINGS amendments must append; restatements replace; notices are not zero portfolios. The Phase 48 state machine must be applied before calculating changes.
- CUSIP is complete in these two samples, but a point-in-time CUSIP/issuer/class/security master and historical F80 membership are still missing.

## 6. Research disposition and next work

**13F feasibility:** continue, but only as a quarterly, lagged, long-side institutional holdings hypothesis. Do not yet calculate a strategy signal from this ledger.

Next:
1. Adjudicate the large row/value exceptions against raw XML, starting with the 1,000x candidates and Ascentis.
2. Run the Phase 48 amendment state machine on actual manager/report-period chains; quarantine unresolved or inconsistent chains.
3. Build effective-dated CUSIP/security-class mapping and historical F80 membership.
4. Obtain conservative availability clocks for the target universe and use the next eligible full XNYS session; do not backdate to quarter-end.
5. Only then construct manager/group position-change features and test incremental information versus frozen LTM/F80, controlling for price momentum and identical exposure/costs.

Other Smart Money lines remain unchanged: FINRA rights hold remains; SEC 13D/G's 44-header live sample still requires manual dispatch; CFTC has no new outcome evidence; no historical options vendor has been approved or purchased.

## 7. Reproducibility and controls

- Final workflow: [run 46230057469](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46230057469)
- Offline regression: 15/15 passed.
- Live SEC archive/XML audit: succeeded.
- Artifact: [phase699-sec13f-value-regime-holdings-integrity](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46230057469/artifacts/15297374281)
- Artifact ZIP SHA-256: 256136e741ca05ce3b4040afaab86c660e0e4d3d3c857b72f3a23bcb791a61e2
- Raw archives/XML were temporary; only aggregate manifest, selected hashes and code were committed.
- Data spend: USD 0.
- New signals promoted: 0. Incremental alpha: none. New OOS/bootstrap/LOO: 0. Holdout: untouched.
- F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen. No parameter, universe, exposure, cost, capital or holding-period change.

## 8. Mainline integration

PR [#272](https://github.com/jafelix81/NuevaEstrategia/pull/272) was squash-merged after all checks passed. Merge commit: f4798106d34f9bc4695c29c6821604638f4b355a. The PR-head validation ran Phase 699 offline regression (15/15), Phase 460 (success) and Phase 461 (success); the bounded live SEC audit remained skipped on the PR event and had already succeeded in run 46230057469. This integration changes research code, tests, workflow and documentation only; it does not alter strategy production code.

Post-merge inventory: 8,462 Actions runs; latest 100 = 81 success / 15 failure / 4 cancelled / 0 active; 86 open PRs. Main HEAD at merge: f4798106d34f9bc4695c29c6821604638f4b355a.
