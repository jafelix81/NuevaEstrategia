# Phase 686 — SEC F80 unmapped-symbol identity-role reconciliation

**Audit date:** 2026-11-28  
**Main HEAD at preflight:** `3ed1f4c92841c7e79ac11aa62d09e4bf2f94d8c6`  
**Disposition:** **CURRENT IDENTIFIER-ROLE RECONCILIATION PASS (35/35); NOT HISTORICAL PIT, SECURITY-MASTER, COVERAGE OR SIGNAL ADMISSION.**

## 1. Material finding

Phase 685 left 16 of the original 35 F80 symbols unverified by the manual SEC fund-series/class header sample. A broader search of SEC EDGAR filing headers shows that the remaining 16 were not one homogeneous class of missing fund mappings:

- **Nine are registered fund/ETF classes** and now have directly observed `OWNER-CIK + SERIES-ID + CLASS-CONTRACT-ID + ticker` relationships in SEC filing headers.
- **Seven are operating-company / REIT issuers**, not registered fund classes in this identity context. They have direct issuer-CIK evidence in SEC EDGAR filing headers. They belong in an issuer-CIK crosswalk, not in the fund Series/Class table.

Combined with the 19 class-level header proofs from Phase 685, the original 35-name gap is now classified as **28 fund-class identities + 7 corporate issuer identities**. This is a role-correct current identity result, not proof that any ticker, class, CUSIP or F80 membership was effective on every historical date.

## 2. Nine additional fund-class identities

All IDs below were observed in the `SERIES-AND-CLASSES-CONTRACTS-DATA` block of the cited SEC filing header. The CIK shown is the series owner/registrant CIK, not necessarily the accession's archive-path CIK or the filing agent.

| Ticker | Series owner CIK | Series ID | Class ID | SEC evidence accession |
|---|---:|---|---|---|
| BITO | 0001174610 | S000073908 | C000231184 | 0001104659-24-095686 |
| IEFA | 0001100663 | S000038931 | C000119715 | 0001193125-22-066536 |
| JETS | 0001540305 | S000048544 | C000153068 | 0001145549-21-016344 |
| KRE | 0001064642 | S000012325 | C000033541 | 0001752724-25-214852 |
| OIH | 0001137360 | S000034408 | C000105866 | 0000930413-16-006945 |
| VEA | 0000923202 | S000004386 | C000051262 | 0001683863-24-002988 |
| VNQ | 0000734383 | S000002924 | C000032424 | 0001104659-21-051200 |
| VWO | 0000857489 | S000005786 | C000015902 | 0001683863-24-006004 |
| XBI | 0001064642 | S000010018 | C000027706 | 0001752724-19-049604 |

Primary SEC evidence:
- BITO: https://www.sec.gov/Archives/edgar/data/1174610/000110465924095686/0001104659-24-095686-index-headers.html
- IEFA: https://www.sec.gov/Archives/edgar/data/1524513/000119312522066536/0001193125-22-066536-index-headers.html
- JETS: https://www.sec.gov/Archives/edgar/data/1540305/000114554921016344/0001145549-21-016344-index-headers.html
- KRE: https://www.sec.gov/Archives/edgar/data/1064642/000175272425214852/0001752724-25-214852-index-headers.html
- OIH: https://www.sec.gov/Archives/edgar/data/1137360/000093041316006945/0000930413-16-006945-index-headers.html
- VEA: https://www.sec.gov/Archives/edgar/data/923202/000168386324002988/0001683863-24-002988-index-headers.html
- VNQ: https://www.sec.gov/Archives/edgar/data/734383/000110465921051200/0001104659-21-051200-index-headers.html
- VWO: https://www.sec.gov/Archives/edgar/data/52848/000168386324006004/0001683863-24-006004-index-headers.html (the relevant VWO series block has OWNER-CIK 0000857489)
- XBI: https://www.sec.gov/Archives/edgar/data/1064642/000175272419049604/0001752724-19-049604-index-headers.html

The accession path CIK is a retrieval locator and must not overwrite the series owner CIK. VWO is a concrete example: the filing is retrieved under a Vanguard World Fund archive path, while the VWO class block identifies Vanguard Emerging Markets Stock Index Fund as the series owner. Likewise, IEFA's archive-path CIK differs from the iShares Trust owner CIK shown in the class block.

