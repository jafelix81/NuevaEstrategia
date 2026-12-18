# Smart Money Research execution audit — 2026-12-18 16:38 UTC

## Canonical preflight
Read `research/SMART_MONEY_RESEARCH_CONTROL_CENTER.md` first, then `research/SMART_MONEY_RESEARCH_CROSS_CHAT_AUDIT_2026-12-01.md`. The prior canonical global maturity remains 15.0%; no conflicting chat-local percentages adopted. Latest main before this audit was `d966ffdc1d38c9ac453ab6bee357f6f75a8dd063`.

## New Form 4 capture
Scheduled workflow [50336560961](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50336560961) completed both jobs successfully:
- `offline-regression`: 92/92 tests passed.
- `live-capture`: Form 4 and Form 4/A polls complete; both watermarks found, no page errors, no incomplete-poll suppression.
- Form 4: 89 new unique accessions / canonical event rows; 89 bounded feed-metadata rows; 89 multi-entity accessions; 93 same-feed repeated accession/entity occurrences are expected multi-entity grain, not duplicate events. Across both feeds: 184 entity-observation rows, zero exact duplicate entity-key groups, zero duplicate entity-observation rows, zero path/entity CIK mismatches, zero missing issuer entities, zero quarantined entity accessions.
- Form 4/A: no new accession; prior watermark unchanged.
- Critical gate: `research_observation_eligible_rows=0`, `public_availability_certified=false`, `signal_eligible_rows=0`. Bounded feed metadata must not be confused with first-public availability.
- Scheduled Phase 510 detail backfill and Phase 525 owner-identity backfill ran. Owner sidecar now covers 450 accessions; 10 single-owner filing-grain identities were added in this run, 20 bounded accessions remain; transaction-line attribution remains unverified.
- Form 144/Form 4 crosswalk: 32 proposed-sale rows across 29 Form 4 accessions; 13 multi-owner accessions quarantined; seven sale accessions without single-owner identity; 10 ambiguous transaction-reuse quarantines; zero signal-eligible matches. Historical F80 membership remains unverified.
- The run's poll timestamps are 16:19:53–16:20:05 UTC on Dec. 18. The capture pushed main commit `d966ffdc1d38c9ac453ab6bee357f6f75a8dd063`.
- Artifact [17244393205](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50336560961/artifacts/17244393205) is unexpired through 2027-03-18; ZIP SHA-256 `50e86422c1fd95fa518c0893536e24279deaa9102c4aca0908889ae7a1e4f4b7`.

## Current source-clock checks
Fresh official CFTC search:
- [Release schedule](https://www.cftc.gov/MarketReports/CommitmentsofTraders/ReleaseSchedule/index.htm) says COT reports release at 3:30 p.m. Eastern, Wednesday (prior Monday positions) and Friday (prior Wednesday positions). It lists Dec. 18, 23 and 30, 2026.
- [CFTC Dec. 14 announcement](https://www.cftc.gov/PressRoom/PressReleases/9336-26) confirms the semiweekly regime began Dec. 16 and applies to all existing COT reports, including TFF.
- At 16:38 UTC Dec. 18, the Dec. 18 release was still future-due at 20:30 UTC. Do not declare it missed or dispatch a manual poll. Existing Phase 384 weekday polling owns capture. Keep legacy weekly 4/52-report features suppressed over 2–5 day gaps pending a separately preregistered semiweekly definition, warm-up and prospective validation.
- [SEC Form 13F archive](https://www.sec.gov/data-research/sec-markets-data/form-13f-data-sets) lists July 2013–November 2026 and the Sep–Nov 2026 ZIP (104.09 MB). This is quarterly as-filed data, not a public-first-seen intraday clock; no new download/holdings reconciliation occurred in this run.

## PR / Actions limitations
PR [#349](https://github.com/jafelix81/NuevaEstrategia/pull/349) remains open and Draft. The connector returned no submitted reviews and no inline review threads. Prior exact-head CI is stale relative to main; historical submissions resolution beyond `filings.recent` and crash-safe/self-healing paired raw/metadata snapshots remain unresolved. The attempted compare used a branch ref that did not resolve, so no fresh ahead/behind or mergeability claim is made. No live CompanyFacts request was made.
The available GitHub Actions connector in this run supports commit-scoped run lookup and run-specific jobs/logs/artifacts, but did not expose a repository-wide latest-run list or global active/queued query. Therefore no exhaustive latest-30 or global in-progress/queued claim is made. The only newly inspected run was the scheduled Form 4 run above; no workflow was dispatched.

## Scientific disposition
New Form 4 rows are metadata coverage only. No new Short Flow evidence was independently retrieved; the subordinate monitor was not duplicated. No lawful broad PIT security-master / price / delisted-terminal-return panel was admitted. Phase 499 remains the controlling MOM120 standalone rejection (eight OOS rebalance dates; inconclusive net excess and bootstrap; strict PIT failed); Phase 426 is not a fresh holdout. Phase 29 remains inadmissible until cost application and survivorship/PIT universe defects are fixed. F80 remains optional.
**Global maturity remains 15.0%.** Statistical edge, net economic edge and independent chronological OOS gates remain unpassed. No paid data, vendor contact, strategy, production or capital change.
