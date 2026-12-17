# Smart Money Research execution audit — 2026-12-17 03:38 UTC

## Scope and operational review
Read the canonical Control Center first, then the 2026-12-01 cross-chat audit and the prior 2026-12-17 02:38 UTC execution record. Current main advanced through scheduled SEC captures to `623ca5d9f90fc8f8e0b3190a41ee973bead04f89`. No Short Flow work was duplicated.

Relevant latest Actions:
- [Form 144 run 49962850172](https://github.com/jafelix81/NuevaEstrategia/actions/runs/49962850172): both offline-regression and live-capture jobs succeeded. The 144 and 144/A feeds completed pagination with no feed-window gap; 36 new feed entries produced 34 unique new accessions after two cross-feed overlaps. All 34 XML documents resolved and parsed; 209 structured detail rows appended; zero parse errors and zero source-hash mismatches. The ledger now has 3,374 accessions / 21,728 detail rows. The 34 new accessions are research-observation eligible only; public-availability certified = 0; signal-eligible = 0. Post-capture acceptance reconciliation covers all 3,374 event accessions, recovers 350 acceptance timestamps, leaves zero unresolved, and still certifies zero public availability. Crosswalk remains descriptive: 29 proposed-sale matches, 13 multi-owner quarantines, 10 ambiguous transaction-reuse quarantines, five Form 4 accessions without single-owner identity, zero signal-eligible matches. Artifacts 17075093236, 17073529767, 17073849135, 17073454959, 17075073154 and 17075535630 are unexpired; their registry digests match upload-log SHA-256 values.
- [SEC 13F run 49968565385](https://github.com/jafelix81/NuevaEstrategia/actions/runs/49968565385): both jobs succeeded; 37/37 offline tests passed. The scheduled poll completed all four feed snapshots, found the prior watermarks, recorded 22 feed/page observations, and appended zero new accessions. No filing XML, holdings, or signal observations were admitted. Artifact 17076303726 is unexpired; digest matches `740dc295312ca97068c83acaf16ee71cc84f56135e4f8197fd1f4ff299031844`.
- No workflow was dispatched. The two latest SEC runs inspected are complete. The connector does not expose a repository-wide Actions run-list query in this execution, so no claim is made about all currently queued/running runs or a latest-30 census.

Repository review:
- All six branch-search pages were inspected: 512 branch names total.
- Exact PR checks: #339, #340, #341, #342 and #1 remain open Drafts. No branch or PR was changed. The prior 105-open-PR inventory is not newly recounted in full during this run.

## New price-source feasibility finding
Market History's public status page, checked 2026-12-16 23:03:12 UTC, shows the website and query API operational and `stocks/us` green (last successful refresh 2026-12-16 15:13 UTC). Its live stocks page reports 20.8K symbols, bars from 2016-01-01 through 2026-12-15, and explicitly warns that departed companies missed by the universe are still being added. The Explore page renders an AAPL daily sample; the public sample documentation now explicitly allows no-key daily stock bars with `start/end` over the last two years, one request per address every 30 seconds. This is broader than the previously recorded “newest 100 only” description.

The source also documents:
- Raw bars are stored as traded; changes to stored bars occur through a corrections log with `published_at`, ticker, range, changed fields and correction type.
- Corporate actions (splits, dividends, symbol changes, mergers, etc.) are published separately from 2016; announced actions can appear up to 90 days ahead and later be withdrawn.
- Adjusted history is recomputed from the current action table and changes as new actions land; exact reproducibility requires retaining raw bars and the action vintages used.
- Daily bars are generally published about 12:00 UTC the following day. This is a typical cadence, not an immutable per-bar first-public timestamp.

Disposition: **conditional candidate for a bounded free prospective/daily-price pilot**, not admitted as a historical cross-sectional alpha panel. The public universe is not certified survivorship-free; departed-company backfill is still in progress; no historical point-in-time membership or immutable per-bar first-public timestamp is documented. The corrections feed provides publication timestamps for revisions, but not proof of each original bar's first publication. The raw API endpoint could not be retrieved as a raw file in this run; no bar/action/correction files were archived and no hashes were produced. No paid bars, account, key or purchase was used.

## Public source cross-check
The SEC page still lists the September–November 2026 Form 13F ZIP at 104.09 MB. The SEC page describes the dataset as as-filed structured filing data and warns it omits some filing metadata and may contain extraction errors. The direct archive download attempt failed; no bytes, SHA-256 or manifest were obtained. The 13F aggregator's current status still says Q3 2026 holdings are processing, with the SEC filings present but not yet published on its holdings/API product; do not treat that as a completed holdings feed.

Fresh public ETF snapshots remain heterogeneous and are not project-owned PIT vintages:
- TickerInside's Dec 15 close reports a three-close net outflow of USD 2.77bn across measured ETFs; its page states that figures are derived from issuer holdings files and that the stock-level file is a holdings-change measure with corporate actions left out.
- ETFIQ as of Dec 14 reports daily net outflow USD 1.6bn across 3,533 funds and weekly net outflow USD 794m across 3,309 funds; 54 two-session observations are excluded from the one-day total.
- ETF Channel's Dec 16 report reports USD 22.9bn day-over-day net outflows across its own ETF universe.
These figures use different universes, methods and windows and were not spliced or promoted to signals.

## Scientific disposition
Global maturity remains **15.0%** under the canonical gate rubric. The Form 144 capture improves bounded metadata/structured-detail coverage, but does not certify public dissemination or make a signal eligible. No incremental statistical edge, net economic edge or independent chronological OOS result changed. Phase 499 remains the controlling MOM120 rejection; Phase 426 is not a fresh holdout; Phase 29 and Phases 775–777 remain unpromoted until the corrected costs/PIT/universe conditions are satisfied. F80 remains optional.

No Short Flow execution, paid data, vendor contact, account/key creation, workflow dispatch, strategy, production, portfolio or capital change.
