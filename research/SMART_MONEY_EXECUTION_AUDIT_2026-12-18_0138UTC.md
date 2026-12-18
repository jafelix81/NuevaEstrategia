# Smart Money Research execution audit — 2026-12-18 01:38 UTC

## Scope and coordination
Read `research/SMART_MONEY_RESEARCH_CONTROL_CENTER.md` first, then `research/SMART_MONEY_RESEARCH_CROSS_CHAT_AUDIT_2026-12-01.md`. Inspected the latest 30 Actions runs, explicit repository-wide `in_progress` and `queued` run queries, latest Form 144 / 13F / CFTC / Form 4 jobs, logs and artifacts, PR #349 diff/code, branch comparison, and the first page of branch inventory. No active or queued Actions runs were present. No workflow was dispatched and Short Flow was not duplicated.

## Latest scheduled captures
- **Form 144 — run 50197517021:** both offline-regression and live-capture jobs succeeded. Post-capture structured ledger: 3,519 accessions; 3,327 research-observation-eligible; 1,503 formal plan-date accessions; 1,433 with both formal plan date and research-observation eligibility. Acceptance reconciliation covered all 3,519 events, recovered 350 acceptance timestamps, and left zero unresolved acceptance rows. It explicitly records 50 possible feed-window gaps; these remain bounded/quarantined, not imputed. Public availability certified = 0; signal eligible = 0. Crosswalk is descriptive only: 32 proposed-sale matches, 13 multi-owner accessions quarantined, six Form 4 accessions without single-owner identity, 10 ambiguous transaction-reuse quarantines, zero signal-eligible matches. Seven artifacts were uploaded; the main capture artifact 17182218099 is unexpired (SHA-256 in GitHub artifact metadata: 16aa009865ced7dc71944d7c46d8b7041bc5e1755f362686ba49793b5b533c5c).
- **13F — run 50197282115:** offline-regression and live-capture jobs succeeded; all four feed snapshots completed. 20 accession observations, zero new accessions, zero metadata/research/signal-eligible observations, zero duplicate occurrences. No holdings/XML were downloaded. Artifact 17183535180 is unexpired (SHA-256 38836694e2364d2fbe1578193d38fff1b4bf8c9801aaa252e14d90171ac852df).
- **CFTC TFF — run 50202083866:** 17/17 offline tests passed. Capture returned `NO_NEW_REPORTS_OR_REVISIONS_NO_STATE_CHANGE`; 3,059 stored rows across four contracts; zero historical rows signal-eligible and alpha testing explicitly not authorized. Artifact 17184159194 is unexpired (SHA-256 e20384e3d4d7d40fa9720588b95a10c8214bdfeffc4fbe7e97818eccd922788c).
- **Form 4 — run 50177127099:** both jobs succeeded and artifact 17172384533 remains unexpired. This is the prior Form 4 capture, not a new run in this cycle.

## Phase 786 / PR #349
PR #349 remains open and Draft; `merged_at` is null. Its head is `8fd2021675a19081911e487794d2df413b29f979`; exact-head push and pull_request CI runs 50175451927 and 50175459724 passed 8/8 offline tests each. The PR is still diverged from current main: 8 commits ahead / 10 behind, merge base `d9bfa650ad25428fd51c8d3e5c37e1f44c329ba5`. Do not merge on the basis of the stale CI or the inconsistent non-null API `merge_commit_sha`; REST still reports open and no merged_at. Main advanced to `b6a657e639bb396005a04de6e4ac7e2d46569d61` after automated Form 144/13F commits.

Code review reconfirmed two outstanding implementation gaps:
1. accession acceptance index only reads `filings.recent`; historical submissions files referenced by SEC are not resolved;
2. immutable raw/metadata files are individually exclusive-created, but the pair is not crash-atomic; failure after raw creation can leave an orphaned snapshot pair.

No live CompanyFacts capture was attempted because no authorized contact string for the SEC User-Agent is available. CIK-to-security identity, historical listing continuity, cross-sectional coverage, and economic feature validation remain unresolved.

## Public-source check (fresh 2026-12-18)
- SEC EDGAR API documentation says submissions and XBRL APIs are public/no-key, updated as filings are disseminated; older submissions are referenced in separate JSON files. [API documentation](https://www.sec.gov/search-filings/edgar-application-programming-interfaces)
- SEC Accessing EDGAR Data describes daily/full index history from 1994Q3 and fair-access / User-Agent requirements. [Accessing EDGAR Data](https://www.sec.gov/search-filings/edgar-search-assistance/accessing-edgar-data)
- SEC Webmaster FAQ says filings are often on sec.gov within 1–3 minutes of the EDGAR system timestamp, but the lag can increase and is not guaranteed; importantly, there is no timestamp identifying when filing content first became available on sec.gov. Thus acceptanceDateTime is a filing-system clock, not a certified first-public timestamp. Prospective first-seen bounds remain necessary for a strict public-availability gate. [SEC FAQ](https://www.sec.gov/about/webmaster-frequently-asked-questions)
- The SEC 13F data page currently lists coverage through November 2026 and a 104.09 MB Sep–Nov 2026 ZIP. The repository's latest 13F capture still did not download or reconcile holdings. [13F datasets](https://www.sec.gov/data-research/sec-markets-data/form-13f-data-sets)

## Disposition
Global maturity remains **15.0%**. This cycle adds no statistical edge, net economic edge, or independent chronological OOS evidence. Phase 499 remains the controlling MOM120 rejection; Phase 426 is not a fresh holdout; F80 remains optional. Short Flow remains a subordinate stream and was not duplicated. No paid data, vendor contact, strategy, production, or capital change.

## Next bounded actions
1. Reconcile PR #349 with current main, implement historical submissions resolution and crash-safe paired snapshot publication, then run CI on the exact reconciled head.
2. Do not treat SEC acceptance time as public availability; define and validate a prospective first-seen interval / latency policy.
3. Keep the corrected independent-alpha lab prioritized in parallel; do not allow further source engineering to substitute for a valid net-of-cost, exposure-matched economic test.