## 3. Seven issuer-CIK identities — not fund classes

These seven names are corporate equity issuers in the F80 list. Their issuer identities were checked against SEC EDGAR filing headers; the ticker itself is inherited from the frozen F80 unmapped-symbol list and is not inferred from the accession prefix.

| Ticker | Issuer | Issuer CIK | SEC evidence accession |
|---|---|---:|---|
| AVB | AvalonBay Communities Inc. | 0000915912 | 0001104659-25-064758 |
| EA | Electronic Arts Inc. | 0000712515 | 0000712515-25-000022 |
| EQR | Equity Residential | 0000906107 | 0000950170-25-078083 |
| LPRO | Open Lending Corp. | 0001806201 | 0001806201-26-000024 |
| ROKU | Roku Inc. | 0001428439 | 0001140361-25-015782 |
| WBD | Warner Bros. Discovery Inc. | 0001437107 | 0000102909-26-002609 |
| WBS | Webster Financial Corp. | 0000801337 | 0000801337-25-000004 |

These belong in a corporate issuer CIK map. They must not be counted as missing ETF classes or treated as inactive because they do not appear in the fund Series/Class table.

## 4. Combined resolution

| Identity role | Prior Phase 685 | New Phase 686 | Combined |
|---|---:|---:|---:|
| Fund class with CIK + Series ID + Class ID | 19 | 9 | **28** |
| Corporate issuer with issuer CIK | 0 | 7 | **7** |
| Symbols assigned a current identifier role | 19 | 16 | **35/35** |

