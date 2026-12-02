# Phase 780 — ETFIQ licence-boundary and artifact forensic audit

**Date:** 2026-12-02 UTC  
**Status:** Code/output correction validated; manual Actions-artifact cleanup remains pending.

## Executive result

A forensic re-download of the two Phase 779 Actions artifacts corrected an earlier factual claim. Neither artifact contains raw issuer-published AUM, NAV-date, share-count values or Tiingo vendor close. However, both contain two project-derived outputs calculated using issuer-owned AUM/NAV-date inputs. ETFIQ's public licence permits ETFIQ-computed fields with attribution but leaves issuer-published data under its owners' terms; it does not clearly address those project-derived outputs. The collector and committed snapshot have therefore been corrected conservatively.

## 1. Exact artifact inspection

- [Artifact 15546194075](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46762170229/artifacts/15546194075), from run [46762170229](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46762170229).
- [Artifact 15548033662](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46762297832/artifacts/15548033662), from the final live capture [46762297832](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46762297832).
- Both ZIPs contain only a flow snapshot JSON, a manifest JSON and compressed ETFIQ TRI vintages. Their raw ETFIQ flow-response SHA-256 is identical: 21d32dffd2a14dbdda5d6c5cf9e1a8a3d4c501509fbd744db5dabadb07d88f33.
- Neither ZIP contains raw startNetAssetsUsd, startNetAssetsDate, navDate, issuer share-count values or Tiingo close. The prior Control Center/audit claim that the older artifact contained raw issuer AUM was incorrect.
- Both ZIPs do contain nav_anchor_valid and flow_ex_round_trip_pct_of_start_aum, derived by the collector from issuer-published AUM/NAV-date fields. Their licence coverage is unclear. This is the actual conservative-retention issue.

## 2. Corrective implementation in PR #342

- The daily flow parser now requires the source citation to classify the file as ETFIQ-computed.
- The collector no longer reads issuer-owned starting-net-assets, NAV-date or share-count fields.
- The collector no longer emits nav_anchor_valid or flow_ex_round_trip_pct_of_start_aum.
- Retained flow fields are ETFIQ-computed flowUsd, roundTripUsd, flowPctOfStartNetAssets and ETFIQ labels. The round-trip-excluded USD sensitivity is computed only as flowUsd - roundTripUsd, using ETFIQ-computed inputs.
- The committed snapshot and manifest were sanitized to remove the two derived fields and document the boundary.
- The first attempted patch was mistakenly written to an unused module path and failed three tests in [run 46778407398](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46778407398). The duplicate path was removed and the correct imported module updated in commit 4a1961eff7ab15771ba71b8e9948f594d8572b17. [Final run 46778743510](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46778743510) passed all 16 offline tests. No live capture was repeated.
- [PR #342](https://github.com/jafelix81/NuevaEstrategia/pull/342) remains draft and unmerged.

## 3. Data findings from the existing capture

### ETF flows

- 22/24 frozen target rows were valid; VOO and VNQ were absent and were not imputed as zero.
- All 22 valid rows had roundTripUsd = 0. Therefore flow_ex_round_trip_usd equals flow_usd for every observed target; the round-trip variant adds no information in this snapshot.
- The flow and coverage feeds still report asOf = 2026-11-27, stale versus the last completed XNYS session 2026-12-01.
- The snapshot array has 2,855 rows, aggregate total 2,845, published 4,826 and not-read 1,971. Published minus not-read equals 2,855. The coverage index reports 2,952 daily funds and 57.7% asset coverage, 97 above the array and 107 above the aggregate total. These discrepancies remain unresolved.
- No flow feature or signal is eligible.

### ETFIQ TRI

- 24/24 frozen ETF series; 153,918 observations.
- Zero duplicate (ticker, date) pairs and zero null TRI, first-seen timestamp or source-hash values.
- The installed XNYS calendar shows no missing sessions for any series from 2006-12-04 through 2026-11-30. Pre-2006 session continuity is not certified because the installed calendar's supported range begins 2006-12-04.
- This validates frozen warm-up continuity only. It does not create a historical PIT panel or retrospective holdout.

## 4. Human action required

The two Actions artifacts still retain the derived nav_anchor_valid and flow_ex_round_trip_pct_of_start_aum fields. The available GitHub connector can inspect and download workflow artifacts but cannot delete them. Unless a clear written rights interpretation permits retention, manually delete:

1. [15546194075](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46762170229/artifacts/15546194075)
2. [15548033662](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46762297832/artifacts/15548033662)

Both are currently retained in Actions with expiry 2027-03-01. The committed PR snapshot is already sanitized; deletion concerns only the two immutable Actions artifacts.

## 5. Global research state

- Global maturity remains 15.0%; this is a data/licence correction, not a strategy or alpha milestone.
- No backtest, return-label analysis, alpha, independent OOS or production change was made.
- Phase 499 remains the controlling MOM120 rejection; Phase 426 is not reused as fresh holdout. F80 remains optional.
- The 13F PR chain #332–#338 and independent-alpha PRs #339–#341 remain drafts. Short Flow was not duplicated and no new verified Short Flow finding was integrated.
- Paid-data spend remains USD 0; no account, key, vendor contact or purchase was made.

**Next:** wait for ETFIQ's flow feed to become current and reconcile its count fields before any prospective flow feature is admitted. Do not create another infrastructure phase unless a concrete economic test is unblocked.
