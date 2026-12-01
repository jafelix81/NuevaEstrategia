# Smart Money Research state addendum — Phase 768
Date: 2026-12-01

## Status
Phase 768 completed with successful offline regression and SEC live reconstruction. PR #335 remains a draft stacked on Phase 767 PR #334; it has not been merged.

## Parent-vintage preservation
- Frozen Phase 765 cohort: 61 filings and 84,292 as-filed Information Table rows.
- Phase 766/767 lineage: 26/26 amendment-parent links and 26/26 parent/amendment comparisons.
- Phase 768 re-fetched and verified 26 unique parent documents: 25 external SEC parent filings (23 13F-HR, 2 13F-HR/A) and one parent already present in the Phase 765 cohort.
- All parent cover SHA-256 values and Information Table XML hash sets matched the Phase 767 comparison.
- Persisted 70,641 rows from the 25 external parent tables in a separate compressed as-filed vintage file. The source accession, CIK, Form 13F file number, report period, filing date, form, table filename/hash, row values, CUSIP check-digit status, report-quarter Official List membership, and filing-date snapshot membership are preserved. External-parent display names are carried from the linked amendment context; verified CIK + file number are the identity keys.
- The Phase 765 raw vintages were not overwritten. The 86-event ledger combines the 61 cohort filings and 25 external parent filings.

## Reconstructed filing-order states
- 60 filer/report-period/file-number groups across 34 distinct filer CIKs and 15 report quarters (2023Q1–2026Q3).
- 53 structurally clean final states, containing 28,549 positions.
- Seven groups remain quarantined:
  - 2 original-state duplicate-key quarantines (NewEdge, Kilter);
  - 1 original-state Summary Page entry-total mismatch (Front Row);
  - 3 RESTATEMENT duplicate-key quarantines (Morgan Stanley, Wellington, Inspire);
  - 1 RESTATEMENT Summary Page entry-total mismatch (Vestor).
- RESTATEMENT replaces the entire prior state. NEW HOLDINGS is appended only when the cumulative state is clean, the Phase 767 pair is a verified additive candidate, and no child duplicate or cumulative-key overlap exists. A NEW HOLDINGS delta without a clean known base does not create a full state.
- No duplicate rows were removed, no CUSIPs were repaired or mapped, and off-list/deleted rows were not dropped. Quarantined raw vintages remain preserved.

## Official List clocks
Fifteen report-quarter Official List versions were re-fetched and their SHA-256 hashes matched the Phase 765 source manifest.

Across 154,933 raw as-filed version rows:
- Report-quarter primary screen: 154,781 current-listed, 20 deleted, 132 not listed.
- Secondary filing-date snapshot screen: 154,250 current-listed, 120 deleted, 563 not listed.

The secondary screen selects the latest Official List whose current_as_of date is on or before the filing date. Membership is exact within that selected snapshot, but the list's actual first-publication timestamp is not certified. This is a descriptive second clock, not proof that the file was publicly available at that moment and not a signal-time authorization.

For the 28,549 positions in clean final states, the separate state-as-of filing-date snapshot contains 27,908 current-listed, 109 deleted, and 532 not-listed rows. These counts describe repeated as-filed vintages and reconstructed states, not independent securities or independent managers.

## Point-in-time and strategy disposition
- Public availability certified: 0.
- Signal eligible: 0.
- No price/return study, alpha test, event study, chronological OOS, bootstrap, leave-one-out, or holdout validation was performed.
- No production or F80 change; F80 remains optional.
- Paid data spend: USD 0.

## Audit trail
- [Draft PR #335 — Phase 768](https://github.com/jafelix81/NuevaEstrategia/pull/335)
- [Live/offline run 46626561994](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46626561994) — 12/12 offline tests passed; live parent retrieval and state reconstruction succeeded.
- [Report](https://github.com/jafelix81/NuevaEstrategia/blob/phase768-sec13f-quarter-state-reconstruction/research/PHASE768_SEC13F_PARENT_VINTAGE_AND_QUARTER_STATE_RECONSTRUCTION_2026-12-01.md)
- [Manifest](https://github.com/jafelix81/NuevaEstrategia/blob/phase768-sec13f-quarter-state-reconstruction/research/phase768_sec13f_quarter_state_reconstruction_2026-12-01.json)
- [External parent vintages](https://github.com/jafelix81/NuevaEstrategia/blob/phase768-sec13f-quarter-state-reconstruction/research/phase768_sec13f_external_parent_vintages_2026-12-01.csv.gz)
- [Clean final states](https://github.com/jafelix81/NuevaEstrategia/blob/phase768-sec13f-quarter-state-reconstruction/research/phase768_sec13f_reconstructed_final_positions_2026-12-01.csv.gz)
- [State event ledger](https://github.com/jafelix81/NuevaEstrategia/blob/phase768-sec13f-quarter-state-reconstruction/research/phase768_sec13f_state_reconstruction_events_2026-12-01.csv)
- [Quarantine register](https://github.com/jafelix81/NuevaEstrategia/blob/phase768-sec13f-quarter-state-reconstruction/research/phase768_sec13f_state_reconstruction_quarantines_2026-12-01.csv)

## Next gate
Independently review the seven quarantines and their source rows; expand beyond this targeted 34-CIK cohort and 15-quarter sample; and certify public-availability bounds before using holdings changes as predictive features. Keep report-quarter eligibility primary and the filing-date snapshot secondary until the Official List publication clock is independently established. No signal promotion until identity, reportability, and point-in-time gates all pass.
