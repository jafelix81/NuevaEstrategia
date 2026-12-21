# Smart Money Research execution audit — 2026-12-21 10:38 UTC

## Canonical state and operational preflight

Read `research/SMART_MONEY_RESEARCH_CONTROL_CENTER.md` first, then `research/SMART_MONEY_RESEARCH_CROSS_CHAT_AUDIT_2026-12-01.md`. The single evidence-backed global maturity score remains 15.0%. The cross-chat audit continues to prioritize the corrected independent-alpha lab in parallel with bounded 13F lineage closure; Phase 499 remains the controlling MOM120 standalone rejection and Phase 426 is not a fresh holdout.

GitHub Actions currently lists 9,621 repository runs. The latest 30 are completed; separate API queries report zero `in_progress` and zero `queued` runs. Latest coordinator: [50762546445](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50762546445), successful at 08:42:26Z. Latest subsequent data capture: [Form 144 run 50773090988](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50773090988), created 09:45:27Z and completed successfully. No later coordinator was found in the latest-30 listing; do not treat the 08:42 coordinator's check as a post-capture global check.

## Latest Form 144 run 50773090988

Both jobs passed:
- `offline-regression`: successful; committed-ledger crosswalk and deterministic checks passed.
- `live-capture`: successful; schema migration, SEC feed capture, post-capture audits, acceptance reconciliation, crosswalk refresh and persistence completed.

The live log reports:
- 50 feed-observation rows appended/observed.
- 0 new accession events and 0 event writes.
- 0 acceptance reconciliations added; 0 unresolved.
- Form 144 feed interval bounded by successive successful polls; lower bound 2026-12-21 02:43:28Z.
- No failed feeds or feed errors.
- Existing structured/reconciliation ledger: 3,651 unique accession rows.
- 13,457 Form 144 sale events; 1,393 acceptance timestamps recovered; 0 unresolved after reconciliation.
- 0 public-availability-certified sale events and 0 signal-eligible reconciliation accession.
- Form 144/Form 4 crosswalk remains descriptive only: 32 proposed-sale matches, 13 multi-owner accession quarantines, 23 Form 4 accessions without single-owner identity, 10 ambiguous transaction-reuse quarantines, 0 signal-eligible matches.
- Intraday execution time is unknown; historical F80 membership is not verified.

Eight artifacts were created and are unexpired through 2027-03-21. Principal capture artifact: [17425013573](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50773090988/artifacts/17425013573). Acceptance reconciliation artifact: [17424739152](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50773090988/artifacts/17424739152).

The workflow committed the append-only poll state as `b84a98fe7666c6042757d2f06c5024944bca2204` (`[skip ci] SEC Form 144 first-seen capture 50773090988`) on main. No new accession/detail was added, so this is a successful repeated capture, not a research-maturity milestone.

## Phase 787 — frozen prospective ETFIQ test

Re-read `analysis.json`, `observations.jsonl`, `signals.jsonl`, and the preregistration. State remains:
- 3 observations; 1 eligible signal; 2 ineligible observations (duplicate flow date and stale flow).
- Eligible signal: flow as-of 2026-12-16, 210/1,031 positive stock ETFs, breadth 20.368574%, SPY 20-session TRI momentum -4.954686%.
- Candidate SH and momentum comparator SH; entry 2026-12-18 close; exit 2026-12-21 close.
- Independent completed observations: 0; cost results: empty.

At this run's timestamp the Dec. 21 XNYS close is still in the future. Do not calculate outcome early, replace first-seen TRI labels, or alter the protocol. Next scheduled capture remains 2026-12-22 01:30 UTC; no manual dispatch.

## New ETFIQ public-series comparability warning

Fresh public checks show a same-date discrepancy that must not be silently combined:
- The daily report for Dec. 17 says +$44.1bn across 3,534 daily-reporting funds ([daily report](https://etfiq.com/flows/daily/)).
- The broader flows page's daily total series displays +$51.9bn for Dec. 17, and its coverage notes explain that funds missing a day still contribute what data they have; daily, weekly and longer windows have distinct eligible populations ([flows page](https://etfiq.com/flows/)).
- The weekly press series for Dec. 14–18 reports +$52.0bn for Dec. 17 and a five-day total of +$107.6bn across 3,909 funds; some leading funds are explicitly counted only through Dec. 17 ([weekly press report](https://etfiq.com/press/)).

The approximately $7.8bn difference between the daily report and broader daily series is not reconciled at fund-level in these public summaries. It is consistent with different coverage/partial-data populations, but the exact decomposition is not established here. Therefore use the frozen raw ETFIQ daily snapshot and its hash/coverage metadata for Phase 787; never substitute the broader aggregate or mix these public totals as if they were one homogeneous series. This is a data comparability caveat, not an alpha finding.

Other fresh public checks: SEC Form 13F datasets currently extend July 2013–November 2026, including the Sep–Nov 2026 ZIP (104.09 MB) ([SEC dataset](https://www.sec.gov/data-research/sec-markets-data/form-13f-data-sets)). Cboe currently lists consolidated short-interest files through Dec. 18, 2026 ([Cboe files](https://www.cboe.com/markets/us/equities/market-statistics/short-interest/)); no file was downloaded or reanalysed because Short Flow owns that work.

## Independent-alpha lab and repository state

PR #339 remains draft. Its Phase 775 harness applies costs to realized absolute turnover, enforces bitemporal membership/identity, feature-known and next-session execution clocks, terminal delisting-return coverage, matched candidate/baseline exposure and rebalance dates, and paired LOO/block-bootstrap gates. Three candidates (residual low-volatility, volatility-targeted market beta, insider-cluster buying) remain NOT TESTED. The code is a deterministic harness only; no admissible stock price/security-master/delisted-return panel has been established, no market-data test has run, and no strategy result exists. Do not add more harness-only phases absent a source that unlocks a concrete economic test.

PR inventory returned 100 open PRs (first page); relevant #339–#342 and #348–#349 remain draft. Branch inventory returned 100 entries (first page), so it is not exhaustive. No PR or branch was changed.

## Decision

Global maturity remains **15.0%**. Infrastructure/capture continues to function, but source identity/PIT is insufficient; incremental statistical edge, net economic edge and independent chronological OOS remain unproven. Phase 499 rejection controls MOM120; Phase 426 is not reused as holdout; F80 remains optional. No paid data, vendor contact, workflow dispatch, strategy/parameter/exposure/portfolio/production change, or Short Flow duplicate work.
