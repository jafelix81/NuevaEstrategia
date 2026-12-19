# Smart Money Research execution audit — 2026-12-19 11:38 UTC

## Control and repository state
Read `research/SMART_MONEY_RESEARCH_CONTROL_CENTER.md` first and the 2026-12-01 cross-chat audit second. Canonical global maturity remains **15.0%**; no gate change is justified. Phase 499 remains the controlling MOM120 rejection; Phase 426 is not a fresh holdout; F80 is optional. No Short Flow work was duplicated.

Inspected the latest 30 repository Actions runs (9,599 total at query time), repository-wide `in_progress` and `queued` queries (both zero), first-page branches (100), open PRs (100), and first-page artifacts (100; 4,452 total, so inventory is partial). Main head at inspection: `ca8011af534b6c6bfae59ebc2831afbb4119c3b7`. No branch, PR, workflow, strategy, or production setting was changed.

## Actions evidence
- Coordinator run [50477040053](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50477040053) completed successfully; job 155750653621 log confirms observational-only mode, zero dispatches, zero other active/queued workflows.
- Form 144 run [50466488743](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50466488743): offline regression and live capture both succeeded. Seven artifacts are present/unexpired; primary capture 17300803704 (SHA-256 `1ea03c24364cad3f2e88b75af8bee78a3db3131659c584894d01f18526e5070c`) and acceptance reconciliation 17301117746 (SHA-256 `a2476179549de1ddecbba6c1de201be900cc8df235381c5e912013a6984c1879`) verified. Existing post-capture evidence remains 13,457 sale events reconciled, public availability certified = 0 and signal-eligible accessions = 0.
- Phase 787 run [50454912145](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50454912145): both jobs succeeded; live job 155681308079 log inspected. Artifact 17295954000 is unexpired (539,524 bytes; SHA-256 `871a59434100cc39d69406e79959454aebd4b9ce6cacd986acf71a2924651b3a`). Its capture receipt was 06:33:50–06:33:51 UTC, roughly five hours after the configured 01:30 UTC slot.
- 13F run [50432982800](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50432982800): both jobs succeeded; artifact 17286553292 unexpired. Existing log/reconciliation indicates 33 candidate entries, no new accessions and no holdings downloaded.
- CFTC TFF run [50425035326](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50425035326): prospective-capture job succeeded; artifact 17283801242 unexpired (1,148 bytes; SHA-256 `76dd9d71d045d546ce9c9963a6fe6f81a079f985b23815c0c1fe8d39373b134f`).

## Phase 787 frozen sample
Read current `analysis.json`, `observations.jsonl`, and `signals.jsonl` directly from main.
- Exactly one eligible signal remains: candidate SH and momentum comparator SH; entry 2026-12-18 close, exit 2026-12-21 close; one close-to-close session; round-trip turnover 2.0.
- The 2026-12-19 receipt repeats flow as-of 2026-12-16 (age two completed XNYS sessions) and TRI through 2026-12-17; it is correctly rejected as stale/duplicate. The first Dec. 18 signal used the same Dec. 16 flow at age one session and was eligible under the frozen rule.
- `analysis.json`: `INSUFFICIENT_INDEPENDENT_OBSERVATIONS`, independent observations 0, cohorts null, completed outcomes 0, no cost results. Promotion requires 60 independent daily observations, positive net paired excess in both 30-observation cohorts, positive leave-one-out lower bound, and a 95% block-bootstrap interval above zero at 10 bps/side; 20 bps/side is stress only.
- The 1,063 raw / 1,031 locally valid Stocks rows versus endpoint/index counts is still not reconciled. Do not impute, substitute universes, backdate, or inject later public data into the frozen capture ledger. The Dec. 21 exit has not occurred at this audit cutoff; do not compute an outcome early.

## Independent-alpha work and PRs
- PRs #339–#341 remain open drafts. Phase 775 is an offline gate harness, not a strategy result; Phase 776 adds bitemporal return-vintage checks; Phase 777 tightens timezone-bearing PIT clocks and active-universe scope. No market data were loaded and no hypothesis has been tested economically.
- PR #349, Phase 786 SEC CompanyFacts accession-clock PIT feasibility, remains open. Its exact-head workflow [50175459724](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50175459724) passed both offline jobs. This is a parser/snapshot feasibility pilot only: no live cohort, historical submissions coverage, security identity mapping, signal, return test or source admission. Do not merge/promote based solely on offline CI.
- The main repository's latest 30 runs contain no new economic backtest or independent OOS run. No PR/branch was modified.

## Fresh public ETFIQ lookup — data as of 2026-12-17
A fresh search on this execution confirms the Dec. 17 daily edition: +$44.1bn across 3,534 daily-reporting funds; 461 funds (13.0%) took in money. The one-day total excludes 185 funds whose share-count change spans two sessions (+$7.8bn) and six extreme fund-days pending confirmation. Weekly page reports +$83.6bn across 3,620 funds, with Stocks +$62.5bn, Bonds +$12.9bn and Commodities −$2.1bn. Endpoint populations differ by date, window and coverage; notably the weekly page's separate daily series displays a different total after held-out multi-session observations. Do not collapse these into one panel or use the totals as investor identity or return. ETFIQ methodology derives flows from shares outstanding and NAV conventions; it does not identify beneficial buyers/sellers. This public update is context only and was not manually inserted into Phase 787.
Sources: [daily report, Dec. 17](https://etfiq.com/flows/daily/2026-12-17/); [flows and windows](https://etfiq.com/flows/); [methodology](https://etfiq.com/methodology/flows).

## Disposition
No statistical alpha, net economic edge, independent chronological OOS result, or verified new Short Flow finding. No paid data, vendor contact, manual dispatch, strategy, exposure, production or capital change. Keep Phase 787 frozen until its Dec. 21 exit and actual TRI receipt. Continue corrected independent-alpha work only when a free, lawful, survivorship-aware PIT price/universe/terminal-return source gate is genuinely met; avoid more test-only scaffolding or source engineering without a concrete economic test.
