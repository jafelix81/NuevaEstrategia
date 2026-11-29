# Smart Money Research state addendum — Phase 712

**Date:** 2026-11-29  
**Result:** filing-date-aware Official List audit passed on live SEC data.

- Reprocessed 3,830,274 rows from the 2026 June–August Form 13F bulk archive.
- Found 2,700 non-option-like CUSIP check-digit mismatch rows across 167 filers, 179 accessions and 2,652 accession/security clusters.
- Selected the latest SEC Official List by filing date: 895 rows used 2026Q1; 1,805 used 2026Q2. The June 30 boundary uses Q1 conservatively because exact intraday ordering is not available in the bulk filing-date field.
- **0/2,700 identifiers were listed as filed** in the list selected for the filing date.
- The 22 older-report-quarter rows from Phase 711 are included: all 22 are also absent from the 2026Q1/Q2 list available when their 2026 amendments were filed.
- Among the 2,678 rows with a report-period list comparison, 12 used a different list edition under the filing-date rule (7: 2025Q4→2026Q2; 5: 2026Q1→2026Q2). None changed membership outcome: zero were reclassified as listed and zero as not listed.
- No as-filed CUSIP was repaired; no ADR substitution, fuzzy matching, source-row deletion, security master, historical F80 membership, or PIT first-public-availability certification was performed.

**Reproducibility:** [Phase 712 workflow](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46261206699), artifact [15310491018](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46261206699/artifacts/15310491018), artifact ZIP SHA-256 `a3170edb43e73ad6407856f36d1280554f9b023999c0030416dabc19d976afb8`. Offline regression 8/8 passed.

**Disposition:** quarantine all 2,700 as-filed identifiers from 13F signal features until independently resolved. This is a reportability/data-quality finding, not an alpha result or evidence of intent. No signal promoted, no alpha/OOS/bootstrap/LOO test, holdout untouched, data spend USD 0. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.
