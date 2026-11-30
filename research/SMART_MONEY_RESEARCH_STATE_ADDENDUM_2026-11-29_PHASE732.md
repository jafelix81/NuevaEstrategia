# Smart Money Research State Addendum — 2026-11-29 (Phase 732)

## SEC Form 4 primary-source adjudication of PRE / HOS / ACON clusters

Phase 732 re-examined the three descriptive multi-reporting-person direct-purchase clusters from Phase 689 using the immutable main-branch Form 4 ledgers and original SEC submissions where retrieved.

- 12 non-derivative code-P/acquired/direct transaction rows across 7 accessions, 3 issuer clusters and 5 issuer-date clusters.
- ACON: two same-date filings by an officer and a director; both primary SEC footnotes state that common stock was purchased on the public market. This is one issuer-date observation, not two independent issuer events. Reported shares 10,596; shares × reported prices USD 13,284.84.
- HOS: two same-date filings; primary footnotes disclose weighted-average prices only and do not resolve venue. Reported shares 249,300; shares × reported prices USD 1,246,655.20.
- PRE: eight rows across three accessions and three trade dates; the committed footnote ledger has no transaction footnote references. Primary filing bodies were not independently reviewed in this phase. Reported shares 127,435; shares × reported prices USD 1,264,440.00.
- All three tickers are outside the static 335-symbol comparison file. That file is not historical F80 membership.
- SEC acceptance timestamps and collector first-seen intervals were retained separately. No exact public-availability certification was inferred from acceptance or first-seen upper bounds.
- All rows remain research-observation-ineligible and signal-ineligible. ACON is retained only as one broad-universe issuer-date candidate; HOS and PRE remain venue-unresolved.

The immutable source vintage is main commit `7a1bd51ce4690f75c22c26917e9124a6d36804b9`; the four input Git blob SHAs are recorded in `research/phase732_form4_primary_candidate_adjudication_2026-11-29.json`. The offline script reads that exact commit with `git show`, verifies all blob IDs and emits a reproducible manifest.

No prices or forward returns were read. No event study, alpha, chronological OOS, bootstrap/LOO or holdout test was performed. No signal promoted, no production or baseline change, no paid data; spend USD 0. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.

Next: expand a high-specificity, issuer-clustered insider cohort. Require explicit venue semantics, conservative availability, effective-dated security identity, historical universe eligibility, and sufficient independent issuers before any return test.
