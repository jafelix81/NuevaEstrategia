# Smart Money Research execution audit — 2026-12-18 03:38 UTC

## Preflight and repository state

Read `research/SMART_MONEY_RESEARCH_CONTROL_CENTER.md` first, then `research/SMART_MONEY_RESEARCH_CROSS_CHAT_AUDIT_2026-12-01.md`. Main advanced during the latest Form 4 capture; the live-capture job pushed commit `2f44970b53068e0ced83c14228e02fef4493c98d`. The current Control Center was re-read after that push.

GitHub Actions REST returned 30 latest runs, all completed. Explicit `in_progress` and `queued` queries each returned zero. Coordinator run [50211265965](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50211265965) completed successfully; its `inspect-active-work` job observed zero other active/queued runs and dispatched nothing. No workflow was dispatched and Short Flow was not duplicated. The current inventory response includes 100 open PRs and 100 branch names only; it is not exhaustive.

## Latest prospective capture evidence

- **Form 4 — run 50209413522:** both `offline-regression` and `live-capture` jobs succeeded. The live capture pushed append-only ledger updates to main (commit above) and uploaded artifact [17188491294](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50209413522/artifacts/17188491294), 8,714 bytes, SHA-256 `cf33858f0fe254063ea38fdda37f3d90bddd60d68cbf7eb30c6b376917e1ed1c`. The preceding audit's counts remain: 276 canonical event observations/new event rows, 566 accession/entity observations, 273 bounded metadata rows, 286 same-feed and two cross-feed duplicate occurrences retained in the observation audit; no exact entity-key/observation duplicates or issuer identity conflicts. Ten structured accessions were parsed; 39 transaction detail rows and 39 footnote references were appended. 13,220 detail accessions and 20 owner identities remain pending. Research-observation and signal eligibility remain zero. Crosswalk remains descriptive only: 32 proposed-sale rows across 29 Form 4 accessions, 13 multi-owner and six no-single-owner cases quarantined, 10 ambiguous transaction-reuse cases; zero eligible matches.
- **Form 144 — run 50197517021:** both jobs succeeded. 3,519 accessions reconciled; 3,327 research-observation-eligible; 1,433 have both formal plan date and research eligibility; 92 acceptance reconciliations added in the run; 50 malformed/missing first-seen intervals remain quarantined. Public availability certified = 0; signal eligible = 0.
- **13F — run 50197282115:** both jobs succeeded; four feed snapshots completed, 20 metadata observations, zero new accessions, zero eligible rows. No holdings/XML were downloaded. Artifact 17183535180 remains unexpired.
- **CFTC TFF — run 50202083866:** its single job passed 17/17 offline tests. The capture found no new reports/revisions relative to the current four-contract snapshot (3,059 rows: ES 857, NQ 857, YM 857, Russell 488); no state changes, no historical signal-eligible rows, and `ALPHA_TEST=NOT_AUTHORIZED`. Artifact [17184159194](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50202083866/artifacts/17184159194), 1,108 bytes, was uploaded with ZIP SHA-256 `e20384e3d4d7d40fa9720588b95a10c8214bdfeffc4fbe7e97818eccd922788c`.

## Material CFTC source-regime change

The CFTC's official December 14, 2026 announcement confirms that **all existing COT report families, including Traders in Financial Futures (TFF), moved to twice-weekly publication beginning December 16, 2026**. Monday positions are released Wednesday at 3:30 p.m. ET; Wednesday positions are released Friday at 3:30 p.m. ET. The official schedule lists the December 16 and 18 release dates. This changes the observation cadence and the correct feature specification, not the evidentiary status of any signal.

The existing Phase 384 workflow already polls every weekday after the release window (`25 22 * * 1-5` UTC), so no second workflow or schedule duplication is needed. The existing capture code identifies semiweekly report-date gaps (2–5 days) but intentionally requires 6–8 day gaps for weekly 4-report/52-report features; those weekly features therefore remain suppressed under the new cadence. This is the correct fail-closed behavior until a separate semiweekly feature definition, warm-up length, and prospective validation protocol are preregistered. The CFTC release on December 18, which should cover positions through December 16, was not yet due at the time of this audit; the latest stored report date remains December 14. No claim is made that the next report was missed.

Official sources:
- [CFTC launch announcement, Dec. 14, 2026](https://www.cftc.gov/PressRoom/PressReleases/9336-26)
- [CFTC release schedule](https://www.cftc.gov/MarketReports/CommitmentsofTraders/ReleaseSchedule/index.htm)
- [CFTC TFF/COT descriptions and classification caveats](https://www.cftc.gov/MarketReports/CommitmentsofTraders/index.htm)

CFTC cautions that trader classifications are based on predominant business purpose and does not publish the individual reasons for positions. These aggregates remain hypotheses about positioning, not evidence of informed directional intent.

## Phase 786 / PR #349

PR #349 remains open Draft, head `8fd2021675a19081911e487794d2df413b29f979`, eight commits ahead and 15 behind main, diverged from merge base `d9bfa650ad25428fd51c8d3e5c37e1f44c329ba5`. Exact-head push and pull_request CI runs 50175451927 and 50175459724 each passed 8/8 offline tests, but predate subsequent main commits. No merge was attempted.

Code review reconfirmed that the parser only resolves `filings.recent`, not referenced historical submissions JSON files. The raw/metadata snapshot pair is created in separate exclusive writes; interruption after the raw write leaves an orphan and retry is not self-healing. The pilot also lacks a live SEC payload and effective-dated CIK-to-security identity coverage. No live request was made because no operator-authorized SEC User-Agent contact was available.

## Research disposition

- Global maturity remains **15.0%**. The CFTC schedule change improves source cadence and prospective capture opportunity, but creates no new alpha observation and does not change any scoring gate.
- No incremental statistical edge, net economic edge, or independent chronological OOS evidence was demonstrated.
- Phase 499 remains the controlling MOM120 rejection; Phase 426 is not a fresh holdout. Phase 29's cost/PIT defects and the Phase 775–777 harness-only status remain unchanged. F80 remains optional.
- No paid data, accounts/keys, vendor contact, strategy, production, portfolio or capital changes. Short Flow was not run or duplicated.

## Next bounded actions

1. Let the existing weekday CFTC poll observe the December 18 report; verify report date, first receipt, row hashes and per-contract completeness. Do not infer a missed report from the pre-release snapshot.
2. Design a separately preregistered semiweekly CFTC feature clock/warm-up before using any twice-weekly changes; retain current weekly features as suppressed until that design is tested prospectively.
3. Reconcile PR #349 against current main and repair historical submissions resolution plus crash-safe/self-healing snapshot pairs; rerun CI on the reconciled exact head. No SEC live request until an authorized contact string is available.
4. Keep independent-alpha research blocked from stock return testing until a lawful, survivor-aware PIT price/identity/terminal-return panel is admitted.
