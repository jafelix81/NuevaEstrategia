# Smart Money Research state addendum — Phase 737 (2026-11-30)

## SEC SCUPDAT public-history feasibility

The SEC's Series/Class maintenance guide identifies SCUPDAT as the form type for the Series/Class update transmission and states that filers can update names, tickers and statuses in EDGAR. The guide describes filer notifications but does not establish public dissemination. The SEC Submissions API is public, requires no API key, and exposes CIK filing history plus older JSON history files.

Phase 737 adds a bounded, aggregate-only audit for four CIKs covering seven Phase735 Class-ID ticker-version observations:
- 0001100663: C000012084 and C000119715;
- 0001579982: C000133119–C000133122;
- 0001064641: C000161049;
- 0001174610: C000231184.

The script fetches each CIK submissions JSON and every older JSON file listed by the API, validates columnar arrays and CIK identity, deduplicates accessions, and counts SCUPDAT plus relevant registration/prospectus forms. It stores only aggregate counts, date ranges, accessions if SCUPDAT exists, retrieval metadata and hashes. It does not download filing bodies or persist filer names/addresses.

**Final live result:** all 17/17 historical JSON files listed by the SEC API were fetched and validated across four CIKs. The four histories contain 37,400 submissions (1998–2026) and 16,133 relevant registration/prospectus forms. SCUPDAT count is zero for all four CIKs. This is a bounded NO-GO for SCUPDAT as a public historical source through the Submissions API for this cohort, not proof that filer-side updates did not occur.

- Run: [46382017654](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46382017654)
- Artifact: [15359665127](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46382017654/artifacts/15359665127)
- Artifact ZIP SHA-256: d28362d7705c006e5a54ec51fa43587e0447acaa49b6c624fb7b939246536
- Manifest SHA-256: 51c3317e7be12607819b7fd385c9353c81579a2c0c9d4229050e1c932a590bd6
- Offline regression: 38/38 tests passed.

Next: inspect public 485APOS/485BPOS/485BXT/497-family documents around the seven ticker-version observations; form counts alone do not establish an identity change.

- Report: research/PHASE737_SEC_SCUPDAT_PUBLIC_HISTORY_AUDIT_2026-11-30.md
- Script: research/phase737_sec_scupdat_public_history_audit.py
- Tests: research/test_phase737_sec_scupdat_public_history_audit.py
- Workflow: .github/workflows/phase737_sec_scupdat_public_history_audit.yml

No prices/returns, event study, OOS, bootstrap/LOO or holdout. No signal promoted, no identifiers repaired, no production change, no paid data. Spend USD 0. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.


## Additional source lead: filing-specific SEC-HEADER

A public SEC accession `-index-headers.html` can contain the filing's `ACCEPTANCE-DATETIME` and `SERIES-AND-CLASSES-CONTRACTS-DATA` block. A 2015-10-07 XLRE filing includes C000161049 with ticker XLRE; a 2025-12-02 ARK 497J includes C000133119–C000133122 with ARKG/ARKQ/ARKK/ARKW. A 2022-06-22 BITO 497K header includes C000231184 but omits the ticker tag, while its prospectus body explicitly identifies BITO. Therefore the header is a promising as-submitted identity observation but is not complete: Phase 738 must parse both header and body, preserve missing ticker as UNKNOWN, and keep acceptance distinct from first-seen.

Primary examples: [BITO 2022 header](https://www.sec.gov/Archives/edgar/data/1174610/000168386322005107/0001683863-22-005107-index-headers.html), [BITO prospectus](https://www.sec.gov/Archives/edgar/data/1174610/000168386322005107/f12515d1.htm), [XLRE 2015 header](https://www.sec.gov/Archives/edgar/data/1064641/000119312515339047/0001193125-15-339047-index-headers.html), [ARK 2025 header](https://www.sec.gov/Archives/edgar/data/1579982/000121390025117113/0001213900-25-117113-index-headers.html).
