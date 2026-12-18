# Smart Money Research execution audit — 2026-12-18 00:38 UTC

## Coordination and workflow inspection

- Read the canonical Control Center first, then `SMART_MONEY_RESEARCH_CROSS_CHAT_AUDIT_2026-12-01.md`.
- Queried repository Actions runs (latest 30), plus explicit `in_progress` and `queued` lists. Both active/queued queries returned zero. Latest coordinator dry-run [50183467929](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50183467929) completed successfully; its job log confirms it observed zero other active/queued runs, dispatched zero research workflows, made zero vendor/data requests and made zero strategy/production changes. No duplicate workflow was launched.
- Inspected the coordinator job and logs; it produced no artifacts.
- Inspected latest Form 4 capture [50177127099](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50177127099): both jobs succeeded. Offline regression passed 92 tests. Live capture recorded 599 new event rows / 1,256 entity/accession observations; 598 bounded metadata rows (598 Form 4, 7 Form 4/A as reported by feed breakdown); 4 exact duplicate entity-observation rows across page offsets, zero quarantined issuer/entity accessions and zero unkeyed observations. No raw transaction rows were stored. Research-observation eligible = 0; signal eligible = 0. Forty structured detail rows and 50 footnote-reference rows were appended; 10 owner records were appended. The bounded detail backlog remains 12,957 accessions; owner backfill has 20 remaining in its bounded queue. The Form 144/Form 4 crosswalk has 32 rows, 13 multi-owner quarantines, 10 ambiguous transaction-reuse quarantines, and zero signal-eligible matches. Artifact [17172384533](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50177127099/artifacts/17172384533) is unexpired (8,732 bytes; SHA-256 `7698d2bc26c19f67258b4c88540bf4d7fbad2960f14ad69f580593618eb92de8`).
- Latest Form 144 [50162359450](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50162359450) and 13F [50162194994](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50162194994) remain successful from the prior capture cycle; no new runs were dispatched. The 13F capture remains metadata-only, with no holdings/XML retrieval or signal eligibility.
- Open PR inventory returned 100 rows; do not claim exhaustive PR enumeration. Open PR #349 remains Draft, exact head `8fd2021675a19081911e487794d2df413b29f979`, with 8 commits ahead / 5 behind `main` and diverged. PR metadata says mergeable=true, but that is not a substitute for synchronization and exact-head CI. Its two successful CI runs (50175451927 and 50175459724) are on the current PR head, each 8/8 offline tests; there are no artifacts. The current main branch advanced after those runs. Do not merge until branch reconciliation and fresh CI. PR #348 remains open/Draft and has not been advanced.
- Branch inventory returned the first 100 branches only; no exhaustive branch cleanup is claimed.

## Phase 786 code review

- Re-read the parser, tests and report on the PR branch. The current implementation correctly rejects timezone-naive clocks, mismatched form/date, missing accession clocks and conflicting duplicate accession rows; it preserves amended accession vintages separately.
- The acceptance index still reads only `filings.recent`; SEC submissions JSON can reference older year-specific history files. Historical accession resolution is therefore incomplete.
- Snapshot writes use exclusive create, but raw and metadata are written as two independent files. A crash between writes can leave a one-sided pair. Add atomic staging/commit semantics or an explicit recovery protocol before retaining live source evidence.
- Additional review risks: validate the companyfacts CIK against the requested/submissions CIK, reject malformed observation containers rather than silently assuming shape, and make sure all raw response metadata needed for reproducibility is captured. These are pre-live hardening items, not reasons to infer bad source data.
- No live SEC CompanyFacts request or raw payload was captured; no operator-authorized User-Agent contact was available. Do not invent contact details. No historical submissions JSONs were retrieved and no CIK-to-security effective-dated identity was established.

## Fresh SEC public-source findings

- SEC EDGAR API documentation currently states that submissions and XBRL JSON APIs are public/no-key and update as filings are disseminated; typical processing delays are under one second for submissions and under one minute for XBRL, with possible longer delays. It also describes year-specific historical submissions files and nightly bulk ZIPs. This supports technical feasibility, not first-consumer timing or complete security identity. [SEC EDGAR APIs](https://www.sec.gov/search-filings/edgar-application-programming-interfaces) (checked 2026-12-18).
- SEC's separate access guidance explicitly states there is **no timestamp indicating when filing content is first available on sec.gov**. Thus `acceptanceDateTime` is an EDGAR acceptance/delivery clock, not a certified first-public-consumer timestamp. A conservative session buffer and first-seen prospective capture remain necessary for any market-availability claim. [SEC Accessing EDGAR Data](https://www.sec.gov/search-filings/edgar-search-assistance/accessing-edgar-data).
- The official SEC 13F data page currently lists coverage July 2013–November 2026 and the Sep–Nov 2026 ZIP (104.09 MB). This verifies that the archive is publicly listed, not that our holdings data have been downloaded, hashed or reconciled. [SEC Form 13F datasets](https://www.sec.gov/data-research/sec-markets-data/form-13f-data-sets).

## Disposition

- Phase 786 remains a source/parser feasibility scaffold only; no live source sample, cross-sectional panel, return calculation, alpha, net economic edge or independent OOS validation.
- Global maturity remains **15.0%**. Infrastructure capture continues to improve, but source/PIT identity and public-availability gates remain incomplete; statistical edge, net economics and independent OOS remain zero.
- Phase 499 remains the controlling MOM120 rejection; Phase 426 is not a fresh holdout; F80 remains optional. Short Flow was not duplicated or assigned a separate progress measure.
- No paid data, vendor contact, account/key, production, portfolio or capital changes.

## Next bounded actions

1. Reconcile PR #349 against the current main tip, then add historical-submissions-file resolution, paired-snapshot crash safety, CIK consistency checks and strict malformed-payload tests.
2. Run exact-head CI after synchronization.
3. Only after those controls, perform a small live SEC capture using an explicitly authorized contact/User-Agent; preserve response bytes, headers, request/receipt times and hashes.
4. Treat acceptance time as an EDGAR clock, not exact public-consumer availability. Establish security-class/listing history and a prospective receipt/session policy before any feature panel or economic test.
5. Continue prioritizing a corrected independent-alpha lab in parallel; do not count this parser work as alpha progress.
