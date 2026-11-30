# Smart Money Research addendum — Phase 726 (2026-11-30)

Phase 726 completed the residual Form 4/A audit of the nine future-dated P/A rows remaining after Phase 725.

- Frozen scope: 9 original Form 4 filings / 9 remaining future-dated P/A rows / 38 later issuer-level Form 4/A candidates.
- Candidate set comes from the complete Phase 724 issuer-history artifact. It includes one candidate that previously failed retrieval/parsing and is retained for retry; one target has no later Form 4/A candidate in that census.
- The new comparator checks all non-derivative transaction rows, not only P/A rows. It separates strict non-date transaction matching from a relaxed security/shares/price match intended to detect possible code, acquired/disposed or ownership corrections. Ambiguous matches cannot qualify as unique corrections.
- Correction text is tied to remarks or footnotes referenced by matched candidate rows; unlinked footnote text is kept separate.
- Run 46327207840: 162 offline tests passed; live retrieval stopped before network access because the Actions `SEC_USER_AGENT` secret was empty.
- Corrected Phase 726 to reuse the shared Phase 616/635/662 SEC User-Agent resolver: valid secret first, established Phase 401 project contact fallback second, fail closed if both invalid. The contact is neither copied into Phase 726 source nor logged/persisted.
- Run 46327842744 passed 163 tests after the code change; Run 46327854180 passed 166 tests after adding fallback/precedence/fail-closed regressions. Live was intentionally skipped on both non-`[run-live]` commits.
- Final live run 46328307471 / artifact 15337510862: 9/9 original XML hashes matched; 38/38 candidate filings retrieved; 37 same-issuer candidates reviewed; one cross-issuer owner-history candidate excluded; zero strict non-date matches and zero relaxed economic matches among the 37 same-issuer candidates.
- SEC filing index evidence shows accession 0001415889-23-004868 belongs to issuer CIK 0001380936, not target issuer CIK 0001864208. The manifest records its actual issuer CIK and official filing-index URL; the live collector retrieved it under the correct issuer CIK and excluded it as cross-issuer.
- One target has no later candidate in the frozen owner-history census. All nine residual future-dated P/A rows remain unresolved and quarantined.

Phase 726 is complete. The 37 same-issuer candidates produced no row-level correction evidence; this is a negative data-adjudication result, not evidence of alpha or proof that the nine dates are wrong.

All nine rows remain quarantined. No signals/features, returns, alpha, OOS, bootstrap/LOO or holdout tests; no data purchases; USD 0 spend. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.
