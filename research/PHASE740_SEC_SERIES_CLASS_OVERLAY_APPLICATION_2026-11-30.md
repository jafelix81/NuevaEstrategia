# Phase 740 — Apply SEC Series/Class IEFA/IXUS correction to the 2010–2026 snapshot panel

**Audit date:** 2026-11-30  
**Status:** COMPLETE — offline, hash-pinned overlay application  
**Scope:** identity reconciliation only; no return data or model feature

## 1. Executive result

Phase 740 applies the primary-source IEFA/IXUS Series-ID correction established in Phase 739 to the Phase 685/686 current identity-role crosswalk and Phase 735 annual snapshot evidence.

- Phase 685/686 inputs contain 28 fund-class mappings and seven corporate-issuer mappings, all checked by the Phase 735 loader against the frozen 335-symbol Git blob.
- The Phase 739 overlay corrects IEFA Class C000119715, CIK 0001100663, from the prior internal Series ID S000038931 to S000038930.
- The companion Series ID S000038931 belongs to IXUS Class C000119716, CIK 0001100663. IXUS is not in the frozen 335-symbol target universe and is retained only as the disambiguating companion reference.
- The original Phase 735 aggregate artifact and SEC CSV vintages remain immutable. Phase 740 does not redownload any SEC source files.

## 2. Source lineage and hash controls

Phase 735 source:
- Run: [46378837778](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46378837778)
- Artifact: [15357069104](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46378837778/artifacts/15357069104)
- Artifact ZIP SHA-256: 579d83c9ca85926b0118e39ce8101cf6618695e2bb5959fd6a09abf28f91355f
- Extracted manifest SHA-256: b7b015710227c9cb9970ed7a468dd1451f816197dc49e178ee35de49207709b2
- Frozen 335-symbol Git blob SHA-1: 7edbd62b4fb34a6123276e4ce45cb3c1c62479c7

Phase 736's SEC page-metadata correction is retained: the 2022 snapshot page date is 2022-06-27. The 2010–2012 publication dates remain undisplayed/unknown.

The committed Phase 740 evidence input is aggregate-only: 17 year-level rows, source row counts, valid/invalid counts, exact-match counts and the IEFA tuple. It contains no raw SEC rows, fund names, addresses or source bytes.

## 3. Corrected identity

| Field | Prior internal mapping | Primary-source correction |
|---|---|---|
| Ticker | IEFA | IEFA |
| CIK | 0001100663 | 0001100663 |
| Class ID | C000119715 | C000119715 |
| Series ID | S000038931 | **S000038930** |

The companion record is IXUS / CIK 0001100663 / Class C000119716 / Series S000038931.

Primary-source lineage is documented in the Phase 739 overlay:
- N-CSRS accession 0001193125-24-085612 — both IEFA and IXUS pairs.
- NPORT-P accession 0001410368-25-043505 — independent IEFA pair.
- Form 497 accession 0001193125-25-237066 — independent SEC index confirmation of both pairs.

The overlay is applied only when the prior tuple matches exactly. A changed or ambiguous prior tuple fails closed.

## 4. Annual snapshot reconciliation

| Snapshot year | Class IDs present / 28 | Exact tuples before | Exact tuples after |
|---:|---:|---:|---:|
| 2010 | 16 | 15 | 15 |
| 2011 | 16 | 16 | 16 |
| 2012 | 18 | 18 | 18 |
| 2013 | 19 | 18 | 19 |
| 2014 | 23 | 18 | 19 |
| 2015 | 25 | 23 | 24 |
| 2016 | 25 | 24 | 25 |
| 2017 | 25 | 24 | 25 |
| 2018 | 25 | 24 | 25 |
| 2019 | 26 | 25 | 26 |
| 2020 | 26 | 25 | 26 |
| 2021 | 26 | 25 | 26 |
| 2022 | 27 | 25 | 26 |
| 2023 | 27 | 26 | 27 |
| 2024 | 27 | 26 | 27 |
| 2025 | 27 | 26 | 27 |
| 2026 | 28 | 27 | **28** |

