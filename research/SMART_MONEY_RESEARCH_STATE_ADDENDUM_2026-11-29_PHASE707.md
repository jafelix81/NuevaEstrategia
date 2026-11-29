# Smart Money Research State Addendum — 2026-11-29 (Phase 707)

## Phase 707 — SEC N-PORT independent cross-source identifier feasibility

- Uses the 1,032 Pacer as-filed CUSIPs and their check-digit-only candidates from Phase 706; does not use the stale 335-ticker universe or current ticker mappings.
- Pilot snapshots: 2019-09-30, 2023-09-30 and 2026-06-30.
- Selects latest NPORT-P / NPORT-P/A per SERIES_ID with FILING_DATE <= REPORT_DATE + 75 days; includes only EC long/blank-payoff holdings.
- Tests exact CUSIP, exact issuer/title, issuer-only class differences and CUSIP/issuer conflicts; retains LEI/ISIN/ticker only as observed identifiers.
- SEC N-PORT source is as-filed, quarterly disseminated and includes amendments; date-only FILING_DATE does not certify intraday public availability. No signal or PIT return test is allowed.
- The legacy Phase27M branch was not reused because it uses an obsolete 335-name universe and materializes full N-PORT tables; Phase707 streams the relevant holdings and uses the Pacer CUSIP cohort directly.

No security master, CUSIP correction, historical F80 membership, PIT availability certification, signal, return/OOS, bootstrap/LOO or holdout result. Data spend USD 0. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.
