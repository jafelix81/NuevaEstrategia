# Phase 767 — SEC 13F parent/amendment Information Table comparison

Status: PASS_26_PARENT_AMENDMENT_TABLE_COMPARISONS_WITH_QUARANTINE

- Parent/amendment pairs compared: 26/26; comparison errors: 0.
- Parent table rows: 70,705; amendment table rows: 70,089.
- Parent sources: 1 reused from the frozen cohort; 25 retrieved from SEC Archives (25 distinct external parents).
- Amendment types compared: {"NEW HOLDINGS": 4, "RESTATEMENT": 22}.
- Pair dispositions: {"NEW_HOLDINGS_ADDITIVE_CANDIDATE": 4, "PAIR_ENTRY_TOTAL_MISMATCH_QUARANTINE": 1, "RESTATEMENT_REPLACEMENT_DIFF_COMPLETE": 18, "RESTATEMENT_REPLACEMENT_WITH_DUPLICATE_KEY_QUARANTINE": 3}.
- Value-unit relation pairs (parent, amendment): {"('MATCH_1X', 'MATCH_1X')": 24, "('MATCH_1X_ROUNDING_1', 'MATCH_1X_ROUNDING_1')": 1, "('NO_EXACT_MATCH', 'NO_EXACT_MATCH')": 1}.
- BI Asset Management: 14/15 restatements are value-only (median amendment/parent cover-total ratio 999.9998229246097194290687446x); 1 has non-value position changes.
- Entry-total mismatch pairs: 1; parent-side accessions: ["0001132699-26-000007"]; child-side accessions: ["0001132699-26-000008"].
- Recursive archive-index audits: 1; nested table files beyond Phase 765's hash set: 0; recursive entry-total mismatches: 1; raw nodes omitted: 0/0.
- SEC cover/table mismatch 0001132699-26-000007 -> 0001132699-26-000008: 194 parent and 194 amendment rows, while both Summary Pages report 198; row-value sum 1,618,417 vs tableValueTotal 1,618,757 (residual 340); identical table XML hashes, no extra table files, no omitted infoTable nodes.
- NEW HOLDINGS pairs: 4; structurally additive candidates: 4; overlap/duplicate quarantines: 0.
- RESTATEMENT pairs: 22; changed keys: 10,904; added keys: 711; removed keys: 104; ambiguous duplicate keys: 9,275.
- Key-level diff records: 62,958. Primary-document hashes verified for all 26 parent and child filings; Summary Page entry totals match 25/26 pairs.
- Phase 765's tableEntryTotal field was blank because its parser looked under coverPage; this phase parses summaryPage directly and verifies the actual row count.
- BI restatement comparison separates value-only unit corrections from one substantive 2026Q1 restatement; no value scaling is applied to the raw rows.
- The count-mismatch filing is audited recursively through every SEC Archives index directory; any unparsed infoTable nodes are preserved in a separate quarantine CSV with node hashes and as-filed fields.
- RESTATEMENT is a full replacement; NEW HOLDINGS is additive only when no parent-key overlap or child duplicate key exists.
- Raw as-filed CUSIPs, values, shares and voting fields are preserved. No repairs, deduplication, row deletion or corporate-action normalization.
- Parent first-public availability is not certified. All pairs remain signal-ineligible; no prices/returns/alpha/OOS/bootstrap/LOO tested.
- No production change; paid data spend USD 0.

- Parent-resolution source: phase766_sec13f_parent_history_audit_2026-12-01.json
- Raw vintages: phase765_sec13f_vintage_filings_2026-12-01.csv and phase765_sec13f_vintage_holdings_2026-12-01.csv
- Machine-readable comparison: phase767_sec13f_parent_amendment_table_diff_2026-12-01.json
- Pair summary: phase767_sec13f_parent_amendment_pairs_2026-12-01.csv
- Key-level differences: phase767_sec13f_parent_amendment_position_diffs_2026-12-01.csv
- Unparsed infoTable-node quarantine: phase767_sec13f_unparsed_info_table_nodes_2026-12-01.csv
