# Smart Money Research execution audit — 2026-12-21 16:38 UTC

## Canonical preflight
Read the Control Center first, then the cross-chat audit dated 2026-12-01. Global evidence-backed maturity remains 15.0%; Phase 499 remains the controlling MOM120 standalone rejection and Phase 426 is not a fresh holdout.

## Actions inventory and current activity
- Repository Actions reports **9,623 total runs**. Latest 30 fetched; all 30 are completed.
- Separate repository-wide in-progress and queued queries both returned zero.
- Latest run: [Phase 614 / 50843531520](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50843531520), scheduled SEC 13F first-seen capture, created 2026-12-21 16:14:47Z; completed successfully at 16:15:35Z.
- Both jobs completed successfully. Offline regression passed **37/37** tests. Live capture processed all four feeds, passed watermark/continuity gates and committed append-only metadata.
- Artifact **17454973605**, 868 bytes, SHA-256 1e43059aafabe8fa25a9abc48f0f4c100ccf6b8ab516c14932c0a486bb5996f2, unexpired through 2027-03-21.
- Capture commit **06e092d** (full SHA begins 06e092d) advances main from f3734748. Workflow logs confirm push to main. No duplicate or manual dispatch.

## New SEC 13F capture — run 50843531520
The four feed snapshots were complete:
- 13F-HR: prior watermark found; 15 candidates scanned; one new accession, 0001867587-26-000006; one bounded metadata observation.
- 13F-HR/A: prior watermark found; seven candidates; zero new accession.
- 13F-NT: prior watermark found; three candidates; zero new accession.
- 13F-NT/A: complete empty snapshot.
- Four page observations; 28 accession occurrences across the feeds; zero cross-feed or same-feed duplicate occurrences.
- One new accession event and one metadata observation eligible at the capture layer; **research-observation eligible = 0; signal eligible = 0**.
- No filing XML/text, holdings rows or transaction rows were downloaded/persisted. Public availability is not certified. The successful feed watermark is not a holdings or alpha milestone.

The 37-test suite covers timezone-aware Atom clocks, stale/future timestamps, pagination completeness, watermark continuity, manual-run non-persistence and fail-closed behavior. The live log explicitly confirms all feeds successful and the metadata-only boundary.

## Phase 787 — exit remains pending
The frozen experiment still has one eligible SH-vs-SH signal: flow as-of 2026-12-16; positive breadth 20.368574% (210/1,031); SPY 20-session momentum −4.954686%; received 2026-12-18 19:07:04.399122Z; entry at the Dec. 18 XNYS close; exit at the Dec. 21 XNYS close.
At 16:38Z on Dec. 21, the scheduled 16:00 ET close is still in the future. Completed outcome labels = 0, independent observations = 0, cost results = 0. The merged Phase 787 workflow remains scheduled for Dec. 22 01:30Z. Do not dispatch manually, anticipate the close, substitute later TRI vintages, or change the frozen sample/thresholds. PR #350 is confirmed merged.

## Fresh public-source check (2026-12-21)
- ETFIQ's newest daily report remains Dec. 17: +$44.1bn across 3,534 funds. Its aggregate page shows +$83.6bn weekly and +$120.4bn monthly with different populations/windows. Methodology says flow is based on share-count changes and prior-count NAV; it does not identify beneficial buyers/sellers. No newer daily public observation was found. Preserve the Phase 787 frozen snapshot/hash and do not backfill aggregate series into it.
- SEC 13F public datasets list coverage July 2013–November 2026; newest September–November archive is 104.09 MB. The fresh SEC capture above is metadata-only and adds no holdings.
- Cboe's short-interest listing includes files through Dec. 18, 2026. Checked publication date only; no file downloaded or reanalysed because Short Flow owns that stream.

Sources: https://etfiq.com/flows/daily/ ; https://etfiq.com/flows/ ; https://etfiq.com/methodology/flows ; https://www.sec.gov/data-research/sec-markets-data/form-13f-data-sets ; https://www.cboe.com/markets/us/equities/market-statistics/short-interest/.

## PRs, branches and research disposition
- PR #350 is merged (confirmed via PR metadata); Phase 787 is active on main. Relevant open drafts include #339–#342 and #348–#349; the first open-PR page is limited to 100 results.
- Branch search for Phase 787 returned the known phase787-etfiq-equity-flow-breadth-oos branch and a continuation cursor; not a full branch census.
- No PR or branch changed.
- Phase 775–777 remains an offline corrected harness only; no admissible broad PIT stock/delisted-return panel has been admitted. Do not extend harness-only work without a lawful source that enables a concrete test.
- Incremental statistical alpha: not demonstrated. Net economic edge after costs/risk: not demonstrated. Independent chronological OOS: not demonstrated.
- Phase 499 remains MOM120 rejection; Phase 426 is not reused; F80 remains optional.
- Global maturity remains **15.0%**. This capture improves prospective metadata coverage only and does not change any scored evidence gate.
- No paid data, vendor contact, manual dispatch, production/strategy/parameter/exposure/capital change.

## Next action
After the Dec. 21 XNYS close, let the scheduled Dec. 22 Phase 787 capture run. Verify first-seen timestamps and both TRI values before calculating the frozen trade's gross and paired net outcomes at 5/10/20 bps per side. If either source receipt or price vintage fails the gate, retain a missing/pending label. Continue 13F source/lineage work only when it can enable a concrete holdings test; no signal is admitted by this metadata capture.
