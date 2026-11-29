# Phase 716 — SEC Form 4 acceptance-to-XNYS session clock mapping

**Date:** 2026-11-29  
**Status:** `PASS_FORM4_XNYS_ACCEPTANCE_CLOCK_MAPPING`  
**Scope:** deterministic calendar mapping of the already verified Phase 715 acceptance-header sample; no new SEC requests.

## Research question

Given an original Form 4 EDGAR acceptance timestamp, what is the first scheduled XNYS open strictly after acceptance, and what is the earliest next-open execution clock if a signal requires a completed daily bar?

This phase reuses the pinned XNYS calendar methodology developed in the Phase 612 research branch, but is self-contained on current `main`. It does not depend on the still-draft Phase 612/613 PR chain.

## Frozen input and provenance

- Phase 715 live run: [46268227076](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46268227076).
- Source artifact: [15312882281](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46268227076/artifacts/15312882281).
- Artifact ZIP SHA-256: `98263c01e3de93700f6a87dbe49dba4e3e4e5643d95c114ccd7edab7f20f84db`.
- Extracted JSON SHA-256: `4157bbb5028a1c18611953166e316c90b2de964109b7d236aa9ddd84ad502ae2`.
- Phase 715 sample: 60 original Form 4 P/A accessions, 10 per quarter across 2006Q1, 2012Q1, 2023Q1, 2023Q2, 2025Q3 and 2026Q3; 47 unique symbols.
- All 60 source rows had `header_status=PASS`, matching accession, Form 4 type, filing date and acceptance date. Phase 716 verifies the source JSON hash and makes no SEC requests.

## Calendar engine and audit

- Pinned dependency: `exchange_calendars==4.13.1`.
- Calendar engine coverage: 2001-01-01 through 2027-12-31.
- Audit interval retained from Phase 612: 2013-01-01 through 2026-11-24.
- 3,496 XNYS sessions and 29 scheduled 13:00 ET early closes.
- All scheduled opens in the audit interval are 09:30 ET; scheduled closes are 13:00 or 16:00 ET; no weekend sessions.
- Selected 2026 holiday/early-close checks and selected 2001, 2012, 2018 and 2025 special closures passed.
- DST checks: 09:30 ET maps to 14:30 UTC in winter and 13:30 UTC in summer.
- Offline tests: 12/12 passed.

The calendar is third-party maintained. Selected dates are cross-checked to the official [NYSE hours and calendars](https://www.nyse.com/trade/hours-calendars); this is not an exhaustive reconciliation of every historical exchange notice.

## Mapping rules

For each timezone-aware EDGAR acceptance timestamp:

1. **Event-only next open:** first scheduled XNYS open strictly later than acceptance. This is a lower-bound session clock, not a guaranteed fill.
2. **First completed daily bar:** first XNYS session whose scheduled close is strictly later than acceptance.
3. **Daily-bar signal next open:** the next XNYS session open after that completed bar.

Strict `>` is intentional. An acceptance exactly at the scheduled open does not use that opening instant; an acceptance exactly at the regular or early close cannot use that session's daily bar. Actual early-close times are taken from the calendar schedule, not hard-coded to 16:00 ET.

## Results on the 60 filing sample

| Acceptance clock | Filings |
|---|---:|
| After 16:00 ET | 40 |
| 09:30–16:00 ET | 18 |
| Before 09:30 ET | 2 |
| **Total** | **60** |

| Mapping result | Count |
|---|---:|
| Event-only next open on the same ET filing date | 2 |
| Daily-bar signal next open equals event-only next open | 18 |
| Median wait to event-only next open | 1,030.9 minutes |
| Median wait to daily-bar signal next open | 2,468.775 minutes |

The two same-date event-only opens are the two premarket filings accepted at approximately 06:00 ET; their next scheduled open is 09:30 ET that day. The 18 regular-hours filings and 40 after-hours filings map to a later session open.

For a daily-bar-derived signal, the first completed bar is available on the filing date for the two premarket and 18 regular-hours observations. For the 40 after-hours observations, the first completed bar is the following XNYS session. The next-open execution clock therefore coincides with the event-only next open for 18 filings and is delayed by one additional session for the other 42.

ET calendar-day lag distributions:

- Event-only next open: 0 days = 2; 1 day = 49; 3 days = 9.
- Daily-bar signal next open: 1 day = 15; 2 days = 21; 3 days = 5; 4 days = 18; 5 days = 1.

Weekend gaps explain why calendar-day lags differ from trading-session lags.

## Point-in-time interpretation and limits

EDGAR acceptance is **not** asserted to equal the exact first-public web-receipt time. The SEC PDS specification describes immediate dissemination to subscribers and says acceptance/dissemination usually takes no longer than two minutes, but this sample does not contain a packet-level receipt timestamp. See the [SEC PDS technical specification](https://www.sec.gov/info/edgar/specifications/pds-dissemination-spec030314.pdf).

Consequently:

- The event-only next-open field is a session mapping after acceptance, not a certified first-public-availability or fill timestamp.
- For an actual historical research clock, prefer a prospective collector first-seen/retrieval upper bound when one exists. If it does not, retain the conservative filing-date-end fallback rather than backdating availability to acceptance alone.
- A scheduled open is not proof of an executable fill, auction allocation, or attainable price. Halts, symbol-specific restrictions, order cutoffs, spreads and slippage are not modeled.
- Multi-owner transaction attribution, footnote-based open-market/private classification, effective-dated security identity and historical F80 membership remain unresolved.
- P-code still means open-market **or private** purchase; it is not proof of exchange execution or informed intent.

## Actions and integration

- Corrected live run: [46271852921](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46271852921), both jobs successful; 12/12 offline tests and 60/60 artifact mappings passed.
- Output artifact: [15314362581](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46271852921/artifacts/15314362581); ZIP SHA-256 `49c80679da7653eb1b5e6251d856b3db4b9c14291c5c3884aac01dc503fe018f`; JSON SHA-256 `b436feea01c9e7061ca21911ce5545c4d9cdfb00932cf2ddc3737035e4dffe03`.
- PR validation: [46271971687](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46271971687) passed offline; Phase 460 [46271971525](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46271971525) and Phase 461 [46271971546](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46271971546) regressions also passed.
- [PR #285](https://github.com/jafelix81/NuevaEstrategia/pull/285) squash-merged at 2026-11-29 14:17:38 UTC; merge commit `2d81940e7a35453858cdad1d8f159a1b3233a242`.
- The first push run [46271763539](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46271763539) failed on a local artifact-field name mismatch (`p_a_rows` vs `p_a_rows_in_accession`). The field mapping was corrected; the final live run above passed. No SEC request or source-data failure was involved.

## Decision

**PASS for deterministic XNYS clock mapping only.** This closes the calendar-mapping feasibility gap for the Phase 715 sample. It does not make any Form 4 row signal-eligible.

Next gates: reconcile acceptance with prospective first-seen/retrieval clocks; resolve transaction-owner attribution and footnote semantics; build the effective-dated security master and historical F80 membership; then test any high-specificity insider feature incrementally against frozen LTM/F80 under chronological OOS, identical exposure/costs, bootstrap/LOO and untouched holdout discipline.

No returns, alpha, OOS, bootstrap/LOO or holdout test was run. No signal was promoted. No production or strategy parameters changed. Data spend USD 0. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.
