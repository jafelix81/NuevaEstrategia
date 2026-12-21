# Smart Money Research execution audit — 2026-12-21 14:38 UTC

## Canonical preflight

Read `research/SMART_MONEY_RESEARCH_CONTROL_CENTER.md` first, then `research/SMART_MONEY_RESEARCH_CROSS_CHAT_AUDIT_2026-12-01.md`. Global maturity remains 15.0%; Phase 499 remains the controlling MOM120 standalone rejection and Phase 426 is not a fresh holdout.

## Current main and Actions evidence

Latest 20 repository commits returned by GitHub search place main's latest known commit at `469e4c6906ef3445202d809d55f5fcc1a47635bb` (control-center update, 2026-12-21 10:40:06Z), immediately after the 10:39:57Z audit commit. The latest data capture commit is `b84a98fe7666c6042757d2f06c5024944bca2204` (Form 144 run 50773090988, 09:46:13Z). Commit-scoped Actions lookups for both the capture commit and latest documentation commit returned no associated push runs (both use `[skip ci]`). The GitHub connector available in this execution exposes commit-scoped workflow-run lookup, job, log and artifact calls, but not a repository-wide latest-runs/status listing; therefore no current repository-wide active/queued assertion is made. The last coordinator known from this audit chain is 50762546445 at 08:42Z and predates the 09:45Z capture.

### Latest Form 144 capture — [50773090988](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50773090988)

Both jobs were fetched and their complete logs inspected:
- `offline-regression` (job 156680375558): success; 92 deterministic tests passed; offline crosswalk and four evidence summaries uploaded.
- `live-capture` (job 156680605060): success; capture, quality checks, 10b5-1 audit, Phase 665 PIT/plan-date join, Phase 727 acceptance reconciliation, Phase 525 descriptive crosswalk and persistence completed.
- 50 feed observations; zero new accession/events/details; zero new acceptance reconciliations; no failed feed.
- 3,651 unique accession reconciliation rows; 13,457 Form 144 sale events, all with reconciled acceptance clocks (1,393 recovered); zero unresolved.
- Public availability certified = 0; signal-eligible reconciliation accession = 0.
- Crosswalk remains descriptive only: 32 proposed-sale rows; 13 multi-owner accessions quarantined; 23 Form 4 accessions without single-owner identity; 10 ambiguous transaction-reuse cases quarantined; zero eligible matches.
- Seven artifacts were listed by the run-artifacts endpoint, all unexpired through 2027-03-21. Primary capture artifact 17425013573; post-capture reconciliation 17424739152; crosswalk 17425832413.
- Capture append-only commit: `b84a98fe7666c6042757d2f06c5024944bca2204`.

### Latest Form 4 and 13F captures

Form 4 [run 50738055366](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50738055366): both jobs/logs inspected. Offline regression passed 92/92. Live capture added 46 accession events and 122 keyed entity observations (46 issuer, 74 reporting-owner occurrences); zero CIK/path mismatches, zero capture quarantines, one multi-entity accession correctly reconciled across pages. Ten accession details were parsed with zero parse errors, appending 64 detail rows. Form 4/A added zero accession. Signal eligibility remains zero. Artifact 17411038570, unexpired through 2027-03-21.

13F [run 50742101866](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50742101866): both jobs/logs inspected. Offline regression passed 37/37. Four feed snapshots and four page observations completed; zero new accession, zero eligible observations, no XML/holdings download. One feed's prior watermark was not found, retained as a feed diagnostic despite snapshot completion. Artifact 17412149614, unexpired through 2027-03-21. No holdings or 13F-derived signal was admitted.

Coordinator [50762546445](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50762546445): job 156645253734 and full log inspected; observational dry run, zero dispatches, zero requests. It is not post-capture proof of current global workflow status.

## Phase 787 — frozen prospective test

Re-read `analysis.json`, `observations.jsonl`, and `signals.jsonl` from main:
- Three observations, one eligible signal, two ineligible observations (duplicate flow date and stale flow).
- The eligible signal is candidate SH versus comparator SH; ETFIQ flow as-of 2026-12-16; 210/1,031 valid stock ETFs positive (breadth 20.368574%); SPY 20-session TRI momentum −4.954686%.
- Signal receipt: 2026-12-18 19:07:04.399122Z; entry 2026-12-18 close; exit 2026-12-21 close.
- Independent completed observations = 0; cost results empty.
- The Dec. 21 XNYS close is still in the future at this audit timestamp. Do not calculate the label early, replace first-seen TRI vintages, or change the frozen protocol.
- PR #350 is merged; its workflow schedule is `30 1 * * 2-6` (Tue–Sat). Next scheduled Phase 787 capture is 2026-12-22 01:30Z. No manual dispatch.

## ETFIQ public-series discrepancy — resolved decomposition

Fresh public pages were checked on 2026-12-21:
- Daily report: Dec. 17 net +$44.1bn across 3,534 daily-reporting funds.
- Broader aggregate daily series: Dec. 17 +$51.9bn.
- The broader page explicitly identifies 185 funds whose Dec. 17 observation covers two sessions, contributing +$7.8bn; those are held out of the one-day total. Thus +$44.1bn + $7.8bn = +$51.9bn. This resolves the previously unexplained aggregate difference at the displayed total level; it does not make the underlying daily-report and broader series populations interchangeable.
- Weekly as-of Dec. 17: +$83.6bn across 3,620 funds. Distinct window and eligible population.
- Methodology states daily flow is derived from change in shares outstanding multiplied by prior-count NAV; it is a creation/redemption measure, not exchange trading volume or beneficial-owner identity. Some issuer counts are estimated and explicitly labelled; one-month coverage is only 3,357/5,321 funds (60% of net assets).
- No new ETFIQ values were injected into Phase 787; its frozen snapshot/hash remains the only permitted input for that signal.

Sources:
- https://etfiq.com/flows/daily/
- https://etfiq.com/flows/
- https://etfiq.com/methodology/flows
- https://etfiq.com/learn/how-are-etf-flows-measured

SEC 13F public data page currently lists July 2013–November 2026: https://www.sec.gov/data-research/sec-markets-data/form-13f-data-sets. Cboe lists consolidated short-interest files through Dec. 18, 2026: https://www.cboe.com/markets/us/equities/market-statistics/short-interest/. No Short Flow file was downloaded or reanalysed.

## PRs and branches

Fetched current metadata for PRs #339–#342 and #348–#349: all six remain open drafts/unmerged. PR #350 is merged. Branch search confirmed `phase787-etfiq-equity-flow-breadth-oos`; broader branch search is paginated and was not treated as exhaustive. No branch or PR was changed.

## Decision

The ETFIQ +$7.8bn partial-session decomposition is a useful source-methodology reconciliation, not an alpha result. It does not alter the signal ledger, strategy, costs, exposure, or holdout. The 15.0% global maturity score remains unchanged. Incremental statistical edge, net economic edge and independent chronological OOS remain unproven. Phase 499 controls MOM120 rejection; Phase 426 is not reused as holdout; F80 remains optional. No paid data, vendor contact, manual workflow dispatch, production, strategy, parameter, exposure or capital change.
