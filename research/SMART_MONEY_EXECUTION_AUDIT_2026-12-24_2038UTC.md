# Smart Money Research execution audit — 2026-12-24 20:38 America/Hermosillo

## Scope and control
Read `research/SMART_MONEY_RESEARCH_CONTROL_CENTER.md` first and reviewed `research/SMART_MONEY_RESEARCH_CROSS_CHAT_AUDIT_2026-12-01.md` before acting. The control-center global maturity estimate remains **15.0%**; no gate changed. No Short Flow work was duplicated.

## Current Actions audit
Latest repository-wide Actions inventory was fetched at 2026-12-25 03:38Z (20 most recent runs). No run was queued or in progress. Relevant scheduled captures completed successfully:

- **Form 144**, run [51716735409](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51716735409): both offline-regression and live-capture jobs succeeded. Post-capture event ledger: 3,909 accessions; all 3,909 acceptance reconciliations joined, 350 previously missing acceptance timestamps recovered, zero unresolved acceptance records, zero conflicts. Public-availability-certified accessions = 0; signal-eligible accessions = 0. Descriptive Form 144/Form 4 crosswalk remains explicitly non-signal; zero signal-eligible matches. The capture committed append-only metadata to main.
- **Form 4**, run [51714942066](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51714942066): both jobs succeeded; 92 offline regression tests passed. No new accessions were observed in this poll; research-observation-eligible = 0 and signal-eligible = 0.
- **CFTC TFF**, run [51710945957](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51710945957): 17 offline tests passed; no historical rows were signal-eligible.
- **SEC 13F**, run [51704606737](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51704606737): 37 offline tests passed. Two metadata-only accessions were observed in one complete feed; other feeds had no new accessions. Research-observation-eligible = 0 and signal-eligible = 0.
- The latest coordinator dry run [51703447774](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51703447774) completed. No overlapping run was started.

Phase 790 full-census run [51654814043](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51654814043) was independently rechecked: its only job completed successfully; the two-page traversal returned 20,000 + 866 records, 20,866 unique symbol IDs/keys, zero duplicate IDs/keys and zero rows missing identity/history span. The raw-page artifact is [17796585902](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51654814043/artifacts/17796585902). This establishes a dated catalogue census for instruments with at least one daily bar in the requested window, not a complete provider universe guarantee, PIT price panel, or terminal delisting-return coverage.

## Material source-feasibility clarification
Rechecked current [Market History API reference](https://getmarkethistory.com/docs/api/reference), [US equities guide](https://getmarkethistory.com/docs/guides/historical-stock-market-data), [exports guide](https://getmarkethistory.com/docs/exports/), and [reliability documentation](https://getmarkethistory.com/docs/reliability/).

- The provider says `stocks/us` stores consolidated one-minute OHLCV from January 2016 and currently has broad instrument coverage, including delisted names.
- The no-key `/api/v1/universe` endpoint can enumerate a requested historical window and page the catalogue. It does **not** return historical price bars.
- The no-key daily-bars route is a limited recent preview (newest 100 daily bars); historical/bulk bar pulls use the authenticated `/query/v1` route, billed per returned bar. The `universe?bars=1` exact per-instrument cost count also requires an account/key.
- The corrections log is free and records when stored history was revised, but it is a change log, not a complete set of immutable historical price vintages. Provider documentation explicitly says corrections can add, replace or withdraw previously served bars. A modern download of revised history therefore cannot be treated as what was known historically without a replayable initial-vintage archive.
- The 2026-12-12 changelog also documents additions of delisted companies and duplicate-key handling. Thus even the current catalogue is subject to provider backfill and should not be described as a certified complete historical security master.

**Disposition:** Market History is admitted only as a public catalogue/metadata feasibility source and a prospective capture candidate. It is **not admitted** as the historical price/terminal-return panel for the corrected independent-alpha lab under the current USD 0 / no-vendor-purchase authorization. Do not query billed routes, create an account, or incur charges. No request for paid access is made here.

## Open PR / branch disposition
- PR [#356](https://github.com/jafelix81/NuevaEstrategia/pull/356) remains draft. Phase 790's two-page census job and artifact are verified; no merge is needed to use its findings. Its stated scope is catalogue census only.
- PR [#354](https://github.com/jafelix81/NuevaEstrategia/pull/354) remains draft; Phase 789 is endpoint smoke testing only.
- PR [#351](https://github.com/jafelix81/NuevaEstrategia/pull/351) remains draft and not on default branch. Its own evidence says the Phase 787 ETFIQ schedule has not been collecting prospectively because scheduled workflows run only from the default branch. Do not treat its one observed signal as a completed outcome or historical backtest.
- PRs #339–#341 remain the corrected independent-alpha harness stack; they are implementation controls, not performance evidence. Phase 499 remains the controlling MOM120 rejection; Phase 426 is not a fresh holdout.

## Research consequence / next gate
The no-cost Market History path has resolved catalogue identity feasibility but not the critical price-history gate. Stop further catalogue-only phases. Next work should be a concrete, bounded no-cost economic test only if an already-authorized source provides both (a) lawful price/total-return outcomes including delisted terminal proceeds and (b) immutable/ex-ante vintages. Otherwise keep the independent-alpha candidates marked NOT TESTED and use only genuinely prospective sources as prospective studies. A paid price archive would require explicit user authorization before any account, quote, or purchase.

No strategy, exposure, benchmark, F80, or production change. No paid data/vendor spend. No alpha, net economic edge, bootstrap/LOO, or independent OOS evidence was generated in this run.
