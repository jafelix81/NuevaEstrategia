# Smart Money Research — execution audit

**Timestamp:** 2026-12-26 22:38 UTC  
**Default branch:** `main`  
**Disposition:** no alpha or maturity-gate change; one material source-quality rule and duplicate-PR cleanup recorded.

## Run and repository audit

- Read `research/SMART_MONEY_RESEARCH_CONTROL_CENTER.md` first and reviewed `research/SMART_MONEY_RESEARCH_CROSS_CHAT_AUDIT_2026-12-01.md`.
- Latest 30 Actions runs inspected. At audit time, queued = 0 and in-progress = 0. No workflow was dispatched or duplicated; Short Flow was not run.
- Latest coordinator dry run [51998304784](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51998304784) passed and its log explicitly reported zero other active/queued runs and zero research dispatches.
- Latest Form 144 capture [52004387901](https://github.com/jafelix81/NuevaEstrategia/actions/runs/52004387901): both jobs passed; seven artifacts unexpired. The 3,909 accession event ledger and 3,909 acceptance reconciliation rows match; 350 acceptance timestamps were recovered; unresolved clocks = 0. Research-observation eligible = 3,717; formal plan dates = 1,682; both = 1,612. Public-availability certified = 0; signal-eligible = 0. Crosswalk: 44 proposed-sale rows / 41 Form 4 accessions; 21 multi-owner accessions quarantined, 36 without single-owner identity, 10 transaction-reuse cases quarantined. Acceptance is not exact public dissemination; Form 144 is not execution confirmation.
- ETFIQ Phase 787 [51915491805](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51915491805): offline regression and live capture passed; 18/18 tests; 1,166 valid stock ETFs; positive-flow breadth 18.7822%; two prospective signals / one completed outcome. Analysis remains `INSUFFICIENT_INDEPENDENT_OBSERVATIONS`; no alpha inference or promotion.
- Form 4 [51888017916](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51888017916), 13F [51885182806](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51885182806), and CFTC [51883785551](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51883785551) jobs succeeded. CFTC explicitly reported no new reports/revisions and zero signal-eligible rows. No new verified Short Flow evidence was integrated.

## Independent-alpha lab reconciliation

- Current `main` already contains the corrected Phase 775 cost/PIT gate, Phase 776 bitemporal return-vintage controls, and Phase 777 strict timezone/active-universe corrections. The current code and test file blob SHAs exactly match the tested head `b4f0a5d51a8b9517a7a316d64c9382f34ec729bf`.
- Hosted workflow [51617013291](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51617013291) passed all **43/43** deterministic offline tests. This validates accounting/PIT gates only; no market-data panel, strategy backtest, statistical edge, net economic edge, or independent OOS result was produced.
- The latest mainline update also includes an average-exposure-matched comparator for variable-weight strategies. This is a methodology control, not a performance result.
- PRs [#339](https://github.com/jafelix81/NuevaEstrategia/pull/339), [#340](https://github.com/jafelix81/NuevaEstrategia/pull/340), and [#341](https://github.com/jafelix81/NuevaEstrategia/pull/341) were closed as superseded duplicates after verifying the equivalent corrected implementation/reports on main. Their branches were 705 commits behind main; each closure comment records the replacement commit/run evidence. No code was lost from main.
- The prior 2024-01-01 through 2026-12-01 interval remains embargoed. 2026-12-02 is now a past chronological boundary, but elapsed calendar time is not an OOS result: no admissible independent strategy return panel or tested strategy observations exist after it. Do not call the period a validated holdout.

## Fresh Market History data-quality finding

Current official changelog and reliability docs were rechecked:
- On **2026-12-14**, the provider filled missing US-stock minute bars for 414 of 847 stocks using another vendor's record for the same market. These bars are flagged `is_gap=true`, `gap_fill_method=4`; resampled 1h/1d bars containing a filled minute are flagged too. Any future panel must preserve these flags and either exclude method 4 from the primary-price sample or report a separately predeclared sensitivity; do not silently treat the fill as ordinary consolidated prints.
- The provider adds official closing-auction prints after serving prior bars. Those updates are logged in `/api/v1/corrections` and can change 1h/1d derived bars. The immutable capture must retain raw response hashes, receipt timestamps, correction IDs and source vintage; corrections metadata alone does not reconstruct prior field values.
- Current guide still says missing departed US names are being backfilled. Phase 790's 20,866 catalogue rows remain a listing census, not proof of complete daily-bar coverage or a survivorship-free PIT security master. No source admission or backtest.
- No API key was created, no paid plan or vendor contact was used, and paid-data spend remains USD 0.

## Disposition

- Global maturity remains **15.0%**: infrastructure/source feasibility has no new scored gate; statistical edge, net economic edge and independent OOS remain 0.
- Phase 499 remains the controlling MOM120 standalone rejection; Phase 426 is not a fresh holdout; F80 remains optional.
- No strategy, production, capital, exposure, or parameter change. Continue to reuse current Phase 775–777 implementation; stop further harness-only engineering until an admissible source supports a concrete economic test.
