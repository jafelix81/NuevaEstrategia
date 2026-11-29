# Smart Money Research state addendum — Phase 715 (2026-11-29)

## Scope
Deterministic sample of original Form 4 P/A accession events from six stratified SEC bulk quarters, with original EDGAR complete-submission headers queried to test acceptance timestamp recoverability.

## Controls
- Up to ten accession events per quarter, one per symbol, deterministic SHA-256 selection.
- Only original Form 4 and Table-I non-derivative P/A rows; P remains open-market OR private.
- Exact-symbol overlap uses the immutable 335-symbol snapshot only; not historical F80 membership.
- Acceptance datetime is parsed from the original SEC header and converted from America/New_York to UTC.
- Acceptance time is not equated with first public receipt; no next-XNYS-session time is computed.
- No owner-level attribution, security-class repair, returns, alpha, OOS, bootstrap/LOO or holdout.
- F80_TOP20_PARTIAL50_BASELINE_C20 frozen; data spend USD 0.

See the Phase 715 report and final Actions artifact for sampled accession hashes and results.
