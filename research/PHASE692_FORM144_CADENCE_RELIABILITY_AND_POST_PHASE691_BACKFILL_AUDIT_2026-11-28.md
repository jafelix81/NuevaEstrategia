# Phase 692 — SEC Form 144 cadence reliability and post-Phase 691 backfill audit

**Audit cutoff:** 2026-11-28 22:16 UTC  
**Main HEAD at preflight:** `4ba1c26190f43ed05b30eb5059d61a598764d0b5`  
**Disposition:** keep Form 144 strictly descriptive; the scheduled workflow is configured hourly but the observed run cadence is approximately every 6–10 hours. Do not infer intraday availability. Continue only conservative next-full-session research after the observed upper bound.

## 1. Repository and Actions preflight

- Latest 100 repository workflow runs: 84 successful, 12 failed, 4 cancelled; zero active or queued.
- Total Actions runs reported by GitHub: 8,435.
- Branches: 427 (five branch-list pages: 100 + 100 + 100 + 100 + 27).
- Open pull requests: 86.
- No workflow was dispatched, rerun, cancelled or duplicated.
- Main HEAD at preflight was the scheduled Form 144 persistence commit `4ba1c26190f43ed05b30eb5059d61a598764d0b5`.

## 2. Latest Form 144 scheduled capture

Run [46193932626](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46193932626) completed successfully on `main`. Both `offline-regression` and `live-capture` jobs succeeded.

The live poll ran 2026-11-28 21:54:43–21:54:44 UTC:

- Form 144 feed: 50 unique accessions in one complete page.
- Form 144/A feed: 2 unique accessions in one complete page.
- 52 feed-observation rows appended, preserving page hashes and receipt timestamps.
- Zero new accessions, zero new event rows, zero XML resolutions, zero acceptance reconciliations.
- Both feeds successful; no feed error and no possible-window-gap flag.
- Latest watermarks remained 0002152878-26-000006 (144) and 0001957799-26-000213 (144/A).

The structured-detail backfill parsed 10 existing accessions, appended 64 detail rows, had zero parse errors or unresolved fetches, and left 108 event accessions without structured detail. The ledger now contains 996 structured accessions and 6,473 detail rows.

The post-capture accession-level PIT join found:

- 908 research-observation-eligible accessions.
- 392 accessions with a formal plan-adoption date across 147 distinct dates.
- 352 plan-date accessions with bounded prospective observation intervals.
- 40 plan-date accessions still in the initial baseline without a lower interval bound.
- 0 public-availability-certified accessions and 0 signal-eligible accessions.

The Form 144/Form 4 crosswalk remains descriptive only: 18 proposed-sale matches across 16 Form 4 accessions; 987 proposed-sale rows considered; 96 Form 4 sale rows, including 49 split-sale rows; 9 multi-owner accessions quarantined; 7 sale accessions without a single-owner identity; 2 unresolved Form 144 acceptance clocks; zero signal-eligible matches.

## 3. Material cadence finding: the hourly schedule is not delivering hourly observations

The current workflow declares cron `47 * * * *`, but the latest 100 Actions runs contain only eight scheduled Phase 403 runs from 2026-11-26 through 2026-11-28. The seven observed start-to-start gaps were:

| From run | To run | Gap (hours) |
|---|---|---:|
| 45827105431 | 45906061652 | 9.408 |
| 45906061652 | 45940802895 | 5.947 |
| 45940802895 | 46015828465 | 9.842 |
| 46015828465 | 46079844681 | 8.557 |
| 46079844681 | 46110032075 | 6.009 |
| 46110032075 | 46155351208 | 9.579 |
| 46155351208 | 46193932626 | 7.332 |

Median observed gap: **8.557 hours**; minimum: **5.947 hours**; maximum: **9.842 hours**. All seven gaps exceeded 1.5 hours. The latest poll's own lower bound was the previous successful poll start at 14:34:37 UTC, so the latest interval was 7.332 hours.

