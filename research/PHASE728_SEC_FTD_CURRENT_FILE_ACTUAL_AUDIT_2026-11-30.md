# Phase 728 — SEC FTD current-file actual-source audit

**Date:** 2026-11-30  
**Base:** `main` at `18d352b5826fe84a909f5c7b40f8fbc5f8e7ccfd`  
**Disposition:** bounded two-file download completed; initial parser quarantined valid SEC source-format conventions; Phase 729 correction pending offline validation.

## 1. Actions and research preflight

Before starting, checked current Actions runs, jobs, artifacts, branches, open PRs, and the latest research files.

- No workflow was in progress or queued.
- Phase 727 / PR #293 had merged into `main`; the latest mainline Form 144 acceptance reconciliation is complete.
- Latest CFTC TFF prospective capture: [Run 46105422375](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46105422375), created 2026-11-28 03:59 UTC. The single job succeeded; artifact [15246818963](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46105422375/artifacts/15246818963) was inspected.
- CFTC artifact disposition: `NO_NEW_REPORTS_OR_REVISIONS_NO_STATE_CHANGE`. The latest report date remained 2026-11-17; the archive held 3,043 rows (853 each for DJIA $5, E-mini S&P 500 and Nasdaq Mini; 484 Russell E-mini). The weekly gaps were at most eight days. This does not add a new prospective outcome observation or change the CFTC feature gate.
- The canonical Phase 43 FTD workflow on main still used a generic placeholder User-Agent and tested `202609b`; Phase 564 had already verified that October 2026 `cnsfails202610a.zip` and `cnsfails202610b.zip` were listed by SEC.
- No SEC FTD request was made during preflight. The live request is deliberately deferred until the PR's offline tests pass and the report-triggered main push runs the existing canonical workflow.

## 2. Why SEC FTD remains worth a bounded parser test

FTD is a distinct public source from FINRA short-sale volume and short interest. It measures aggregate fails outstanding in NSCC's Continuous Net Settlement system. It is a settlement-friction / fails-balance hypothesis, not participant-level positioning or directional Smart Money.

The SEC's documented semantics constrain interpretation:

- A settlement-date quantity is an aggregate balance, not a daily flow of new fails.
- The balance includes prior outstanding fails, new fails and fails that settle on the date.
- Fails can arise from long or short sales; they are not proof of naked short selling.
- Since July 2009, the SEC publishes two files per month. First-half files are available at month-end; second-half files are available around the 15th of the following month. The SEC does not guarantee an exact posting date.
- Before 2008-09-16, only balances of at least 10,000 shares were included. This is a structural measurement break and is outside the 2018/2026 parser sample.

The current sample remains the existing bounded two-file design:

1. `cnsfails201801a.zip` — mature historical format.
2. `cnsfails202610b.zip` — current October 2026 format.

No full-history backfill is authorized by this phase.

## 3. Transport correction

The previous Phase 43 workflow sent the generic header `NuevaEstrategia research contact`. The new workflow reuses the established Phase 616 `configure_user_agent()` resolver:

1. Prefer a valid `SEC_USER_AGENT` Actions secret.
2. If missing or placeholder-like, use the existing Phase 401 project contact already validated in prior SEC workflows.
3. Fail closed before the first request if both are invalid.

The value is never printed or persisted. This avoids a new credential, hardcoded contact, or user intervention.

## 4. Parser and integrity gate

New module: `research/phase728_sec_ftd_actual_file_audit.py`  
New tests: `research/test_phase728_sec_ftd_actual_file_audit.py`

The live artifact will preserve the two raw ZIP files and an anonymized JSON summary. The parser records:

- requested/final URL, HTTP status, Content-Type, ETag, Last-Modified, Content-Length, bytes and SHA-256;
- ZIP member count/path, uncompressed bytes and SHA-256;
- exact six-column pipe-delimited schema;
- valid row count, settlement-date range and ordering;
- invalid date/quantity/price rows, negative quantities and nonpositive prices;
- missing CUSIP/ticker counts, unique CUSIPs/symbols and CUSIP-length distribution;
- exact duplicate rows and duplicate settlement-date/CUSIP keys.

No rows are deduplicated, aggregated, or converted into zeros. Duplicate economic keys trigger quarantine rather than silent repair. Missing tickers with usable CUSIPs remain visible; identity is not inferred.

## 5. Workflow design

The canonical `.github/workflows/phase43_sec_ftd_actual_file_audit.yml` is updated rather than adding a duplicate workflow.

- Pull-request event: offline parser and resolver regressions only; no SEC request.
- Merge push to main that updates the Phase 43 report: one bounded live two-file sample.
- Manual dispatch: requires explicit `run_live_audit=true`.
- Raw files and summary are uploaded even if the live parser gate fails, so failures remain inspectable.

## 8. Initial live result and parser correction

After merge, [Run 46338375246](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46338375246) successfully downloaded both SEC ZIPs with HTTP 200 and uploaded [artifact 15341142298](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46338375246/artifacts/15341142298). The parser correctly found no duplicate settlement-date/CUSIP keys or exact duplicate rows, but quarantined the files because it incorrectly treated the SEC literal `.` in PRICE as an invalid number and the two official trailer lines as malformed rows.

Raw-file inspection established the actual format:

| File | Data rows | Missing PRICE marker `.` | Trailer count | Trailer total quantity |
|---|---:|---:|---:|---:|
| 2018A | 43,567 | 650 | 43,567 | 1,225,418,614 |
| 2026-10B | 63,157 | 412 | 63,157 | 2,664,792,363 |

Both trailer counts and total quantities match the raw data exactly. Both files have zero exact duplicate rows and zero duplicate settlement-date/CUSIP keys. All nonblank CUSIPs are nine characters; 2026-10B has one missing ticker and no missing CUSIP.

Phase 729 updates the parser to preserve `PRICE='.'` as missing (never zero), parse both trailer records, and reconcile the trailer count and total quantity. The same two files will be retried only after the offline regression passes. No additional source files or history are being downloaded.


## 6. What a pass would and would not establish

A successful sample would establish only that two actual SEC ZIP files can be retrieved with the shared User-Agent resolver and parsed with reproducible hashes/schema/type checks.

It would **not** establish:

- historical active/listed universe coverage;
- effective-dated CUSIP/security-class identity;
- historical F80 membership;
- exact historical SEC publication timestamps;
- a zero-vs-missing rule for securities outside a validated active universe;
- that FTD is short-sale flow, institutional activity, or directional informed trading;
- any return predictability or incremental alpha.

The existing Phase 44 fixed-335 overlap percentages remain diagnostics against a static snapshot, not historical active-universe coverage.

## 7. Next gate

If the two-file parser passes, continue only with an effective-dated CUSIP/security identity and active-universe audit. Preserve the distinction between inactive, active-with-zero, active-with-observed-FTD and identity-unresolved. Use the conservative file-availability convention only as a sensitivity; prospective first-seen capture is preferable. If duplicate grain, schema drift, or source retrieval is unreliable, quarantine the affected file and do not backfill.

No return/event study, alpha, OOS, bootstrap, LOO or holdout test in Phase 728. No vendor contact or purchase; USD 0. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.

## Phase 729 final outcome

The parser correction passed 38 offline tests and the same 2018A / 2026-10B sample passed the live actual-file gate in [Run 46338820516](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46338820516). Final raw-file summary and ZIPs are in [artifact 15340808939](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46338820516/artifacts/15340808939). The SEC dot-price marker remains missing (never zero); both trailer counts and total quantities match; no exact duplicate rows or duplicate settlement-date/CUSIP keys were found. This is parser integrity only, not a historical PIT or alpha result.
