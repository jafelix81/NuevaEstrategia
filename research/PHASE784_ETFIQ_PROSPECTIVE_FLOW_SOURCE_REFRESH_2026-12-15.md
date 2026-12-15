# Phase 784 — ETFIQ prospective flow source refresh and fixed-basket coverage check

**Audit time:** 2026-12-15 13:38 UTC  
**Disposition:** SOURCE FEASIBILITY IMPROVED; prospective ETF-only candidate remains conditional. No signal or alpha admission.

## 1. New public-source observation

A fresh public read of ETFIQ's machine-readable daily flow snapshot and coverage index found both current as-of dates at **2026-12-11**:

- The daily snapshot declares **3,217** funds, with aggregate daily flow of **−USD 4.5665bn**, **USD 9.171tn** of starting net assets, and 44 funds held out for review.
- The coverage index reports **3,569** daily-flow funds and **61.9%** of ETF assets. This is 352 more funds than the snapshot's declared total.
- The snapshot header also reports 5,071 funds published and 1,704 not read; their difference is 3,367, which is 150 above the snapshot's declared 3,217. The raw array row count was not independently counted in this browser inspection. Preserve all three figures separately; do not select one as authoritative.
- In the frozen 24-ETF Phase 779 basket, **22/24** symbols have one visible row in the current snapshot. **VOO and VNQ are absent**, not zero. The other 22 were individually checked for a row; no duplicate or held-row issue was observed in those checked entries.

The source's coverage has expanded materially relative to the Phase 780 snapshot (which had 2,952 funds in the index and 2,845 declared in the file, as of 2026-11-27). This improves the case for a prospective ETF-only pilot, but does not resolve count reconciliation.

Public source references:
- https://etfiq.com/data/flows/daily/latest.json
- https://etfiq.com/data/flows/index.json
- https://etfiq.com/flows/daily/
- https://etfiq.com/data/

## 2. Eligibility and limitations

- The newest flow file is as-of 2026-12-11. At this audit, the last completed XNYS session was 2026-12-14, so the file is stale by one completed session. It is not feature-eligible for the latest completed session.
- This was a browser/public-page inspection, **not** a collector receipt: no immutable raw response was stored, no SHA-256/ETag/Last-Modified was recorded by the project, and no exact first-seen clock was established. Do not backfill this observation as a PIT vintage or claim signal eligibility.
- ETFIQ's TRI files remain useful only as a prospective total-return label source once their own first-receipt clocks and source hashes are captured. The 153,918 historical TRI observations from the Phase 779 one-time capture remain warm-up only; they are not historical PIT price vintages.
- The 24-ETF basket is an explicitly limited instrument cohort, not a broad stock universe. Missing VOO/VNQ must remain missing.
- The Phase 779 draft PR #342 contains a one-time collector, not a scheduled append-only daily capture process. It must not be mistaken for a live prospective panel.

## 3. Other current source gate

Market History's live status JSON still reports `stocks/us` as failed/red, last successful refresh **2026-12-15 08:10 UTC**. The live dataset table lists daily bars through 2026-12-11 for about 14.6K instruments and minute bars through 2026-12-12 for about 21.2K. Recovery is not verified; the existing PIT, identity, catalogue-backfill and terminal-outcome caveats in Phase 783 remain.

## 4. Repository and workflow audit