The committed state reports 41 poll attempts, 40 complete and one partial since the prospective collector was created on 2026-11-14. The observed schedule therefore cannot be described as hourly in practice. This is consistent with the existing data contract: first-seen receipt is only a conservative upper bound, not exact SEC public-release time.

**Consequence:** no same-day or intraday use. For any later event study, use a conservative next-full-session entry after the first-seen upper bound. Do not backdate to acceptance time, filing date, proposed sale date or transaction date. Do not claim a precise event timestamp.

No cron change was made: increasing trigger frequency cannot guarantee GitHub schedule delivery and could increase SEC requests without solving the observed delay. Keep monitoring actual run timestamps rather than trusting the declared cron alone.

## 4. Cross-source status checked in this preflight

| Source | Latest inspected run | Result and disposition |
|---|---|---|
| Form 4 | [46099559273](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46099559273) | 156 new accession events across 8 Form 4 pages; both feeds successful; 10 structured accessions parsed into 32 detail rows; 52 linked footnote references; 3,614 bounded accessions remain in the broad structured-detail backfill. Owner backfill parsed 10 accessions into 12 owner rows (9 single-owner, 1 multi-owner), leaving 20 bounded owner accessions. No transaction-line owner attribution and no eligible signals. |
| CFTC TFF | [46105422375](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46105422375) | 3,043 rows; no new reports or revisions; zero signal-eligible historical rows; 17 offline tests passed. |
| FINRA Reg SHO | [46105917821](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46105917821) | Historical pre-hold capture appended 327 rows; 14 duplicate-symbol occurrences quarantined; one research-observation-eligible row; zero signal-eligible rows; raw payload not persisted. The direct-CDN workflow currently has no schedule and requires explicit `rights_clearance_confirmed=true`; rights hold remains in force. |
| SEC 13F | [46084129349](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46084129349) | Four new metadata accessions; no filing XML/text or holdings downloaded; zero research-observation-eligible and zero signal-eligible records. |
| SEC 13D/G | [45988473657](https://github.com/jafelix81/NuevaEstrategia/actions/runs/45988473657) | 34/34 offline tests passed; live 44-header sample was skipped. The bounded manual dispatch remains the next identity-feasibility gate. |
| N-PORT | [46006090277](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46006090277) | Otter Creek amendment comparison: 20/20 short-position rows unchanged; no new economic event established. |

## 5. Backfill prioritization decision

The Form 4 prospective feed is broad-market, not an F80-only feed. The current structured-detail backlog of 3,614 accessions is therefore not a 3,614-event F80 research sample. The static 335-ticker file is not a historical membership/security master.

Do **not** increase the broad backfill batch merely to process more non-target issuers. First build effective-dated issuer CIK → security/class → ticker/listing → historical F80 membership. Then prioritize a bounded historical Form 4 census for securities that were actually in the frozen universe on each event date. Any retrospective filings added through a targeted backfill must be marked historical/no-PIT and kept separate from the prospective first-seen event ledger.

Phase 691's ACON, HOS and PRE primary-source cases remain useful parser/semantics examples, but none is in the static 335-symbol snapshot and historical F80 membership is unverified. They are not strategy observations.

## 6. Decision and controls

- Form 144 remains descriptive; the schedule cadence is too coarse for intraday use.
- Form 4 remains a conditional source; the broad historical backfill is not yet universe-targeted.
- FINRA direct CDN remains on rights hold; no FINRA-derived predictive use.
- SEC 13D/G bounded live sample remains pending manual dispatch; no full rebuild.
- No paid data, vendor contact or external data purchase.
- No forward returns, event study, alpha test, OOS, bootstrap, LOO or holdout analysis was run.
- No signal promoted.
- `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen; no universe, feature, parameter, cost, exposure, capital or holding-period change.

**Conclusion:** the latest Form 144 capture is technically successful and expanded the descriptive detail ledger, but its observed polling cadence is 6–10 hours rather than hourly. The right response is stricter timing discipline and better historical universe targeting—not a weaker availability gate or an unproven signal.
