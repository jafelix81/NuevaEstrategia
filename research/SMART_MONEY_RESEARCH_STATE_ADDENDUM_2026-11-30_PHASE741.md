# Smart Money Research State Addendum — 2026-11-30 (Phase 741)

## CFTC TFF historical coverage and PIT feasibility

Phase 741 upgrades CFTC TFF from a limited-history watch item to a **conditional historical-source candidate**.

- CFTC FAQ states TFF historical data back to 2006-06-13.
- The official Historical Compressed page lists annual TFF Futures-Only and Futures-and-Options-Combined archives from 2009 onward, plus a 2006–2016 historical file.
- Public TFF Data Hub/OData is available; Futures-Only was last updated 2026-11-20. The current static TFF report at this checkpoint remains positions as of 2026-11-17.
- Tuesday position date is not public availability. Ordinary release is Friday 3:30 p.m. ET, but holidays and disruptions can delay it. The 2026 schedule marks 2026-11-30 as a delayed release. The 2025 appropriations lapse demonstrates why a nominal Friday rule is not a valid historical availability clock.
- CFTC's 2026-10-27 semiweekly COT announcement focuses on agricultural-market transparency and does not explicitly confirm TFF applicability. Do not alter TFF cadence until the agency publishes and the archive demonstrates a TFF-specific change.
- TFF categories are coarse business-purpose classifications, not beneficial-owner identities or proof of informed trading. Use only as a potential broad market-regime feature, not single-stock flow.

**Disposition:** conditional GO for a free historical archive/hash/schema/revision and actual-publication-calendar audit; NO-GO for historical feature use until revision-vintage and PIT gates pass.

Phase 742 will inspect official annual archives, compare archive vintages with Data Hub, reconcile report dates to actual release dates and special announcements, and keep Futures-Only and Combined separate. No files were downloaded in Phase 741; no new data counts or hashes are claimed. No model tests or signal promotion. Data spend USD 0. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.


## Integration and repository validation

- PR [#308](https://github.com/jafelix81/NuevaEstrategia/pull/308) merged on 2026-11-30 10:51:31 UTC; merge commit c249235cf53bd7c0e376c51c6df124ed386ae804.
- Phase 460 regression [Run 46403870408](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46403870408) and Phase 461 regression [Run 46403870348](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46403870348) both succeeded. No Phase 741 code or external-data workflow was added because this phase is a source-feasibility document only.
- Post-merge check found no active or queued Actions runs.
