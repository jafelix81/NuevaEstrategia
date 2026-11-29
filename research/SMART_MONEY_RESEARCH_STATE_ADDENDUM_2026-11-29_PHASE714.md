# Smart Money Research state addendum — Phase 714 (2026-11-29)

## Result

The complete SEC Insider Transactions quarterly archive census passed for **83/83 quarters (2006Q1–2026Q3)**:
- 930,565,342 archive bytes downloaded; all ZIPs verified; zero failures.
- 83/83 core SUBMISSION / REPORTINGOWNER / NONDERIV_TRANS integrity passes; zero core quarantines.
- 809,273 original Form 4 Table-I P/A candidate rows across 393,127 quarterly-summed accessions.
- 355,718 footnote references; 100% resolved.
- 37,982 multi-owner accessions (9.6615%); transaction-level owner attribution remains unresolved.
- 13,709 exact-symbol matches to the static 335-symbol snapshot (1.6940%); not historical F80 membership.
- Phase 271 anchor counts reproduced exactly in 2012Q1 and 2026Q3.
- AFF10B5ONE absent in 68 quarters and present in 15 (2023Q1–2026Q3); absence/blank is not FALSE.

## Auxiliary warnings

All quarters carry OWNER_SIGNATURE duplicate-key warnings: 15,834 duplicate-key rows and 5,515 affected accessions (quarterly sums); 83 duplicate groups with multiple dates and 5,731 same-date-only groups. These are auxiliary and do not fail core cohort integrity. No rows were silently deduplicated or repaired.

## Actions / evidence

- Live run [46263548782](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46263548782): both jobs successful.
- PR validation [46263585364](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46263585364): offline pass; live job skipped, preventing duplicate downloads.
- Artifact [15311595254](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46263548782/artifacts/15311595254), ZIP SHA-256 `c8689254837205a8ccd767b4338a4b35b3598ece039901631f97194abd2b313f`.
- SEC listing snapshot SHA-256 `92601e4a333d25ec09ee675b7db6e18af851a2a6065513071e908a0aaa4a1e40`.

## Interpretation / next gate

P/A is not proof of exchange execution: SEC code P includes open-market or private purchases. The quarterly bulk archive is not a PIT feed. Acceptance and first-public timestamps, transaction-owner attribution, effective-dated security identity and historical F80 membership remain unresolved. Build and validate those before any return test.

No returns, alpha, OOS, bootstrap/LOO or holdout test. No signal promoted, no production change, data spend USD 0. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.
