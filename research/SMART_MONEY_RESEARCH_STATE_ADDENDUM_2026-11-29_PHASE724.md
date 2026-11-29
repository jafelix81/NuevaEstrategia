# Smart Money Research addendum — Phase 724 (2026-11-29)

Phase 724 completed the SEC Form 4/A correction-lineage search for the 15 original filings and 25 future-dated P/A rows from Phase 722.

- 30 issuer/reporting-owner submissions histories covered 2006-03-21 through 2026-11-29; 15/15 target accessions were found and 15/15 original XML hashes revalidated.
- 176 candidate Form 4/4/A filings inspected; 142 same-issuer candidates passed header validation.
- 30 same-owner candidates: 18 Form 4/A and 12 later Form 4.
- Seven same-owner/same-period Form 4/A candidates had row overlap. Six matched 16 of the 25 anomalous rows on all compared fields except transactionDate; one 2020 candidate had no row overlap.
- No later same-owner Form 4 around the reported future dates matched the anomalous row economics.
- Candidate lineage is not authoritative; 25 rows remain quarantined pending Phase 725 XML adjudication.

The Form 4/A-aware acceptance-header parser correction and 136 offline regression tests passed. Live run 46325369769 produced artifact 15335806953.

No return/alpha/OOS/bootstrap/LOO test, no holdout use, no signal promotion, no production change and no data spend. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.

Next: compare complete original/amendment P/A row sets and determine whether the date-only overlaps actually move reported dates to on/before the original filing date. Preserve strict PIT availability and quarantine unresolved observations.