- Main branch's latest scheduled SEC captures: Form 4 run [49535505607](https://github.com/jafelix81/NuevaEstrategia/actions/runs/49535505607) and 13F run [49537267469](https://github.com/jafelix81/NuevaEstrategia/actions/runs/49537267469). Both offline and live jobs succeeded.
- Form 4: 708 new accession events and 1,492 entity-observation rows; 772 repeated accession occurrences were recognized as duplicates. Only 10 bounded accessions were structured in this tranche (26 transaction rows, 52 footnote references); 10,712 bounded accessions remain. Descriptive Form 144/Form 4 crosswalk: 28 matched Form 4 accessions, 13 multi-owner quarantines, zero signal-eligible matches. Artifact [16877209147](https://github.com/jafelix81/NuevaEstrategia/actions/runs/49535505607/artifacts/16877209147), SHA-256 verified against upload log.
- 13F: four feed snapshots completed, 17 new metadata accessions, zero page errors/duplicates. One feed's prior watermark was not found; retain the continuity exception. No filing XML or holdings were downloaded; research-observation eligible and signal eligible remain zero. Artifact [16878345637](https://github.com/jafelix81/NuevaEstrategia/actions/runs/49537267469/artifacts/16878345637), SHA-256 verified against upload log.
- Current inventory: 0 queued and 0 in-progress Actions runs; 512 branches; 105 open PRs. PR #339–#342 remain draft/unmerged; no stale branch was merged or rebased. Short Flow was not run or duplicated; no newer verified monitor evidence was integrated.

## 5. Decision and next concrete action

**Keep ETFIQ as a conditional prospective ETF-flow/return experiment; do not claim alpha.** Its current coverage is better than the December 1 capture, and 22/24 frozen basket rows are present, but the flow file is stale and its count fields disagree. The next economic-test-enabling step is a small append-only daily collector for the fixed 24-ETF basket, recording exact raw response hashes and first-receipt timestamps for flow and TRI, then building next-session 5/20-session labels with the corrected Phase 775 gates. No historical backfill, no zero imputation, no parameter search, and no promotion before at least 30 independent prospective rebalance dates and paired net-of-cost validation.

Market History remains blocked for a broad historical stock panel; FINRA ATS archive access remains blocked under Phase 535's HTTP 530 and rights/identity gates. Do not start another broad data-engineering branch or repeat SEC metadata work for the sake of activity.

**Global maturity remains 15.0%.** This is a source-feasibility update only: no statistical edge, net economic edge, bootstrap/LOO promotion or independent chronological OOS result has been produced. Phase 499 remains the controlling MOM120 standalone rejection; Phase 426 is not a fresh holdout; Phase 29 remains inadmissible; F80 remains optional. Paid-data spend remains USD 0; no account/key, vendor contact, workflow dispatch, strategy, production, portfolio or capital change.


## Follow-up correction — ETFIQ count semantics (2026-12-15)

A subsequent direct inspection of the machine-readable JSON and ETFIQ's published methodology resolves the apparent count discrepancies described above. The original comparison treated different populations as if they were the same denominator.

- The index's **3,569** is the number of funds with daily-flow coverage in the covered universe (61.9% of assets); it is not the number with an eligible one-day flow row on Dec 11.
- The daily snapshot's **3,217** is the one-day total count for Dec 11.
- The snapshot header implies **3,367** published/read rows (5,071 published minus 1,704 not read). The methodology identifies **44** funds held out for review and **106** funds whose flow spans more than one session and which are excluded from one-day totals. These exclusions sum to 150; 3,367 - 44 - 106 = **3,217**, exactly reconciling the header-derived row count to the one-day total.
- Therefore, the 3,569 vs 3,217 comparison is a scope/eligibility distinction, not a demonstrated source inconsistency. The 150-row difference is also explained by the stated exclusions. The raw array length was not separately counted in this audit, so no claim is made about a byte-level array-count verification.

Sources checked directly:
- Daily JSON: https://etfiq.com/data/flows/daily/latest.json (asOf 2026-12-11; total.funds 3,217; fundsPublished 5,071; fundsNotRead 1,704; heldFunds 44).
- Coverage index: https://etfiq.com/data/flows/index.json (asOf 2026-12-11; daily.funds 3,569).
- Methodology: https://etfiq.com/methodology/flows (defines universe-level daily coverage, one-day window counts, held funds, and multi-session exclusions).

**Corrected disposition:** remove the unresolved-count-reconciliation blocker from ETFIQ's source assessment. This is a real improvement in interpretability and makes the daily flow schema more coherent than Phase 784 initially stated. It does **not** make the Dec 11 snapshot current for the Dec 14 close, certify a project first-receipt timestamp/hash, fill the two missing frozen-basket symbols (VOO/VNQ), or establish PIT TRI labels/alpha. Keep the ETF-only route conditional and signal-ineligible until a daily append-only receipt collector records exact response bytes/hash and first-seen clocks for both flow and TRI, and the 22/24 coverage limitation is explicitly handled without zero imputation.
