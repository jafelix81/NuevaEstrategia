# Smart Money Research — execution audit

**Timestamp:** 2026-12-27 05:38 UTC  
**Repository:** jafelix81/NuevaEstrategia  
**Disposition:** no new alpha evidence; one current documentation conflict recorded.

## Actions and repository inspection

- Read the canonical Control Center and the 2026-12-01 cross-chat audit before acting.
- Inspected the latest 30 repository Actions runs. The newest was coordinator dry-run [52062618888](https://github.com/jafelix81/NuevaEstrategia/actions/runs/52062618888), completed successfully at 05:26 UTC. Its decoded job log explicitly reports zero other queued/in-progress runs, zero research dispatches and zero vendor/data requests.
- Inspected jobs, logs and artifacts for coordinator 52062618888; Form 144 52029394956; ETFIQ 51915491805; Form 4 51888017916; 13F 51885182806; and CFTC 51883785551. All listed jobs completed successfully. Form 144 retained seven unexpired artifacts; ETFIQ one; Form 4 one; 13F one; CFTC one; coordinator none.
- Latest Form 144 capture reports no new accessions on either feed. Cumulative ledger remains 3,909 structured accessions / 14,777 sale-detail rows; acceptance reconciliation covers 3,909/3,909, with 350 timestamps recovered and zero unresolved. Public availability certified = 0; signal eligible = 0. Crosswalk remains 44 proposed-sale rows / 41 Form 4 accessions, descriptive only.
- ETFIQ latest live evidence remains run 51915491805. Two prospective signals exist, one completed outcome; the second SH-vs-SPY-momentum signal has entry/exit scheduled for 2026-12-28/29 and has no outcome yet. No new ETFIQ capture or outcome is available in this run. Do not duplicate the monitor/workflow.
- Inspected all 107 open PRs (100 + 7) and 200 branches across two pages. Relevant open drafts include #356 (Phase 790), #354 (Phase 789), #351 (ETFIQ legacy branch), #349 (CompanyFacts), #348 (Phase 785), and the older 13F stack. No PR or branch was changed or merged.

## New Market History documentation conflict

Current official pages disagree about authentication for the exact-count universe mode:

- API reference, checked 2026-12-27, lists GET /v1/universe with bars=1 as **Free** and lists the bars parameter in the endpoint description: [API reference](https://getmarkethistory.com/docs/api/reference), lines 157–158.
- Exports guide says the same bars=1 count needs an account/key and returns HTTP 401 without one: [Exports — Universes](https://getmarkethistory.com/docs/exports), lines 257–258.

The mode is distinct from a bars export: it counts bars and returns per-instrument counts/estimated export charges; it does not itself return price bars. The exact live no-key request could not be verified in this run (the public web fetch could not access the API endpoint). Therefore the prior statement that a free key is definitely required remains **unresolved**, not confirmed. Do not request a key from the user solely on the basis of the older guide; first resolve this documentation contradiction with a direct no-key endpoint test or authoritative provider clarification. No billed /query/ route, export creation, account, API key, or purchase was attempted.

## Research disposition

- Phase 790 remains a catalogue census only; its 20,866 rows do not certify daily-bar counts because the collector omitted bars=1.
- Market History remains conditional, not admitted as a complete survivor-free strict-PIT panel. Preserve raw bars, receipt clocks, correction vintages, corporate-action vintages and gap flags if a pilot is later authorized.
- Phase 775–777 remains deterministic harness validation only; no admissible price panel or economic test was produced.
- Phase 499 remains the controlling MOM120 standalone rejection; Phase 426 is not a fresh holdout; F80 remains optional.
- No verified Short Flow finding was integrated. No strategy, production, capital, or exposure change; paid-data spend USD 0.

**Global maturity remains 15.0%.** No source/PIT, statistical-edge, net-economic-edge, or independent chronological OOS gate changed.
