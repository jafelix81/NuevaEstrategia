# Smart Money execution audit — 2026-12-23 10:38 UTC

## Scope and current repository state
Read the canonical Control Center and cross-chat audit before work. Queried the latest 30 repository Actions runs and explicit repository-wide in-progress and queued filters: all 30 listed runs were completed; zero active and zero queued runs. The newest run is coordinator dry-run [51288644412](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51288644412); its job [158433922344](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51288644412/job/158433922344) confirmed zero other active/queued workflows and dispatched zero research workflows. No overlapping workflow was started.

Inspected the first 100 open PRs, first 100 branches and second branch page; these are page-limited listings, not a full historical census. Open PR #351 (Phase 787 activation), #349 (CompanyFacts PIT feasibility), #348 (Market History pilot), #339 (Phase 775 gates) and stacked 13F drafts remain open/draft as applicable. PR #351 is still stale/divergent and its earlier claim that Phase 787 was absent from main is superseded: the scheduled workflow is on main and has run. No PR or branch mutation was made.

## Newest economic experiment: Phase 787
Scheduled run [51275797467](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51275797467), main, completed successfully. Offline job [158391230884] passed 17/17 tests. Live job [158391400823] recorded:
- 1,192 valid Stocks ETF rows;
- positive-flow breadth 19.7987%;
- one completed outcome in the ledger;
- current capture marked signal-ineligible because flow age exceeded the one-completed-session gate;
- artifact [17637708621](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51275797467/artifacts/17637708621), 910,101 bytes, SHA-256 `fc158eed6c6dff498a2d138af71e6b4faadee0d88f399a421de09f16ad8370ec`;
- append-only evidence commit [6c6286e](https://github.com/jafelix81/NuevaEstrategia/commit/6c6286e79aa057ef413e2ea90096d2dbe610dde4).

The only completed outcome remains candidate = 20-session momentum comparator = SH, -0.5587% gross / -0.7587% net at 10 bps per side; SPY reference +0.5623% gross / +0.3623% net. Thus the candidate has not shown incremental selection and n=1 is descriptive only. The new flow capture was not eligible and cannot be counted as a second signal/outcome. Do not infer alpha or alter the frozen rule.

## SEC/CFTC capture status
- Form 4 run [51274585801](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51274585801): both jobs successful; latest structured-detail step parsed 10 accessions / 36 detail rows with zero parse errors; 37 proposed-sale matches, 19 accessions without single-owner identity, 16 multi-owner quarantines and zero signal-eligible matches. Artifact [17637268133](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51274585801/artifacts/17637268133), SHA-256 `89057ebf4c5b3b5b012de27fe61cc2443ddf5f0a361a1e27967ea3f52c5a260f`.
- 13F run [51266944903](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51266944903): both jobs successful; 27 accession observations, zero new accessions, no holdings/XML downloaded, zero research/signal eligibility. 13F-NT/A prior watermark remains absent. Artifact [17635420888](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51266944903/artifacts/17635420888), SHA-256 `dc85afff4cddb293ff8d08584c762daebae507f7c42f0813318f7a6f7566f596`.
- Form 144 run [51232964832](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51232964832): both jobs successful; 50 new primary-feed accessions, 13 newly parsed/acceptance-reconciled accessions, 3,659 research-observation-eligible headers and zero signal-eligible headers. Feed additions, parsed accessions and acceptance metadata are different counts; acceptance is not first-public receipt. Seven artifacts remain available, including [first-seen artifact 17620283489](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51232964832/artifacts/17620283489), SHA-256 `5db7da13b2629471839a60773befead2407962bcf31a463ce2bf4e61649aadfa`.
- CFTC run [51229622187](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51229622187) remains no-new-report/no-state-change (3,063 historical TFF rows; latest report Dec 16).

## Public ETFIQ check (2026-12-23)
Fresh public pages still date the latest daily flow to Dec 18: +$29.7bn across 3,802 funds; weekly +$117.9bn across 4,018. Stocks category shows 1,219 of 1,990 on the current flow page. Methodology says daily flows are share-count changes valued at prior NAV, with issuer-specific dating conventions and estimated observations in some cases. This is fund-share demand, not investor identity or price return. Preserve source-vintage differences: current category counts do not reconcile the historical Phase 787 snapshot. No backfill, threshold change or retrospective relabeling.

Sources: [daily report](https://etfiq.com/flows/daily/), [weekly/category page](https://etfiq.com/flows/), [methodology](https://etfiq.com/methodology/flows).

## Independent-alpha priority and disposition
The corrected Phase 775 gate module is present on main (costs applied to absolute turnover; bitemporal membership/feature clocks; next-session execution; delisting terminal-return coverage; matched exposure/rebalance calendar; embargoed prior 2024-01-01–2026-12-01 interval). It is deterministic gate code, not a market-data experiment. PR #339 remains a draft/duplicate workstream requiring reconciliation, not a reason to create another harness. No admitted PIT security-master/terminal-return panel or candidate performance result was found. Phase 499 remains the controlling MOM120 rejection; Phase 426 is not a fresh holdout; Phase 29 remains inadmissible until cost and strict-PIT defects are corrected.

Short Flow was not fetched or duplicated; no new Short Flow evidence was integrated. No paid data/vendor spend, strategy, capital, exposure or production change.

## Decision
Global maturity remains **15.0%**. Data/infrastructure captures continue, but statistical edge = 0, net economic edge = 0 and independent chronological OOS = 0. No gate changed; no promotion or strategy change. Next useful step is not more scaffolding: it is a lawful, reproducible PIT return/universe input for the already-corrected independent-alpha lab, or a separately preregistered fixed-instrument experiment that does not claim single-stock PIT coverage.
