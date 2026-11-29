# Smart Money Research state addendum — Phase 694

**Audit cutoff:** 2026-11-29 00:21 UTC  
**Main HEAD:** `bd0b7219a7009a35b7d6ff4cd192a76f31c0d70f`  
**Full report:** [Phase 694 — SEC 13F stacked-branch integration gate](PHASE694_SEC_13F_STACK_INTEGRATION_AND_SOURCE_STATE_AUDIT_2026-11-29.md)

- Rechecked all 8,435 Actions runs (latest 100: 84 success / 12 failure / 4 cancelled / 0 active/queued), all 427 branch pages and 86 open PRs. No duplicate dispatch/rerun.
- Latest Form 144 run [46193932626] succeeded in both offline and live jobs; 52 feed observations, no new accessions; 1,104 event accessions, 996 structured accessions / 6,473 rows, 108 pending, zero public-availability-certified and zero signal-eligible. Five artifacts were inventoried with sizes and SHA-256 digests.
- Latest natural Form 4 run [46099559273] succeeded in both jobs; 156 new accession events, 32 detail rows and 12 owner rows appended; current ledger 170 filing headers / 347 transaction rows. The 93 code-P/acquired/non-derivative rows remain signal-ineligible.
- CFTC [46105422375] retained 3,043 rows with no new report/revision; two prospective Russell observations are insufficient for an outcome test. FINRA run [46105917821] predates the rights hold. SEC 13F [46084129349] added four metadata observations but persisted zero raw transaction rows; artifact is 864 bytes.
- **13F stack gate:** PR #230 is based on Phase 612; PR #262 is based on Phase 613. Phase 613 is 137 ahead / 789 behind main; Phase 675 is 145 ahead / 789 behind main. The Phase 48 state machine is absent from main. Phase 675's eight added cases are synthetic; 22/22 tests pass but no holdings XML was downloaded. Do not merge either PR directly to main or cherry-pick the selector alone.
- **13D/G:** Phase 616's workflow remains on main; the 44-header global-index sample still needs a manual `workflow_dispatch` with `run_live_sample=true`. The connected GitHub interface cannot dispatch it.
- No signals promoted, no incremental alpha, no new OOS/bootstrap/LOO, no holdout use, no vendor contact or paid data. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen; spend USD 0.
