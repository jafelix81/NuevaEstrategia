# Smart Money Research execution audit — 2026-12-24 21:38 UTC

## Scope and repository state

Read the canonical Control Center and the 2026-12-01 cross-chat audit before work. Default branch is `main`; latest observed main commits include the Phase 789 evidence note and a scheduled SEC 13F first-seen capture append. Latest 20 Actions runs were inspected. No run was queued or in progress at the time of inspection.

Relevant current runs:
- Phase 790 full historical universe census, run [51654814043](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51654814043), completed successfully. Its single job passed.
- Phase 789 live endpoint capture, run [51636284224](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51636284224), completed successfully; its limitations remain as recorded in the Control Center.
- Phase 775 corrected independent-alpha gates, run [51617013291](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51617013291), passed 43/43 deterministic tests on its branch.
- Scheduled coordinator dry run [51669678759](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51669678759) succeeded and dispatched no work.
- Scheduled SEC 13F first-seen capture [51670762880](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51670762880) succeeded. It is a source-monitoring run, not an alpha test.

PR #356 is the current Phase 790 draft on `phase790-market-history-full-universe-census-r2`; it is not merged. PR #354 remains a draft for the Phase 789 endpoint smoke test. Other open drafts #339–#351 remain divergent/legacy or subordinate work; no duplicate branch, workflow, merge, or strategy change was made. The Short Flow monitor was not duplicated.

## Phase 790 — live paginated historical-universe census

Inspected the actual job logs and downloaded artifact [17796585902](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51654814043/artifacts/17796585902), not only the workflow summary. Artifact SHA-256: `360434ba7d46777776cc6e76ec2236ce0944f90ad6d04ba64e00ead7540e572f`.

The public no-key `stocks/us` universe endpoint was traversed sequentially for timeframe `1d`, start `2016-01-01`, end `2026-12-24`:
- Page 1: 20,000 instruments; continuation cursor `WHG`.
- Page 2: 866 instruments; terminal page.
- Total: **20,866 catalogue rows**.
- 20,866 unique `symbol_id` values and 20,866 unique `symbol` keys; zero duplicates.
- All rows contain a symbol identity and first/last history span.
- 1,020 rows have a `ticker` lookup alias of the form `id:<symbol_id>`; retain `symbol_id` as the durable identity and do not assume the ticker string is a unique issuer/security key.
- 6,511 rows have their last stored bar before 2026-01-01; 1,875 end before 2020-01-01. This confirms the catalogue is not merely the current active list.

Raw JSON pages, response headers, local UTC request/receipt bounds and SHA-256 hashes are preserved in the 30-day Actions artifact. Both pages returned HTTP 200. The census used no bars endpoint, API key, account, billed route, export, vendor contact or paid data.

### Interpretation and source admission

This is a material source-feasibility improvement: we now have a reproducible, paginated, broad historical instrument catalogue with stable provider IDs and many ended histories. The provider's current public documentation describes its universe route as including delisted companies and earlier holders of reused tickers; the changelog also says departed-name backfill is being added in batches. Therefore the traversal is complete for the endpoint response, but **the provider catalogue's global completeness is not certified**. The 20,866 count must not be called a complete survivorship-free universe without external reconciliation.

The catalogue does not establish point-in-time price vintages, effective-dated issuer/security identity, corporate-action completeness, terminal delisting proceeds, or executable outcomes. The Phase 789 corrections capture already proved that historical bars can be revised after their observation dates; raw present-day history is not PIT by itself.

Current API documentation further constrains the no-key daily-bars route: one ticker at a time; with dates/cursors it pages only within the last two years, with one such request per address every 30 seconds. Other timeframes or multiple tickers require the keyed query route. This is decisive for the research calendar: the two-year anonymous price window overlaps the already embargoed 2024-01-01–2026-12-01 research interval and cannot provide the old discovery/validation history from 2017–2023. Only the short post-2026-12-02 holdout tail is unembargoed, far below the minimum independent rebalance count. No account/key was created and no paid access was used.

Public documentation checked on 2026-12-24:
- API reference: https://getmarkethistory.com/docs/api/reference (anonymous daily preview limits, catalogue and route semantics).
- Exports/universes: https://getmarkethistory.com/docs/exports/ (universe route description and keyed exports).
- Reliability: https://getmarkethistory.com/docs/reliability (daily publication cadence and corrections).
- Changelog: https://getmarkethistory.com/docs/changelog (departed-name backfill and historical corrections).

## Disposition and next gate

- **Admit Phase 790 only as a catalogue/identity discovery source**, not as a strict-PIT price or return panel.
- Keep PR #356 draft pending review and source-completeness reconciliation; no reason to merge it as a strategy/data admission.
- Do not run a historical stock backtest on present-day bars or the anonymous two-year preview. That would either violate PIT or reuse embargoed dates.
- Next source gate should be a bounded, no-purchase check of identity continuity for selected ended/reused instruments and a correction-vintage reconstruction feasibility test. If a full historical price route requires a key or payment, stop and preserve the blocker rather than create an account or incur spend without authorization.
- Continue the corrected independent-alpha lab as a harness only until an admitted price/terminal-return source unlocks a concrete economic test. Phase 499 remains the controlling MOM120 standalone rejection; Phase 426 is not a fresh holdout.

Global maturity remains **15.0%**. The source-feasibility gate has stronger catalogue evidence, but no score change is warranted: no admitted PIT price panel, no incremental statistical edge, no net economic edge and no independent OOS validation. No Short Flow finding was integrated, no paid data was purchased, and no strategy/F80/production/capital/exposure change was made.
