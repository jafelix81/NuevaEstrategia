# Smart Money Research execution audit — 2026-12-17 01:38 UTC

## Canonical state and repository audit

- Read `research/SMART_MONEY_RESEARCH_CONTROL_CENTER.md` first, then `research/SMART_MONEY_RESEARCH_CROSS_CHAT_AUDIT_2026-12-01.md`. The single global maturity estimate remains **15.0%**.
- GitHub Actions REST reports **9,536** total historical runs. The latest 30 are all completed successfully. Repository-wide `in_progress` and `queued` queries each returned **0**. No workflow was dispatched.
- Main was at `fe44132193364b5c65220990afa018dafad030e6` before this audit.
- Branch inventory fully paged: **512** (100/100/100/100/100/12).
- Open PR inventory fully paged: **105** (100 + 5). PRs #338–#342 remain open Drafts; Phase 29 PR #1 remains open Draft. Direct fetch confirms #342 and #1 both have `state=open`, `draft=true`, `merged=false`; a populated `merge_commit_sha` is not proof of merge. No branch or PR was changed.

## Latest SEC capture

[Form 4 run 49939407775](https://github.com/jafelix81/NuevaEstrategia/actions/runs/49939407775) completed successfully. Both jobs were inspected with full logs:

- `offline-regression`: **92/92 tests passed**.
- `live-capture`: both Form 4 and Form 4/A watermark/continuity gates passed; no page errors or path/entity CIK mismatches.
- The feed capture appended **617 new accession events** represented by **1,263 keyed entity-observation rows**. The 642 same-feed repeated accession/entity occurrences are overlap diagnostics, not extra unique accessions. Nine legitimate multi-entity accessions were split across pages.
- No filing XML/text or raw transactions were persisted. Public availability certified=false; research-observation eligible=0; signal eligible=0.
- Structured backfill parsed 10 accessions and appended 26 transaction-detail rows. The structured ledger still reports **12,111 bounded accessions pending transaction-detail backfill**. Separately, the owner-sidecar pass had 10 single-owner accessions and 20 bounded accessions remaining in that narrower owner-identity queue; these are different ledgers, not conflicting totals.
- Crosswalk remains descriptive only: 29 proposed-sale matches; 13 multi-owner quarantines; 10 ambiguous transaction-reuse quarantines; five Form 4 accessions without single-owner identity; zero signal-eligible matches. Acceptance reconciliation covers 12,201 Form 144 sale events, with 1,393 acceptance timestamps recovered and zero unresolved. Filing acceptance is not first public dissemination.
- Artifact [17064881206](https://github.com/jafelix81/NuevaEstrategia/actions/runs/49939407775/artifacts/17064881206) is unexpired (8,393 bytes). Registry digest equals upload-log SHA-256: `a670628cc4a641235e9e02069b02ffcb85de169c3ef154d75ae1ca52945b5980`.

Latest 13F [run 49933015524](https://github.com/jafelix81/NuevaEstrategia/actions/runs/49933015524) and Form 144 [run 49914810600](https://github.com/jafelix81/NuevaEstrategia/actions/runs/49914810600) each retain two successful jobs. The 13F artifact [17061613469](https://github.com/jafelix81/NuevaEstrategia/actions/runs/49933015524/artifacts/17061613469) and all seven Form 144 artifacts remain unexpired. The 13F registry digest remains matched to its upload log; the Form 144 artifacts remain registered and unexpired.

## Independent-alpha and price-source gate

- Re-read Phase 775, Phase 777 and the Phase 499 adjudication. The independent-alpha code is a deterministic harness only; its residual low-volatility, volatility-targeted beta and verified insider-cluster candidates have not been tested on admitted market data. Actual costs must be turnover-based; membership, feature, execution, terminal-return and source-known clocks remain strict.
- Phase 499 remains the controlling MOM120 standalone rejection (eight OOS rebalance dates; intervals include zero; C20 sign-test p=0.214). Phase 426 is not a fresh holdout. The 2024-01-01 through 2026-12-01 interval remains embargoed; 2026-12-02 is only the earliest future holdout boundary.
- Market History's latest public coverage page now shows US daily bars through **2026-12-15**, 14.6K daily instruments, 8B bars overall; the general symbol catalogue advertises 20.8K symbols and raw bars plus separately published corporate actions. The provider still says departed companies missed by its universe are being added in nightly updates. Its status page checked **2026-12-15 23:34:36Z** says the website and query API are operational but `stocks/us` is **red**, last successful refresh 2026-12-15 08:10Z and the previous run did not finish. Current bars plus correction logs still do not prove immutable per-bar first-public vintages. A direct no-key AAPL daily-bar sample URL could not be retrieved by the available web fetch, so no sample bytes, corporate actions or corrections were obtained. No account/key or paid bars were used.
- Therefore Market History remains **conditional, not admitted** for a historical stock-alpha backtest. No return test was run on its survivor-incomplete and non-first-public-vintage panel.

## Fresh public flow/source observations (not project-owned PIT data)

- **TickerInside, close 2026-12-15 (page revised 2026-12-16):** −USD 326m net across 358 measured ETFs; it read 473 ETFs daily, representing about 58% of US stock ETF assets. Its method publishes a flow only when holdings-based basket change and NAV/AUM growth estimates agree within 10%; 107 ETFs were not measured on that close. This is a useful independently measured public aggregate, but it is not a project-owned first-receipt vintage, its coverage is partial, and it does not establish historical survivorship-free ETF membership. Keep it prospective/conditional; do not backtest or bulk-ingest it under the current constraints. [TickerInside](https://tickerinside.com/etf-flows/).
- **ETFIQ, Dec 14 daily report:** −USD 1.6bn across 3,533 funds; the weekly/overview page also discusses held-out two-session fund observations and a different adjusted total. Preserve the page's stated population and exclusion rules; do not splice totals. [Daily](https://etfiq.com/flows/daily/) · [Methodology/overview](https://etfiq.com/flows/).
- **ICI, release dated Dec 16, 2026:** estimated ETF net issuance +USD 57.62bn for the week ended Dec 9; combined long-term mutual-fund and ETF outflows were USD 11.15bn. This is a weekly estimate, not comparable to a daily holdings-based ETF report. [ICI combined release](https://www.ici.org/research/stats/combined_flows).
- **ETF Channel, Dec 16 report:** −USD 22.9bn day-over-day across its covered ETF universe. This is another distinct measurement population/method; do not splice with TickerInside, ETFIQ or ICI. [ETF Channel](https://www.etfchannel.com/article/202612/etf-flows-report-for-12-16-2026-tlt-bil-ief-tfflowreport12162026.htm).
- **SEC:** primary Form 13F page still lists the Sep–Nov 2026 as-filed ZIP at **104.09 MB**; DERA lists Form 13F updated Dec 14. The exact ZIP was not retrieved in this run; no bytes, SHA-256, member manifest or Phases 768/771/772 holdings reconciliation exists. [SEC datasets](https://www.sec.gov/data-research/sec-markets-data/form-13f-data-sets) · [DERA](https://www.sec.gov/about/divisions-offices/division-economic-risk-analysis/dera-data-library).

## Controls and disposition

- Short Flow was not run or duplicated; no new independently verified Short Flow finding was integrated.
- No paid data, account/key, vendor contact, workflow dispatch, production/portfolio/capital change, or branch/PR mutation.
- Retain global maturity at **15.0%**. New SEC feed metadata and public flow snapshots do not change source/PIT admission or any alpha gate. Statistical edge, net economic edge and independent chronological OOS evidence remain absent.
- Next concrete work: retrieve a bounded free price/action/correction sample and verify response bytes, timestamps, raw/action vintages, symbol identity and terminal outcomes; independently recover and hash the official SEC 13F ZIP before reconciliation. If the free sample cannot satisfy those gates, do not backtest the incomplete panel or extend metadata work for its own sake.
