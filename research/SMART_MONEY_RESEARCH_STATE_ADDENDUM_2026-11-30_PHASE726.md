# Smart Money Research addendum — Phase 726 (2026-11-30)

Phase 726 is an in-progress residual audit of the nine remaining future-dated Form 4 P/A rows after Phase 725.

- Frozen scope: 9 original Form 4 filings / 9 remaining future-dated P/A rows / 38 later issuer-level Form 4/A candidates.
- Candidate set comes from the complete Phase 724 issuer-history artifact. It includes one candidate that previously failed retrieval/parsing and is retained for retry; one target has no later Form 4/A candidate in that census.
- The new comparator checks all non-derivative transaction rows, not only P/A rows. It separates strict non-date transaction matching from a relaxed security/shares/price match intended to detect possible code, acquired/disposed or ownership corrections. Ambiguous matches cannot qualify as unique corrections.
- Correction text is tied to remarks or footnotes referenced by matched candidate rows; unlinked footnote text is kept separate.
- Run 46327207840: 162 offline tests passed. Live retrieval stopped before network access because the GitHub Actions SEC_USER_AGENT secret was empty.
- Run 46327423629: 163 offline tests passed after tightening the high-confidence classification guard. Live job intentionally skipped for the non-live code update.
- No live Phase 726 artifact exists yet. No Phase 726 SEC downloads or economic results are claimed.

Human configuration gate: populate Actions secret SEC_USER_AGENT with a descriptive SEC-compliant contact string and monitored email, then rerun the live job. Do not hardcode personal contact data in source.

All nine rows remain quarantined. No signals/features, returns, alpha, OOS, bootstrap/LOO or holdout tests; no data purchases; USD 0 spend. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.
