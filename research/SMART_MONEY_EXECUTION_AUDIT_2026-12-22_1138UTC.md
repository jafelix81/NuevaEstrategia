# Smart Money Research — execution audit
**Timestamp:** 2026-12-22 11:38 UTC  
**Repository:** `jafelix81/NuevaEstrategia`  
**Default branch:** `main`  
**Global maturity:** 15.0% (unchanged)

## Control and governance
Read the canonical Control Center first and the required cross-chat audit before acting. Phase 499 remains the controlling MOM120 rejection; Phase 426 is not a fresh holdout. F80 is optional. Short Flow remains subordinate; its files and workflows were not duplicated.

## Actions inventory
GitHub reports 9,635 total runs. The latest 100-run inventory contains no queued/in-progress runs. Latest relevant runs and artifacts:
- Phase 787 [51002266728](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51002266728): offline-regression and live-capture succeeded; 17/17 tests passed. Artifact [17522348218](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51002266728/artifacts/17522348218), 712,747 bytes, unexpired, downloaded and inspected.
- Form 144 [51023887394](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51023887394): both jobs succeeded; seven artifacts present/unexpired. 50 new feed observations, one newly parsed accession, 3,768 structured accessions; 3,768/3,768 acceptance reconciliation; public availability certification and signal eligibility remain zero.
- Coordinator [51004638806](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51004638806): successful observational-only dry run; zero dispatches and zero other active/queued workflows.
- 13F [50970217280](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50970217280): 37/37 tests passed; two accession observations; no holdings/XML downloaded; zero research/signal eligible.
- Form 4 [50967608837](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50967608837): 92/92 tests passed.
- CFTC TFF [50962547243](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50962547243): 17/17 tests passed, no new economic observation.

## Phase 787 artifact-level finding
The run 51002266728 ZIP was inspected directly. Its snapshots were requested/received on Dec. 22 and named for the Dec. 21 session, but the SPY and SH TRI JSON payloads each have `last=2026-12-18`; the final series points are Dec. 18. The HTTP Last-Modified header (Dec. 21) is not proof that the series contains a Dec. 21 value. The append-only ledger correctly contains only first-seen Dec. 18 values: SPY 3035.324 (received 07:40:12.883436Z; SHA-256 `0c2160d32da02342b947ad2f34c1674347c1cb9028a242432898ec084f1883eb`) and SH 9.405265 (received 07:40:13.289666Z; SHA-256 `dd3ca15a626716637e0deb123896e862179ab1e570cf310f444cb4286a9b1716`). No Dec. 21 exit TRI exists; completed independent outcomes = 0 and cost results = empty. The previously eligible signal selected SH for both candidate and momentum comparator (flow date Dec. 16; entry Dec. 18; exit Dec. 21), so this observation cannot demonstrate incremental asset-selection alpha even once an outcome is received. The new Dec. 18 flow observation has 986 valid stock ETFs, breadth 19.9797%, 59.2% asset coverage; it fails the frozen 1,000-ETF minimum. No thresholds changed.

## Public-source check (fresh on this run)
- ETFIQ daily latest remains Dec. 18, 2026: +$23.0bn across 2,893 funds (~47% US ETF asset coverage). Aggregate weekly window: +$111.5bn across 4,019 funds; fixed 859-fund cohort: +$86.6bn. Distinct populations/windows; not interchangeable. [Daily](https://etfiq.com/flows/daily/) · [Aggregate](https://etfiq.com/flows/)
- ETFIQ methodology dates share-count flows to the later count day; issuer-specific/estimated records may use different conventions or one-day lags. [Methodology](https://etfiq.com/methodology/flows)
- SEC Form 13F datasets extend through November 2026. [SEC](https://www.sec.gov/data-research/sec-markets-data/form-13f-data-sets)
- Cboe lists consolidated Short Interest files through Dec. 21, 2026. Listing checked only; no Short Flow file downloaded. [Cboe](https://www.cboe.com/markets/us/equities/market-statistics/short-interest/)

## Independent-alpha and PR disposition
Phase 775/PR #339 remains a deterministic offline gate harness; this run did not establish a PIT price panel or candidate economic result. PR #351 remains draft/open; the workflow already operates on main and no merge was attempted. No PR or branch was modified.

## Conclusion
No statistical edge, net economic edge, or independent chronological OOS result. Global maturity remains 15.0%. No paid data, vendor contact, production/strategy/capital/exposure change, manual workflow dispatch, or Short Flow duplication.
