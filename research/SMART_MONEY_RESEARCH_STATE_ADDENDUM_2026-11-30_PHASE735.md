# Smart Money Research state addendum — Phase 735 (2026-11-30)

## SEC Investment Company Series/Class annual snapshot history

Phase 735 completed the annual SEC fund-class snapshot audit for 2010–2026.

- All 17/17 listed annual CSV snapshots were retrieved, hashed and parsed; zero unavailable years.
- 133,564,515 source bytes; 713,470 rows across snapshots; 713,299 valid CIK/Series/Class identity rows; 171 invalid rows excluded.
- No within-snapshot conflicting identity tuple for a Class ID. The 2012 snapshot had 285 extra repeated Class-ID rows without a conflicting tuple.
- Ticker-to-Class-ID multiplicity is material: 101–414 tickers mapped to multiple Class IDs per snapshot. Ticker alone is not a safe security/class key.
- Frozen 335-symbol comparison file hash verified: 7edbd62b4fb34a6123276e4ce45cb3c1c62479c7. It remains a static comparison list, not a historical F80 constituent ledger.
- All 28 current SEC-header-confirmed fund-class targets from Phases 685/686 have their expected Class ID present in the 2026 snapshot; 27/28 match the full CIK + Series ID + Class ID + ticker tuple. IEFA Class ID C000119715 appears with Series ID S000038930 in every snapshot from 2013–2026, versus expected S000038931. It remains quarantined; no repair.
- Seven Class IDs have multiple observed ticker versions across snapshots: C000012084 (IGW in 2010, SOXX from 2011); four ARK classes (blank in 2014, ARKG/ARKQ/ARKK/ARKW from 2015); C000161049 (blank in 2015, XLRE from 2016); and C000231184 ([NULL] in 2022, BITO from 2023). These are snapshot observations, not row-level effective dates.
- SEC page publication dates were absent for 2010, 2011 and 2012; these three dates remain unknown. The 2022 snapshot is explicitly listed as Updated 6/27/22 (SEC page lines 62–63). Phase 736 corrected the metadata; the original Phase 735 artifact remains immutable and no source data were re-downloaded. The source page was last updated 2026-06-01 and lists coverage January 2010–June 2026.
- The 307 symbols without a class row in the 2026 snapshot are not thereby inactive, delisted, outside F80 or historically ineligible. This is an investment-company class registry, not a general equity security master.
- Annual snapshots do not establish row-level effective dates, complete CUSIP/ISIN continuity, listing intervals, exact first-public availability or historical F80 membership.

## Reproducibility

- Canonical live run: [46378837778](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46378837778); both offline and live jobs passed.
- PR regression: [46378847450](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46378847450); 23/23 offline tests passed.
- Aggregate-only artifact: [15357069104](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46378837778/artifacts/15357069104).
- Artifact ZIP SHA-256: 579d83c9ca85926b0118e39ce8101cf6618695e2bb5959fd6a09abf28f91355f.
- Manifest SHA-256: b7b015710227c9cb9970ed7a468dd1451f816197dc49e178ee35de49207709b2.

See [Phase 735 report](PHASE735_SEC_SERIES_CLASS_SNAPSHOT_HISTORY_AUDIT_2026-11-30.md).

**Disposition:** GO for dated fund-class identity observations only; NO-GO for historical F80 membership, effective-dated security master, or return testing from these snapshots alone. No identifiers repaired, no signal promoted, no prices/returns, event study, OOS, bootstrap/LOO or holdout used. Data spend USD 0. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.

Next: adjudicate the ticker-version histories and IEFA discrepancy using primary SEC filings and independent issuer/exchange evidence; obtain effective-dated identity, CUSIP/ISIN continuity, listing and point-in-time availability before any Form 4/13F event study.
