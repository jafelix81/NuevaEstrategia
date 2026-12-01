# Phase 766 — SEC 13F amendment-parent history false-negative audit

Status: PASS_EXPANDED_HISTORY_PARENT_AUDIT_WITH_QUARANTINE

- Amendments re-audited: 26.
- Previously unique links retained: 5.
- Previously unresolved links recovered: 21.
- Expanded-history unique parent links: 26.
- Of the recovered parents, isAmendment absent: 21; explicit false: 0.
- Phase 765's initial structural row gate: 19,660; recovered amendment rows: 64,501; recovered rows passing the other (clock/list/CUSIP) gates: 64,495.
- Recomputed raw-vintage structural rows across all as-filed versions: 84,155; this is not a final quarter-level holdings state and includes superseded/restatement vintages.
- Root cause: the Phase 765 resolver required original 13F-HR parent covers to contain explicit isAmendment=false; all 21 recovered original covers omitted that optional element (parsed null).
- Still unresolved: 0; ambiguous: 0.
- Candidate primary-document fetch errors: 0; submission-history fetch errors: 0.
- reportDate is only a prefilter when populated; blank values are adjudicated from SEC primary cover XML.
- Recent submissions and date-overlapping SEC historical submissions files are both searched.
- Parent links require earlier filing time, same CIK, same report period, same Form 13F file number, and valid amendment sequence.
- Phase 765 files are not overwritten. This phase creates a separate parent-resolution overlay.
- Parent-versus-amendment Information Table comparison is not performed; public availability is not certified; signal eligibility remains zero.
- No production change; paid data spend USD 0.

- SEC submissions API: https://data.sec.gov/submissions/
- SEC EDGAR Archives: https://www.sec.gov/Archives/edgar/data/
