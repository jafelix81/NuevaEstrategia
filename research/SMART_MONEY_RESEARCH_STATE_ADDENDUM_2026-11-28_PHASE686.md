# Smart Money Research state addendum — Phase 686

**Audit cutoff:** 2026-11-28  
**Main HEAD at preflight:** `3ed1f4c92841c7e79ac11aa62d09e4bf2f94d8c6`

## Completed
- Reconciled the 16 remaining names in Phase 603's original 35-symbol F80 unmapped list by identity role.
- Added nine SEC-header-confirmed fund class mappings: BITO, IEFA, JETS, KRE, OIH, VEA, VNQ, VWO and XBI.
- Identified seven names as corporate issuer CIKs rather than fund Series/Class records: AVB, EA, EQR, LPRO, ROKU, WBD and WBS.
- Combined with Phase 685's 19 fund-class proofs, all 35 symbols now have a current identity role: 28 fund classes and seven issuer CIKs.

## Important limitations
- This is not historical point-in-time security mapping. No ticker/class inception, continuity, CUSIP/ISIN history, F80 membership interval or first-public availability is certified.
- The annual SEC Series/Class CSV/XML files were not downloaded or hashed. The SEC's current `company_tickers_mf.json` and `company_tickers_exchange.json` are cross-check sources only; SEC says the associations are periodically updated and not guaranteed for accuracy/scope.
- The VWO evidence explicitly demonstrates why archive-path CIK must not replace Series OWNER-CIK.
- Phase 616's 44-header live sample remains pending; its last known offline run passed 34/34 tests and skipped the live job.

## Source state at this cutoff
- Form 144 run 46155351208: 1,104 unique accessions, 986 with structured details, 6,409 detail rows, 118 pending; 908 research-observation eligible, zero public-availability certified and zero signal eligible. Crosswalk: 17 proposed-sale rows, 16 Form 4 accessions, two unresolved Form 144 acceptance clocks, nine multi-owner accessions quarantined.
- Form 4 run 46099559273: bounded owner/detail capture successful, 170 structured accessions seen, 30 bounded accessions pending in that run, zero signal-eligible rows.
- FINRA Reg SHO run 46105917821 predates Phase 683 rights hold; 327 symbol rows for one first-seen date, zero signal-eligible. Rights hold remains.
- CFTC TFF run 46105422375: 3,043 rows, zero signal-eligible historical rows.
- SEC 13F run 46084129349: four metadata observations, zero holdings rows downloaded.
- Phase 616 run 45988473657: 34/34 offline tests passed; live sample skipped.

## Branch / workflow controls
- PR #219 (Phase 603 pilot) remains open draft and not mergeable; it is not Phase 616.
- PR #230 (Phase 613) remains open draft, stacked on Phase 612.
- PR #262 (Phase 675) remains open draft, stacked on PR #230.
- Phase 20C remains no-go because its legacy backtest enters at signal-date close after post-close FINRA publication.
- The connected GitHub actions do not expose a complete repository-wide run inventory here; no fresh global active/queued count is asserted. Individual known jobs, logs and artifacts were checked; no workflow was dispatched, rerun or duplicated.

## Quantitative disposition
- New signals promoted: **0**.
- Incremental alpha: **none demonstrated**.
- New valid OOS / bootstrap / LOO: **0**.
- Holdout untouched.
- `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.
- No universe, parameter, exposure, cost, capital or holding-period changes.
- Data spend: **USD 0**.
