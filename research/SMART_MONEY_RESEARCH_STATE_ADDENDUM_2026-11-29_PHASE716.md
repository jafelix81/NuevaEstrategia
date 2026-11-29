# Smart Money Research state addendum — Phase 716 (2026-11-29)

## Result

Mapped the 60 already verified Phase 715 original Form 4 acceptance timestamps to XNYS session clocks using pinned `exchange_calendars==4.13.1`; no new SEC requests were made.

- Input: Phase 715 run `46268227076`, artifact `15312882281`; extracted JSON SHA-256 `4157bbb5028a1c18611953166e316c90b2de964109b7d236aa9ddd84ad502ae2`.
- 60/60 filing headers and acceptance timestamps remained validated; 47 unique symbols across six stratified quarters.
- XNYS audit: 3,496 sessions from 2013-01-01 through 2026-11-24; 29 early closes; selected official 2026 and historical closure checks and DST checks passed.
- Acceptance buckets: 40 after-hours, 18 regular-hours, 2 premarket.
- Event-only next open was on the same ET filing date for the two premarket filings; the remaining 58 mapped to a later session.
- First-completed-daily-bar signal next open equaled the event-only next open for 18 regular-hours filings; it was one additional session later for the other 42 (40 after-hours + 2 premarket).
- Median wait: 1,030.9 minutes to event-only next open; 2,468.775 minutes to daily-bar signal next open.
- Offline regressions: 12/12 passed.

## Interpretation

This is a deterministic calendar mapping, not a first-public-receipt certification or a fill model. EDGAR acceptance is not equated to exact public web receipt. For actual PIT research, use collector first-seen/retrieval upper bounds where available; otherwise retain a conservative filing-date-end fallback. P-code remains open-market or private purchase, not proof of exchange execution.

## Evidence

- Corrected live run [46271852921](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46271852921), artifact [15314362581](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46271852921/artifacts/15314362581); artifact ZIP SHA-256 `49c80679da7653eb1b5e6251d856b3db4b9c14291c5c3884aac01dc503fe018f`, JSON SHA-256 `b436feea01c9e7061ca21911ce5545c4d9cdfb00932cf2ddc3737035e4dffe03`.
- PR #285 merged at 2026-11-29 14:17:38 UTC, merge commit `2d81940e7a35453858cdad1d8f159a1b3233a242`; PR offline validation [46271971687](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46271971687) passed, as did Phase 460/461 regression runs [46271971525](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46271971525) and [46271971546](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46271971546).

## Evidence

- [Phase 715 source run](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46268227076)
- [Phase 715 source artifact](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46268227076/artifacts/15312882281)
- [Phase 716 implementation](phase716_form4_xnys_availability_clock.py)
- [Phase 716 report](PHASE716_FORM4_XNYS_ACCEPTANCE_CLOCK_MAPPING_2026-11-29.md)

No security master, historical F80 membership, owner-to-transaction attribution, footnote classification, return/alpha, OOS, bootstrap/LOO or holdout test was completed. No signal promoted, no production change, no paid data; spend USD 0. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.
