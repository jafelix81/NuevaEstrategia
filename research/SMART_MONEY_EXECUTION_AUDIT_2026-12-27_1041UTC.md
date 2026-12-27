# Smart Money Research execution audit — 2026-12-27 10:41 UTC

## Executive result

A documentation recheck corrected the Phase 790 Market History prerequisite. The exact-count endpoint is documented as free/unbilled, but an unauthenticated live request returned HTTP 401. No bars or paid data were consumed. The collector and workflow on PR #356 were updated to use exact per-instrument daily-bar counts and the `MARKET_HISTORY_KEY` Actions secret.

## Phase 790 — exact daily-bar census

- Current API reference lists `GET /v1/universe` as **Free**, with `bars=1` enabling exact per-instrument counts and dropping instruments with no bar in the requested window; counted pages are capped at 1,000. Source: https://getmarkethistory.com/docs/api/reference (endpoint table, lines 157–158).
- The separate `/query/v1/exports` workflow is authenticated and billed by returned bars; it is not the route used by the census. Source: https://getmarkethistory.com/docs/exports/.
- Live run 52096316763 added `bars=1` and limit 1,000 but returned HTTP 401 because no Authorization header was sent. The failure was verified from job 161086656867 logs. No artifact was produced.
- Corrected PR #356 collector to: send Bearer `MARKET_HISTORY_KEY`; use `bars=1`; page at 1,000; require a positive integer `bars` count on every returned instrument; record per-page counts and total daily bars; retain raw response bytes, headers, UTC request/receipt bounds and SHA-256. It still downloads no price bars.
- Updated the workflow to map `secrets.MARKET_HISTORY_KEY` into the collector. Commit: `3d92f323c92b435078bbd27e5e81bb3dd621c794`.
- New run 52096395838 is in progress at audit time. Do not start another run. It cannot authenticate unless the repository secret exists.
- Human prerequisite: create a free Market History account/key and add repository Actions secret `MARKET_HISTORY_KEY`. The count endpoint is unbilled; no paid bars, export, subscription or vendor purchase is authorized or required. If the key is not configured, the current run will fail authentication; wait for the secret before another attempt.
- Prior Phase 790 run 51654814043 succeeded with 20,866 catalogue rows, but omitted `bars=1`; it remains a catalogue/identity census only, not a verified daily-bar universe.

## Latest relevant research workflows checked

- Form 144 run 52070007941: offline and live jobs succeeded; seven artifacts are unexpired. Log confirms the descriptive Form 144/Form 4 crosswalk has 44 proposed-sale rows and zero unresolved acceptance-clock rows; the run's committed ledger summary reports no newly eligible signal. No strategy implication.
- Form 4 run 51888017916: offline and live jobs succeeded; the crosswalk summary retains 41 matched Form 4 accessions, 21 multi-owner accessions quarantined, and zero signal-eligible matches. Historical F80 membership is not verified.
- 13F run 51885182806: offline and live jobs succeeded; four feed snapshots completed, no holdings downloaded, research-observation eligibility 0 and signal eligibility 0.
- CFTC TFF run 51883785551: capture/tests succeeded; 3,067 rows, zero historically signal-eligible rows.
- ETFIQ run 51915491805: both jobs succeeded; artifact 17899805723 retained. The latest prospective capture reports `signal_eligible=true`, total signal records 2, flow as-of 2026-12-23, first received 2026-12-26 07:28:28Z, one completed XNYS session old, 1,166 valid ETFs, positive-flow breadth 18.782%, SPY 20-session momentum +2.507%, candidate SH vs comparator SPY. Entry 2026-12-28 / exit 2026-12-29 is still future at this audit; no outcome or alpha result yet. The only completed trade remains the shared SH/SH outcome with zero paired excess.
- Phase 775–777 remains an offline validation harness; no admissible PIT price/terminal-return panel or economic candidate result. Phase 499 remains the controlling MOM120 rejection; Phase 426 is not a fresh holdout.

## Repository inspection and scope

- Re-read the canonical Control Center and 2026-12-01 cross-chat audit before work.
- Inspected PR #356 metadata, diff, comments, branch collector/workflow, and latest Phase 790 job/log/artifact state. PR #356 remains draft and unmerged.
- Inspected current relevant workflow jobs, logs and artifacts listed above. The connector does not expose a repository-wide latest-runs listing; per-commit run lookups were used, so no claim is made about a complete global run inventory.
- No Short Flow monitor was run or duplicated; no unverified Short Flow finding was integrated.
- No PR merged, no production strategy/capital/exposure change, no paid data spend.

## Global maturity

**15.0%, unchanged.** Infrastructure/source discovery advanced, but the exact-count census is awaiting authenticated execution. No source/PIT admission, statistical alpha, net economic edge, or independent OOS gate changed. No score increase is warranted.

- Follow-up after workflow completion: run 52096395838 failed fast with the explicit message `MARKET_HISTORY_KEY secret is required; the endpoint is unbilled but authenticated`. This confirms the repository secret is not configured/available to this workflow. No API request or bars were made in that attempt. The corrected collector is now waiting on the human secret prerequisite; do not rerun until it is configured.
