# Phase 685 — SEC Investment Company Series/Class identity source feasibility

**Audit date:** 2026-11-28  
**Main HEAD at preflight:** `bd7fb7305343d4ecbd01451ae06f090da34aed6f`  
**Disposition:** **IDENTITY-FEASIBILITY PASS; NOT HISTORICAL PIT OR SIGNAL ADMISSION.**

## 1. Material finding

Phase 603 reported 35 unmapped symbols in the frozen 335-name F80 snapshot. A separate official SEC source is available: the Investment Company Series and Class Information archive. Its public page covers January 2010 through June 2026 and exposes annual XML/CSV downloads. The 2026 CSV is 7.68 MB (updated 2026-06-01), the 2025 CSV is 7.25 MB (updated 2025-06-02), and the 2010 CSV is 6.85 MB. The documented fields include registrant CIK, Series ID, Class ID and optional class ticker. The SEC says the report covers active registered investment-company series/classes, but also warns that registrant-maintained fields are not guaranteed accurate, inactive status may lag, and N-2 closed-end funds / S-6 UITs are not comprehensively listed.

Official source: [SEC Investment Company Series and Class Information](https://www.sec.gov/data-research/sec-markets-data/investment-company-series-class-information).

## 2. Manual filing-header proof of concept

The 35 symbols in Phase 603's unmapped list were compared against official SEC EDGAR filing headers containing `SERIES-AND-CLASSES-CONTRACTS-DATA`. **Nineteen of the 35 (54.3%) now have a directly observed ticker → registrant CIK → Series ID → Class ID relationship.** These are not yet loaded from the annual CSV; they were independently confirmed in the cited SEC filing headers.

| Ticker | Registrant CIK | Series ID | Class ID | Evidence accession | Filed date |
|---|---|---|---|---|---|
| ARKG | 0001579982 | S000042975 | C000133119 | 0000940400-24-000416 | 2024-10-22 |
| ARKQ | 0001579982 | S000042976 | C000133120 | 0000940400-24-000416 | 2024-10-22 |
| ARKK | 0001579982 | S000042977 | C000133121 | 0000940400-24-000416 | 2024-10-22 |
| ARKW | 0001579982 | S000042978 | C000133122 | 0000940400-24-000416 | 2024-10-22 |
| ARKF | 0001579982 | S000064752 | C000209702 | 0000940400-24-000416 | 2024-10-22 |
| IWM | 0001100663 | S000004344 | C000012074 | 0001193125-24-142903 | 2024-05-20 |
| QQQ | 0001067839 | S000101292 | C000271435 | 0001067839-26-000024 | 2026-05-28 |
| SMH | 0001137360 | S000034411 | C000105869 | 0000930413-14-003837 | 2014-08-27 |
| SOXX | 0001100663 | S000004354 | C000012084 | 0001193125-21-370773 | 2022-01-03 |
| XLY | 0001064641 | S000006408 | C000017594 | 0001193125-26-027312 | 2026-01-28 |
| XLP | 0001064641 | S000006409 | C000017595 | 0001193125-26-027312 | 2026-01-28 |
| XLE | 0001064641 | S000006410 | C000017596 | 0001193125-26-027312 | 2026-01-28 |
| XLF | 0001064641 | S000006411 | C000017597 | 0001193125-26-027312 | 2026-01-28 |
| XLV | 0001064641 | S000006412 | C000017598 | 0001193125-26-027312 | 2026-01-28 |
| XLI | 0001064641 | S000006413 | C000017599 | 0001193125-26-027312 | 2026-01-28 |
| XLB | 0001064641 | S000006414 | C000017600 | 0001193125-26-027312 | 2026-01-28 |
| XLK | 0001064641 | S000006415 | C000017601 | 0001193125-26-027312 | 2026-01-28 |
| XLU | 0001064641 | S000006416 | C000017602 | 0001193125-26-027312 | 2026-01-28 |
| XLRE | 0001064641 | S000051152 | C000161049 | 0001193125-26-027312 | 2026-01-28 |

Primary filing evidence:
- [ARK ETF Trust — accession 0000940400-24-000416](https://www.sec.gov/Archives/edgar/data/1579982/000094040024000416/0000940400-24-000416-index-headers.html)
- [iShares Trust — accession 0001193125-24-142903](https://www.sec.gov/Archives/edgar/data/1100663/000119312524142903/0001193125-24-142903-index-headers.html)
- [Invesco QQQ Trust — accession 0001067839-26-000024](https://www.sec.gov/Archives/edgar/data/1067839/000106783926000024/0001067839-26-000024-index-headers.html)
- [Market Vectors ETF Trust — accession 0000930413-14-003837](https://www.sec.gov/Archives/edgar/data/1137360/000093041314003837/0000930413-14-003837-index-headers.html)
- [iShares Trust — accession 0001193125-21-370773](https://www.sec.gov/Archives/edgar/data/1524513/000119312521370773/0001193125-21-370773-index-headers.html)
- [Select Sector SPDR Trust — accession 0001193125-26-027312](https://www.sec.gov/Archives/edgar/data/1064641/000119312526027312/0001193125-26-027312-index-headers.html)

The remaining 16 Phase 603 symbols not verified in this proof of concept are: `AVB, BITO, EA, EQR, IEFA, JETS, KRE, LPRO, OIH, ROKU, VEA, VNQ, VWO, WBD, WBS, XBI`. Absence from this manual sample is **not** evidence that a ticker is not a registered class or was inactive.

## 3. What this establishes — and what it does not

- It establishes a direct class-level identity relationship for 19 names that the current stock-ticker mapping missed.
- It demonstrates why a fund registrant CIK must not be treated as a one-to-one ticker key: one trust CIK can own many series/classes. Preserve `CIK + Series ID + Class ID + ticker` as a composite identity.
- It does **not** establish that these tickers were effective from the earliest filing date shown. The cited filing date is only an observed upper bound for existence of that class/ticker relationship, not the inception date.
- It does **not** establish daily historical F80 membership, continuous ticker use, listing/delisting intervals, first public receipt, or a tradable security at every prior date.
- It does **not** turn a fund's CIK or a 13D/G reporting person's CIK into the subject issuer without the separate SEC header role checks.

## 4. Raw annual-file retrieval status

The annual SEC CSV/XML files were identified from the official page but **not downloaded in this run**. The web reader rejected the CSV as `application/octet-stream`, and the direct container download attempt failed. No raw file bytes, SHA-256, parser output, row count, duplicate audit or annual-snapshot comparison is claimed.

The annual archive should be retrieved in a bounded, rate-limited SEC workflow using the already-established project User-Agent path. Hash every original file before parsing. Parse the actual header row rather than assuming it matches `company_tickers.json`. Keep ticker blanks and multiple classes; never collapse by CIK. Compare at least 2010, 2015, 2020, 2023, 2024, 2025 and 2026 releases to measure continuity, first/last observed ticker, class changes and false-zero coverage. Treat each file's public update date as the earliest time that particular snapshot is known; do not backdate the snapshot itself.

The SEC page warns that some records may have ceased operations without being marked inactive and that the file is not a comprehensive list for N-2 / S-6 registrants. A missing row therefore remains UNKNOWN, not inactive.

## 5. Phase 616 / Schedule 13D/G operational correction

The Phase 616 workflow and collector are already present on `main`:
- `.github/workflows/phase616_sec_13dg_global_index_discovery.yml`
- `research/phase616_sec_13dg_global_index_discovery.py`

The latest known offline regression run [45988473657](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45988473657) ran 34/34 Phase 616 + Phase 485 tests successfully. The `live-sample` job was skipped because the run was a pull-request validation. No SEC master indexes or 44 headers were downloaded by that run.

The 44-header sample can be dispatched from the workflow on `main` with `run_live_sample=true`; no merge of the old Phase 616 branch is required. **PR #219 is the Phase 603 pilot, not Phase 616.** The old `phase616-sec-13dg-global-index-discovery-sample` branch is 27 commits ahead / 208 behind current main and should not be merged. The current main collector includes the Phase 401 shared-contact fallback; the Phase 603 live pilot previously used that fallback successfully for 147/147 headers. This does not substitute for a new Phase 616 live run.

The connected GitHub action set does not expose workflow dispatch. A repository maintainer must perform that one manual dispatch. No new secret value was read, written or exposed.

## 6. Repository / workflow preflight

Main HEAD at preflight: `bd7fb7305343d4ecbd01451ae06f090da34aed6f`.

Known source runs inspected in this audit were complete:
- Form 144 [46155351208](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46155351208): both jobs succeeded; 52 feed observations, no new canonical accession; ten bounded backfills added 49 structured-detail rows.
- Form 4 [46099559273](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46099559273): jobs succeeded; 17 proposed-sale crosswalk rows / 16 matched Form 4 accessions; two Form 144 acceptance clocks unresolved; three ambiguous transaction-reuse cases and nine multi-owner accessions quarantined; zero signal-eligible matches.
- FINRA Reg SHO [46105917821](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46105917821): jobs succeeded; 327 unique-symbol observations for one date, 28 duplicate-related rows quarantined, one research-eligible date, zero signal-eligible rows. Its 2,246-byte artifact does not contain the original 542,627-byte source file. This run predates the Phase 683 rights hold; no predictive use is authorized while that hold remains.
- CFTC TFF [46105422375](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46105422375): job succeeded; 3,043 rows, no new reports/revisions and zero signal-eligible history.
- SEC 13F [46084129349](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46084129349): jobs succeeded; four new metadata accessions, no holdings downloaded and zero research/signal rows.
- Phase 616 offline regression [45988473657](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45988473657): 34/34 tests passed; live sample skipped.

Branch comparison against current main:
- `phase675-13f-latest-report-period-selector`: 145 ahead / 761 behind; PR #262 is draft and stacked on PR #230.
- `phase613-sec-13f-legal-dissemination-floor`: 137 ahead / 761 behind; PR #230 remains a separate draft.
- `phase20c-finra-walkforward`: 12 ahead / 833 behind; no-go remains because the legacy calculation enters at signal-date close despite post-close FINRA publication.
- Do not merge these stale branches automatically.

The current connected GitHub actions expose per-run jobs/logs/artifacts and commit-associated PR runs, but not a complete repository-wide run inventory in this turn. Therefore this report makes no fresh global active/queued count. No workflow was dispatched, rerun or duplicated.

## 7. Quantitative disposition

- Series/class mapping: 19/35 header-verified candidates; annual CSV still unparsed.
- 13D/G: identity-only 44-header sample remains unrun.
- Signals promoted: **0**.
- Incremental alpha demonstrated: **none**.
- New valid OOS / bootstrap / LOO: **0**.
- Holdout: untouched.
- `F80_TOP20_PARTIAL50_BASELINE_C20`: **frozen**.
- No universe, parameters, exposure, costs, capital or holding-period policy changed.
- Data spend: **USD 0**; no vendor contact or quote request.

## 8. Next gates

1. Retrieve/hash/parse the SEC annual Series/Class CSV/XML releases and reconcile the 19 known examples.
2. Audit all 35 unmapped names; resolve the remaining 16 or classify them as non-fund issuer, inactive, unsupported or unresolved with evidence.
3. Build an effective-dated CIK/series/class/ticker table; preserve many-to-one and one-to-many relationships and filing-vintage changes.
4. Join the verified issuer/class identities to historical F80 membership before any 13D/G or N-PORT return test.
5. Dispatch Phase 616's fixed 44-header sample on `main`; require all 44 identities and all five preregistered quarters before proceeding.
6. Only after the security and availability gates pass, preregister the 13D versus 13G event hypotheses separately and test incremental information against frozen LTM/F80 with chronological OOS, identical exposure/costs, bootstrap/LOO and no-lookahead.

No source in this phase is admitted as a predictive signal.
