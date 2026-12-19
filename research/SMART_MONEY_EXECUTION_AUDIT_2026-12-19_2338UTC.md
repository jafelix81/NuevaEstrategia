# Smart Money Research execution audit — 2026-12-19 23:38 UTC

## Canonical state and repository checks

Read `research/SMART_MONEY_RESEARCH_CONTROL_CENTER.md` first, then `research/SMART_MONEY_RESEARCH_CROSS_CHAT_AUDIT_2026-12-01.md`. Global maturity remains 15.0%; no evidence gate changed.

- Latest 30 Actions runs: **9,605 total**. Latest run is coordinator dry-run **50550542549**, completed successfully at 22:55:22Z.
- Repository-wide status queries: **0 in_progress**, **0 queued**.
- Coordinator job **155978461845** succeeded. Its log confirms observational-only mode, zero dispatches, zero vendor/data requests and zero strategy/production changes.
- Latest Form 144 run **50548654039** completed successfully at 22:36:20Z. Offline-regression **155972485771** and live-capture **155972666004** both succeeded; logs inspected. Seven artifacts are unexpired through 2027-03-19 22:35:22Z. Primary artifact **17333968345**, SHA-256 `496ab22770d16f36ff03e4e33d5777b6326e9abf61c1b867d65ebdea146ca508`; post-capture acceptance reconciliation **17334590119**, SHA-256 `38cb0e743f8ffa6cd3d0a27a751cd06d67d956e19c9b603f9d6ef65222e19cef`.
- Form 144 poll appended 50 feed-observation rows, but **zero new accessions**, zero parsed accessions, zero detail rows and zero acceptance reconciliations. Structured ledger remains **3,651 accessions / 23,635 rows**. Form 144 interval is bounded; Form 144/A remains unbounded because of the historical prior-poll gap.
- Post-capture join covers **13,457 sale events**; zero unresolved acceptance joins, **zero public-availability-certified events**, and **zero signal-eligible matches**. The 32-row Form 144/Form 4 crosswalk is descriptive only; intraday execution time is unknown and historical F80 membership is unverified.
- SEC 13F run **50432982800**, CFTC TFF **50425035326**, and Form 4 **50419382372** jobs were inspected. SEC 13F had four complete feed snapshots, zero new accessions, zero holdings downloads and zero eligible signals. CFTC ledger contains 3,063 rows, with zero historically signal-eligible rows. Form 4 jobs passed; no signal eligibility is established.
- Open PRs #349, #348, #342 and #339–#341 remain draft/unmerged. The first 100 PRs/branches and first 100 artifacts are page-limited inventories. No manual dispatch or overlapping workflow was started.

## Phase 787 — prospective state

Directly re-read the preregistration, `analysis.json`, `observations.jsonl`, and `signals.jsonl` from main.

- Exactly one eligible signal remains: **SH vs SH**, entry 2026-12-18 close, exit 2026-12-21 close; known at **2026-12-18 19:07:04.399Z**.
- Flow as-of **2026-12-16**; SPY 20-session TRI momentum **−4.9547%**; positive-flow breadth **20.37%** (210/1,031 valid stock ETFs). The repeated receipt is rejected as already signaled.
- The 2026-12-19 capture is ineligible: flow as-of Dec. 16 is two completed XNYS sessions old at receipt; SPY/SH TRI end Dec. 17. `analysis.json` still reports **0 completed outcomes**, **0 independent observations**, and empty cost results. Entry/exit TRI labels for the eligible trade are not yet available; do not infer or backdate its outcome.
- Preserve the frozen 60-observation/two-cohort promotion rules. No backfill, tuning, or public-data retrofit.

## Fresh public ETFIQ lookup

Search was performed on this run. Latest daily edition remains **Dec. 17, 2026**: +$44.1bn across 3,534 funds; IVV +$23.0bn and SPY −$5.9bn. Weekly flow is +$83.6bn across 3,620 funds; 21-trading-day flow is +$120.4bn across 3,357. The clean one-day total excludes 185 two-session observations (+$7.8bn); six extreme fund-days remain held pending confirmation. The weekly report lists Stocks +$62.5bn (999 funds), Bonds +$12.9bn (502), and Commodities −$2.1bn (48). These are different windows/populations, not directly comparable counts. ETFIQ flows are creations/redemptions, do not identify beneficial buyers/sellers, and are not returns. No public values were injected into Phase 787.

Sources:
- https://etfiq.com/flows/daily/2026-12-17/
- https://etfiq.com/flows/
- https://etfiq.com/research/daily/2026-12-18-bond-etfs-in-commodity-etfs-out/
- https://etfiq.com/

## Disposition

No new verified Short Flow evidence. Phase 499 remains the controlling MOM120 standalone rejection; Phase 426 is not a fresh holdout; F80 remains optional. PR #348 still lacks a real captured survivor-free strict-PIT price/terminal-return panel; PR #349 is a CompanyFacts source-clock pilot, not a price panel. No statistical edge, net economic edge, or independent chronological OOS gate passed. No paid data, vendor contact, strategy, exposure, production, or capital change. Global maturity remains **15.0%**.
