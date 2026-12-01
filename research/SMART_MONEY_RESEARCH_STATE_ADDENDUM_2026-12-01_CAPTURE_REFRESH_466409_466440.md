# Smart Money Research — scheduled capture refresh (2026-12-01)

**Scope:** verification of the latest SEC Form 4 and SEC Form 13F scheduled capture runs after Phase 769. This is a capture/lineage update, not a new predictive phase.

## SEC Form 4 — run 46640917600

- Poll window: 2026-12-01 11:54:36–11:54:46 UTC. Both jobs completed successfully; the offline regression job passed 92 tests. Artifact: [phase476-sec-form4-first-seen](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46640917600/artifacts/15484448441).
- The Form 4 feed returned 175 new unique accession events across 6 pages. The 4/A feed added no new accession; its latest feed timestamp was 2026-12-01 02:55:04 UTC. The Form 4 feed's latest timestamp was 11:26:28 UTC.
- Of the 175 new event rows, **174 have a bounded first-seen metadata interval and one is unbounded**. The unbounded accession is `0001628280-26-076297`: its feed `updated` timestamp is 2026-11-30 22:40:32 UTC, earlier than the previous successful poll end at 2026-11-30 22:41:07 UTC. Its disposition is `FEED_TIMESTAMP_NOT_AFTER_PREVIOUS_POLL`. Preserve it, but do not backdate or treat it as a new bounded observation.
- The 175 rows include 173 Form 4 and 2 Form 4/A submissions in the Form 4 feed snapshot; two cross-feed duplicate occurrences were detected and retained in provenance. The combined ledger added 368 keyed entity-observation rows, with 0 exact duplicate entity-key groups, 0 cross-page duplicate-key groups, 0 missing issuer entities, 0 path/entity CIK mismatches, 0 quarantined entity accessions, and 0 unknown entity roles. The 189 repeated accession occurrences represent multi-entity filing observations, not 189 duplicate transaction rows.
- Structured backfill attempted 10 accessions, parsed all 10, appended 39 transaction-detail rows and 43 footnote-reference rows, and left 4,160 bounded accessions for later backfill. Fetch/parse unresolved = 0.
- The descriptive Form 144/Form 4 crosswalk remains non-signal: 19 proposed-sale matches across 17 Form 4 accessions, 0 prior-sale matches, 9 multi-owner accessions quarantined, 10 Form 4 sale accessions without a single-owner identity, and 3 ambiguous transaction-reuse cases quarantined.
- Public availability certified = 0; research-observation eligible = 0; signal eligible = 0. The run did not authorize alpha testing or change production.

## SEC Form 13F — run 46644004277

- Poll window: 2026-12-01 12:14:01–12:14:22 UTC. Offline regression passed 37 tests; live capture and all four feed snapshots succeeded. Artifact: [phase614-sec-13f-first-seen](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46644004277/artifacts/15485513895).
- Four feed pages were observed: 16 candidate entries in 13F-HR and 16 in 13F-HR/A; both had 0 new accessions and their prior watermarks were found. The latest feed timestamps remain 2026-11-30 21:20:19 UTC (13F-HR) and 21:58:15 UTC (13F-HR/A). The 13F-NT and 13F-NT/A snapshots were empty and complete.
- The poll added no new accession observations, downloaded no filing XML or holdings rows, and had 0 same-feed or cross-feed duplicate occurrences. Public availability certified = 0; research eligible = 0; signal eligible = 0.

## Repository and coordination audit

- Both latest runs' jobs completed successfully; no Actions run was active in the latest repository run window.
- Main was advanced by the capture commits to `accc4c2`; the append-only Form 4 and 13F ledgers and state files are persisted on main.
- PRs #332–#335 remain open drafts in the sequential 13F vintage/reconstruction stack; #336 remains an open draft for Phase 769. None has a submitted review. #336 and #332 are currently non-mergeable; do not merge the stack merely because its individual workflows passed.
- The unassociated branch `control-center-evidence-reconciliation-2026-12-01` is 2 commits ahead / 40 behind main and has no PR; its control-center edits are superseded. Do not merge it.
- No new Short Flow evidence was imported. The direct-CDN rights hold remains in force. The Phase 769 Russell high-crowding feature remains only a feature observation (three prospective observations, one high); no price outcome is yet available or inspected.

## Disposition and next gates

1. Keep `0001628280-26-076297` unbounded; investigate the feed-order/updated-time anomaly without assigning it a false first-seen interval.
2. Continue the existing scheduled Form 4 capture and bounded structured-detail backfill; do not run duplicate manual polls.
3. Continue the 13F first-seen poll. The current feed watermark is stable; any later accession must retain its first-seen interval and separate report-quarter / filing-date Official List status.
4. Continue the Phase 768 seven-quarantine review and broaden the 13F sample only after identity, reportability, and point-in-time availability gates are defensible.
5. For CFTC TFF, wait for the Russell first eligible session's price path to mature; do not inspect future outcomes before the frozen adjusted-price/VIX source and capture policy are documented.

**Global progress:** remains pending re-baseline. This refresh improves prospective capture coverage and exposes one unbounded Form 4 accession; it does not demonstrate incremental statistical/economic edge or independent OOS validation. F80 remains optional. No strategy/production change. Paid data spend: USD 0.
