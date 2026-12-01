# Phase 766 — SEC 13F amendment-parent history false-negative audit

Status: PASS_EXPANDED_HISTORY_PARENT_AUDIT_WITH_QUARANTINE

- Amendments re-audited: 26.
- Previously unique links retained: 5.
- Previously unresolved links recovered: 21.
- Expanded-history unique parent links: 26.
- Of the recovered parents, isAmendment absent: 21; explicit false: 0.
- Still unresolved: 0; ambiguous: 0.
- Candidate primary-document fetch errors: 0; submission-history fetch errors: 0.
- Root cause: Phase 765 required an original Form 13F-HR parent cover to contain explicit `isAmendment=false`. All 21 recovered original parents omitted that optional flag (parsed as null); the filing form, same CIK/period/file number, earlier filing order, and amendment sequence establish the original-parent role.
- reportDate is only a prefilter when populated; blank values are adjudicated from SEC primary cover XML.
- Recent submissions and date-overlapping SEC historical submissions files are both searched.
- Parent links require earlier filing time, same CIK, same report period, same Form 13F file number, and valid amendment sequence.
- Phase 765 files are not overwritten. This phase creates a separate parent-resolution overlay.
- Parent-versus-amendment Information Table comparison is not performed; public availability is not certified; signal eligibility remains zero.
- No production change; paid data spend USD 0.

- SEC submissions API: https://data.sec.gov/submissions/
- SEC EDGAR Archives: https://www.sec.gov/Archives/edgar/data/
