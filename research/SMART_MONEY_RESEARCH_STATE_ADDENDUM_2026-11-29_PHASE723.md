# Smart Money Research state addendum — Phase 723 (2026-11-29)

## Result

Phase 723 re-fetched the 15 Phase 722 filings and audited the 25 future-dated P/A rows for Form 4 Column 2A `deemedExecutionDate` and `transactionTimeliness`.

- All 15 original XML hashes match Phase 722; all header, issuer, owner-count, P/A-row and future-row checks pass.
- `deemedExecutionDate`: absent in 15 rows, present-but-empty in 10, nonblank in **0/25**.
- `transactionTimeliness`: absent in 16, present-but-empty in 9, nonblank in **0/25**.
- All 25 are Form type 4, common stock, P/A rows, with `equitySwapInvolved=0`; 22 direct and 3 indirect.
- Therefore no Column 2A deemed-execution date or timeliness marker is recorded for these rows. The special Rule 16a-3(g)(2)–(3) notification mechanism is not documented in the XML sample. This does not prove no plan existed or establish a violation.
- All 25 rows remain quarantined from signal use.

## Evidence

- Live run [46319401573](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46319401573), artifact [15333092430](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46319401573/artifacts/15333092430).
- ZIP SHA-256: `62ef3f9778ce84d17884d67f2b1143cd9bb88b36355d6334af12960d50b6c26f`.
- Extracted JSON SHA-256: `4c119fe900277c89594bf16f71cd96807ce25f8a0626624aa6e64ba2525750d0`.
- Offline regression: 121 tests passed.
- Report: [Phase 723](PHASE723_SEC_FORM4_DEEMED_EXECUTION_TIMELINESS_FIELD_AUDIT_2026-11-29.md).

## Next gate

Search subsequent Form 4/A corrections and later filings by the same reporting owners around the future dates. Classify only when corroborated by primary evidence. Then resolve effective-dated security identity and historical F80 membership before testing insider features.

No OOS/alpha/bootstrap/LOO, no holdout, no signal promotion, no production change, no paid data. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen; spend USD 0.
