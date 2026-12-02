# Smart Money Research — Form 4 / 13F prospective capture update

**Audit cutoff:** 2026-12-02 11:20 UTC  
**Default branch HEAD after captures:** `0d6da4b5892f14bcb70875c737d24c535fe44dfd`  
**Disposition:** successful metadata capture and append-only persistence; no new research-eligible or signal-eligible observations.

## 1. SEC Form 4 — Phase 476

Workflow [46866383380](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46866383380) completed successfully. Both `offline-regression` and `live-capture` passed; the offline suite ran 92 tests.

The scheduled poll ran 2026-12-02 10:57:52–10:58:44 UTC. It found the prior Form 4 watermark and captured 477 new unique Form 4 accessions, all 477 with bounded first-seen metadata, over 20 feed pages. The Form 4/A feed had nine bounded candidate accessions but zero new accessions. The poll recorded 1,017 accession/entity observations and 477 new canonical issuer events. No filing XML was downloaded by the first-seen poll.

Entity audit:
- 529 reporting-entity occurrences / repeated-accession occurrences across the feed; 486 accessions were multi-entity.
- Four legitimate multi-entity accessions were split across pages.
- Exact duplicate entity-key groups = 0; exact duplicate entity-observation rows = 0.
- Missing issuer entities = 0; path/entity CIK mismatches = 0; unknown roles = 0; quarantined entity accessions = 0.

The 529 repeated-accession occurrences are reporting-entity multiplicity, not 529 duplicate filing records; exact-duplicate checks were zero.

The same scheduled run performed bounded downstream backfills:
- Phase 510 parsed 10 accessions, appended 21 structured transaction-detail rows and 19 transaction-linked footnote references; parse/fetch unresolved counts were zero. Raw XML was not persisted.
- Phase 525 appended filing-level owner identity for 10 single-owner accessions; transaction-line attribution remains unverified.
- The descriptive Form 144/Form 4 crosswalk now has 20 proposed-sale rows matched to 18 Form 4 accessions. Nine multi-owner accessions remain quarantined; 13 Form 4 sale accessions lack a single-owner identity. Intraday execution time and historical F80 membership are not verified.

Despite the bounded metadata capture, the run explicitly reports **public availability certified = 0, research-observation eligible = 0, signal eligible = 0**. No event-return test or alpha test was run.

Artifact [15596176005](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46866383380/artifacts/15596176005) is 7,338 bytes, SHA-256 `e81dab275f38521b857dd3032f6306d2ac498fac3f3cee4c4a3b85cb086f1269`, retained until 2027-03-02. Commit [a9899cb](https://github.com/jafelix81/NuevaEstrategia/commit/a9899cb57be4c0c923fea86b15b2e7e13fe96702) appended the accession/entity ledgers, 477 event rows, 21 feed-observation rows, 19 footnote references, 10 owner rows and 21 transaction-detail rows.

## 2. SEC 13F — Phase 614

Workflow [46870102791](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46870102791) completed successfully. Both `offline-regression` and `live-capture` passed; the offline suite ran 37 tests.

The scheduled poll ran 2026-12-02 11:20:01–11:20:04 UTC. All four feed snapshots completed:
- 13F-HR: 21 candidate occurrences; nine bounded/new accessions.
- 13F-HR/A: seven candidate occurrences; six bounded/new accessions.
- 13F-NT and 13F-NT/A: empty, complete snapshots; zero new accessions.

Total: 15 new metadata observations, all 15 bounded under the capture's watermark/interval rules. The poll found no cross-feed or same-feed duplicate occurrences. The two empty NT feeds had no prior watermark, but their complete empty snapshots were successful and did not create candidates.

**No filing XML/text or holdings rows were downloaded.** The run reports metadata-observation eligible = 15, but research-observation eligible = 0, public availability certified = false, and signal eligible = 0. These are first-seen metadata observations only—not a holdings panel or signal.

Artifact [15597128589](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46870102791/artifacts/15597128589) is 869 bytes, SHA-256 `0c143494f6129632c61742393343b8e1b4079f40e52963452766225c5af02a4f`, retained until 2027-03-02. Commit [0d6da4b](https://github.com/jafelix81/NuevaEstrategia/commit/0d6da4b5892f14bcb70875c737d24c535fe44dfd) appended 30 accession-observation rows, 15 event rows and four page-observation rows and updated the feed state.

## 3. Repository and workflow audit

At the audit cutoff:
- Latest 100 Actions runs: zero queued or in progress; newest run was 46870102791, followed by 46866383380.
- Repository Actions history: 9,422 runs total.
- Open PRs: 106.
- Branches: 508 (five pages of 100 plus eight on page six).
- No workflow was dispatched or duplicated.

Priority PRs remain drafts with no submitted reviews. At comparison snapshot main=`0d6da4b` (before this audit's documentation commits), the 13F stack is 89 commits behind (#332/#333/#334/#335/#338 are 12/27/49/84/20 commits ahead); independent-alpha #339–#341 are 48 behind (11/16/21 ahead); ETFIQ #342 is 26 behind (17 ahead); coordinator #343 is 11 behind (two ahead). PR #337 is 69 behind and #336 is 77 behind. Do not merge or rebase the stacked 13F work blindly; refresh in dependency order and rerun the affected gates.

The three previously flagged retention artifacts remain unexpired:
- FINRA Phase 20C artifact [12562171831](https://github.com/jafelix81/NuevaEstrategia/actions/runs/40098425254/artifacts/12562171831), 145,921,861 bytes, expires 2027-01-22.
- ETFIQ artifacts [15546194075](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46762170229/artifacts/15546194075) and [15548033662](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46762297832/artifacts/15548033662), about 1.13 MB each, expire 2027-03-01.
The prior rights/retention review remains with the repository owner; no deletion or rights determination was made.

## 4. Strategic disposition

- Short Flow was not re-run or duplicated. Its latest verified report remains 2026-12-01: last prospective trade date 2026-11-27, 327/335 symbols, 28 duplicate row occurrences quarantined and zero signal-eligible observations.
- No lawful broad PIT/delisted price panel was admitted. ETFIQ remains blocked by stale flow date and unreconciled counts.
- No new predictive, statistical, net-economic, bootstrap/LOO or independent-OOS evidence was produced.
- Phase 499 remains the controlling MOM120 standalone rejection; Phase 426 is not a fresh holdout. F80 remains optional.
- No signal, universe, portfolio, strategy or production change; paid-data spend remains USD 0.

The single global maturity estimate remains **15.0%**. These captures improve append-only first-seen metadata coverage but do not change the source/PIT gate because public availability and research eligibility remain zero; statistical edge, net economic edge and independent OOS remain unproven.
