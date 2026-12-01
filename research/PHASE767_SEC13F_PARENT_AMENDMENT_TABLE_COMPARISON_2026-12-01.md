# Phase 767 — SEC 13F parent/amendment Information Table comparison

Status: PARTIAL_PARENT_AMENDMENT_TABLE_COMPARISON

- Parent/amendment pairs compared: 25/26; comparison errors: 1.
- Parent table rows: 70,511; amendment table rows: 69,895.
- Parent sources: 1 reused from the frozen cohort; 24 retrieved from SEC Archives (25 distinct external parents).
- Amendment types compared: {"NEW HOLDINGS": 4, "RESTATEMENT": 21}.
- Pair dispositions: {"NEW_HOLDINGS_ADDITIVE_CANDIDATE": 4, "RESTATEMENT_REPLACEMENT_DIFF_COMPLETE": 18, "RESTATEMENT_REPLACEMENT_WITH_DUPLICATE_KEY_QUARANTINE": 3}.
- Value-unit relation pairs (parent, amendment): {"('MATCH_1X', 'MATCH_1X')": 24, "('NO_EXACT_MATCH', 'NO_EXACT_MATCH')": 1}.
- NEW HOLDINGS pairs: 4; structurally additive candidates: 4; overlap/duplicate quarantines: 0.
- RESTATEMENT pairs: 21; changed keys: 10,904; added keys: 711; removed keys: 104; ambiguous duplicate keys: 9,275.
- Key-level diff records: 62,764. Parent cover hashes and Summary Page entry totals verified for every completed pair.
- Phase 765's tableEntryTotal field was blank because its parser looked under coverPage; this phase parses summaryPage directly and verifies the actual row count.
- RESTATEMENT is a full replacement; NEW HOLDINGS is additive only when no parent-key overlap or child duplicate key exists.
- Raw as-filed CUSIPs, values, shares and voting fields are preserved. No repairs, deduplication, row deletion or corporate-action normalization.
- Parent first-public availability is not certified. All pairs remain signal-ineligible; no prices/returns/alpha/OOS/bootstrap/LOO tested.
- No production change; paid data spend USD 0.

- Parent-resolution source: phase766_sec13f_parent_history_audit_2026-12-01.json
- Raw vintages: phase765_sec13f_vintage_filings_2026-12-01.csv and phase765_sec13f_vintage_holdings_2026-12-01.csv
- Machine-readable comparison: phase767_sec13f_parent_amendment_table_diff_2026-12-01.json
- Pair summary: phase767_sec13f_parent_amendment_pairs_2026-12-01.csv
- Key-level differences: phase767_sec13f_parent_amendment_position_diffs_2026-12-01.csv
