# Smart Money Research execution audit — 2026-12-18 02:38 UTC

## Scope and preflight

Read `research/SMART_MONEY_RESEARCH_CONTROL_CENTER.md` first on main, then `research/SMART_MONEY_RESEARCH_CROSS_CHAT_AUDIT_2026-12-01.md`. Reviewed the latest 30 Actions runs, the current open-PR first page (100 entries), branch first page (100 entries), PR #349 head/compare, current Phase 786 source and tests, Phase 775–777 lab controls, Phase 480 Phase 29 adjudication, and latest available jobs/logs/artifacts.

The latest 30 Actions runs were completed; no active run appeared in that page. The latest coordinator dry run, 50183467929, observed zero other active/queued workflows and dispatched nothing. Its observation predates the latest Form 4 capture. The connector did not permit a fresh repository-wide active/queued query or complete branch/PR pagination in this pass, so no exhaustive inventory claim is made. No workflow was dispatched and Short Flow was not duplicated.

## New Form 4 capture — run 50209413522

Both jobs succeeded: `offline-regression` and `live-capture`. The capture recorded:
- 276 canonical event observations / new event rows and 566 accession/entity observation rows.
- 273 bounded metadata rows; two cross-feed duplicate occurrences and 286 same-feed duplicate occurrences were retained in the observation audit.
- Zero exact duplicate entity-key groups or exact duplicate entity-observation rows, including across page offsets; zero issuer-entity omissions, unkeyed observations, or quarantined entity accessions.
- Ten structured accessions parsed with zero errors; 39 transaction-detail rows and 39 footnote-reference rows appended. The structured-detail backlog reports 13,220 bounded accessions remaining.
- Ten filing-level owner identities appended; 20 bounded accessions remain in that owner-identity queue.
- Crosswalk remains descriptive: 32 proposed-sale rows across 29 Form 4 accessions; 13 multi-owner accessions and six accessions without a single-owner identity remain quarantined, with 10 ambiguous transaction-reuse cases. Signal-eligible matches = 0.
- Research-observation-eligible rows = 0; signal-eligible rows = 0; raw transaction rows are not persisted and transaction-line attribution is not verified.

Artifact 17188491294 is unexpired (8,714 bytes), SHA-256 `cf33858f0fe254063ea38fdda37f3d90bddd60d68cbf7eb30c6b376917e1ed1c`. The live-capture job committed append-only ledgers to main at commit `2f44970b53068e0ced83c14228e02fef4493c98d`.

## Other latest source runs

- Form 144 run 50197517021: both jobs successful. Its post-capture join covers 3,519 accessions; 3,327 are research-observation-eligible; 1,433 have both formal plan date and research eligibility; 92 acceptance reconciliations were added in this run, none unresolved. Fifty malformed/missing first-seen intervals remain quarantined; public availability certified = 0 and signal eligible = 0. Crosswalk remains descriptive with 32 proposed-sale matches, 13 multi-owner quarantines, six without single-owner identity and 10 ambiguous transaction-reuse cases.
- 13F run 50197282115: both jobs successful; all four feed snapshots complete, 20 accession observations, zero new accessions, zero research-observation-eligible and zero signal-eligible. No filing XML or holdings rows downloaded. Artifact 17183535180 remains unexpired.
- CFTC TFF run 50202083866: successful; 17/17 offline tests passed, 3,059 stored rows, no new reports/revisions, zero signal-eligible historical rows. Artifact 17184159194 remains unexpired.
- The latest 30-run inventory includes the Phase 786 PR/push CI runs 50175459724 and 50175451927; both passed 8/8 offline tests on head `8fd2021675a19081911e487794d2df413b29f979`. Earlier failures on prior commits are superseded by these exact-head passes.

## Phase 786 / PR #349

PR #349 remains open and Draft. The current compare is diverged: 8 commits ahead, 13 behind main; merge base `d9bfa650ad25428fd51c8d3e5c37e1f44c329ba5`. Do not merge blindly. Main advanced to `2f44970b53068e0ced83c14228e02fef4493c98d` after the Form 4 capture.

