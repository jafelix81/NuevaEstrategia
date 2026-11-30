# Smart Money Research state addendum — Phase 737 (2026-11-30)

## SEC SCUPDAT public-history feasibility

The SEC's Series/Class maintenance guide identifies SCUPDAT as the form type for the Series/Class update transmission and states that filers can update names, tickers and statuses in EDGAR. The guide describes filer notifications but does not establish public dissemination. The SEC Submissions API is public, requires no API key, and exposes CIK filing history plus older JSON history files.

Phase 737 adds a bounded, aggregate-only audit for four CIKs covering seven Phase735 Class-ID ticker-version observations:
- 0001100663: C000012084 and C000119715;
- 0001579982: C000133119–C000133122;
- 0001064641: C000161049;
- 0001174610: C000231184.

The script fetches each CIK submissions JSON and every older JSON file listed by the API, validates columnar arrays and CIK identity, deduplicates accessions, and counts SCUPDAT plus relevant registration/prospectus forms. It stores only aggregate counts, date ranges, accessions if SCUPDAT exists, retrieval metadata and hashes. It does not download filing bodies or persist filer names/addresses.

**Live audit has not yet been dispatched.** Zero SCUPDAT has not been observed; no public-visibility conclusion is made.

- Report: research/PHASE737_SEC_SCUPDAT_PUBLIC_HISTORY_AUDIT_2026-11-30.md
- Script: research/phase737_sec_scupdat_public_history_audit.py
- Tests: research/test_phase737_sec_scupdat_public_history_audit.py
- Workflow: .github/workflows/phase737_sec_scupdat_public_history_audit.yml

No prices/returns, event study, OOS, bootstrap/LOO or holdout. No signal promoted, no identifiers repaired, no production change, no paid data. Spend USD 0. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.
