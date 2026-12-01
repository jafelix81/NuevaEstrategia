# Smart Money Research addendum — 2026-12-01, Phase 766

## SEC 13F vintage panel and amendment-parent correction

Phase 765 processed the 61 Form 13F-HR / 13F-HR/A filings from the frozen Phase 763 event cohort: 35 originals and 26 amendments. The immutable as-filed panel contains 84,292 information-table rows and 8,460 distinct as-filed CUSIPs. Across 15 report-quarter Official Lists, the row counts were 84,156 current-listed, 12 deleted, and 124 absent; 11 rows failed CUSIP check-digit validation. Phase 765's initial structural gate marked 19,660 rows, but that count was understated by the 21 parent false negatives. Phase 766 recovered the links and recomputed the same non-parent gates: 64,501 rows belonged to those 21 amendments, 64,495 passed clock/list/CUSIP checks, and six were deleted-list rows. The recovered set comprises 18 RESTATEMENT amendments (63,693 rows; 63,687 pass) and three NEW HOLDINGS amendments (808 rows; all 808 pass). The corrected raw-vintage structural count is 84,155 rows across all as-filed versions. This is not a final quarter holdings state because restatements supersede prior tables and NEW HOLDINGS amendments are additive. Exact public availability certified = 0 and signal eligible = 0. No CUSIP repair, row deletion, or deduplication was applied.

Phase 765's first parent resolver returned 5 unique links and 21 no-match statuses. Phase 766 independently re-audited all 26 amendments against SEC submissions history and candidate primary cover XML. It recovered all 21 false negatives and retained the five previous unique links: **26/26 unique parent links, 0 ambiguous, 0 submission-history errors, and 0 primary-document fetch errors**.

### Root cause

The Phase 765 sequence check required an original Form 13F-HR parent cover to contain an explicit `isAmendment=false`. The 21 recovered original 13F-HR covers omitted that optional element, so the parser returned null and the strict identity test incorrectly rejected them. Phase 766 treats Form 13F-HR as an original when `isAmendment` is false or absent; 13F-HR/A parent links still require the expected prior amendment number. Same CIK, report period, Form 13F file number, earlier filing order, and primary-cover identity are all checked.

Phase 766 creates a separate immutable parent-resolution overlay; it does not rewrite Phase 765's original filings or holdings vintages. It also includes the primary-document hashes and the observed `isAmendment` state for every recovered parent.

### Remaining limits and next gate

- Parent-versus-amendment Information Table comparison has **not** yet been performed.
- SEC Form 13F instructions distinguish full-report RESTATEMENT amendments from additive NEW HOLDINGS amendments; Phase 767 must compare the actual tables and reconstruct the quarter state without silently deduplicating or merging rows.
- Exact first-public availability for the parent filings remains uncertified.
- Signal eligibility remains zero; no returns, alpha, chronological OOS, bootstrap/LOO, or independent holdout result exists.
- No production change; paid data spend USD 0.

## Evidence

- [Phase 765 draft PR #332](https://github.com/jafelix81/NuevaEstrategia/pull/332)
- [Phase 766 draft PR #333](https://github.com/jafelix81/NuevaEstrategia/pull/333)
- [Phase 766 live/offline run 46607199182](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46606384172)
- [Phase 766 report on PR branch](https://github.com/jafelix81/NuevaEstrategia/blob/phase766-sec13f-parent-history-false-negative-audit/research/PHASE766_SEC13F_PARENT_HISTORY_FALSE_NEGATIVE_AUDIT_2026-12-01.md)
- [Phase 766 JSON parent-resolution overlay](https://github.com/jafelix81/NuevaEstrategia/blob/phase766-sec13f-parent-history-false-negative-audit/research/phase766_sec13f_parent_history_audit_2026-12-01.json)
