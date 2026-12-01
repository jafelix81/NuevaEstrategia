# Smart Money Research — evidence addendum (2026-12-01)

## Executive disposition

No signal was promoted. No incremental statistical/economic edge, independent OOS result, bootstrap/LOO robustness, or holdout result was demonstrated. No strategy, universe, parameters, exposure, costs, holding-period policy, or production logic changed. Data spend remains USD 0.

The prior 69% global estimate was provisional and is withdrawn. The single global measure in the Control Center is now **pending re-baseline** until a documented gate-weighting rubric can distinguish data readiness from edge, independent OOS, and integration. No chat-local percentage is authoritative.

## SEC 13F — Phases 754–757

The current research is in a stacked, unmerged PR sequence: [#321 Phase 754](https://github.com/jafelix81/NuevaEstrategia/pull/321), [#322 Phase 755](https://github.com/jafelix81/NuevaEstrategia/pull/322), [#323 Phase 756](https://github.com/jafelix81/NuevaEstrategia/pull/323), and [#324 Phase 757](https://github.com/jafelix81/NuevaEstrategia/pull/324). All remain draft; #324 is based on the Phase 756 branch. Phase 757's offline and live jobs passed in [run 46557265385](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46557265385), including 14 regression tests and the live SEC retrieval.

- Phase 755 reconciled primary-document filer identity for 15/15 frozen feed observations; the accession-prefix/path-CIK anomaly was resolved by the primary filing identity. No ticker identity or historical universe membership is implied.
- Phase 756 passed 18/18 acceptance-header checks across 15 feed observations plus three amendment-chain documents. The 15 feed observations were first seen after acceptance; the conservative next eligible XNYS session open is 2026-12-01 09:30 ET for this cohort.
- Phase 757 found exactly one Information Table XML for 15/15 filings: 4,243 rows and 1,997 distinct as-filed CUSIPs. It used eight SEC Official Lists matched to each filing's report-period quarter (2024Q4–2026Q3), not one latest list for every filing. The archived list files are linked from the [SEC Official List page](https://www.sec.gov/rules-regulations/staff-guidance/official-list-section-13f-securities). Exact initial public-release timestamps for the historical list files were not independently captured.
- Across the 4,243 rows: 4,227 were on the current list for their report quarter, two carried a deletion status, 14 were absent, and three had CUSIP check-digit mismatches. There were no mixed active/deleted status conflicts. All three check-digit mismatches occur in one 13F-HR filing; the 14 absent rows occur in three filings. No identifier was repaired or fuzzy-matched.
- The Q3 2026 list illustrates why identifiers must be adjudicated rather than guessed: the Vestor restatement reports Arista as CUSIP 040413106, while the SEC list carries Arista Networks at 040413205; the list marks Exxon Mobil CUSIP 30231G102 as deleted and separately marks 30233Q209 for ExxonMobil Holdings as added. These are identity/status discrepancies, not automatic corrections.
- 923 rows contain FIGI (21.7%); 141 rows have a nonblank PUTCALL field. Eighteen selected-field position fingerprints repeat in one NewEdge filing; no rows were deduplicated, and these fingerprints are not assumed to be erroneous duplicates.
- Seven White Sand filings form a one-manager, seven-quarter series; they are not seven independent managers. Both 13F-HR/A filings are restatements and are not treated as new manager events.
- This is a bounded 15-filing feasibility sample, not a historical universe census. Effective-dated CUSIP-to-issuer/class-to-ticker mapping, historical universe membership, holdings-change features, return tests, incremental alpha, chronological OOS, bootstrap/LOO, and holdout remain untested. Form 13F is delayed quarterly holdings, not transaction/order flow.

The reproducible Phase 757 report, JSON, and metadata-only row CSV are in PR #324 under research/PHASE757_SEC13F_INFOTABLE_AVAILABILITY_COVERAGE_2026-11-30.md. The PR remains draft pending manual review of the deleted/absent/check-digit cases and repeated fingerprints.

## Form 4 — Phase 746 final disposition

The latest primary adjudication artifact from [run 46456174940](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46456174940) contains 620 sampled accessions: 615 exact reconciliations, three quarantined bulk/primary discrepancies, and two fetch/parse failures. The sample remains incomplete for signal work. The quarantines are retained; no owner/transaction attribution, discretionary intent, historical universe membership, or signal eligibility is inferred. No return or alpha test was run.

## Short Flow — subordinate stream, no new evidence

The latest verified FINRA first-seen panel remains the single 2026-11-27 trade-date observation: 327/335 reference symbols (97.61%). Eight symbols had no row; absence is not zero. Duplicate-symbol handling quarantined all rows for BCPC and TPC across seven diagnostic/bootstrap files (14 symbol-date groups, 28 row occurrences). The 2026-11-26 file returned HTTP 403. The 2026-11-27 panel remains research-observation eligible only; every row remains signal-ineligible.

The canonical poll ledger confirms no newer FINRA observation after 2026-11-27. Phase 683/684's direct-CDN rights hold removed the scheduled poll; manual live collection requires explicit rights clearance. Phase 593's short-flow hypothesis remains no-go. The Short Flow monitor's 2026-11-30 check found no new source evidence; it has no separate global progress measure and must not duplicate the rights-paused collector.

## Other sources and next gates

- CFTC TFF remains low-frequency context; no new historical signal-eligible rows.
- SEC MIDAS remains conditional liquidity/market-quality context; historical PIT/security identity and actual ZIP ingestion are not passed.
- FTD remains parked pending an effective-dated security master and date-appropriate universe.
- Options/OPRA remains parked; no quote, vendor contact, or purchase is authorized.
- SEC 13D/G remains a potentially useful free disclosure path, but its bounded manual live-sample gate is still pending review/merge and a deliberate manual run with the configured SEC user agent.
- F80 remains an optional benchmark. If a different universe or strategy produces stronger robust evidence, change direction without preserving F80 architecture for its own sake.

### Next research gates

1. Compare the Vestor Q3 restatement and its parent/amendment chain; determine whether the nine non-current CUSIPs reflect stale identifiers, report construction, or a legitimate class/security transition.
2. Adjudicate the 14 absent CUSIPs, two deletion-status rows, and three check-digit mismatches against original filing XML and quarter-specific Official Lists. Never auto-correct.
3. Expand the 13F cohort across independent managers and historical quarters; build an effective-dated CUSIP/issuer/class/security map and test universe coverage without assuming F80 is mandatory.
4. Keep Form 4 owner/transaction-line reconciliation separate from return testing until the 615/620 sample's three quarantines and two failures are resolved.
5. Keep Short Flow paused under the existing rights hold; do not schedule or dispatch direct-CDN polling without the required clearance.
6. Promote nothing until a candidate survives strict availability/execution timing, identical exposure and costs, chronological OOS, bootstrap/LOO, and independent holdout.

*This addendum is an evidence snapshot, not a strategy change. No paid data; USD 0 spend.*
