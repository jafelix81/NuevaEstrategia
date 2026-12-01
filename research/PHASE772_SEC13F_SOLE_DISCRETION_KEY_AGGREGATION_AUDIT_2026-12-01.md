# Phase 772 — SEC 13F sole-discretion key aggregation audit

Status: PASS_SOLE_DISCRETION_AGGREGATE_VIEW_AND_EXACT_DUPLICATE_SENSITIVITY

## Scope and legal/data rule

Phase 771 showed that two duplicate-key quarantine states (NewEdge and Kilter) report only SOLE investment discretion with blank Column 7 Other Manager. SEC Form 13F FAQ Q38 says a manager with sole investment discretion can aggregate positions within the same class; Q35 explains why separate line items exist when class or discretion differs. This derived view uses a stricter exact key (issuer, title/class, CUSIP, put/call, share type, discretion and other manager). The SEC FAQ is staff guidance, not a Commission rule.

## Results

| Manager | Raw lines | Aggregate keys | Duplicate-key groups | Exact duplicate extras | Voting mismatch rows |
|---|---:|---:|---:|---:|---:|
| NewEdge Wealth, LLC | 1,464 | 1,406 | 18 | 18 | 117 |
| Kilter Group LLC | 2,031 | 2,030 | 1 | 0 | 0 |

Combined: 3,495 as-filed lines become 3,436 exact-key aggregate rows, representing 59 excess line rows without deleting any raw line. The all-lines view preserves every filed value/share/voting amount.

NewEdge's 18 duplicate-key groups include 18 exact repeated full-row extras across 7 keys. The exact-content sensitivity view excludes those 18 occurrences only in a separate diagnostic file; it does not alter the all-lines view or raw source. The sensitivity exclusion reduces NewEdge's reported value sum by $3,478,497 and shares by 15,200. These rows may be separate reported account lines or filing-level duplicates; no preferred interpretation is imposed.

NewEdge also has 117 line rows where voting_sole + voting_shared + voting_none differs from shares by exactly plus or minus one; net shares minus voting totals is 7. Kilter has no such mismatch. The vote fields are preserved, not forced to reconcile.

The three DFND/Column 7 duplicate-key states (Morgan Stanley, Wellington and Inspire) are not aggregated. Vestor (198 declared / 194 parsed) and Front Row (570 declared / 571 parsed) remain quarantined for entry-total mismatch.

## Output semantics

- All-lines aggregate: sums every row within the exact reporting key and preserves line counts/provenance.
- Exact-duplicate sensitivity: keeps one occurrence per identical full-row content hash, as a diagnostic only.
- Neither output replaces the original filing or changes Phase 768 state status.
- No aggregation across CUSIPs/classes, put/call, share type, discretion or Other Manager values.

Official SEC guidance:
- FAQ Q35: https://www.sec.gov/rules-regulations/staff-guidance/frequently-asked-questions-about-form-13f
- FAQ Q38: https://www.sec.gov/rules-regulations/staff-guidance/frequently-asked-questions-about-form-13f

## Controls

- Two derived aggregate views only; raw rows and seven Phase 768 quarantines unchanged.
- Public availability certified: 0; signal eligible: 0.
- No price/return/alpha/OOS/bootstrap/LOO/holdout test or production change.
- Paid data spend: USD 0.

## Evidence files

- All-lines aggregate: phase772_sec13f_sole_discretion_key_aggregate_2026-12-01.csv.gz
- Exact-duplicate sensitivity: phase772_sec13f_sole_discretion_exact_duplicate_sensitivity_2026-12-01.csv.gz
- Manifest: phase772_sec13f_sole_discretion_aggregate_audit_2026-12-01.json
