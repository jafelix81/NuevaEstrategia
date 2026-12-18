# Smart Money Research execution audit — 2026-12-18 12:38 UTC

## Scope and preflight

Read `research/SMART_MONEY_RESEARCH_CONTROL_CENTER.md` first, then `research/SMART_MONEY_RESEARCH_CROSS_CHAT_AUDIT_2026-12-01.md`. Current default branch before this audit: `main` at `9ac43c52f8ee93e0496a0b6ea2547321803f81ca`.

Fetched the latest 30 repository Actions runs. All 30 are completed; direct repository-wide `in_progress` and `queued` queries each returned zero. Coordinator run [50265678703](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50265678703) independently queried both states at 09:23 UTC, observed zero other active/queued workflows, and dispatched none. No workflow was started or duplicated.

The open-PR inventory returned 100 items and the branch search returned its first 100 names with a continuation cursor; neither inventory is claimed exhaustive. PR #349 and the relevant research branches were inspected directly.

## Latest scheduled captures

### Form 4 — run [50269269799](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50269269799)

Both jobs succeeded. The offline regression passed **92/92** tests. The live Form 4 and Form 4/A feeds completed with watermarks and no page errors.

- 37 new unique Form 4 accessions and 37 canonical event rows; all 37 have bounded feed metadata. Form 4/A added no new accession.
- The accession-observation ledger contains 76 rows: 74 entity occurrences (37 reporting-owner plus 37 issuer) and two pre-existing watermark observations. The 37 same-feed repeated accession occurrences reflect the two-entity grain, not duplicate canonical events. Exact duplicate entity-observation rows, duplicate entity-key groups, cross-page duplicate keys, issuer omissions, path/CIK mismatches, unkeyed observations and quarantined entity accessions were all zero.
- Phase 510 parsed 10 accessions without error and appended 27 transaction-detail rows plus 70 footnote-reference rows; 13,247 bounded accessions remain for structured-detail backfill.
- Phase 525 appended 10 filing-level owner-identity rows, all single-owner in this batch; 20 bounded owner-identity accessions remain. This does not establish transaction-line attribution.
- Crosswalk remains descriptive only: 32 proposed-sale matches across 29 Form 4 accessions, 13 multi-owner quarantines, five sale accessions without a single-owner identity, 10 ambiguous transaction-reuse quarantines, zero signal-eligible matches; historical F80 membership remains unverified.
- Public availability certified = 0; research-observation eligible = 0; signal eligible = 0.

Artifact [17214806111](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50269269799/artifacts/17214806111) is unexpired. Its SHA-256 is `bf40327bcce8fe7c1cde084d1c7fa2c79f34a4dbcccac8fafa1f9658fa71bc7e`. The capture commit recorded in the workflow is `6b98095a249f216cdd8268b17442f23ddf2b6b32`.

### Form 144 — run [50246798447](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50246798447)

Both jobs succeeded; the offline suite passed **125/125**. Six new feed events were captured and parsed without errors; all six are research-observation-bounded. The final cumulative reconciliation is 3,333 research-observation-eligible accessions and 1,434 with both formal plan date and research-observation eligibility. Fifty malformed/missing first-seen intervals remain quarantined, not imputed. Public availability certified = 0; signal eligible = 0. The primary artifact [17204314520](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50246798447/artifacts/17204314520) remains unexpired.

### 13F — run [50246290639](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50246290639)

Both jobs succeeded; offline regression passed **37/37**. All four feed snapshots completed. There were 15 accession observations but **zero new accessions**, zero bounded metadata rows and zero research-observation-eligible or signal-eligible rows. No filing XML or holdings rows were downloaded. Artifact [17203508446](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50246290639/artifacts/17203508446) remains unexpired; SHA-256 `7e51ececdb7838dca6fdf6c5c957d73f8752dc98109b801cad2adde395accf50`.

## CFTC source clock — fresh public lookup

The CFTC's official schedule states that reports publish at 3:30 p.m. ET on Wednesday and Friday; Friday's report reflects the previous Wednesday. The December 18 release is scheduled for **20:30 UTC** and was still in the future at this audit's 12:38 UTC cutoff. The official COT reports page still lists reports dated December 14, and the TFF Futures Only / TFF_All datasets show last update December 16. Do not call the December 18 report missed and do not launch a manual poll: existing Phase 384 weekday polling owns capture.

