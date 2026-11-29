# Smart Money Research — Phase 700 addendum (2026-11-29)

## SEC 13F CUSIP identifier integrity

Phase 700 extended Phase 699's 9-character CUSIP presence audit to the ANSI X9.6 check digit across the same two official SEC archives.

- 5,710,005 INFOTABLE rows.
- 5,665,222 check-digit matches.
- 44,307 mismatches and 476 non-digit check characters.
- 23,134 rows had noncanonical case/whitespace.
- No missing CUSIPs, invalid lengths, invalid body alphabet, or unjoined accession rows.
- 931 filings had at least one check-digit mismatch.

The important stratification is that 39,992 (90.26%) of mismatches are explicitly option-marked by PUTCALL or title class; another 345 are in unclassified issue-code-pattern buckets; 3,970 remain outside those buckets. The issue-code pattern is not assigned an economic meaning. Option-marked and unclassified issue-code-pattern rows must be separated from ordinary common-equity CUSIPs.

The 3,970 non-option-like mismatches are unresolved and must be adjudicated against primary filing XML and an independent identifier source. No automatic correction or row deletion is permitted. A valid check digit does not prove issuer/security-class identity or PIT availability.

The live archive audit passed technically and the offline suite passed 8/8. Full metrics, ZIP hashes, and the artifact link are in [Phase 700](PHASE700_SEC13F_CUSIP_CHECKDIGIT_INTEGRITY_AUDIT_2026-11-29.md).

### Next
1. Adjudicate the 3,970 ordinary/non-option-like mismatch rows, beginning with repeat CUSIPs and repeat accessions.
2. Build the effective-dated CUSIP-to-issuer/security-class master; preserve option and unclassified issue-code mappings separately.
3. Only after that, join CUSIPs to historical F80 membership and reconstruct manager-period holdings through the Phase 48 amendment state machine.
4. Keep the conservative public-availability clock and next-full-XNYS-session rule.

No signal, alpha, OOS, bootstrap, LOO or holdout result. Data spend USD 0. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.
