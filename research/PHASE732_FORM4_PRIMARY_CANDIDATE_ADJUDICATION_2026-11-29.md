# Phase 732 — SEC Form 4 primary-source adjudication of PRE / HOS / ACON purchase clusters

**Audit date:** 2026-11-29  
**Source vintage:** main commit `7a1bd51ce4690f75c22c26917e9124a6d36804b9`  
**Disposition:** one issuer-date candidate with issuer-reported public-market wording (ACON); HOS and PRE remain venue-unresolved. No signal admitted.

## 1. Question and scope

Phase 689 retained three descriptive multi-reporting-person direct-purchase clusters for follow-up: Prenetics Global (PRE), Hornbeck Offshore Services (HOS), and Aclarion (ACON). This phase asks a narrow question: do the original SEC Form 4 documents actually resolve the transaction venue, or do they merely report code P and price/ownership details?

The audit uses the exact committed Form 4 transaction, owner and footnote ledgers from the source commit above. It does not download new datasets, read prices or forward returns, or change the frozen strategy. The 335-symbol file is a static comparison snapshot, not historical F80 membership.

## 2. Reconciled cohort

| Issuer / ticker | Transaction rows | Accessions | Reporting persons | Trade dates | Shares | Shares × reported price |
|---|---:|---:|---:|---:|---:|---:|
| Aclarion (ACON) | 2 | 2 | 2 | 1 | 10,596 | $13,284.84 |
| Hornbeck Offshore (HOS) | 2 | 2 | 2 | 1 | 249,300 | $1,246,655.20 |
| Prenetics Global (PRE) | 8 | 3 | 3 | 3 | 127,435 | $1,264,440.00 |
| **Total** | **12** | **7** | **7** | **5 issuer-date clusters** | **387,331** | **$2,524,380.04** |

All 12 rows are non-derivative code-P acquisitions, reported as direct ownership. Each accession has one reporting-owner sidecar and a filing-level AFF10B5ONE value of false. These are filing-grain owner links, not separately certified transaction-line owner attribution. All three tickers are outside the static 335-symbol comparison list; none is established as a historical F80 member.

The notional column is arithmetic (reported shares × reported price), not independently verified cash paid. Rows are clustered by issuer/date; they are not treated as independent observations.

## 3. Primary-source adjudication

### ACON — issuer-reported public-market wording

