# Smart Money Research — Phase 771 evidence addendum

**Audit date:** 2026-12-01  
**Workstream:** SEC Form 13F row integrity and quarantine review  
**PR:** [#335 — Phase 768 parent vintages / quarter-state reconstruction](https://github.com/jafelix81/NuevaEstrategia/pull/335), still draft and stacked on #334  
**Validation:** [Actions run 46671614735](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46671614735), 21/21 offline tests; [artifact 15501098937](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46671614735/artifacts/15501098937)

## Finding

The Phase 768 legacy `row_sha256` for external-parent rows omitted `value` and `shares`: the standard-row builder populated `value_raw` and `shares_raw`, while the legacy hash function looked up the unpopulated `value` and `shares` keys. The historical digest was therefore not a complete row-content fingerprint for the 70,641 external-parent rows.

Phase 771 preserves every legacy digest and adds a canonical `SEC13F_ROW_CONTENT_V1` SHA-256 over issuer, title/class, CUSIP, put/call, value, shares, share type, investment discretion, other manager, voting authority and FIGI.

- Phase 765 cohort: 84,292/84,292 legacy hashes reproduced.
- Phase 768 external parents: 70,641/70,641 legacy hashes reproduced under the defective schema.
- Canonical row-content hashes: 154,933/154,933.
- Final positions reconciled 1:1: 28,549/28,549, including 2,099 rows sourced from external parents.
- Source XML hashes and raw as-filed vintages remain unchanged.

The defect did not affect the duplicate-key or state-transition logic; those use Phase 767 position-key fields, not `row_sha256`. The 53 clean / 7 quarantined classification is unchanged. The Phase 768 builder now emits the canonical row-content hash as a separate field on future reruns; the current historical output is corrected by the Phase 771 overlay.

## Seven quarantine review

| Manager | Final rows | Cover entries | Duplicate keys | Excess rows | Exact repeated full-row extras |
|---|---:|---:|---:|---:|---:|
| Morgan Stanley | 45,240 | 45,240 | 9,186 | 9,275 | 0 |
| Wellington Management | 7,574 | 7,574 | 4 | 8 | 0 |
| Vestor Capital | 194 | 198 | 0 | 0 | 0 |
| Front Row Advisors | 571 | 570 | 0 | 0 | 0 |
| Inspire Advisors | 768 | 768 | 85 | 115 | 20 |
| NewEdge Wealth | 1,464 | 1,464 | 18 | 58 | 18 |
| Kilter Group | 2,031 | 2,031 | 1 | 1 | 0 |

The five duplicate-key states reconcile to their Summary Page entry totals. Corrected full-row hashes identify 38 exact repeated full-row occurrences across NewEdge and Inspire. Morgan Stanley, Wellington and Kilter have repeated position keys but no exact repeated full rows. The exact repeated rows are flagged, not removed; they may be separate reported account lines or filing-level duplicate entries.

The two entry-total cases remain quarantined:
- Vestor: both parent and restatement declare 198 entries but contain the same single Information Table XML with 194 parsed rows.
- Front Row: 570 declared entries versus 571 parsed rows.

No rows were deduplicated, deleted, aggregated or promoted.

## Next research gate

SEC Form 13F FAQ Q35 explains why line items may be separated by class or discretion; FAQ Q38 permits aggregation within the same class when the manager has sole discretion. A separately labeled aggregate-key view may be worth testing, but only within exact issuer/class/CUSIP/put-call/share-type/discretion/other-manager keys, retaining all raw line provenance and explicitly flagging exact repeated full rows. This phase does not perform that aggregation.

Official references:
- https://www.sec.gov/rules-regulations/staff-guidance/frequently-asked-questions-about-form-13f
- https://www.sec.gov/about/forms/form13f.pdf

## Guardrails

- 53 clean and 7 quarantined states unchanged.
- Public availability certified: 0; signal eligible: 0.
- No return/alpha/event study/OOS/bootstrap/LOO/holdout analysis.
- No production or F80 change.
- Paid data spend: USD 0.
