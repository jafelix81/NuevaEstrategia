# Smart Money Research execution audit — 2026-12-19 09:38 UTC

## Control and scope
Read the canonical Control Center first and reviewed the 2026-12-01 cross-chat audit. Global maturity remains 15.0%; no statistical-edge, net-economic-edge or independent chronological OOS gate has passed. Phase 499 remains the controlling MOM120 rejection; Phase 426 is not a fresh holdout; F80 remains optional. No Short Flow work was duplicated.

## GitHub Actions and repository state
- Latest 30 workflow runs inspected. Repository-wide `in_progress` and `queued` queries both returned zero.
- Latest scheduled Phase 403 Form 144 capture: run **50466488743**, created 2026-12-19 08:40:38 UTC, completed 08:41:26 UTC. Both jobs succeeded: offline-regression and live-capture.
- Live job 155717796560 log inspected. Append-only event ledger commit **251334f** was pushed to main. Seven artifacts were uploaded and remain unexpired; primary capture artifact **17300803704**, SHA-256 `1ea03c24364cad3f2e88b75af8bee78a3db3131659c584894d01f18526e5070c`. Acceptance reconciliation artifact **17301117746**, SHA-256 `a2476179549de1ddecbba6c1de201be900cc8df235381c5e912013a6984c1879`.
- Form 144 post-capture reconciliation: 13,457 sale events; 1,393 acceptance timestamps recovered in this reconciliation; all 13,457 events have reconciliation rows; zero unresolved acceptance events. Public availability certified = 0; signal-eligible accessions = 0.
- Descriptive Form 144/Form 4 crosswalk: 32 proposed-sale matches across 29 Form 4 accessions; 13 multi-owner accessions quarantined; 10 Form 4 accessions without single-owner identity; 10 ambiguous transaction-reuse cases quarantined; zero signal-eligible matches. Execution intraday time remains unknown; historical F80 membership is unverified. This is descriptive source/identity work, not alpha.
- Phase 787 scheduled run **50454912145** remains the latest verified run; both jobs succeeded, 17/17 offline tests passed, artifact **17295954000** remains unexpired (SHA-256 `871a59434100cc39d69406e79959454aebd4b9ce6cacd986acf71a2924651b3a`). Its capture was received 06:33:50–06:33:51 UTC, roughly five hours after the configured 01:30 UTC slot.
- Inspected open PRs and their current heads for #349 (Phase 786 CompanyFacts accession-clock parser) and #348 (Phase 785 Market History free PIT pilot). Both remain draft and unmerged; their stated limits remain material. Open PR listing and branch listing were first-page inventories (up to 100); do not claim exhaustive enumeration. Relevant workflow files and Phase 787 code/report/current ledgers were inspected. No PR or branch was changed, and no workflow was dispatched.

## Phase 787 — frozen prospective test
Current main ledgers still contain exactly one eligible signal: flow as-of 2026-12-16, 1,031 eligible Stocks ETF rows, 210 positive, breadth 0.20368574199806014; SPY 20-session TRI momentum −4.9547%; candidate and comparator both selected SH. Signal known 2026-12-18 19:07:04 UTC; entry 2026-12-18 close, exit 2026-12-21 close. The Dec. 19 capture is a repeated as-of and is correctly marked ineligible (FLOW_ASOF_ALREADY_SIGNALED); the later observation is stale (flow age two XNYS sessions) and also has no TRI after Dec. 17. Analysis remains INSUFFICIENT_INDEPENDENT_OBSERVATIONS, completed outcomes 0, independent observations 0, cost results empty. No outcome can be computed before the exit session and receipt of both first-seen TRI label points. Do not backdate or alter the protocol.

## Fresh public ETFIQ check — Dec. 17 data
A fresh public search now exposes ETFIQ's flows page as of **2026-12-17**, newer than the Dec. 16 daily report referenced in prior audits:
- One-day flow: **+$44.1bn** across 3,534 funds; 13.0% of funds took in money.
- One-week flow: **+$83.6bn** across 3,620 funds.
- Stocks category: **+$62.5bn**; Bonds: +$12.9bn; Commodities: −$2.1bn for the displayed weekly category summary.
- ETFIQ says the Dec. 17 one-day total excludes 185 funds whose share-count change spans two sessions (+$7.8bn), and 6 extreme fund-days pending a second reading. These details must not be collapsed into the Dec. 16 daily report's 3,173-fund universe.
- Methodology as of Dec. 17 describes 3,982 ETFs with daily data and 1,033 with monthly SEC-filed flows. Flow is based on share-count changes valued using the earlier NAV under issuer-specific conventions; it does not identify who bought or sold and is not a return.

Sources:
- https://etfiq.com/flows/ (data as of 2026-12-17)
- https://etfiq.com/methodology/flows (methodology as of 2026-12-17)
- https://etfiq.com/flows/daily/ (Dec. 16 daily edition)

This newer public Dec. 17 dataset is not yet present in the verified Phase 787 capture ledger. It must not be manually injected into the frozen experiment or used to create an eligible signal. The next scheduled capture after the Monday Dec. 21 US session is the appropriate prospective opportunity; preserve actual project receipt times. The 1,063 raw / 1,031 locally valid rows from the Dec. 16 snapshot are not directly comparable to the newer public 3,982/1,316-style coverage counts without matching exact file, category and date definitions.

## Disposition
No new alpha, net economic result, independent OOS result, or verified Short Flow finding. New Form 144 observations and ETFIQ public coverage improve source context only. Global maturity remains **15.0%**. No paid data, vendor contact, strategy, exposure, production or capital change.
