# Phase 693 — Form 4 current-ledger PIT interval extension and source-state reconciliation

**Audit cutoff:** 2026-11-28T23:25:18Z  
**Main HEAD at preflight:** `60665bb1eee140293630580244c87d0a75c1d531`  
**Disposition:** current Form 4 transaction details remain descriptive metadata only. The extended 170-accession interval census confirms that nominal hourly scheduling does not provide hourly receipt precision; 19 accessions share a weekend interval wider than 54 hours. No signal or return test is authorized.

## 1. Preflight: Actions, branches, PRs and research state

Before analysis, the current default branch, latest 100 Actions runs, jobs, logs, artifacts, branch pages, open PRs, source workflows and relevant research files were inspected.

- Actions runs: **8,435 total**.
- Latest 100: **84 success / 12 failure / 4 cancelled / 0 queued, waiting, requested or in progress**.
- Branches: **427** (five pages: 100 + 100 + 100 + 100 + 27).
- Open PRs: **86**.
- Main HEAD at preflight: `60665bb1eee140293630580244c87d0a75c1d531`.
- No workflow was dispatched, rerun, cancelled, or duplicated.

Relevant open research drafts remain separate:
- PR #262 (Phase 675, latest 13F report-period selection) is stacked on PR #230.
- PR #230 (Phase 613, 13F legal dissemination floor) is stacked on PR #229 and its preceding 13F audit chain.
- PR #219 is the Phase 603 13D/G discovery pilot, not the Phase 616 global sample.
- PR #200 (Cboe OPRA/Open-Close), #188 (Massive Options), #186 (ThetaData) and #171 (OCC account-type) remain feasibility drafts; no data license, account, sample or spend was authorized.

## 2. Latest natural Form 144 run: live capture succeeded, but no new accessions

Run [46193932626](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46193932626), created 2026-11-28 21:54:16 UTC, completed successfully. Both `offline-regression` and `live-capture` jobs succeeded. The live job actually executed SEC Latest Filings capture; it was not skipped.

Post-capture poll:
- Poll start/end: 2026-11-28 21:54:43–21:54:44 UTC.
- Both Form 144 and Form 144/A feeds succeeded; zero failed feeds.
- 52 feed-observation rows appended.
- Zero new accessions, zero new events, zero new XML resolutions and zero candidate-manifest issuer matches.
- Disposition: `POLL_COMPLETE_NO_NEW_ACCESSIONS`.
- The current first-seen interval lower bound was 2026-11-28 14:34:37 UTC. Receipt is an upper bound, not an exact public-release timestamp.

Post-capture ledgers and joins:
- Form 144 event ledger: 1,104 accessions.
- Structured sale-detail ledger: 996 accessions / 6,473 rows; 108 event accessions still lack structured detail.
- Phase 665 join: 908 research-observation-eligible accessions, 392 formal plan-date accessions, 352 bounded plan-date accessions, 40 initial-baseline plan-date accessions without a lower bound, zero public-availability-certified and zero signal-eligible.
- Form 144/Form 4 crosswalk: 18 proposed-sale rows across 16 matched Form 4 accessions; 96 Form 4 sale rows consolidated into 49 groups; 16 split-sale groups; 3 ambiguous transaction-reuse groups quarantined; 7 sale accessions still missing owner identity; 9 multi-owner accessions quarantined; 2 missing Form 144 acceptance timestamps; zero signal-eligible matches.

Artifacts from run 46193932626:
- [Form 144 poll artifact 15283215263](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46193932626/artifacts/15283215263), 11,485 bytes, SHA-256 `ee678ba5d5f6cb03474ce0ca0e1547fb92a777def1ec6e7b1bb05ca1a0eef274`.
- [Phase 665 PIT join artifact 15282966284](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46193932626/artifacts/15282966284), 1,294 bytes.
- [Phase 687 crosswalk artifact 15282821787](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46193932626/artifacts/15282821787), 3,657 bytes.
- [Phase 560 current 10b5-1 refresh 15282836793](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46193932626/artifacts/15282836793), 1,551 bytes.

