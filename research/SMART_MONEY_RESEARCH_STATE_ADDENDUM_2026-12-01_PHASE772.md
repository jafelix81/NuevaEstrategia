# Smart Money Research — Phase 772 state addendum
Date: 2026-12-01

## SEC 13F sole-discretion key aggregation audit

**Disposition:** research-only derived views completed; no quarantine promotion, no PIT authorization, no signal.

### Scope

Phase 771 identified two Phase 768 duplicate-key quarantine states whose information-table rows are exclusively SOLE investment discretion and have blank Column 7 Other Manager:

- NewEdge Wealth, LLC — accession 0001580642-26-007949
- Kilter Group LLC — accession 0002058915-26-000007

The audit required matching filer identity, cover entry total, table row count, report-quarter Official List membership, valid CUSIP check digits, and a 1:1 join to the Phase 771 canonical 13-field row-content hash overlay.

### Rule and aggregation key

SEC Form 13F FAQ Q38 states that a manager with sole investment discretion may aggregate shares/principal value, but only within the same class of security for a given issuer. FAQ Q35 explains why multiple line items can exist for an issuer when classes or discretion types differ. The FAQ expressly represents SEC staff views, not a Commission rule.

The derived key is intentionally more restrictive than issuer-level aggregation:

issuer + title/class + CUSIP + put/call + share type + investment discretion + other manager

No aggregation occurs across CUSIPs, classes, put/call status, share type, discretion categories, or Other Manager values.

### Results

| Manager | Raw lines | Exact-key rows | Duplicate-key groups | Excess lines represented | Exact repeated full-row extras | Voting mismatch rows |
|---|---:|---:|---:|---:|---:|---:|
| NewEdge Wealth, LLC | 1,464 | 1,406 | 18 | 58 | 18 | 117 |
| Kilter Group LLC | 2,031 | 2,030 | 1 | 1 | 0 | 0 |
| **Combined** | **3,495** | **3,436** | **19** | **59** | **18** | **117** |

- The all-lines aggregate sums every source line within each exact key and conserves each filing's total reported value, shares, and voting-authority amounts across output groups. It does not modify or delete raw lines.
- NewEdge's 18 exact repeated full-row extras occur across seven keys. A separate exact-content sensitivity view keeps one occurrence per canonical full-row hash and excludes 18 occurrences only in that diagnostic. Relative to the all-lines view, the sensitivity reduces NewEdge's reported value sum by **$3,478,497** and shares by **15,200**.
- Exact repeated lines may be separate account lines or filing-level duplicates. The available filing does not establish which interpretation is correct; neither view is designated as preferred.
- NewEdge has 117 rows where voting_sole + voting_shared + voting_none differs from shares by exactly +1 or -1; net shares minus voting totals is +7. Kilter has no voting mismatch. No voting values were corrected.
- The three DFND/Column 7 duplicate-key states (Morgan Stanley, Wellington, Inspire) were not aggregated. Vestor (198 declared / 194 parsed) and Front Row (570 / 571) remain quarantined for entry-total mismatch.

### Validation and provenance

- Workflow: [46673559257](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46673559257).
- Offline regression: 29 tests passed across Phases 768, 771 and 772.
- Phase 771 row-content-hash audit job: success.
- Phase 772 sole-discretion aggregate job: success; status PASS_SOLE_DISCRETION_AGGREGATE_VIEW_AND_EXACT_DUPLICATE_SENSITIVITY.
- Aggregate artifact: [15501876887](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46673559257/artifacts/15501876887).
- The job committed the generated report, manifest, and two compressed CSV views to branch phase768-sec13f-quarter-state-reconstruction at commit 5456d3c032767c06d45755d9e1681a13e1567022. A subsequent run 46673733805 listed zero jobs; it is not a second validation run.
- Manifest output SHA-256:
  - all-lines aggregate: e5788b3f28fa6adb1ae8b691e41877771aa0ced074b66eec28517ac948152f4e
  - exact-duplicate sensitivity: 57a9c15728eeb93e7a3085487d03eb4efcf9955343dd57f5a4b98a570aa7db41

### Follow-up: primary SEC Summary Page value-total reconciliation (2026-12-01)

The Phase 772 manifest records raw value sums of $10,835,279,141 for NewEdge and $288,288,757 for Kilter. Both exactly match the Summary Page value totals in the original SEC primary cover documents:

- [NewEdge primary cover XML](https://www.sec.gov/Archives/edgar/data/1861796/000158064226007949/xslForm13F_X02/primary_doc.xml): Summary Page tableValueTotal = 10,835,279,141.
- [Kilter primary cover XML](https://www.sec.gov/Archives/edgar/data/2058915/000205891526000007/primary_doc.xml): Summary Page tableValueTotal = 288288757.

The all-lines aggregates therefore conserve the filed value total exactly for both audited filings. The values are reported in dollars under the post-2023 nearest-dollar convention (SEC FAQ Q36). The exact-duplicate sensitivity view is a diagnostic alternative and intentionally removes value/share amounts, so it does not preserve the filed cover total.

The source parser gap remains: Phase 765's filing ledger marks value_unit_check as MISSING_COVER_TOTAL for both rows because the Summary Page value total was not extracted into the machine-readable ledger. This is a parser/metadata gap, not a discrepancy in the underlying SEC filing or Phase 772 sum. A separate deterministic parser patch and regression test should populate the raw cover total and compare it with the summed Information Table values; retain raw source values and an explicit unit/rounding regime.

### Limitations and next gates

1. The 2026-12-01 follow-up independently reconciled the all-lines aggregate value sums to the primary SEC Summary Pages: NewEdge $10,835,279,141 and Kilter $288,288,757, exact matches in dollars. The Phase 765 machine-readable filing ledger still says MISSING_COVER_TOTAL because the parser did not extract the cover value total; add deterministic Summary Page extraction and regression coverage in a separate source-integrity patch. Do not infer units from magnitudes. The exact-duplicate sensitivity view is diagnostic only and is not expected to preserve the cover total.
2. Review exact repeated-line provenance without assuming they are errors. Preserve the all-lines and sensitivity views side by side.
3. Do not extend this SOLE-only rule to DFND/OTHER or Column 7 manager relationships without a separate role-aware aggregation specification.
4. Keep Vestor and Front Row quarantined.
5. Expand to other filers only after the same identity, cover, Official List, hash, and row-grain gates pass.
6. First-public availability remains uncertified. The outputs are not point-in-time eligible and must not be used for return tests or signals.

### Global strategy status

- Global progress: **pending re-baseline**.
- Public availability certified: **0**.
- Signal-eligible positions: **0**.
- Statistical/economic edge: **not demonstrated**.
- Independent OOS validation: **not performed**.
- Production/strategy changed: **no**.
- Paid data spend: **USD 0**.

F80 remains optional. Short Flow remains a subordinate stream under its existing rights hold; no new Short Flow evidence was imported in this phase.
