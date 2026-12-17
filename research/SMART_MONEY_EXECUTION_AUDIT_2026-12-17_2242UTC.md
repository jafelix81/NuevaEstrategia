# Smart Money Research execution audit — 2026-12-17 22:42 UTC

## Coordination and repository state

- Read the canonical Control Center first, then the 2026-12-01 cross-chat audit.
- Repository default branch is `main`; the Control Center was unchanged at the start of this run.
- Fresh repository-wide Actions queries returned zero `in_progress` and zero `queued` runs at the final check. The latest 100-run inventory was inspected; no duplicate SEC capture or Short Flow workflow was dispatched.
- Latest coordinator dry run [50143639660](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50143639660) passed and its job log explicitly recorded zero other active/queued workflows and zero dispatches.
- Latest Form 144 [50162359450](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50162359450): both jobs passed. The post-capture ledger contains 3,427 accessions / 22,049 structured rows; 3,235 are research-observation eligible and 1,384 have both a formal plan date and research-observation eligibility. Acceptance reconciliation covers all 3,427 accessions, recovers 350 timestamps and leaves zero unresolved/conflicting acceptance rows. Public-availability-certified = 0; signal-eligible = 0. The descriptive Form 144/Form 4 crosswalk remains 31 proposed-sale matches and zero eligible matches. Seven artifacts are unexpired; artifact ZIP hashes match their upload logs.
- Latest 13F [50162194994](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50162194994): both jobs passed. Four feeds completed; seven new accession metadata rows (one HR, six HR/A) were observed. Metadata-observation eligible = 7; research-observation eligible = 0; public availability certified = false; signal eligible = 0. No filing XML/text or holdings rows were downloaded. Artifact 17165303682 remains unexpired and its digest matches the upload log.
- Latest Form 4 remains [50133662906](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50133662906), both jobs passed, 92 offline tests; no newer Form 4 run was in the latest 100-run inventory.
- PR #348 remains Draft/open. Its current head is unchanged; prior audit's 10-ahead / 31-behind divergence and absence of exact-head CI remain blockers. Do not merge based only on PR metadata's mergeable flag.
- Branch and open-PR inventories were read (first 100 entries each); these are paged inventories, not claimed exhaustive totals.
- Short Flow was not executed or duplicated.

## Phase 786 — SEC CompanyFacts accession-clock PIT feasibility

Created draft [PR #349](https://github.com/jafelix81/NuevaEstrategia/pull/349), branch `phase786-sec-companyfacts-pit-feasibility`, currently 8 commits ahead / 0 behind `main`, mergeable and still Draft.

Files added:
- `research/phase786_sec_companyfacts_pit.py`
- `research/test_phase786_sec_companyfacts_pit.py`
- `research/PHASE786_SEC_COMPANYFACTS_PIT_FEASIBILITY_2026-12-17.md`
- `.github/workflows/phase786_sec_companyfacts_pit.yml`

The parser requires an exact accession join to a timezone-aware `acceptanceDateTime` from SEC submissions metadata and checks form and filing date. It does not infer availability from period end or filing date. Original and amended accessions remain separate vintages; unmatched/conflicting facts are quarantined. The snapshot writer stores exact response bytes, headers, receipt time and SHA-256 with overwrite refusal. The sequential SEC fetch helper is restricted to `data.sec.gov` and requires an operator-supplied User-Agent with contact email.

The first CI attempts exposed fixture syntax and accession-regex defects. Both were corrected; exact current head `8fd2021675a19081911e487794d2df413b29f979` passed 8/8 offline tests in push run [50175451927](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50175451927) and pull_request run [50175459724](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50175459724). No live endpoint request was made: this run did not have an explicitly supplied operator contact to place in the SEC User-Agent. No raw SEC response payload was captured. The current parser covers `filings.recent`; historical submissions JSON files beyond that bounded window are not yet fetched automatically.

SEC's official documentation confirms that CompanyFacts and submissions APIs are public, require no API key, and update as filings are disseminated. CompanyFacts aggregates non-custom taxonomies and entity-wide facts; company-specific extensions and segment/footnote detail are not comprehensively represented. [SEC EDGAR APIs](https://www.sec.gov/search-filings/edgar-application-programming-interfaces).

## Scientific disposition

- Keep global maturity at **15.0%**. Phase 786 is a source-feasibility/parser scaffold only; it does not change statistical edge, net economics or independent chronological OOS.
- CompanyFacts is not admitted as a research panel or signal source. CIK is not a security identifier; effective-dated security/listing mapping, delisted issuer coverage, broad cross-sectional coverage, historical submissions metadata and market-session availability policy remain open.
- No backtest, alpha claim, strategy/portfolio/production change, paid data, account/key, vendor contact or purchase.
- Phase 499 remains the controlling MOM120 standalone rejection; Phase 426 is not a fresh holdout; F80 remains optional.
- Next concrete gate: add a bounded historical-submissions resolver and run a reviewed small live SEC capture using an operator-authorized contact string, then audit CIK/security identity and coverage before feature design. Do not broaden to a full universe or calculate returns yet.
