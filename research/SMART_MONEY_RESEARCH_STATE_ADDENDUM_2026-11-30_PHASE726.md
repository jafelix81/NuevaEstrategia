# Smart Money Research addendum — Phase 726 (2026-11-30)

Phase 726 is an in-progress residual audit of the nine remaining future-dated Form 4 P/A rows after Phase 725.

- Frozen scope: 9 original Form 4 filings / 9 remaining future-dated P/A rows / 38 later issuer-level Form 4/A candidates.
- Candidate set comes from the complete Phase 724 issuer-history artifact. It includes one candidate that previously failed retrieval/parsing and is retained for retry; one target has no later Form 4/A candidate in that census.
- The new comparator checks all non-derivative transaction rows, not only P/A rows. It separates strict non-date transaction matching from a relaxed security/shares/price match intended to detect possible code, acquired/disposed or ownership corrections. Ambiguous matches cannot qualify as unique corrections.
- Correction text is tied to remarks or footnotes referenced by matched candidate rows; unlinked footnote text is kept separate.
- Run 46327207840: 162 offline tests passed; live retrieval stopped before network access because the Actions `SEC_USER_AGENT` secret was empty.
- Corrected Phase 726 to reuse the shared Phase 616/635/662 SEC User-Agent resolver: valid secret first, established Phase 401 project contact fallback second, fail closed if both invalid. The contact is neither copied into Phase 726 source nor logged/persisted.
- Run 46327842744 passed 163 tests after the code change; Run 46327854180 passed 166 tests after adding fallback/precedence/fail-closed regressions. Live was intentionally skipped on both non-`[run-live]` commits.
- Live run 46327949437 / artifact 15336369985: 9/9 original XML hashes matched; 37/38 candidate filings retrieved; 0 strict non-date matches and 0 relaxed economic matches among the 37 retrieved candidates. One failure was accession 0001415889-23-004868.
- Official SEC index evidence shows that accession 0001415889-23-004868 belongs to issuer CIK 0001380936, not the target issuer CIK 0001864208. It was included only because it appeared in reporting-owner history. The manifest now records its actual issuer CIK and official filing-index URL; Phase 726 will fetch and explicitly exclude it as cross-issuer rather than count it as a failed amendment.

Next gate: rerun the same deterministic audit once with the corrected cross-issuer locator/exclusion. The shared resolver has already demonstrated that the existing project contact fallback works with an empty Actions secret.

All nine rows remain quarantined. No signals/features, returns, alpha, OOS, bootstrap/LOO or holdout tests; no data purchases; USD 0 spend. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.
