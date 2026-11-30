# Phase 746B — exact finite-population bounds for zero-event controls

**Date:** 2026-11-30  
**Source:** Phase 746 live artifact from run [46478165613](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46478165613), artifact [15407438094](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46478165613/artifacts/15407438094).  
**Status:** statistical interpretation addendum; no sample redraw and no changes to the preregistered estimand.

## Why this addendum is necessary

Phase 746's preregistered stratified normal-approximation estimator calculates the plug-in sample variance from the observed binary outcomes. When a complete sample contains zero positives, that plug-in variance is zero and the resulting normal interval degenerates to [0, 0].

That interval must **not** be interpreted as evidence that the population prevalence is exactly zero, nor as a useful 95% confidence interval. A zero-event sample still has sampling uncertainty. The live artifact correctly reports the zero point estimate, but its zero-width normal interval is not an informative upper confidence bound.

The preregistration is not rewritten. This addendum supplies a clearly labeled, post-preregistration exact sensitivity bound for the two zero-event control cohorts.

## Exact stratified hypergeometric bound

For stratum h, with population size N_h, sample size n_h, and K_h population positives, the probability of observing zero positives under SRS without replacement is:

`P(X_h = 0 | K_h) = C(N_h - K_h, n_h) / C(N_h, n_h)`.

Across independent strata, the probability is the product. For a fixed total population positive count K = sum(K_h), the implementation maximizes this probability over every feasible allocation of K across strata. The negative-log probability has nondecreasing marginal increments within each stratum; a min-heap therefore finds the global maximizing allocation. The one-sided 95% upper confidence limit is the largest K for which this worst-case probability is at least 0.05. The next integer total is rejected at the 5% level for every allocation.

This is an exact, conservative finite-population statement for the observed all-zero sample under the preregistered stratified SRS design. It does not assume a binomial superpopulation.

## Results

| Control cohort | Population | Sample | Observed positives | Exact one-sided 95% upper count | Upper population rate |
|---|---:|---:|---:|---:|---:|
| Buy without venue | 68,404 | 120 | 0 | 1,806 | **2.6402%** |
| Private purchase | 1,199 | 100 | 0 | 38 | **3.1693%** |

Boundary checks:

- Buy-without-venue: worst-case probability of zero observations at K=1,806 is 0.0500289; at K=1,807 it is 0.0499441.
- Private-purchase: worst-case probability at K=38 is 0.0541086; at K=39 it is 0.0499464.

The maximizing allocations are recorded in the JSON output. They place more unseen positives in the least-sampled strata, which is the conservative configuration.

## Reconciliation with Phase 746's main positive cohort

The Phase 746 accession-level outcome is “at least one P/A transaction row in the filing has a transaction-field-linked sentence explicitly describing a purchase/acquisition on the open/public market.”

- Positive lexical cohort: 277/300 accessions, design-weighted estimate **92.4324%**, preregistered normal-approximation 95% interval **89.5253%–95.3395%**.
- The filing-level primary_context_label count is 275 because two MYOV accessions contain both an explicit-positive P/A row and a separate conditional/future row. Those two are labeled MIXED_OR_CONFLICTING_CONTEXT at filing level but correctly count positive for the preregistered accession-level “at least one positive P/A row” estimand.
- Mixed/ambiguous control: 5/100 positive accessions; weighted estimate **5.1895%**, preregistered normal interval **0.8368%–9.5422%**.
- Buy-without-venue control: 0/120; exact one-sided upper bound **2.6402%**.
- Private-purchase control: 0/100; exact one-sided upper bound **3.1693%**.

The positive cohort's 277 is an accession count (binary “any positive P/A row”), not the sum of positive transaction rows. Multiple positive rows within one accession do not count as multiple sampled units.

The controls are separate candidate buckets, not matched issuer-level controls. Their rates should not be described as causal treatment effects or classifier specificity.

## Source and sample integrity

- 83/83 quarterly archive hashes matched the immutable Phase 714 catalog.
- 620/620 selected original SEC submissions were retrieved and parsed.
- 620/620 bulk-to-primary reconciliations were exact; zero quarantines and zero fetch/parse failures.
- The accession-level probability sample and seed are unchanged.
- 437 distinct issuer CIKs; 183 repeated accession observations beyond the first occurrence of each issuer. Issuers were intentionally not deduplicated because accession is the preregistered sampling unit.
- The exact upper-bound script reads only the metadata-only artifact. It does not retrieve raw XML, prices, returns, or footnote text.

## Disposition

**Phase 746 source-semantic adjudication passed its technical acceptance gate.** This does not mean the original zero-width normal intervals are valid evidence; use the exact one-sided bounds above for the zero-event controls.

The finding is limited to text semantics in Form 4 footnote context. It does not establish that trades were executed on an exchange, that the purchases were discretionary, that the insider was informed, or that the filing had a precisely certified first-public-availability timestamp.

No event study, price/return analysis, incremental alpha test, chronological OOS, bootstrap, LOO or holdout test was run. No signal was promoted, no production or portfolio change was made, no paid data was acquired. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.

## Reproducibility

- Source manifest SHA-256: `722b7241aca21eb53f7ec4987318c31372955e40b6701a3d91e6e5134e92cb52`.
- Source artifact ZIP SHA-256: `4f0cc01e5e5e67f1c44f422815a793d84c46d6f03bac7b18dbdb7658e1a7a0ea`.
- Artifact ID: `15407438094`.
- Offline tests include exhaustive small-population comparison of the heap optimizer against all feasible stratum allocations, alpha-boundary checks, and fail-closed nonresponse handling.
