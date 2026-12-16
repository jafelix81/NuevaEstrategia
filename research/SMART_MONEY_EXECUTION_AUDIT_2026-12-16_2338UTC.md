# Smart Money Research execution audit — 2026-12-16 23:38 UTC

## Canonical state and repository audit

- Read `research/SMART_MONEY_RESEARCH_CONTROL_CENTER.md` first and then `research/SMART_MONEY_RESEARCH_CROSS_CHAT_AUDIT_2026-12-01.md`. The canonical maturity estimate remains **15.0%**; statistical edge, net economic edge and independent chronological OOS gates remain zero.
- Latest 30 Actions runs: all 30 completed. Repository-wide queries returned **0 in_progress** and **0 queued**. Total historical runs: **9,535**. No workflow was dispatched.
- Branch inventory fully paged: **512** (100/100/100/100/100/12).
- Open PR inventory fully paged: **105** (100 + 5). PRs #338–#342 remain open Drafts; PR #1 (Phase 29) remains open Draft. Direct PR fetch confirms #342 and #1 both have `state=open`, `draft=true`, `merged=false`; a populated `merge_commit_sha` is not proof of merge.
- Latest scheduled capture advanced main from `53e1cc1e9daa63f332137886d155c26425dc4a5f` to `d244bd885f4820d29887bb6a4ba181d93d72f6e6` via append-only metadata persistence.

## SEC 13F latest capture

[Actions run 49933015524](https://github.com/jafelix81/NuevaEstrategia/actions/runs/49933015524) completed successfully. Both jobs were inspected with full logs:

- `offline-regression`: **37/37 tests passed**.
- `live-capture`: all four feeds returned complete snapshots; no page errors; the poll-continuity gate passed.
- 27 accession-observation rows were recorded. Four new accessions were found, all Form 13F-HR/A: `0001104659-26-137788`, `0001104659-26-137785`, `0001104659-26-137779`, and `0001104659-26-137775`. All four are bounded metadata observations.
- The 13F-HR feed had no new accession; 13F-NT had no new accession; 13F-NT/A was a complete empty snapshot.
- **Public availability certified: false; research-observation eligible: 0; signal eligible: 0.** No filing XML or holdings were downloaded. These observations do not close the official ZIP/holdings lineage gap.
- Artifact [17061613469](https://github.com/jafelix81/NuevaEstrategia/actions/runs/49933015524/artifacts/17061613469) is unexpired (872 bytes). GitHub registry digest and upload-log SHA-256 agree: `a722bf5e9be7fbd811f6a1828c2f08d3e82bbc0d97fd425f9fdaed1a89d52644`.

## Independent-alpha and price-source disposition

- Re-read [Phase 775 corrected independent-alpha gates](PHASE775_INDEPENDENT_ALPHA_LAB_CORRECTED_GATES_2026-12-01.md). Cost accounting uses realized absolute turnover; membership is bitemporal; features must be known by signal time; execution is strictly later; delisting outcomes must be finite; candidate/baseline exposures and rebalance calendars must match; bootstrap promotion requires at least 30 independent rebalances. The three preregistered candidates (residual low-volatility, volatility-targeted market beta, verified insider-cluster buying) remain **untested** because no admitted market-data panel exists.
- Re-read [Market History PIT price-source audit](MARKET_HISTORY_PIT_PRICE_SOURCE_AUDIT_2026-12-16.md). It remains conditional, not admitted: 14.6K tickers / 14.6M bars claimed from 2017-05-15 to 2026-12-14, but missed departed companies are still being added; raw bars require vintage-preserved corporate actions; correction logs do not establish original per-bar first-public timestamps. No sample, account or key was acquired.
- Phase 29 remains unrerun and unpromoted. Phase 499 remains the controlling MOM120 rejection; Phase 426 is not a fresh holdout; F80 remains optional.

## Public source refresh

- SEC's official Form 13F page currently lists the September–November 2026 as-filed ZIP at **104.09 MB**; page last reviewed Nov. 30. [SEC Form 13F datasets](https://www.sec.gov/data-research/sec-markets-data/form-13f-data-sets).
- SEC DERA's Data Library lists Form 13F updated **Dec. 14, 2026**. [DERA Data Library](https://www.sec.gov/about/divisions-offices/division-economic-risk-analysis/dera-data-library).
- The 13F third-party status page checked today says it has all **10,937** filings in the SEC Q3 dataset and is still processing holdings/checks; this is a third-party coverage cross-check only, not our archive-byte, holdings, or lineage verification. [The 13F status](https://the13f.com/status.html).
- Current ETF flow publications disagree materially in their aggregate totals and measurement windows: ICI's Dec. 15 release reports +$57.62bn estimated ETF net issuance for the week ended Dec. 9, while ETF Channel's Dec. 16 report reports −$22.9bn day-over-day across its covered universe. These are not directly comparable and must not be spliced into one signal series. [ICI, Dec. 15](https://www.ici.org/research/stats/etf_flows) · [ETF Channel, Dec. 16](https://www.etfchannel.com/article/202612/etf-flows-report-for-12-16-2026-tlt-bil-ief-tfflowreport12162026.htm).

## Controls and next step

- Short Flow was not run or duplicated; no new Short Flow finding was integrated.
- No paid data, account/key, vendor contact, workflow dispatch, strategy/production/portfolio/capital change, or PR/branch mutation.
- Retain global maturity at **15.0%**. The new 13F observations improve capture continuity only; they do not change source/PIT admission or any alpha gate.
- Next concrete work: obtain and hash the official SEC 13F ZIP and reconcile its accession/holdings contents against Phases 768/771/772; in parallel, pursue only a bounded free price/corporate-action/correction sample that can satisfy the Phase 775 PIT and terminal-outcome gates. Do not run a return test on the current survivor-incomplete panel.
