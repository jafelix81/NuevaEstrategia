# Smart Money Research execution audit — 2026-12-19 21:38 UTC

## Canonical state and repository checks
Read `research/SMART_MONEY_RESEARCH_CONTROL_CENTER.md` first and then `research/SMART_MONEY_RESEARCH_CROSS_CHAT_AUDIT_2026-12-01.md`. The canonical global maturity score remains 15.0%; no evidence gate changed.

GitHub Actions:
- Latest 30-run listing: 9,603 total runs. Latest run is coordinator dry-run **50531252447**, completed successfully at 19:42:15Z.
- Repository-wide status queries: **0 in_progress**, **0 queued**.
- Coordinator job **155918038321** log confirms observational-only operation, zero dispatches, and zero other active/queued runs at its execution.
- Form 144 run **50526335888**: offline regression and live capture jobs both succeeded. Seven artifacts are unexpired; primary capture **17325735431** has archive SHA-256 `1e7bea0e37d39815010f70d4f6aebbaad74928693b492c52a507e2a455044c12`. Its latest poll appended 50 feed observations but no new accessions or parsed detail rows; Form 144/A remains unbounded because of the prior-poll gap. The existing event ledger remains at 13,457 sale events, with zero public-availability-certified and zero signal-eligible matches.
- Phase 787 run **50454912145**: both jobs succeeded; 17/17 offline tests passed. Artifact **17295954000** remains unexpired, SHA-256 `871a59434100cc39d69406e79959454aebd4b9ce6cacd986acf71a2924651b3a`.
- SEC 13F run **50432982800**, CFTC TFF run **50425035326**, and Form 4 run **50419382372** were checked for job status and logs; their capture/test jobs completed successfully. No new eligible signal was established.
- First-page open-PR inventory: #349, #348, #342, #341, #340, #339 and earlier source/lineage drafts remain open and draft. First-page branch inventory returned 100 branches and a continuation cursor; this is not a complete branch census. First-page artifact inventory is also partial.

## Phase 787 — direct ledger inspection
Read `analysis.json`, `observations.jsonl`, and `signals.jsonl` from main.
- The only eligible signal remains **SH vs SH**, entry at the 2026-12-18 XNYS close and exit at the 2026-12-21 close.
- Entry signal was known at **2026-12-18 19:07:04Z**, based on ETFIQ flow as-of **2026-12-16**; the 20-session SPY TRI momentum was −4.9547%, positive-flow breadth 20.37% across 1,031 valid stock ETFs (210 positive).
- A duplicate receipt for the same flow date was rejected as `FLOW_ASOF_ALREADY_SIGNALED`.
- The next capture received 2026-12-19 06:33:51Z still carried flow as-of Dec. 16, now two completed XNYS sessions old, and TRI through Dec. 17. It was rejected as stale. No new signal was created.
- Completed outcomes = 0; independent observations = 0; cost results = empty. The exit session is still in the future at this audit time. Do not calculate, backdate, or infer the outcome. Do not alter the preregistered 60-observation / two-cohort promotion gate.

The public ETFIQ daily page now displays Dec. 17 flows, but the repository's immutable prospective capture does not contain that response. Its public appearance in this later audit does not establish the exact first-public receipt time before the Dec. 18 close. Do not retrofit the newer page into the frozen signal or use it as a replacement observation.

## Fresh public ETFIQ evidence
Search on this run confirmed:
- Daily report as of **Dec. 17, 2026**: +$44.1bn across 3,534 funds.
- Weekly report as of Dec. 17: +$83.6bn across 3,620 funds; category totals include Stocks +$62.5bn (999 funds), Bonds +$12.9bn (502), and Commodities −$2.1bn (48).
- The 21-trading-day window is +$120.4bn across 3,357 funds, including Stocks +$79.9bn and Bonds +$32.5bn.
- The clean one-day total excludes 185 multi-session observations (+$7.8bn); six extreme fund-days are held pending confirmation. These must not be mixed into clean one-day breadth.
- Methodology says ETFIQ has daily flows for 3,982 ETFs and monthly SEC-filed flows for 1,033 more as of Dec. 17. Its broader catalog page says 5,321 US-listed ETFs as of Dec. 18. These are different coverage universes/cadences; the 306-fund difference between the catalog and stated flow-coverage totals is not explained in the pages reviewed and should remain a denominator/coverage caveat, not be silently reconciled.
- Flow is computed from changes in shares outstanding and NAV conventions; it does not identify beneficial buyers/sellers and is not return. It is not proof of institutional or informed trading.

Sources:
- https://etfiq.com/flows/daily/
- https://etfiq.com/flows/
- https://etfiq.com/methodology/flows
- https://etfiq.com/

## Independent-alpha and price-source status
PR #339–#341 remain a draft dependency stack; their offline correctness tests do not establish an economic result. PR #348's Market History pilot remains draft and its own description says live endpoint retrieval failed; no raw market-data capture exists. The Dec. 16 Market History audit says published daily bars through Dec. 14 and broad coverage, but explicitly not a complete survivor-free universe; per-bar initial publication time remains unproven. Correction publication timestamps do not reconstruct initial historical vintages. No valid broad PIT/delisted return panel is admitted. PR #349 CompanyFacts is also a source-clock pilot, not a price panel or alpha result. Phase 499 remains the controlling MOM120 rejection; Phase 426 is not a fresh holdout; F80 remains optional.

No new Short Flow evidence was found or duplicated. No branch, PR, workflow, strategy, exposure, production, or capital was changed. No paid data or vendor contact occurred.

## Disposition
No material research-maturity milestone occurred. Keep global maturity at **15.0%**. Next economic gate is the Phase 787 Dec. 21 exit only after source TRI is received and its first-seen clock is verified; separately, Market History needs a real, legally usable capture and effective-dated universe/delisted-return evidence before it can unblock the independent-alpha lab.