## 3. Form 4 natural-capture state and current transaction ledger

The latest natural Form 4 schedule run remains [46099559273](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46099559273), created 2026-11-28 02:44:59 UTC. Both jobs succeeded; the live job captured both feeds and passed the post-persistence feed completeness gate.

- Form 4 feed: 156 new accession events.
- Form 4/A feed: zero new accession events.
- Both feeds successful; zero feed errors.
- Ten bounded structured-detail backfills appended 32 rows; zero parse errors.
- Ten owner enrichments appended 12 owner rows; zero parse errors.
- Current transaction-details file: `research/data/sec_form4_first_seen/transaction_details.csv`, Git blob SHA `e453ac3aee49471c853874616b0184eb8cf59e84`.
- Current file census: 517 rows = 170 filing-header rows + 347 transaction rows; 168 Form 4 and 2 Form 4/A headers.
- The later Phase 476 PR validation run [46186659751](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46186659751) passed offline regressions; its live-capture job was skipped. It is not a newer natural capture.

The Form 4 workflow still declares `17 * * * 1-5`. The last natural poll ended 2026-11-28 02:45:08 UTC (Friday evening in New York); the audit cutoff is Saturday, so no weekday schedule was due. The current state file remains consistent with that last natural poll. No manual catch-up was started.

## 4. New current-ledger interval census

I independently parsed the committed 170 filing-header rows in `transaction_details.csv`. All 170 are `BOUNDED_METADATA_ONLY`; all 170 acceptance fields are `PARSED_NOT_EXACT_PUBLIC_AVAILABILITY`.

The interval width is the difference between the persisted prior-successful-poll lower bound and the collector-receipt upper bound. It is not the exact time at which the filing became public.

| Interval-width statistic | Hours |
|---|---:|
| Minimum | 6.2022 |
| 25th percentile | 6.5139 |
| Median | 8.5264 |
| 75th percentile | 10.5186 |
| 90th percentile | 54.9636 |
| Maximum | 54.9636 |

Distribution:
- 70/170 intervals are at most 8 hours.
- 60/170 are greater than 8 and at most 12 hours.
- 21/170 are greater than 12 and at most 24 hours.
- **19/170 (11.2%) exceed 24 hours.**

The 19 longest intervals are one weekend batch: lower bound 2026-11-21 00:51:03 UTC, upper bound 2026-11-23 07:48:52 UTC, width 54.9636 hours. These include multiple accessions across BNAI, REG, FLD, AERO, NLST, ENOV, ONDS, BOLD, VTIX, APO, QCLS and UPST. This is a polling/receipt limitation, not evidence of a filing delay by the SEC.

For descriptive comparison only, the difference between parsed EDGAR acceptance time and the first-seen receipt upper bound has:
- Minimum 0.0594 hours.
- Median 6.3735 hours.
- 75th percentile 8.3372 hours.
- 90th percentile 53.2359 hours.
- Maximum 54.4492 hours.

This is **not** a measured public-release latency: acceptance time is not exact publication time, and the first-seen receipt is only an upper bound. Do not use this difference as a delay correction or as an intraday timing label.

The earlier Phase 498 census found 655 bounded Form 4 events with 6.47–8.54 hour intervals as of 2026-11-19. The current 170 structured filing-header rows are a later, different denominator; the two samples should not be pooled as if they were identical observations. Both audits reject any claim of demonstrated hourly receipt precision.

**Timing rule remains:** for daily research, the first eligible execution session is the first full XNYS regular session whose open occurs after the conservative first-seen upper bound. Same-day/intraday use is not authorized.

## 5. Current Form 4 purchase cohort: source semantics, not signal eligibility

