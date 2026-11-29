# Phase 694 — SEC 13F stacked-branch integration gate and source-state reconciliation

**Audit cutoff:** 2026-11-29T00:21:17Z  
**Main HEAD at preflight:** `bd0b7219a7009a35b7d6ff4cd192a76f31c0d70f`  
**Disposition:** no 13F state-machine code is present on `main`; PRs #230 and #262 remain a stacked, deeply divergent research chain. Do not merge either directly into `main`. Current SEC 13F production capture remains metadata-only. No new signal or return test is authorized.

## 1. Repository and Actions preflight

The default branch, latest Actions runs, relevant jobs/logs/artifacts, all branch pages, open PRs, current research state and source workflows were checked before any work.

- Actions runs: **8,435 total**.
- Latest 100: **84 success / 12 failure / 4 cancelled / 0 queued, waiting, requested or in progress**.
- Branches: **427**, enumerated across five pages.
- Open PRs: **86**.
- Main HEAD: `bd0b7219a7009a35b7d6ff4cd192a76f31c0d70f`.
- No workflow was dispatched, rerun, cancelled or duplicated.

## 2. Latest source captures and artifacts

### SEC Form 144

Run [46193932626](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46193932626), created 2026-11-28 21:54:16 UTC, completed successfully. Both `offline-regression` and `live-capture` succeeded; the live SEC Latest Filings capture actually ran.

- Form 144 and 144/A feeds both succeeded.
- 52 feed-observation rows appended; zero new accessions/events/XML resolutions/candidate matches.
- Event ledger: 1,104 accessions.
- Structured detail: 996 accessions / 6,473 rows; 108 event accessions still lack detail.
- Phase 665 join: 908 research-observation-eligible; 392 formal plan-date accessions; 352 bounded plan-date; 40 initial-baseline plan-date without a lower bound.
- Public-availability-certified: 0. Signal-eligible: 0.
- Form 144/Form 4 crosswalk: 18 proposed-sale rows / 16 Form 4 accessions; 96 Form 4 sale rows / 49 groups / 16 split-sale groups; 3 ambiguous groups quarantined; 7 sale accessions missing owner identity; 9 multi-owner accessions quarantined; 2 missing Form 144 acceptance clocks; 0 signal matches.

Artifacts:
- [15283215263 — Form 144 poll](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46193932626/artifacts/15283215263), 11,485 bytes, SHA-256 `ee678ba5d5f6cb03474ce0ca0e1547fb92a777def1ec6e7b1bb05ca1a0eef274`.
- [15282966284 — Phase 665 PIT join](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46193932626/artifacts/15282966284), 1,294 bytes, SHA-256 `658d5599f9e7d50a5b70550350cf7d0dffed7c6c88a32166be7a10dc2d7d8a67`.
- [15282821787 — Phase 687 crosswalk](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46193932626/artifacts/15282821787), 3,657 bytes, SHA-256 `7a6e3084500ca193bacbc250e01b2be18002137ba7d7973401d912c9a6a4643c`.
- [15282836793 — Phase 560 current 10b5-1 refresh](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46193932626/artifacts/15282836793), 1,551 bytes, SHA-256 `5792e4c9e99328871dbe2796dc84f5ec5f3849906262aea88722bfe795769e3f`.
- [15282469698 — Phase 565 post-capture audit](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46193932626/artifacts/15282469698), 1,596 bytes, SHA-256 `07fe545ba13b153671c5b06da06ee2362043efe4c649c38e420cc46e00e21f08`.

### SEC Form 4

Latest natural scheduled run in the reviewed set: [46099559273](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46099559273), created 2026-11-28 02:44:46 UTC. Both jobs succeeded; both Form 4 and Form 4/A feeds passed continuity/completeness gates.

- 156 Form 4 accession events; zero new Form 4/A events.
- Ten bounded detail backfills added 32 transaction rows; ten owner enrichments added 12 owner rows.
- Zero parse errors and zero signal rows.
- Current committed transaction-details file census: 517 rows = 170 filing-header rows + 347 transaction rows.
- Code-P / acquired / non-derivative cohort: 93 rows / 62 accessions / 48 issuer-symbol strings. Direct 54, indirect 39; 87 filing-grain single-owner rows, 6 multi-owner rows quarantined; 13 filing-level Rule 10b5-1 yes and 80 no.
- All 93 remain public-availability-, historical-F80-, economic-event- and signal-ineligible. The static 335-symbol comparison list is not historical F80 membership.