Both original Form 4 filings were reviewed:
- [Accession 0001683168-26-009023 — SEC filing index](https://www.sec.gov/Archives/edgar/data/1635077/000168316826009023/0001683168-26-009023-index.htm) · [complete submission text](https://www.sec.gov/Archives/edgar/data/1252905/000168316826009023/0001683168-26-009023.txt)
- [Accession 0001683168-26-009022 — SEC filing index](https://www.sec.gov/Archives/edgar/data/1635077/000168316826009022/0001683168-26-009022-index.htm) · [complete submission text](https://www.sec.gov/Archives/edgar/data/1310687/000168316826009022/0001683168-26-009022.txt)

Each filing reports a direct, non-derivative code-P acquisition of Aclarion common stock on 2026-11-20. Both attach footnote F1 to the **transaction-shares field**, and both state that the reporting person purchased the common stock on the “public market.” One reporting person is an officer (CFO); the other is a director. The reported purchases are 6,612 shares at $1.25 and 3,984 shares at $1.26.

This resolves the issuer-reported transaction context more strongly than code P alone. It does **not** establish the exact exchange/venue, prove discretionary intent, certify public dissemination time, or make the two filings independent issuer observations. They are one ACON issuer-date cluster.

SEC acceptance timestamps are 2026-11-23 07:02:03Z and 07:00:16Z. The collector's common first-seen interval is bounded by 2026-11-23 07:48:52Z and 2026-11-24 05:22:13Z (poll run 45332760566). Because that interval crosses the Monday session, do not backdate availability to the acceptance timestamp or assume the information was known before Monday's open. Use the upper bound as the conservative knowledge bound.

### HOS — weighted-average-price disclosure only

Both original Form 4 submissions were reviewed:
- [Accession 0001284591-26-000004 — SEC filing index](https://www.sec.gov/Archives/edgar/data/866829/000128459126000004/0001284591-26-000004-index.htm) · [complete submission text](https://www.sec.gov/Archives/edgar/data/866829/000128459126000004/0001284591-26-000004.txt)
- [Accession 0001312482-26-000001 — SEC filing index](https://www.sec.gov/Archives/edgar/data/866829/000131248226000001/0001312482-26-000001-index.htm) · [complete submission text](https://www.sec.gov/Archives/edgar/data/866829/000131248226000001/0001312482-26-000001.txt)

The filings report direct, non-derivative code-P acquisitions on 2026-11-20. Their footnotes explain weighted-average prices and transaction price ranges, but do not state “public market,” “open market,” private purchase or private placement. One reporting person is the CEO/director; the other is a director. The reported quantities are 202,300 shares at $5.024 and 47,000 shares at $4.90.

**Decision:** venue unresolved. A weighted-average-price footnote is not evidence of exchange execution.

The two acceptance timestamps are 2026-11-23 12:05:05Z and 12:00:05Z. Both share the collector interval 2026-11-23 07:48:52Z to 2026-11-24 05:22:13Z (poll run 45332760566). Preserve that conservative upper bound.

### PRE — no transaction footnote references in the committed ledger

The 8 rows span three accessions, three reporting persons and trade dates 2026-11-20, 2026-11-23 and 2026-11-24. The committed footnote ledger contains no transaction footnote references for these accessions. This phase did not independently retrieve the three primary filing bodies, so it does not claim that no relevant statement exists elsewhere in the filings or exhibits.

**Decision:** venue unresolved; primary-document review remains incomplete.

The first accession (0001628280-26-075614) has an acceptance timestamp of 2026-11-24 13:06:14Z and first-seen interval 2026-11-24 05:22:13Z to 17:53:15Z (poll run 45453400450). The other two accessions (0001628280-26-075888 and 0001628280-26-075886) were accepted at 14:16:50Z and 14:10:02Z on 2026-11-25; their common first-seen interval is 2026-11-25 13:05:26Z to 22:37:40Z (poll run 45714679017). These intervals are collector bounds, not exact public-release times.

## 4. Interpretation

1. **ACON is the only cluster with explicit issuer-reported public-market wording in both filings.** It is one issuer-date observation, not two independent issuers or two independent signal events.
2. **HOS remains venue-ambiguous.** Price-range disclosure does not resolve execution venue.
3. **PRE remains venue-ambiguous and has not received primary-body review in this phase.**
4. All three issuers are outside the static 335 comparison list. That is not a historical F80 membership test.
5. AFF10B5ONE=false is a filing-level statement, not proof of discretion. The issuer-reported public-market wording for ACON does not prove informed trading or future returns.
6. Acceptance time is not exact first public availability. First-seen upper bounds remain conservative metadata bounds.

## 5. Disposition and next gate

- Retain ACON as **one broad-universe issuer-date candidate only** for a future, preregistered multi-issuer study.
- Keep HOS and PRE in the descriptive queue, but do not label them confirmed open-market purchases.
- Do not run an event study on these three issuers. Three issuer clusters, only one with explicit public-market wording, are far too few for inference.
- Expand the high-specificity cohort prospectively and historically only where primary footnotes resolve venue; deduplicate by issuer/date and amendments.
- Require effective-dated security identity, historical universe eligibility, conservative first-seen availability, liquidity/cost estimates and sufficient independent issuers before testing returns.
- Any future test must compare incremental information with frozen LTM/F80 under identical exposure/costs, chronological OOS, block bootstrap and issuer/time-block LOO.

No forward returns, event study, alpha, OOS, bootstrap/LOO or holdout test was run. No signal was promoted. No source values were modified. No paid data or vendor contact. Data spend USD 0. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.
