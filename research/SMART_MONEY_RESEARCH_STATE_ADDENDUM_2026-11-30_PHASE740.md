# Smart Money Research State Addendum — 2026-11-30 (Phase 740)

## SEC Series/Class IEFA/IXUS crosswalk overlay application

Phase 740 applied the Phase 739 primary-source IEFA/IXUS correction to the Phase 685/686 35-symbol current identity-role pilot and the Phase 735 aggregate annual snapshot panel.

- Corrected IEFA CIK 0001100663 / Class C000119715 from prior internal Series S000038931 to S000038930.
- Confirmed the companion Series S000038931 belongs to IXUS Class C000119716; IXUS is not in the frozen 335-symbol universe and was not added as a target.
- IEFA appears in 14 annual snapshots (2013–2026); the corrected tuple matches 14/14.
- The 2026 snapshot now reconciles 28/28 expected Class IDs and 28/28 exact CIK/Series/Class/ticker tuples, up from 27/28.
- Across all 17 annual snapshots, exact tuple matches increase from 385 to 399 (+14), solely from the same known IEFA correction. The 2010–2012 absence remains unknown, not inactive.
- The Phase 735 artifact is immutable. The Phase 740 input is aggregate-only and hash-pinned to the Phase 735 manifest and ZIP; no source CSVs were redownloaded.
- The 2022 SEC page date uses the Phase 736 correction (2022-06-27); 2010–2012 dates remain unknown.

The Phase 740 script reuses the Phase 735 frozen-universe validation, applies the overlay only when the prior tuple matches exactly, verifies all 17 snapshots and fails closed on hash, tuple or coverage mismatches. Thirteen offline tests are included. No live SEC requests are made by this workflow.

This is a data-identity correction, not an effective-dated security master. No ticker-effective dates, first-public availability, listing intervals, CUSIP/ISIN continuity or historical F80 membership were inferred. IXUS remains a companion reference only.

## Concurrent feeds and other source gates

- Form 4 first-seen run 46382919343: two feeds successful; zero candidates and zero new accessions/events.
- SEC 13F first-seen run 46386478706: four feeds successful; 33 accession observations, 31 already-known candidates, zero new accessions, zero holdings downloads and zero signal-eligible rows.
- Official SEC 13F bulk page still lists June–August 2026 as the latest bulk period; Q3 2026 is not yet listed.
- CFTC TFF latest available report remains as of 2026-11-17.
- PR #280 remains draft. No rebase/merge, data purchase or vendor contact.

No prices/returns, event study, alpha, OOS, bootstrap/LOO or holdout test. No signal promoted. No production or portfolio changes. Data spend USD 0. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.

Next: effective-dated identity, listing/first-public-availability clocks, CUSIP/ISIN continuity and actual historical F80 membership remain prerequisites before any Form 4/13F/FTD return test.


## Reproducibility and integration

- PR [#307](https://github.com/jafelix81/NuevaEstrategia/pull/307) merged on 2026-11-30 10:47:48 UTC; merge commit e4fabb12b367decf2126edf783f5c26e0eb7c6f2.
- Phase 740 branch run [46403214837](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46403214837) passed and produced artifact [15371396653](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46403214837/artifacts/15371396653). PR run [46403237200](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46403237200), Phase 460 run [46403237177](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46403237177) and Phase 461 run [46403237179](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46403237179) also passed.
- Post-merge MAIN run [46403329324](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46403329324) passed all 13 offline tests and produced artifact [15370602461](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46403329324/artifacts/15370602461).
- MAIN summary JSON SHA-256: 493c45fd0d046da30dce7c30f9a2a2f369970935c7c8697ecdb1b6e6435ac1bb. Artifact ZIP SHA-256: 5fe5715b64aa657c57ec03615d6c4a0f40760860bbca1be95912e83625410ea9.