The prior 19 class mappings remain in [Phase 685's manifest](phase685_sec_series_class_identity_mapping_pilot_2026-11-28.json). The 16 newly classified symbols and evidence links are in [the Phase 686 JSON manifest](phase686_sec_f80_unmapped_symbol_identity_role_reconciliation_2026-11-28.json).

**Do not interpret 35/35 as historical PIT coverage.** None of these observations establishes:
- the first date the ticker/class relationship became public or effective;
- continuous ticker use, listing/delisting intervals or corporate-action continuity;
- the security's historical CUSIP/ISIN at each date;
- F80 membership on each historical date;
- the correct subject security for every 13D/G or N-PORT row; or
- a tradable first-public timestamp for a signal.

A cited filing date is an observed disclosure date for that filing, not a class inception date. No mapping is backdated.

## 5. SEC machine-readable cross-check endpoints

The SEC's EDGAR guidance identifies two periodically updated reference files:
- `company_tickers_mf.json`: fund CIK, series, class and ticker associations: https://www.sec.gov/files/company_tickers_mf.json
- `company_tickers_exchange.json`: company name, CIK, ticker and exchange associations: https://www.sec.gov/files/company_tickers_exchange.json

The SEC explicitly says these associations are periodically updated and does not guarantee their accuracy or scope. They are useful current-state cross-checks, not historical point-in-time security masters. The annual Investment Company Series/Class archive is also not a row-level effective-date ledger. Its 2010–2026 releases must be treated as dated snapshots only after each raw file is actually downloaded, hashed and its release date/semantics verified. The raw annual files remain un-downloaded in this phase.

## 6. 13D/G research implications

The identity-role gate is improved, but Phase 616's global 44-header sample remains an identity-only feasibility test and has not been run live. No return test is authorized yet.

When the sample and historical coverage gates pass, keep separate preregistered hypotheses:
1. **SC 13D initial filings:** potential active/activist intent; parse the full filing's purpose, ownership, class/CUSIP and group information. Measure only from conservative first public availability, entering no earlier than the next full executable session. Test continuation versus reversal after controlling for pre-filing price/volume momentum.
2. **SC 13D/A:** treat as a change to a reporting-group × subject issuer × class state. Do not count an amendment as a new purchase unless the reported state actually changes.
3. **SC 13G initial/amendments:** ownership-state/context hypothesis, not presumed informed buying. Preserve filer category and the applicable legal deadline regime; never use the event date or report-period date as if the market knew the filing then.
4. **Issuer/security mapping:** require CUSIP/class and issuer identity to reconcile to the contemporaneous F80 security record. Current ticker maps and accession path CIKs are insufficient.

For all eventual tests, retain strict no-lookahead, pre-trend/return-chasing diagnostics, chronological OOS, the frozen LTM/F80 comparator, identical exposure and costs, bootstrap/LOO, and an untouched holdout. No thresholds or holding periods are selected in this phase.

## 7. Repository preflight and current source state

Main HEAD at preflight was `3ed1f4c92841c7e79ac11aa62d09e4bf2f94d8c6`. The latest ten commits show no later commit than that HEAD. Its combined status has no reported statuses and its commit-associated workflow-run query is empty; this is not a repository-wide Actions inventory. The connected GitHub interface does not expose a full repository-wide run list in this turn, so no fresh global active/queued count is asserted.

Individual known runs and their jobs/logs/artifacts were inspected:
- Form 144 [46155351208](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46155351208): offline regression and live capture both succeeded. Ledger log: 1,104 unique event accessions; 986 structured-detail accessions; 6,409 detail rows; 118 event accessions pending details; 391 formal plan-date accessions; 908 research-observation-eligible accessions; zero public-availability-certified and zero signal-eligible. Form 144/Form 4 crosswalk: 17 proposed-sale rows, 16 matched Form 4 accessions, two unresolved Form 144 acceptance clocks, nine multi-owner accessions quarantined, zero signal-eligible matches.
- Form 4 [46099559273](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46099559273): both jobs succeeded; 170 structured accessions seen in the bounded owner/detail state; 30 bounded accessions pending at that run; zero signal-eligible rows. Crosswalk remains 17 proposed-sale rows / 16 matched Form 4 accessions.
- FINRA Reg SHO [46105917821](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46105917821): both jobs succeeded before the Phase 683 rights hold. The poll log reports one first-seen date, 327 symbol rows and zero signal-eligible rows. No predictive use while the source-channel rights hold remains.
- CFTC TFF [46105422375](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46105422375): job succeeded; 3,043 rows and zero signal-eligible historical rows.
- SEC 13F [46084129349](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46084129349): both jobs succeeded; four metadata observations, zero holdings rows downloaded, zero research/signal-eligible rows.
- Phase 616 [45988473657](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45988473657): 34/34 offline tests passed; live-sample job was skipped.

Relevant branches and PRs:
- PR #219 / `phase603-sec-13dg-global-index-discovery-pilot`: open draft, not mergeable; this is Phase 603, not Phase 616.
- PR #230 / `phase613-sec-13f-legal-dissemination-floor`: open draft, stacked on `phase612-xnys-session-knowledge-clock-audit`.
- PR #262 / `phase675-13f-latest-report-period-selector`: open draft, stacked on PR #230; not merged.
- `phase616-sec-13dg-global-index-discovery-sample` and `phase616-correct-master-index-identity-docstring` remain separate old branches.
- `phase20c-finra-walkforward` remains no-go because the legacy test enters at signal-date close despite post-close FINRA publication. FINRA rights hold remains in force.

No workflow was dispatched, rerun, duplicated or cancelled. No source bytes were purchased or requested. No vendor was contacted.

## 8. Quantitative disposition

- Current identifier-role classification for the 35-symbol gap: **35/35**.
- Historical effective-dated security mappings: **0 certified**.
- Research/signal-eligible new observations from this phase: **0**.
- Signals promoted: **0**.
- Incremental alpha demonstrated: **none**.
- New valid OOS / bootstrap / LOO: **0**.
- Holdout: untouched.
- `F80_TOP20_PARTIAL50_BASELINE_C20`: **frozen**.
- No universe, parameter, exposure, cost, capital or holding-period changes.
- Data spend: **USD 0**.

## 9. Next gates

1. Retrieve, hash and parse the annual SEC Series/Class releases with the existing SEC contact path; compare annual snapshots without backdating rows.
2. Cross-check the 28 class-level identities against `company_tickers_mf.json`, retaining every series/class relationship and ticker blank.
3. Cross-check the seven issuer CIKs against `company_tickers_exchange.json` and historical filings; retain ticker changes as separate intervals.
4. Build a CUSIP/ISIN ↔ class/issuer ↔ ticker crosswalk with explicit effective/first-seen intervals and corporate-action continuity.
5. Run the already-existing Phase 616 manual 44-header sample on `main` with `run_live_sample=true`; no PR #219 merge is needed.
6. Only after identity, coverage and availability gates pass, preregister separate 13D, 13D/A, 13G and 13G/A event studies. Do not open the holdout before the preregistered development/OOS gates are satisfied.

**No strategy change.**
