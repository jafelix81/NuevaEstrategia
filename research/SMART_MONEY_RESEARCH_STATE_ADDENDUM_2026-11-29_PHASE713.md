# Smart Money Research state addendum — Phase 713 (2026-11-29)

## Completed: SEC Form 4 six-quarter bulk-history feasibility

- Six official SEC quarterly archives downloaded: 2006Q1, 2012Q1, 2023Q1, 2023Q2, 2025Q3, 2026Q3.
- 72,767,570 compressed bytes; SHA-256 recorded for every archive.
- Core SUBMISSION / REPORTINGOWNER / NONDERIV_TRANS schema, key and accession-join checks passed in all six.
- 42,944 original Form 4 P/A rows across 22,943 accessions.
- Phase 271 anchor counts reproduced exactly: 2012Q1 = 6,702; 2026Q3 = 5,007.
- Static exact-symbol intersection with the immutable 335-ticker snapshot: 1,078 rows (2.51%); not historical F80 membership.
- 2,047 candidate accessions (8.92%) have multiple reporting owners; no transaction-to-owner many-to-many join was performed.
- 21,893 distinct candidate footnote references; zero unresolved.
- OWNER_SIGNATURE has 1,107 repeated documented primary-key rows across 395 accessions. It is quarantined for signer-level use; the three core candidate tables remain clean.
- AFF10B5ONE is absent from 2006Q1/2012Q1 schema; 2023Q1 has 2,803 blanks; 2023Q2 onward in the sample has populated true/false values. Missing/blank remains unknown, never false.

## Decision

SEC quarterly bulk Form 3/4/5 archives are promoted to a historical **candidate-census source only**. They are not a PIT signal feed. Exact EDGAR acceptance/first-public timestamps, effective-dated security identity, historical F80 membership, owner attribution and footnote adjudication remain gates.

## Validation

- Live Actions run: 46262970650 — success.
- PR offline regression: 46262976068 — success, 10/10 tests.
- Artifact: 15310738607.
- PR: #282, clean branch from main.
- No return/alpha/OOS/Bootstrap/LOO/holdout test; no signal promoted; no production change.
- F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen; no paid data or vendor contact; USD 0 data spend.

See `PHASE713_SEC_FORM4_BULK_SIX_QUARTER_AUDIT_2026-11-29.md` and the JSON manifest for the full per-quarter evidence.
