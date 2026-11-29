# Smart Money Research — Phase 702 addendum (2026-11-29)

## Three SEC 13F CUSIP mismatch candidates adjudicated

Phase 702 scanned both Phase 700 SEC archives (5,710,005 INFOTABLE rows) for three recurring as-filed CUSIP variants and fetched six SEC primary documents. All six returned HTTP 200 and all required issuer/CUSIP tokens were present.

| As-filed variant | Candidate only | 2018 Q1 as-filed rows | 2026 Jun–Aug as-filed rows | Primary evidence |
|---|---|---:|---:|---|
| 28176E109 | 28176E108 | 1 | 0 | Edwards 13G reports 28176E108; a separate 2023 13F XML contains both values under Edwards Lifesciences / COM |
| 87612E109 | 87612E106 | 1 | 0 | 2018 13F contains 87612E109 for Target; N-PORT identifies Target/TGT as 87612E106 |
| 74251V109 | 74251V102 | 0 | 1 | 2026 13F contains 74251V109 for Principal; 13G identifies Principal common stock as 74251V102 |

Each as-filed row in the two archive snapshots was common-like with blank PUTCALL and matched the expected issuer name. The candidate CUSIPs appear under the expected issuer in hundreds or thousands of rows in the same archive snapshots. There were no same-accession wrong/candidate overlaps in the two snapshots; the separate Edwards 2023 13F XML contains both values in one filing.

These are candidate mappings, not corrections. The as-filed variants remain quarantined until effective dates, issuer/class identity, and corporate-action history are resolved. No positions were deduplicated and no CUSIP was rewritten.

The report, primary document URLs, archive hashes and artifact are in [Phase 702](PHASE702_SEC13F_CUSIP_MISMATCH_PRIMARY_SOURCE_ADJUDICATION_2026-11-29.md).

### Next
1. Extend the same primary-source process to the remaining 3,970 non-option-like check-digit mismatches, prioritizing repeated CUSIPs and issuer/class clusters.
2. Build a provenance-backed, effective-dated CUSIP/security-class/ticker master; do not merge candidate identifiers until ambiguity is resolved.
3. Join only after public-availability clocks and historical F80 membership are established.

No signal, alpha, OOS, bootstrap, LOO or holdout result. Data spend USD 0. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.
