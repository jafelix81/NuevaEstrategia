# Phase 706 — Pacer 13F CUSIP cross-filer corroboration census

**Date:** 2026-11-29  
**Status:** bounded live census passed; check-digit-only candidate route rejected for this Pacer cohort  
**Workflow:** [push run 46249799008](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46249799008)  
**PR validation:** [run 46249816393](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46249816393)  
**Artifact:** [15305980466](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46249799008/artifacts/15305980466)

## Executive result

Phase 705 proved that the 1,838 non-option-like CUSIP check-digit mismatch rows are present in Pacer's two original SEC 13F information-table XMLs. Phase 706 extracted all 1,032 distinct as-filed CUSIPs / 1,038 issuer-class clusters and scanned two official SEC 13F archives for the check-digit-only candidate and the original as-filed value.

**The blind check-digit-only candidate route failed for this cohort: none of the 1,032 candidate CUSIPs appeared in other filers' non-option-like 13F rows in either archive.** There were zero exact issuer/class/report-period matches for candidates.

The original as-filed values did recur in other managers' filings, but none of those occurrences had an exact normalized issuer + title-of-class match:
- 2026 Jun–Aug archive: 118 distinct original CUSIPs / 119 clusters; 72 had the same issuer label but a different class label, and 46 had a different issuer label.
- 2018 Q1 archive: 77 distinct original CUSIPs / 78 clusters; 43 had the same issuer label but a different class label, and 34 had a different issuer label. This is historical context only, not contemporaneous 2026 evidence.

These are not valid identity confirmations. The same CUSIP string can be repeated with a different class label or issuer alias, and the candidate computed from its first eight characters has no cross-filer corroboration in the two sampled archives.

## 1. Cohort and source coverage

| Item | Result |
|---|---:|
| Pacer Q1 RESTATEMENT rows | 868 |
| Pacer Q2 original rows | 970 |
| Total mismatch rows | 1,838 |
| Distinct as-filed CUSIPs | 1,032 |
| Distinct issuer/class clusters | 1,038 |
| Clusters present in both report periods | 800 |
| Clusters present in one period | 238 |

The source archives were scanned in streaming mode:
- 2018 Q1: 1,879,731 INFOTABLE rows; zero unjoined accession rows; zero missing filer CIK rows.
- 2026 Jun–Aug: 3,830,274 INFOTABLE rows; zero unjoined accession rows; zero missing filer CIK rows.

Actual filer identity came from SUBMISSION.CIK, never the accession prefix. Matching used strict normalized issuer, title-of-class, put/call and report-period fields. No fuzzy issuer alias matching was attempted.

## 2. Candidate vs. as-filed evidence

| Evidence | 2026 Jun–Aug | 2018 Q1 |
|---|---:|---:|
| Unique check-digit-only candidates tested | 1,032 | 1,032 |
| Candidate CUSIPs with any other-filer match | **0** | **0** |
| Candidate exact issuer/class support | **0** | **0** |
| As-filed CUSIPs with other-filer occurrences | 118 unique | 77 unique |
| As-filed exact issuer/class support | **0** | **0** |
| Same issuer label, different class label | 72 unique | 43 unique |
| Different issuer label | 46 unique | 34 unique |

The scan found 119 matching rows in the 2026 archive and 79 in 2018; all were occurrences of original as-filed values, not the computed candidates. The per-cluster artifact preserves the complete matching details. The 2018 archive is not the same report period as Pacer's 2026 filings and cannot establish current security identity.

## 3. Hypothesis disposition

**Killed for this Pacer cohort:** “replace the ninth character with the mathematically expected CUSIP check digit and use that value as a security crosswalk.” The proposed candidate was absent from both sampled archives for all 1,032 values.

This does not prove that every as-filed value is invalid, nor does it identify the correct alternative. The repeated original values may reflect shared reference-data conventions, issuer aliases, class-label differences or nonstandard identifiers. The current evidence cannot distinguish those explanations.

Keep every as-filed value unchanged and quarantined for security-level attribution. Do not promote a candidate solely because its check digit is mathematically valid.

## 4. Next research gate

Proceed with independent SEC evidence, prioritizing:
1. N-PORT holdings where a Pacer-advised registered fund can be identified through registrant CIK / series ID, not just the adviser name.
2. 13D/G and issuer filings for explicit CUSIP + class + issuer corroboration.
3. Effective-dated corporate-action and security-master evidence, preserving original identifiers and aliases separately.

Do not infer historical ticker or F80 membership from a current mapping. Any accepted identity must be valid for the relevant report date and known by the conservative public-availability date.

## 5. Reproducibility and controls

Source archives:
- 2018 Q1 ZIP: 45,338,425 bytes; SHA-256 a233fd802ed028f47743af5a82974adea2e44223ac02978bb6db4ef6e2af6cff.
- 2026 Jun–Aug ZIP: 100,719,015 bytes; SHA-256 4db97d5652e262de51617971104e06313211de4d092e6bcb5d7bf34ee7efe054.

The uploaded artifact ZIP is 101,187 bytes; SHA-256 39a979ba4f8124a95a59a920f28b05444ce21ea9b237c317a04ab24937be3f12. It contains the full 1,038-cluster result and per-cluster candidate/original cross-filer diagnostics.

- Push run 46249799008: offline 5/5 and bounded live scan succeeded.
- PR run 46249816393: offline 5/5; live job correctly skipped.
- Artifact retained by GitHub Actions for 30 days.

No CUSIP was corrected; no row was dropped or deduplicated; no security master or historical F80 membership was created. No PIT availability, signal, return/OOS, bootstrap, LOO or holdout test was performed. No data spend or vendor contact. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.
