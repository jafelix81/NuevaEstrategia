# Short Flow monitor update — 2026-12-01

**Audit cutoff:** 2026-12-01 08:56 America/Hermosillo (15:56 UTC)  
**Repository:** `jafelix81/NuevaEstrategia`  
**Default-branch HEAD inspected:** `d6eb345aaa017150d77d306ab7527bd4b1bb0344`  
**Disposition:** no new predictive result; FINRA direct-CDN collection remains on rights hold. A legacy public Actions artifact containing raw FINRA files requires owner review.

## 1. Current Short Flow capture and workflow state

- Explicit Actions queries returned **0 in-progress / 0 queued** runs.
- Latest FINRA Reg SHO run remains [46105917821](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46105917821), created 2026-11-28 04:05:39 UTC.
- Both jobs completed successfully; offline regression passed **65/65** tests.
- The live poll recorded seven HTTP-200 partial files and one `not_available` date; 14 duplicate symbol-date groups / 28 row occurrences were quarantined across BCPC and TPC.
- One date-level first-seen event (trade date 2026-11-27) produced **327** symbol rows from the exact 335-symbol static filter. The file's first-seen interval was 2026-11-28 04:05:56.775438–04:05:57.090923 UTC, after the trade-date close. All 327 rows are research-observation eligible but **signal-ineligible**.
- The append-only ledgers show no later poll: `polls.csv` has 62 rows, `events.csv` has 8 rows (seven bootstrap events plus one first-seen event), and `symbol_observations.csv` has 327 rows. The last poll in `state.json` is run 46105917821.
- Run artifact [15247531846](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46105917821/artifacts/15247531846) is 2,246 bytes and contains only a summary and duplicate diagnostics; it does not contain raw payload bytes.
- The current [Phase 469 workflow](https://github.com/jafelix81/NuevaEstrategia/blob/main/.github/workflows/phase469_finra_regsho_daily_first_seen_capture.yml) has no scheduled trigger. Manual capture requires `rights_clearance_confirmed=true`; workflow permissions are read-only. No dispatch or rerun was made.

## 2. Material artifact-retention finding

The older Phase 20C run [40098425254](https://github.com/jafelix81/NuevaEstrategia/actions/runs/40098425254) still has unexpired artifact [12562171831](https://github.com/jafelix81/NuevaEstrategia/actions/runs/40098425254/artifacts/12562171831).

The downloaded ZIP is 145,921,861 bytes and contains:
- **1,382** raw daily CNMS text files under `raw_cnms/`;
- **423,192,004** uncompressed bytes of raw CNMS files;
- a 412,645-row parsed FINRA panel and Phase 20C summary files.

The repository is public and the artifact is marked unexpired. Treat this as a potential public data-retention / redistribution exposure pending rights clarification. Unauthenticated access was not separately tested. This artifact predates the Phase 683 hold; its existence does not establish permission for continued storage or predictive use.

**Owner review required:** decide whether to remove/expire or otherwise restrict the legacy artifact, or obtain written FINRA clarification covering automated collection, persistent storage/database creation and predictive analytics. No artifact was deleted, no access setting was changed, and no contact was made. The Phase 683 finding remains a conservative rights hold, not a legal finding of breach.

## 3. Predictive evidence and blockers

- Phase 20C's latest run [40098425254](https://github.com/jafelix81/NuevaEstrategia/actions/runs/40098425254) used same-signal-day close as entry even though the FINRA file is published after the regular session. This is look-ahead. Its 12 pseudo-OOS dates had H5 mean +0.141% / median −0.049% / 5 of 12 positive; H10 mean −1.686% / median −1.837% / 3 of 12 positive; H20 mean −0.858% / median −0.333% / 5 of 12 positive. The intervals include zero, inputs were not fully frozen, costs and identical-exposure portfolio tests were absent, and the six final holdout signals remain sealed. The current Phase 20C implementation remains **NO-GO**.
- The next-session-open branch's latest run [43481200906](https://github.com/jafelix81/NuevaEstrategia/actions/runs/43481200906) failed before performance output: 328/329 required price histories, with AVB, EA, EQR, LPRO, ROKU, WBD and WBS unresolved; no artifact or return table was produced. This hypothesis remains untested, not disproven.
- No new price/return study, incremental comparison, OOS, bootstrap or LOO result exists. No Short Flow signal is admitted.

## 4. Relevant alternative evidence

- SEC Form 4 Phase 746 passed its source-semantic sample gate: 620/620 primary submissions reconciled; 277/300 lexical-positive accessions met the preregistered transaction-linked open-market wording estimand (design-weighted 92.4324%). The zero-event controls have exact one-sided 95% finite-population upper bounds of 2.6402% and 3.1693%. This validates text classification only; no execution, event-return or alpha test was run.
- CFTC Phase 769 records the first high Russell crowding feature state (80.8333rd percentile) among three prospective observations. It is a feature-state observation only; no price/outcome test or signal was run.

Neither alternative currently demonstrates predictive or incremental alpha.

## 5. Decision

1. Keep direct FINRA CDN collection and CDN-derived predictive use paused until written rights clarification or a separately accepted, properly provisioned API route.
2. Do not interpret the single 2026-11-27 observation as a signal or run an event study from it.
3. Keep BCPC/TPC quarantined; do not sum, drop or infer overlapping facility rows.
4. Keep Phase 20C same-day-close implementation rejected for promotion. Do not open the six-event holdout.
5. Keep the next-open retest blocked until source rights, effective-dated security identity, full inactive-name price histories, immutable inputs and executable cost assumptions are resolved.
6. Ask the repository owner to review legacy artifact 12562171831 for retention/removal or written source permission.

**Incremental information versus F80/LTM:** none demonstrated. No evidence supports changing any benchmark or strategy. F80 is not treated as mandatory; no better-supported return-tested replacement exists yet.

**Controls:** no workflow dispatched or rerun; no code, schedule, credential, universe, parameter, exposure, cost, holdout or production change; no paid data or vendor purchase; USD 0 spend.
