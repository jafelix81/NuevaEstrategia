# Phase 717 — SEC Form 4 P/A purchase footnote-semantics census

**Status:** corrected implementation; full live rerun pending.  
**Scope:** descriptive classification of footnote text referenced by original Form 4 non-derivative Table-I P/A rows across all 83 SEC quarterly archives (2006Q1–2026Q3).

## Research question

How often do P/A candidate rows contain footnote text mentioning open-market, private-purchase, Rule 10b5-1, trust, gift, tax/withholding, compensation/vesting, option/cashless, or employee-plan context? How much can be separated using explicit source text, and how much remains unknown?

## Preregistered rules

- Include only `SUBMISSION.DOCUMENT_TYPE=4`, `NONDERIV_TRANS.TRANS_FORM_TYPE=4`, `TRANS_CODE=P`, `TRANS_ACQUIRED_DISP_CD=A`.
- Count Form 4/A P/A rows separately; do not add amendments as new trades.
- Resolve exact accession/footnote pairs only through the same accession's `FOOTNOTES` table and `FOOTNOTE_ID`.
- Preserve field-specific `_FN` references in aggregate diagnostics; do not collapse source fields.
- Report keyword **mentions only**. No polarity, truth, venue, discretion, or intent is inferred from a keyword.
- `AFF10B5ONE` remains filing-level; absent, blank, false, and true are distinct.
- Multiple reporting owners remain at filing grain; no transaction-to-owner allocation is invented.
- An existing footnote row with blank text is resolved-but-empty, not an unresolved key. Duplicate keys remain ambiguous and quarantined.
- Footnote text, raw filings, and transaction-level rows are not persisted; only aggregate counts and source hashes are retained.
- Compare current archive hashes against the 83 per-quarter hashes from Phase 714 artifact 15311595254. The compact Phase 714 manifest alone does not contain those hashes.
- No price/return data, event study, alpha, OOS, bootstrap, LOO, or holdout use.
- No changes to F80, production, parameters, exposure, costs, capital, or holding-period policy. Data spend USD 0.

## First live attempt and root-cause analysis

- Initial live run [46279786269](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46279786269) completed with `incomplete_quarter_census`; offline regression passed.
- PR regression [46279792003](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46279792003) passed; the live job was correctly skipped on the pull-request event, so it did not duplicate the archive download.
- Root cause from source inspection: Phase 713's `audit_archive_bytes` uses the module-level `SAMPLE_URLS[quarter]` when returning its audit record. Phase 714 explicitly replaces that six-quarter sample map with the full 83-link SEC listing; Phase 717 initially omitted this step. Consequently, archive parsing could finish but the audit return raised a missing-key error for quarters outside the six-quarter sample, and the per-quarter exception handler recorded failures. This is an integration defect, not evidence of a SEC source outage.
- The live job log did not preserve the partial result because validation ran before writing the metadata artifact. The corrected implementation writes the aggregate/partial metadata first and emits per-quarter pass/fail log lines.

## Additional point-in-time parser correction

The SEC README specifies `FILING_DATE` and `TRANS_DATE` in `DD-MON-YYYY` format (see [SEC README, lines 78 and 122](https://www.sec.gov/files/insider_transactions_readme.pdf)). The initial Phase 717 date relation helper accepted ISO dates only, which would have misclassified valid bulk dates as unknown. The corrected parser accepts the documented SEC format plus ISO test inputs; this correction is independent of the incomplete-census root cause.

## Phase 714 hash baseline

- Downloaded and inspected the original Phase 714 artifact [15311595254](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46263548782/artifacts/15311595254), whose ZIP SHA-256 is `c8689254837205a8ccd767b4338a4b35b3598ece039901631f97194abd2b313f`.
- Extracted all 83 quarter-level archive SHA-256 values and byte sizes into [the Phase 714 hash catalog](phase714_sec_form4_archive_hash_catalog_2026-11-29.json).
- The catalog records source artifact ID, run ID, digest, quarter ordering, archive byte sizes, and SHA-256. Phase 717 now requires all 83 comparisons; missing baseline hashes cannot be mislabeled as source drift.

## Corrected live decision gate

A full live pass requires all 83 archives, zero download failures, all 83 Phase 713 core-integrity checks, zero unresolved/ambiguous candidate footnote pairs, and 83/83 archive-hash comparisons against the Phase 714 artifact. Actual source hash differences, if any, are reported explicitly and do not get silently treated as a match.

The output remains a source-semantics census, not a trade classifier or signal. Any future event study still requires transaction-owner attribution, effective-dated security identity, historical F80 membership, and a conservative public-availability/execution clock.