Key results:
- IEFA is observed in 14 annual snapshots, 2013–2026; the corrected tuple matches 14/14.
- In the 2026 snapshot, all 28 expected Class IDs are present and all 28 full CIK/Series/Class/ticker tuples now match, versus 27/28 before the overlay.
- Across the 17 snapshots, exact tuple matches increase from 385 to 399, solely because the same one known IEFA mismatch is corrected in each of 14 snapshots.
- IEFA is absent from the 2010–2012 snapshots; those rows are unchanged. Absence remains unknown, not inactive.

This is a deterministic identity correction, not a new source observation or an economic result.

## 5. Implementation and validation

The offline script reuses the Phase 735 frozen-universe loader, then:
1. verifies the exact Phase 739 correction ID and prior IEFA tuple;
2. verifies the corrected IEFA tuple and the IXUS companion tuple;
3. refuses to add IXUS to the frozen 335-symbol crosswalk;
4. validates the 17 annual snapshot years, Phase 735 artifact/manifest hashes, row-count reconciliation and the 2022 Phase 736 date correction;
5. verifies the observed IEFA tuple in every year where Class C000119715 is present; and
6. emits an aggregate JSON summary without changing the original Phase 735 artifact.

Thirteen offline regression tests cover exact overlay application, mismatch rejection, snapshot coverage, hash pins, companion exclusion and no-lookahead guardrails. The Phase 740 workflow performs no network requests and uploads only the derived aggregate summary.

## 6. What this does not establish

The SEC annual Series/Class registry is an identity observation panel, not an effective-dated security master.

Phase 740 does **not** establish:
- exact ticker-effective dates, first trade, listing/delisting intervals or exchange-symbol history;
- exact first-public availability of each filing or annual snapshot;
- CUSIP/ISIN continuity;
- historical F80 membership or historical eligibility of the 335 symbols; or
- any insider/13F/FTD event eligibility.

No prices or forward returns were accessed. No event study, backtest, chronological OOS, bootstrap, LOO or holdout test was performed. No signal was promoted.

## 7. Concurrent source status at the checkpoint

- SEC Form 4 first-seen run [46382919343](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46382919343): both feeds succeeded; zero candidate accessions and zero new events.
- SEC 13F first-seen run [46386478706](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46386478706): four feeds completed; 33 accession observations, 31 already-known candidates, zero new accessions, zero holdings downloads and zero signal-eligible rows.
- The official [SEC Form 13F Data Sets page](https://www.sec.gov/data-research/sec-markets-data/form-13f-data-sets) still lists June–August 2026 as its latest bulk period at this checkpoint; Q3 2026 bulk is not yet listed.
- The official [CFTC TFF page](https://www.cftc.gov/dea/futures/financial_lf.htm) still shows positions as of 2026-11-17; no newer TFF observation was available in this run.
- SEC 13F/N-PORT PR #280 remains draft. No rebase or merge was attempted.

## 8. Research disposition and next gate

**GO:** use the corrected IEFA tuple in the current identity-role crosswalk and in future snapshot reconciliation.

**NO-GO:** do not treat this panel as an investable point-in-time security master or historical F80 membership record.

Next gate: independently establish effective-dated issuer/security/class identity, listing and first-public-availability clocks, CUSIP/ISIN continuity and actual historical universe membership. Only then revisit whether Form 4, 13F/N-PORT or FTD observations can enter an event study.

No production, universe, exposure, cost, capital, parameter or holding-period changes. Paid data spend USD 0. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.


## Reproducibility and integration

- PR [#307](https://github.com/jafelix81/NuevaEstrategia/pull/307) merged on 2026-11-30 10:47:48 UTC; merge commit e4fabb12b367decf2126edf783f5c26e0eb7c6f2.
- Phase 740 branch run [46403214837](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46403214837) passed and produced artifact [15371396653](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46403214837/artifacts/15371396653). PR run [46403237200](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46403237200), Phase 460 run [46403237177](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46403237177) and Phase 461 run [46403237179](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46403237179) also passed.
- Post-merge MAIN run [46403329324](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46403329324) passed all 13 offline tests and produced artifact [15370602461](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46403329324/artifacts/15370602461).
- MAIN summary JSON SHA-256: 493c45fd0d046da30dce7c30f9a2a2f369970935c7c8697ecdb1b6e6435ac1bb. Artifact ZIP SHA-256: 5fe5715b64aa657c57ec03615d6c4a0f40760860bbca1be95912e83625410ea9.
