# Smart Money Research — execution addendum (2026-12-02 13:30 UTC)

## Latest repository and capture audit

- Re-read the canonical Control Center and the required cross-chat audit before acting. GitHub reports 9,422 workflow runs in total; the latest 100 are all completed, with zero queued/in-progress. Latest scheduled captures remain Form 4 [run 46866383380](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46866383380) and 13F [run 46870102791](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46870102791). Both jobs in each run passed; logs and uploaded artifacts were downloaded and inspected.
- Form 4 artifact [15596176005](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46866383380/artifacts/15596176005), SHA-256 e81dab275f38521b857dd3032f6306d2ac498fac3f3cee4c4a3b85cb086f1269: 477 new bounded accessions; 1,017 entity-observation rows; zero exact duplicate entity-key groups/rows, missing issuer entities, CIK/path mismatches, or quarantined entity accessions. The Form 144/Form 4 crosswalk has 20 proposed-sale matches across 18 Form 4 accessions; nine multi-owner accessions and 13 accessions without a single-owner identity remain excluded. Intraday execution time and historical F80 membership are not verified. Public availability certified = 0; research-observation eligible = 0; signal eligible = 0. The offline regression passed 92/92.
- 13F artifact [15597128589](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46870102791/artifacts/15597128589), SHA-256 0c143494f6129632c61742393343b8e1b4079f40e52963452766225c5af02a4f: 15 new bounded metadata observations (nine 13F-HR and six 13F-HR/A); all four feed snapshots complete. No filing XML/text or holdings rows were downloaded. Metadata-observation eligible = 15; research-observation eligible = 0; public availability certified = false; signal eligible = 0. The offline regression passed 37/37.
- Re-enumerated 508 branches and 106 open PRs (100 on page 1, six on page 2). Against current main at the audit snapshot, the 13F stack (#332–#335, #338) is 95 commits behind; independent-alpha #339–#341 is 54 behind; ETFIQ #342 is 32 behind; coordinator #343 is 17 behind. These branches remain divergent. No PR was merged and no branch was rebased blindly.
- Short Flow was not duplicated. No newer verified Short Flow evidence was available to integrate.

## Independent-alpha code review — strict PIT membership correction

A direct review of the Phase 775–777 residual-low-volatility builder found that it derived the candidate cross-section from the sector map alone. It did not require the independent bitemporal security-membership map. This could silently omit an active member with a missing sector assignment and could allow a sector-map row for a non-member to define universe membership. That is a genuine gap in the strict-PIT universe gate, even though the existing 37-test suite passed.

Corrected the existing draft PR #341 branch phase777-strict-pit-clock-and-universe-scope in commit [62bba7cc5087b548fbd113f88e5db7835f582791](https://github.com/jafelix81/NuevaEstrategia/commit/62bba7cc5087b548fbd113f88e5db7835f582791):

- The residual-volatility builder now requires a separate bitemporal membership map and obtains its cross-section only through point_in_time_universe.
- Sector data can no longer create universe membership.
- Every active member must have a known sector assignment; missing assignments fail closed.
- The regression fixtures now pass an explicit membership map, verify that future/non-member sector rows are ignored, and verify that an active member without a sector assignment causes failure.

**Validation limitation:** the new commit is visible on PR #341, but no workflow run has been triggered for it. The existing Phase 777 result (37/37) validates the prior commit only, not this follow-up. The repository's Phase 775 workflow is not present on main, and the available GitHub connector exposes no workflow-dispatch operation. Do not describe the new patch as CI-passed until a hosted or reproducible local test run covers commit 62bba7c. PR #341 remains draft and 54 commits behind main; it must be refreshed and tested in dependency order before integration.

## Disposition

- No market-price panel was admitted, no backtest or economic test ran, and no candidate alpha, bootstrap/LOO, net edge or independent OOS result is claimed.
- Phase 499 remains the controlling MOM120 standalone rejection; Phase 426 is not a fresh holdout. F80 remains optional; production unchanged; paid-data spend USD 0.
- The global maturity estimate remains **15.0%**. The new membership guard improves implementation correctness but does not change source feasibility or any statistical/economic evidence gate.
- The FINRA Phase 20C artifact and the two ETFIQ Phase 779 artifacts remain subject to the previously recorded owner retention/rights review. No deletion or rights determination was made.