Artifact [15244348107 — Form 4 first-seen](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46099559273/artifacts/15244348107), 6,065 bytes, SHA-256 `02ce6c7b2585954d0f79aac209d939266ed2976a417ebdc63d8eac4b88230605`.

### CFTC, FINRA and SEC 13F

- CFTC TFF [run 46105422375](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46105422375) succeeded. The prospective capture reports no new reports/revisions; 3,043 retained rows; zero historical signal-eligible rows. Only two prospective Russell observations are available in the current state, insufficient for an outcome test.
- FINRA Reg SHO [run 46105917821](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46105917821) predates the rights hold. No post-hold capture or predictive use was performed.
- SEC 13F [run 46084129349](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46084129349) succeeded in both jobs. Four bounded metadata observations were captured; `raw_transaction_rows_persisted=false`; research-observation count 0; signal-eligible count 0. Artifact [15237828087](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46084129349/artifacts/15237828087) is only 864 bytes, SHA-256 `186048628561bbf04e72a092ca2e9ba8e5d23d40c6c02e1c6623a27175f462f0`.

## 3. Material 13F integration finding

PR #230 and PR #262 are not independent patches targeting `main`:

- PR #230 is Draft, base `phase612-xnys-session-knowledge-clock-audit`, head `phase613-sec-13f-legal-dissemination-floor`, 11 commits.
- PR #262 is Draft, base `phase613-sec-13f-legal-dissemination-floor`, head `phase675-13f-latest-report-period-selector`, 8 commits.
- Comparing the Phase 613 branch to current `main`: **137 commits ahead / 789 behind**.
- Comparing the Phase 675 branch to current `main`: **145 commits ahead / 789 behind**.
- The merge-base is `fd9bdca939153a54f235cf4885f24402c289bd64`.
- `research/phase48_sec_13f_asof_amendment_state_machine.py` is absent from `main` (404) but exists on the Phase 675 branch. The branch adds the entire Phase 45–48/605–613 dependency chain as well as the Phase 675 selector.

GitHub's `mergeable=true` on each PR refers to its configured stacked base branch; it does **not** mean the PR is ready to merge into `main`. The Phase 675 selector adds eight synthetic regression cases (22/22 tests passed in run [46092474064](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46092474064)), but no holdings XML was downloaded and no live portfolio reconstruction was performed.

**Decision:** do not merge #230 or #262 directly, do not retarget either PR to main, and do not cherry-pick the selector in isolation. First review and port/rebase the dependency chain in a controlled sequence, then validate against actual holdings XML and report-period amendment histories. Until then, main's 13F line remains metadata-only.

## 4. SEC 13D/G manual sample gate

Phase 616's workflow and collector are present on `main`. The workflow requires `workflow_dispatch` with `run_live_sample=true`; it selects five preregistered quarterly master indexes and 44 headers. The script prefers the `SEC_USER_AGENT` secret and falls back to the established Phase 401 project contact if the secret is absent/invalid. No secret value was read or exposed.

No dispatch endpoint is available through the connected GitHub interface, so the 44-header live sample remains pending. This is a bounded identity/discovery feasibility sample only; even a pass would authorize a historical coverage audit, not an alpha test.

## 5. Research disposition

- No new Smart Money signal promoted.
- No incremental alpha demonstrated.
- No new OOS, bootstrap or LOO result.
- Holdout untouched.
- No vendor contact, quote, paid data or new spend; data spend USD 0.
- FINRA rights hold unchanged.
- `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.
- No universe, parameter, exposure, cost, capital, production or holding-period change.

**Next gates:** (1) one-time manual Phase 616 dispatch for the 44-header sample; (2) controlled review/rebase of the 13F dependency chain; (3) actual 13F holdings XML and amendment-state validation before any institutional-position feature is considered; (4) effective-dated F80 security membership before broad Form 4 backfill or return testing.