Source review reconfirmed two material implementation gaps:
1. `accession_acceptance_index()` only reads `filings.recent`; it does not resolve the historical submissions JSON files referenced by SEC for older accessions.
2. `write_immutable_snapshot()` creates the raw file and metadata file separately with exclusive-create semantics. A crash after the first write leaves an orphan raw file; retry then fails at the existing raw path rather than completing/reconciling the pair. This is not crash-atomic or self-healing.

No live CompanyFacts request was made: the required identified SEC User-Agent/contact string was not authorized/provided. No raw payload, broad cohort or CIK-to-security identity panel exists. PR #349 remains a parser/snapshot feasibility scaffold only.

## Independent-alpha lab and Phase 29

Phase 775 documents that transaction costs are now deducted from gross returns using realized turnover, bitemporal membership and delisting outcome gates are implemented, matched exposure/turnover comparisons are required, and the untouched holdout boundary is 2026-12-02 or later. Phase 776 adds bitemporal return vintages; Phase 777 tightens explicit timezone clocks and active PIT universe scoping. These are deterministic harness controls, not a market-data test: no candidate has been selected or tested. The lab remains blocked by a lawful, survivorship-aware PIT security/price/terminal-return panel and source-specific session-close/availability clocks.

Phase 480 continues to control the old Phase 29 interpretation: MOM120 is baseline-family confirmation, not incremental alpha; COST_BPS was not applied in that old run; Yahoo/static universe was not survivorship-free. Do not rerun/promote the old output. Phase 499 remains the controlling standalone MOM120 rejection; Phase 426 is not a fresh holdout.

## Fresh public-source check

- SEC EDGAR API documentation, reviewed 2026-12-18: [EDGAR APIs](https://www.sec.gov/search-filings/edgar-application-programming-interfaces). Submissions and XBRL APIs are public/no-key and update as filings are disseminated. Company submissions expose at least one year or 1,000 recent filings and reference separate historical submissions JSON files for older history.
- SEC access guidance: [Accessing EDGAR Data](https://www.sec.gov/search-filings/edgar-search-assistance/accessing-edgar-data). Public filing indexes extend from 1994 Q3 through present and include filer CIK, form, filed date and accession path.
- SEC FAQ: [Webmaster FAQ](https://www.sec.gov/about/webmaster-frequently-asked-questions). Filings are often on sec.gov within 1–3 minutes after the EDGAR system timestamp, but the lag is not guaranteed; SEC explicitly says there is no timestamp identifying when content first becomes available on sec.gov. Thus acceptanceDateTime is not first-public-consumer time; prospective first-seen intervals remain necessary.
- SEC 13F datasets: [Form 13F Data Sets](https://www.sec.gov/data-research/sec-markets-data/form-13f-data-sets). The current listing covers July 2013–November 2026 and lists the September–November 2026 ZIP (104.09 MB). The repository still has not downloaded or reconciled its holdings; dataset publication is quarterly and the as-filed extract is not a substitute for the original filing.

## Disposition

No new signal, alpha, net economic edge, independent chronological OOS result, or material maturity-gate change. No new Short Flow evidence was inspected/integrated; its workstream was not duplicated. No paid data, vendor contact, strategy, production, capital, universe, or holdout change.

**Global maturity remains 15.0%.** Statistical edge = not demonstrated; net economic edge = not demonstrated; independent OOS = not demonstrated. Phase 499 rejection, Phase 426 restriction and optional F80 status remain unchanged.

## Next bounded actions

1. Reconcile PR #349 against current main without discarding either side's history; fix historical submissions resolution and crash-safe snapshot-pair recovery, then run CI on the exact reconciled head.
2. Keep SEC CompanyFacts out of any alpha panel until a small live capture with an authorized User-Agent, historical submission coverage, issuer/security identity, and source-clock policy are verified.
3. Continue the independent-alpha lab only when a lawful PIT price/security-master and delisted-outcome source enables a concrete net-of-cost test. Do not increase project progress for more harness-only work.