Keep weekly TFF features suppressed for 2–5 day intervals until a separate semiweekly feature definition, warm-up and prospective validation protocol is preregistered. This cadence change is source-operational context, not alpha evidence.

Sources:
- [CFTC release schedule](https://www.cftc.gov/MarketReports/CommitmentsofTraders/ReleaseSchedule/index.htm)
- [CFTC December 14 announcement](https://www.cftc.gov/PressRoom/PressReleases/9336-26)
- [CFTC current reports page](https://www.cftc.gov/MarketReports/CommitmentsofTraders/index.htm)
- [TFF Futures Only dataset](https://publicreporting.cftc.gov/Commitments-of-Traders/TFF-Futures-Only/gpe5-46if)
- [TFF_All dataset](https://publicreporting.cftc.gov/Commitments-of-Traders/TFF_All/udgc-27he)

## 13F archive and source lineage

The SEC's official Form 13F archive now lists September–November 2026 (104.09 MB), alongside prior quarterly archives. This is an available as-filed source archive, but the repository has not downloaded, hashed, parsed or reconciled this newest holdings ZIP in this run. Do not count its listing as completed holdings lineage or as point-in-time tradability. The quarterly publication cadence and late filing clock remain material.

Source: [SEC Form 13F Data Sets](https://www.sec.gov/data-research/sec-markets-data/form-13f-data-sets).

## PR #349 — Phase 786

PR #349 remains open and Draft at head `8fd2021675a19081911e487794d2df413b29f979`. Compare against current main: **8 commits ahead / 26 behind**, diverged from merge base `d9bfa650ad25428fd51c8d3e5c37e1f44c329ba5`. Its two exact-head CI runs (push and pull_request) passed 8/8 offline tests, but those runs predate current main and do not validate an integrated head.

Source review reconfirmed:
- submissions lookup reads only `filings.recent`; older accessions require historical submissions JSON resolution not yet implemented;
- immutable raw and metadata files are created sequentially with exclusive-create, but a crash between writes can leave an orphaned half-pair and retries do not self-heal it;
- CIK is not a security identifier; effective-dated security/listing identity and delisted coverage remain absent.

Do not merge this diverged draft or add more CompanyFacts infrastructure absent a concrete source-to-economic-test path. No live SEC request was made in this run; no operator-authorized User-Agent contact was used.

## Independent-alpha and Short Flow disposition

Reviewed the controlling Phase 480 adjudication, Phase 499 rejection and Phase 775–777 corrected-gate reports. Phase 29's original `COST_BPS` omission and static Yahoo universe remain disqualifying for promotion. Phase 775 applies turnover costs and matched exposure/rebalance comparisons; Phase 776 requires immutable return vintages; Phase 777 requires strict timezone-aware clocks, active PIT universe and authenticated session-close/source-availability rules. These are deterministic controls, not a market-data source or a backtest. No lawful broad PIT price/security-master/delisted-return panel is newly admitted; do not run a survivor-only economic test.

Phase 499 remains the controlling MOM120 rejection (eight OOS rebalance dates; block-bootstrap intervals include zero; C20 sign-test p=0.214; strict PIT failed). Phase 426 is not a fresh holdout. The 2024-01-01 through 2026-12-01 interval remains embargoed; the post-2026-12-02 holdout has no meaningful sample yet. No candidate statistical edge, net economic edge or independent chronological OOS validation changed.

No new Short Flow finding was independently verified in this run; the subordinate monitor was not run or duplicated.

## Disposition

- Correct the prior Control Center's Form 4 observation-ledger count: the run log reports 76 rows, not 75; the 37 repeated accession occurrences are expected two-entity observations, while exact duplicate entity rows remain zero.
- No change to global maturity: **15.0%**. Data capture/infrastructure has progressed, but statistical edge, net economic edge and independent OOS gates remain zero.
- No paid data, vendor contact, account/key, strategy, production or capital change.
- Next concrete work: verify the natural Phase 384 capture after the scheduled December 18 CFTC release; keep weekly features suppressed until semiweekly rules are preregistered; prioritize an admitted lawful PIT return/security-master source before further independent-alpha harness work. Reconcile PR #349 only if its CompanyFacts work is still needed for a defined economic test.
