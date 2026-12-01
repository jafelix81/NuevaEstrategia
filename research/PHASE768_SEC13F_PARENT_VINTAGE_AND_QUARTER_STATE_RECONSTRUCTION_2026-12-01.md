# Phase 768 — SEC 13F parent vintages and quarter-state reconstruction

Status: PASS_PARENT_VINTAGES_AND_STATE_RECONSTRUCTION_WITH_QUARANTINE

- Frozen Phase 765 cohort: 61 filings / 84,292 raw rows.
- Verified amendments: 26/26; parent documents: 26 unique (25 external).
- External parent Information Table rows persisted: 70,641.
- State groups: 60; clean final states: 53; quarantined/unknown: 7.
- Final clean-state positions: 28,549; event ledger rows: 86; quarantine records: 7.
- Official List versions re-fetched and SHA-256 matched to Phase 765: 15.
- Secondary filing-date snapshot screen: 154,933 as-filed rows; selected latest current_as_of snapshot on/before filing date; status counts {"DELETED_AS_OF_LIST": 120, "LISTED_CURRENT": 154250, "NOT_LISTED_AS_FILED": 563}.
- Final clean-state rows also carry a separate list-membership snapshot as of the state-final filing date; publication timestamps remain uncertified.

## Reconstruction rules

- Parent tables outside Phase 765 are stored in a separate compressed as-filed vintage file; their SEC cover and table hashes are retained.
- Original 13F-HR tables establish the initial state only when the Summary Page entry count matches and duplicate position keys are absent.
- RESTATEMENT replaces the entire prior state; it can reset an earlier unknown/quarantined state only when the replacement table itself is structurally clean.
- NEW HOLDINGS adds rows only when the cumulative state is clean, the amendment pair is a verified additive candidate, and the child has no duplicate or cumulative-key overlap.
- No rows are deduplicated, repaired or deleted. Quarantined raw vintages remain in the immutable source files.
- Report-quarter Official List membership remains primary; report-quarter status and CUSIP check-digit status are preserved on parent rows.
- A separate filing-date snapshot is attached to each as-filed version using the latest current_as_of date on/before filing_date; final positions also carry a state-as-of filing-date snapshot.
- Filing-date snapshot membership is exact within the selected list file, but list publication timestamps are not certified; this is not a proof of ex-ante availability or signal eligibility.

## Point-in-time and strategy limitations

- This is an accession-order reconstruction, not an exact first-public-availability panel. Parent first-public availability is not certified.
- All outputs have public_availability_certified=false and signal_eligible=false.
- No prices, returns, alpha, event study, chronological OOS, bootstrap, LOO or holdout test.
- No production change; paid data spend USD 0.

- Phase 765 source: phase765_sec13f_vintage_holdings_amendment_panel_2026-12-01.json
- Phase 766 parent overlay: phase766_sec13f_parent_history_audit_2026-12-01.json
- Phase 767 pair comparison: phase767_sec13f_parent_amendment_table_diff_2026-12-01.json
- Machine-readable manifest: phase768_sec13f_quarter_state_reconstruction_2026-12-01.json
- External parent vintages: phase768_sec13f_external_parent_vintages_2026-12-01.csv.gz
- Clean final states: phase768_sec13f_reconstructed_final_positions_2026-12-01.csv.gz
- State events: phase768_sec13f_state_reconstruction_events_2026-12-01.csv
- Quarantines: phase768_sec13f_state_reconstruction_quarantines_2026-12-01.csv


**Identity-label note:** external-parent display names are carried from the linked amendment context; the verified CIK, Form 13F file number, report period, accession, and source hashes are the identity/lineage keys. The display name is not used to join or deduplicate positions.