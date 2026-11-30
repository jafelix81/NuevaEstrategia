# Phase 726 — SEC Form 4/A residual anomaly cross-code and footnote-context audit

**Status:** IN PROGRESS — offline validation passed; live SEC retrieval is blocked by an empty SEC_USER_AGENT GitHub Actions secret.

## Scope

Phase 725 resolved 16 of the 17 future-dated P/A rows covered by seven same-owner/same-period Form 4/Form 4/A pairs. Nine rows remain unresolved: the unmatched 2020 row in that seven-pair set plus eight rows in target filings without a relevant same-owner/same-period correction candidate.

Phase 726 freezes a deterministic residual sample comprising:

- 9 original Form 4 target filings containing 9 remaining future-dated P/A rows.
- 38 later issuer-level Form 4/A candidate filings from the Phase 724 submissions-history census.
- One candidate that failed retrieval/parsing in Phase 724 is explicitly retained for retry.
- One target has no later Form 4/A candidate in the Phase 724 issuer-history search.

Source lineage:
- Phase 722 target manifest: research/phase722_form4_after_filing_date_target_manifest_2026-11-29.json
- Phase 724 live run 46325369769, artifact 15335806953, ZIP digest sha256:fb6ed2ec84f2e7743064e88822d3c5b9054dcc7817d93a865fcfebcfde1a5715
- Phase 725 live run 46326086038, artifact 15335572298

## Method

The live audit will:

1. Re-fetch all nine original Form 4 submissions and require their XML SHA-256 hashes, issuer CIK, reporting-owner node count, period of report and future P/A row count to match the frozen target manifest.
2. Re-fetch all 38 later Form 4/A candidates and validate accession, filing date, acceptance header, form type and issuer.
3. Compare each anomalous original P/A row against all non-derivative transaction rows in every candidate amendment, not only candidate P/A rows.
4. Use two match layers:
   - Strict non-date fingerprint: transaction code, acquired/disposed code, security title, shares, price and ownership.
   - Relaxed economic fingerprint: security title, shares and price, to detect possible corrected transaction code, acquired/disposed or ownership fields.
5. Reject ambiguous duplicate matches as proof. Flag any cross-code/ownership match for manual review.
6. Inspect remarks and footnotes referenced by matched candidate rows, while storing only boolean context flags and counts.
7. Preserve each candidate Form 4/A acceptance timestamp as the first verified knowledge time for its correction. Never backdate corrected facts to the original filing or reported transaction date.

Numeric values are normalized to two decimals using half-up rounding, consistent with the prior primary-source reconciliation convention. A relaxed match is only a candidate link; it is not proof of transaction identity, legal correction, execution or informed intent.

## Validation and execution

- GitHub Actions run 46327207840: offline regression passed 162 tests; live job failed before any SEC request because the workflow supplied an empty SEC_USER_AGENT.
- The failure is an environment/configuration issue, not a parser or SEC response failure. The job log explicitly shows SEC_USER_AGENT with no value and the script stopped at its required-user-agent preflight.
- After tightening the high-confidence classification guard and adding a mixed exact/cross-code regression, run 46327423629 passed 163 offline tests. The live job was intentionally skipped on this non-live update.
- No Phase 726 live artifact exists yet. No candidate XML was downloaded in Phase 726.

## Required human configuration

Populate the repository Actions secret named SEC_USER_AGENT with a descriptive SEC-compliant user-agent identifying the research contact and a monitored email address. Do not hardcode a personal email in the repository. Once the secret is populated, the live job can be rerun from the Phase 726 workflow; it will retrieve the nine originals and 38 candidate amendments.

## Research disposition

Until live retrieval and row-level adjudication complete:

- All nine remaining observations stay quarantined.
- The 16 Phase 725 high-confidence correction candidates remain a separate versioned layer; their corrected facts are known only from their Form 4/A acceptance timestamps.
- No source row is overwritten or deleted.
- No reporting-owner identifiers/names, transaction dates, shares, prices, footnote IDs/text, remarks or raw XML are persisted.
- No signal or model feature is created or promoted.
- No returns, alpha, OOS, bootstrap/LOO or holdout test is run.
- No data is purchased; spend remains USD 0.
- F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.