Within the 347 transaction rows, the exact code-P / acquired / non-derivative cohort is:
- 93 rows across 62 accessions and 48 issuer-symbol strings.
- 54 direct and 39 indirect ownership rows.
- 87 rows are in filing-grain single-owner accessions; 6 rows are in multi-owner accessions quarantined because line-level owner attribution is not verified.
- 13 rows have the Form 4 filing-level Rule 10b5-1 indicator set to yes; 80 have it set to no. A “no” flag does not prove discretionary trading or an open-market venue.
- All 93 rows remain false for research-observation eligibility, public-availability certification, historical F80 membership and authorization as a new economic trade; all are signal-ineligible.

Phase 689's exact join to the static 335-symbol comparison file found 11 rows across TEAM and UPST. That file is not an effective-dated historical F80 membership panel. Both cases have indirect/trust context; neither is a clean discretionary-insider signal.

Phase 691 primary-source review also established that the current ledger is not a complete issuer-history census: earlier ACON and HOS accessions were missing from the committed ledger. The 93-row cohort is therefore a bounded sample/lower bound, not a complete Form 4 history.

## 6. Other source status

| Source | Latest verified state | Research disposition |
|---|---|---|
| CFTC TFF | Run [46105422375](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46105422375) succeeded; `NO_NEW_REPORTS_OR_REVISIONS_NO_STATE_CHANGE`; 3,043 rows; zero signal-eligible historical rows. | Keep as a prospective market-positioning context candidate only. Russell historical archive remains an unverified PIT warm-up panel; two prospective observations (2026-11-10 and 2026-11-17) had fixed-reference percentiles 0.40625 and 0.45417, neither high-crowding. Too few prospective events for an outcome or alpha test. |
| FINRA Reg SHO | Last known run [46105917821](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46105917821) predates the rights hold; its artifact is only 2,246 bytes and does not preserve original raw file bytes. | Rights hold remains. No further capture or predictive use. Phase 20C remains no-go due its signal-date-close/look-ahead defect. |
| SEC 13F | Latest Phase 675 validation [46092535366](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46092535366) was offline-only; current first-seen ledger is metadata, not holdings. | PR #230/#262 remain stacked drafts; no holdings-based signal. |
| SEC 13D/G | Phase 616 run [45988473657](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45988473657) passed 34/34 offline tests; `live-sample` was skipped. | The bounded 44-header sample still requires manual `workflow_dispatch` with `run_live_sample=true`; no dispatch action is exposed by the current connection. |
| SEC N-PORT | Run [46006090277](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46006090277) completed its parent/position-vintage audit; the 20 Otter Creek short rows were unchanged across original/amendment. | No new position-change evidence. |
| Options data | Massive, ThetaData, Cboe and OCC remain conditional feasibility paths with unresolved rights/coverage/PIT gates. | No account, sample, license, provider contact or purchase; data spend remains USD 0. |

## 7. Decision and next gates

1. Keep Form 4 and Form 144 as descriptive, conservatively timed sources until effective-dated security identity, historical F80 membership, transaction semantics and public-availability controls are satisfied.
2. Do not expand the 3,614-accession broad Form 4 detail backfill before an effective-dated F80 security master exists. Backfill only historically relevant issuers after CIK/security/class/ticker/listing membership is resolved.
3. Resolve missing owner sidecars and multi-owner line attribution without weakening the quarantine.
4. Complete the bounded Phase 616 13D/G sample when the manual workflow dispatch is available; do not substitute PR #219 or infer the sample result.
5. Keep CFTC as a low-frequency market-context hypothesis until more prospective reports and a properly lagged outcome panel exist.
6. Keep FINRA and licensed options sources behind their rights gates.

Signals promoted: **0**. Incremental alpha demonstrated: **none**. New valid OOS/bootstrap/LOO results: **0**. Holdout used: **no**. Data spend: **USD 0**.

`F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen. No production code, workflow schedule, universe, parameters, exposure, costs, capital or holding-period policy changed.
