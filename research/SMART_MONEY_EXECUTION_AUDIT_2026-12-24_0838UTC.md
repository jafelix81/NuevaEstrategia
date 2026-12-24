# Smart Money Research — execution audit
Date: 2026-12-24 08:38 UTC
Repository: `jafelix81/NuevaEstrategia`
Disposition: prospective capture operational; no new eligible signal; corrected independent-alpha PIT defect on PR branch, pending CI validation.

## Current Actions and capture state

All inspected scheduled runs completed successfully; no queued or in-progress research run was duplicated. The latest coordinator dry run (51547450870) was observational only and dispatched zero workflows.

| Stream | Latest run | Verified result | Research disposition |
|---|---:|---|---|
| SEC 13F first-seen (Phase 614) | [51539937274](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51539937274) | All four feeds polled successfully; zero new accession observations; zero research-observation and signal-eligible records. | Keep prospective metadata capture; no holdings downloaded or promoted. |
| ETFIQ breadth (Phase 787) | [51536804026](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51536804026) | Offline regressions and live capture succeeded. Latest flow as-of 2026-12-21, received 2026-12-24 07:33 UTC; age was two completed XNYS sessions, so no new signal. Positive-flow breadth 13.54%; 1,241 valid stock ETFs; coverage gate passed, freshness gate failed. | Preserve snapshot; no parameter change or new observation. |
| SEC Form 144 (Phase 403) | [51502863089](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51502863089) | 3,909 unique event accessions; 3,717 research-observation eligible; 0 public-availability certified; 0 signal eligible. Acceptance/first-seen reconciliation had zero unresolved rows. | Filing acceptance and poll receipt are not exact public dissemination; no signal. |
| SEC Form 4 (Phase 476) | [51493776757](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51493776757) | 237 new accession observations; both feeds successful; 10 accessions parsed with 26 transaction-detail rows and 43 footnote-reference rows appended. 0 research-observation eligible and 0 signal eligible; public availability not certified. | Retain source/identity work; Form 144/Form 4 crosswalk remains quarantined where owner identity is ambiguous. |
| CFTC TFF (Phase 384) | [51494294014](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51494294014) | 3,067 rows reconciled across four contracts; 0 historically signal-eligible rows. | Capture/lineage only; no alpha inference. |

The SEC 13F run's append-only commit [08ee376](https://github.com/jafelix81/NuevaEstrategia/commit/08ee3766a6c15a56a6d50ad7d5ea57cd7c6d09ab) updated feed snapshots and watermarks; the run log confirms zero new accessions in run 51539937274. This is not a new holdings observation.

## Phase 787 — economic ledger

The ledger contains one completed independent observation:
- Signal known 2026-12-18; entry 2026-12-18 close; exit 2026-12-21 close.
- Candidate and 20-session momentum comparator both selected SH.
- Gross return: -55.866 bps; net at 10 bps/side: -75.866 bps.
- Paired net excess: 0.00 bps. At 5/10/20 bps per side, candidate and comparator remain identical.
- No bootstrap, sign-test or leave-one-out inference is available at n=1. The 30/60 observation gates remain unchanged.

The 2026-12-24 capture did not create a second signal: ETFIQ's public daily report remains as of Dec 21, 2026. Its methodology says flows are derived from changes in shares outstanding and NAV and do not identify who bought or sold. The flow hypothesis is market-level ETF breadth, not an institutional-identity signal. See [ETFIQ daily report](https://etfiq.com/flows/daily/), [methodology](https://etfiq.com/methodology/flows), and [flow measurement explainer](https://etfiq.com/learn/how-are-etf-flows-measured).

## Independent-alpha lab — PIT defect corrected on PR branch

Independent review of Phase 775 identified a real look-ahead defect: date-only daily returns were normalized to UTC midnight and included when their session date equaled the signal date, even for intraday signals. The interface did not carry a certified per-row close/availability timestamp.

Corrective commit [209922c](https://github.com/jafelix81/NuevaEstrategia/commit/209922cb1aab2b394b34dd736af3d837cb922bac) on branch `phase775-independent-alpha-cost-pit-gates` now:
- excludes the entire signal session from asset, market, sector and realized-volatility inputs;
- adds intraday and post-close regressions that perturb the signal-session row and require feature invariance;
- documents the conservative date-only availability rule.

**Validation status:** code and tests are committed to PR #339, but no Actions run is associated with the new commit. PR #339 remains draft and unmergeable; the Phase 775 workflow exists on the PR branch, not the default branch, so the ordinary PR trigger has not supplied validation. Do not run an economic test or call the PIT gate passed until CI validates this correction. No merge was attempted.

## Source feasibility and decisions

- Market History remains a conditional price-source candidate, not an admitted strict-PIT or survivor-free panel: its correction log does not reconstruct every historical bar's first-public timestamp, and its departed-company coverage is still being backfilled. No account, API key, paid data or vendor contact.
- Phase 499 remains the controlling MOM120 standalone rejection; Phase 426 is not a fresh holdout.
- Short Flow remains a subordinate monitor; this execution did not duplicate its work or integrate unverified findings.
- No strategy, capital, exposure, F80, production or holdout changes. Paid-data spend: USD 0.

## Global maturity

Global progress remains **15.0%** under the canonical weighted gate rubric. The new capture receipts and a code-level PIT correction do not demonstrate incremental statistical edge, net economic edge or independent OOS validation.
