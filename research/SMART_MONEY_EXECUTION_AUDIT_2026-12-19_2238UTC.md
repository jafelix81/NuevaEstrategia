# Smart Money Research execution audit — 2026-12-19 22:38 UTC

## Canonical state and repository checks
Read `research/SMART_MONEY_RESEARCH_CONTROL_CENTER.md` first, then `research/SMART_MONEY_RESEARCH_CROSS_CHAT_AUDIT_2026-12-01.md`. Global maturity remains 15.0%; no evidence gate changed.

- Latest 30 Actions runs: 9,604 total. Latest run **50548654039**, SEC Form 144, completed successfully at 22:36:20Z.
- Repository-wide status queries: **0 in_progress**, **0 queued**.
- Latest run jobs **155972485771** (offline-regression) and **155972666004** (live-capture) both succeeded. Both logs were inspected.
- Seven artifacts are unexpired; primary first-seen artifact **17333968345**, SHA-256 `496ab22770d16f36ff03e4e33d5777b6326e9abf61c1b867d65ebdea146ca508`; acceptance reconciliation artifact **17334585245**, SHA-256 `a12094bdf2d04a649a7ba380b2a60f21b0c74416d839dd0d74ce254a9207ef1d`; post-capture reconciliation **17334590119**, SHA-256 `38cb0e743f8ffa6cd3d0a27a751cd06d67d956e19c9b603f9d6ef65222e19cef`.
- The Form 144 poll appended 50 feed-observation rows, but **zero new accessions**, zero parsed accessions, zero detail rows, and zero acceptance reconciliations. Form 144's previous latest accession was present and its interval is bounded. Form 144/A returned an empty page but remains **unbounded** because the prior latest accession was absent after the historical poll gap. Structured ledger remains **3,651 accessions / 23,635 rows**.
- Post-capture reconciliation covers **13,457 sale events**; 1,393 acceptance timestamps are represented as recovered in the current join summary, zero unresolved joins, **zero public-availability-certified events**, and **zero signal-eligible matches**. The 32-row Form 144/Form 4 crosswalk remains descriptive only: intraday execution time unknown, historical F80 membership unverified, and zero eligible matches.
- Latest 30-run listing, first-page open PRs, first 100 branches, and first 100 artifacts were reviewed. PR #349, #348, #342 and #339–#341 remain draft/unmerged. Branch/artifact inventories are page-limited (100 of 4,473 artifacts); main advanced to **58938680c8** through the automated append-only Form 144 capture commit. No manual dispatch or overlapping workflow was started.

## Phase 787 — current prospective state
Directly re-read `analysis.json`, `observations.jsonl`, and `signals.jsonl` from main:
- Exactly one eligible signal remains: **SH vs SH**, entry 2026-12-18 close, exit 2026-12-21 close; known at **2026-12-18 19:07:04Z**.
- Flow as-of **2026-12-16**; 20-session SPY TRI momentum **−4.9547%**; positive-flow breadth **20.37%** (210/1,031 valid stock ETFs). The repeated Dec. 16 receipt is rejected as already signaled.
- The Dec. 19 receipt remains ineligible: flow as-of Dec. 16 is two completed sessions old at receipt; TRI ends Dec. 17. The one eligible observation's outcome is not yet available. Completed outcomes = **0**; independent observations = **0**; cost results empty. Preserve frozen 60-observation/two-cohort promotion rules; no backfill, tuning, or public-data retrofit.

## Fresh public ETFIQ lookup
Search performed on this run. Latest daily edition remains **Dec. 17, 2026**: +$44.1bn across 3,534 funds; IVV +$23.0bn, SPY −$5.9bn. Weekly flow is +$83.6bn across 3,620 funds; 21-trading-day flow +$120.4bn across 3,357. Daily clean total excludes 185 two-session observations (+$7.8bn) and six extreme fund-days held pending confirmation. ETFIQ methodology describes 3,982 daily-flow ETFs plus 1,033 monthly SEC-filing ETFs; the broader catalog lists 5,321 ETFs, so these populations/cadences are not interchangeable. ETF flows measure net creations/redemptions, do not identify beneficial buyers/sellers, and are not returns. No public figures were injected into Phase 787.

Sources:
- https://etfiq.com/flows/daily/2026-12-17/
- https://etfiq.com/flows/
- https://etfiq.com/methodology/flows
- https://etfiq.com/

## Disposition
No new verified Short Flow evidence. Phase 499 remains the controlling MOM120 standalone rejection; Phase 426 is not a fresh holdout; F80 remains optional. PR #348 still does not provide a real captured survivor-free, strict-PIT price/terminal-return panel; PR #349 is a source-clock pilot, not a price panel. No statistical edge, net economic edge, or independent chronological OOS gate passed. No paid data, vendor contact, strategy, exposure, production, or capital change. Global maturity remains **15.0%**.
