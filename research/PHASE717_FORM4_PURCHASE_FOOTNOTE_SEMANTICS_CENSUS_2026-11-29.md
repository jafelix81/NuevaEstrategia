# Phase 717 — SEC Form 4 P/A purchase footnote-semantics census

**Status:** preregistered implementation; live full-archive result pending.  
**Scope:** descriptive classification of footnote text referenced by original Form 4 non-derivative Table-I rows with transaction code P and acquired/disposed code A, across the 83 SEC quarterly archives (2006Q1–2026Q3).

## Research question

How often do P/A candidate rows contain footnote text mentioning open-market, private-purchase, Rule 10b5-1, trust, gift, tax/withholding, compensation/vesting, option/cashless, or employee-plan context? How much of the cohort can be separated using explicit source text, and how much remains unknown?

## Preregistered rules

- Include only \`SUBMISSION.DOCUMENT_TYPE=4\`, \`NONDERIV_TRANS.TRANS_FORM_TYPE=4\`, \`TRANS_CODE=P\`, \`TRANS_ACQUIRED_DISP_CD=A\`.
- Count Form 4/A P/A rows separately; do not add amendments as new trades.
- Resolve row references only through the same accession's \`FOOTNOTES\` table and exact \`FOOTNOTE_ID\`.
- Preserve field-specific \`_FN\` references in aggregate diagnostics; do not collapse their source fields.
- Treat keyword results as **mentions only**. No polarity, truth, venue, discretion, or intent is inferred from a keyword.
- \`AFF10B5ONE\` remains filing-level; absent, blank, false, and true are distinct.
- Multiple reporting owners remain at filing grain; no transaction-to-owner allocation is invented.
- Footnote text, raw filings, and transaction-level rows are not persisted; only aggregate counts and source hashes are retained.
- Compare archive hashes with Phase 714 to detect source-vintage changes.
- No price/return data, event study, alpha, OOS, bootstrap, LOO, or holdout use.
- No changes to F80, production, parameters, exposure, costs, capital, or holding-period policy. Data spend USD 0.

## Decision gate

A source-semantics census can pass only if all 83 archives download, Phase 713 core integrity passes in all quarters, and every candidate accession/footnote pair is uniquely resolved. Any duplicate or unresolved candidate footnote is quarantined rather than silently selected.

The output is a quality/coverage audit, not a trade signal. Any future event study still requires transaction-owner attribution, effective-dated security identity, historical F80 membership, and a conservative public-availability/execution clock.
