# Smart Money Research execution audit — 2026-12-23 19:38 UTC

## Scope and repository state
- Read `research/SMART_MONEY_RESEARCH_CONTROL_CENTER.md` first and reviewed `research/SMART_MONEY_RESEARCH_CROSS_CHAT_AUDIT_2026-12-01.md`.
- Latest 30 Actions runs: all completed; no queued/in-progress run in this window. Latest: Form 144 run [51404122409](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51404122409), scheduled on main, both jobs successful.
- Other reviewed runs: Form 4 [51373733673](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51373733673), 13F [51354868367](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51354868367), Phase 787 [51275797467](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51275797467), coordinator dry-run [51381710545](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51381710545). All reviewed jobs completed successfully. Latest 30 artifact inventory inspected; latest Form 144 artifacts include Phase 727 reconciliation, Phase 665 PIT join and Phase 687 crosswalk.
- 100 branches returned on first page; 100 open PRs returned on first page. Recent main commits at audit time: b437675a (control-center update), 75ec255c (execution audit), ae70cce5 (Form 144 capture).
- No workflow dispatched, no active run duplicated, no Short Flow work duplicated.

## Phase 787 — first economic outcome, still no incremental alpha
The scheduled run 51275797467 executed on `main` (event=`schedule`), so the earlier PR #351 assertion that no scheduled Phase 787 run existed on the default branch is stale. The exact workflow file is present on main and includes cron `30 1 * * 2-6`. This is independently confirmed by the scheduled run event on main.

The run's live capture recorded:
- Flow as-of 2026-12-18, last completed XNYS session 2026-12-22; flow age 2 sessions.
- 1,262 stock ETF rows seen; 1,192 valid; positive breadth 19.7987%.
- Signal rejected: `FLOW_ASOF_FUTURE_OR_OLDER_THAN_ONE_COMPLETED_SESSION`; no new eligible signal.
- One previously completed outcome, for the sole eligible 2026-12-16 flow observation: entry 2026-12-18, exit 2026-12-21. Candidate and 20-session momentum comparator both held SH. Both gross returns were -55.866 bps; at 10 bps/side both net returns were -75.866 bps. Paired net excess is exactly zero. This is one descriptive outcome only, far below the 30-observation inference gate; no tuning or promotion.
- SPY descriptive gross return over the same interval was +56.228 bps (not the exposure-matched comparator).

The live workflow's offline regression and capture jobs passed. Artifact 17637708621 (SHA-256 `fc158eed6c6dff498a2d138af71e6b4faadee0d88f399a421de09f16ad8370ec`). The current branch main contains the workflow and evidence files. PR #351 remains draft/open and is 18 commits ahead / 199 behind main (diverged); do not merge blindly. Its schedule/default-branch rationale is superseded by the observed scheduled run. No PR change made.

## SEC streams
- Form 144 run 51404122409: offline regression and live capture succeeded. Post-capture ledger: 3,859 event accessions and 3,859 structured-detail accessions; 3,667 bounded research-observation eligible; 1,665 formal plan-date accessions; 0 public-availability certified; 0 signal-eligible. Acceptance reconciliation covered all 3,859 accessions with no unresolved rows. Descriptive Form 144/Form 4 crosswalk: 37 proposed-sale rows, 34 matched Form 4 accessions, 16 multi-owner accessions quarantined, 25 Form 4 accessions without single-owner identity; zero signal-eligible matches.
- Form 4 run 51373733673: both jobs successful; latest 10-accession structured backfill parsed without errors, but research-observation eligible count and signal-eligible count in the capture summary remain zero for this incremental batch; crosswalk still has zero signal-eligible matches.
- 13F run 51354868367: both jobs successful; two new accession metadata observations, 0 research-observation eligible and 0 signal-eligible. HR/HR-A watermarks found; NT/A remains empty with no prior watermark found. No holdings/XML were downloaded.

## Current public ETFIQ context
ETFIQ's public daily page is now marked as of 2026-12-21 and reports +$15.4bn across 3,768 daily funds. Its methodology says a flow does not identify who bought/sold; creations/redemptions can reflect authorized participants acting for clients or their own book. This is context only, not an institutional-intent label or a new eligible Phase 787 signal. The Phase 787 collector's latest captured flow vintage remains 2026-12-18 and was correctly rejected as stale at capture. Preserve source receipt clocks and do not backfill the stale run as if it were known earlier.

## Disposition
- No new statistical edge, net incremental economic edge or independent OOS evidence. Phase 499 remains the controlling MOM120 rejection; Phase 426 is not reused.
- Global maturity remains 15.0%; no score change for a single outcome or repeated capture.
- No strategy, capital, exposure, production, F80, vendor or paid-data change.
- Next: keep Phase 787 rules frozen; allow normal scheduled captures only, and reassess after enough valid prospective signals/outcomes. Reconcile PR #351's now-stale rationale and branch divergence before any human merge decision. Continue corrected independent-alpha work only when a lawful PIT price/universe panel enables a real economic test.
