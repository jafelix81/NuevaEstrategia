# Phase 771 — SEC 13F row-content hash integrity and quarantine review

Status: PASS_ROW_CONTENT_HASH_OVERLAY_AND_SEVEN_QUARANTINE_REVIEW

## Row-hash finding

Phase 768's legacy row_sha256 for external parent rows was not a full row-content digest. The standard-row builder stored value_raw and shares_raw, while the legacy hash function read value and shares. Consequently, all 70,641 external-parent legacy digests omitted both numeric fields. The Phase 771 overlay preserves every legacy digest and adds one canonical row-content SHA-256 that includes issuer, class, CUSIP, put/call, value, shares, share type, discretion, other manager, voting authority and FIGI.

- Phase 765 cohort rows: 84,292; legacy hash reproduced: 84,292/84,292.
- Phase 768 external-parent rows: 70,641; legacy hash reproduced under the defective schema: 70,641/70,641.
- Canonical row-content hashes generated: 154,933.
- Reconciled final-state positions: 28,549/28,549; 2,099 originate from external parents.
- Source XML SHA-256 values and raw vintages remain unchanged.

The defect did not affect Phase 768's duplicate-key logic or state transitions: those use the separate Phase 767 position-key fields, not row_sha256. The 53 clean / 7 quarantined state classification is unchanged.

## Independent review of the seven quarantines

| Manager | Final rows | Cover entries | Duplicate keys | Excess rows | Exact repeated full rows |
|---|---:|---:|---:|---:|---:|
| MORGAN STANLEY | 45240 | 45240 | 9186 | 9275 | 0 |
| WELLINGTON MANAGEMENT GROUP LLP | 7574 | 7574 | 4 | 8 | 0 |
| VESTOR CAPITAL, LLC | 194 | 198 | 0 | 0 | 0 |
| Front Row Advisors LLC | 571 | 570 | 0 | 0 | 0 |
| Inspire Advisors, LLC | 768 | 768 | 85 | 115 | 20 |
| NewEdge Wealth, LLC | 1464 | 1464 | 18 | 58 | 18 |
| Kilter Group LLC | 2031 | 2031 | 1 | 1 | 0 |

The five duplicate-key states all have matching Summary Page entry totals. Corrected full-row hashes show 38 exact repeated full-row occurrences across NewEdge and Inspire; Morgan Stanley, Wellington and Kilter have repeated position keys but no exact repeated full rows. These are descriptive findings only. No rows were deduplicated, deleted, aggregated or promoted.

The two entry-total cases remain unresolved: Vestor reports 198 entries but contains 194 parsed rows in both parent and restatement; Front Row reports 570 entries but contains 571 parsed rows. Neither has duplicate position keys.

## Next research implication

SEC Form 13F FAQ Q35 explains why multiple line items can exist for one issuer when classes or discretion categories differ. FAQ Q38 permits aggregation within the same class when the manager has sole discretion. A future derived exposure view may therefore aggregate only within exact issuer/class/CUSIP/put-call/share-type/discretion/other-manager keys, while retaining line-level provenance and separately flagging exact repeated full rows. This phase does not perform that aggregation.

Official references:
- https://www.sec.gov/rules-regulations/staff-guidance/frequently-asked-questions-about-form-13f
- https://www.sec.gov/about/forms/form13f.pdf

## Controls

- Seven quarantines remain quarantined; 53 clean states remain unchanged.
- No row deletion, deduplication, CUSIP repair, corporate-action normalization or exposure aggregation.
- Public availability certified: 0; signal-eligible rows: 0.
- No price/return/alpha/OOS/bootstrap/LOO/holdout test; no production change; paid data spend USD 0.

## Evidence files

- Canonical row-content overlay: phase771_sec13f_row_content_hash_overlay_2026-12-01.csv.gz
- Quarantine detail: phase771_sec13f_quarantine_duplicate_review_2026-12-01.csv
- Machine-readable manifest: phase771_sec13f_row_content_hash_audit_2026-12-01.json
