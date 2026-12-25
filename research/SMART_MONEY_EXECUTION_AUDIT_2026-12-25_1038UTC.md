# Smart Money Research execution audit — 2026-12-25 10:38 UTC

## Required reads and repository state
- Read `research/SMART_MONEY_RESEARCH_CONTROL_CENTER.md` first and `research/SMART_MONEY_RESEARCH_CROSS_CHAT_AUDIT_2026-12-01.md` before acting.
- Default-branch head at inspection: `d3206aea40dfa8b5dca01d52f6ac73a79fa39d66`.
- Open PR inventory and branch search refreshed. Branch search returned a paginated 100-entry page with a continuation cursor; no exhaustive branch count is claimed.
- No research workflow was dispatched or rerun. No PR/branch was merged, closed, or modified.

## Latest workflow evidence inspected
### SEC 13F Phase 614 — [run 51763365698](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51763365698)
- Both `offline-regression` and `live-capture` completed successfully.
- All four feeds completed; 33 accession observations were reconciled.
- Live summary: 0 new accessions, 0 metadata-observation-eligible accessions, 0 research-observation-eligible observations, 0 signal-eligible events; no holdings were downloaded.
- Metadata artifact [17840215526](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51763365698/artifacts/17840215526) is 843 bytes and remains unexpired.
- Live job log was inspected; feed watermark/continuity gate passed.

### Phase 787 ETFIQ — [run 51749829766](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51749829766)
- Offline regression and live capture completed successfully; 17/17 offline tests passed.
- Artifact [17834637496](https://github.com/jafelix81/NuevaEstrategia/actions/runs/51749829766/artifacts/17834637496) remains unexpired; ZIP digest `d49a03d1379a209a02a91800bf9e40f3751451b045fd0b8379a0202fba4b2a68`.
- Latest captured ETFIQ flow vintage was as-of 2026-12-22 and first received 2026-12-25 07:46:51Z. Against the last completed XNYS session 2026-12-24 it was two sessions old. Coverage was 1,287 valid stock ETFs and positive-flow breadth 19.1919%, but the frozen freshness gate rejected it. No new eligible signal or completed outcome was added.
- The previously recorded first completed outcome remains n=1: SH selected by both candidate and momentum comparator; candidate-minus-comparator excess 0.00 bps at all tested cost levels. This is descriptive only, not inferential evidence.

## Short Flow legacy artifact recheck
- Searched recent Short Flow commits; no new monitor evidence has been added since the 2026-12-01 monitor update.
- Queried artifact listing for run [40098425254](https://github.com/jafelix81/NuevaEstrategia/actions/runs/40098425254): no artifacts are now returned.
- Attempted exact download of artifact `12562171831`; GitHub returned HTTP 404.
- Therefore the previously flagged 1,382-file raw CNMS artifact is no longer retrievable through the Actions artifact API. Cause (expiry vs. deletion) is unknown; do not claim which occurred. The specific retention/removal owner-review item is closed. This does not establish FINRA rights clearance or lift the Phase 683/684 hold on new capture/use.

## PR and research-code disposition
- #351 remains stale/diverged draft; its old statement that the scheduled Phase 787 run did not exist on default branch is superseded. Do not merge.
- #342 ETFIQ source pilot; #339–#341 independent-alpha/PIT; #348 Market History PIT pilot; #354/#356 Market History endpoint/census remain drafts/unpromoted.
- Phase 775 cost arithmetic exists in current main, but the independent-alpha hypotheses remain NOT TESTED; Phase 776/777 are PIT harness gates, not economic results.
- Market History authenticated pilot remains blocked on user-provisioned `MARKET_HISTORY_KEY`; no key was available to this execution. No paid access or spend.

## Decision
- No Short Flow evidence qualifies for integration as a new predictive finding.
- Phase 499 remains the controlling MOM120 standalone rejection; Phase 426 is not a fresh holdout.
- No statistical alpha, net economic edge, or independent chronological OOS validation has passed. Global maturity remains **15.0%**. No F80/strategy/production/capital/exposure change. Paid-data spend USD 0.
