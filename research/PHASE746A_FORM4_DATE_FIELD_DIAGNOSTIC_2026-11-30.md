# Phase 746A — SEC Form 4 transaction-date quarantine diagnostics

**Date:** 2026-11-30  
**Purpose:** Resolve the three transaction-date-only bulk/XML quarantines and retry the two transient HTTP 504 retrieval failures from the first Phase 746 probability-sample run.

## Result

The targeted diagnostic retrieved and parsed all **5/5** original SEC submissions. Issuer CIKs and Form 4 document types matched the frozen sample metadata. No sample was redrawn and the Phase 746 seed, frame, inclusion probabilities and weights were unchanged.

| Accession | Prior status | Targeted result |
|---|---|---|
| 0001591763-16-000130 | HTTP 504 | Recovered; 2/2 P/A dates matched |
| 0001477932-22-004087 | Date mismatch | Timezone-qualified XSD dates identified |
| 0001209191-12-042866 | HTTP 504 | Recovered; 1/1 P/A date matched |
| 0001477932-23-002361 | Date mismatch | Timezone-qualified XSD date identified |
| 0000769993-13-000313 | Date mismatch | Timezone-qualified XSD date identified |

## Root cause

All three quarantines were caused by a date-normalization gap, not a disagreement in the underlying transaction dates.

The SEC XML XSD date values included a timezone offset suffix:

| Original XML calendar-date token | Normalized calendar date | Bulk date |
|---|---|---|
| 2022-05-31-05:00 | 2022-05-31 | 2022-05-31 |
| 2022-06-01-05:00 | 2022-06-01 | 2022-06-01 |
| 2023-04-07-05:00 | 2023-04-07 | 2023-04-07 |
| 2013-03-28-04:00 | 2013-03-28 | 2013-03-28 |

The previous parser accepted bare ISO dates and SEC bulk DD-MON-YYYY dates, but not timezone-qualified XSD calendar dates. It therefore returned an empty normalized date and incorrectly quarantined otherwise matching primary documents.

The corrected parser validates the optional Z or ±HH:MM timezone suffix and preserves the stated calendar date. It does **not** convert the date to UTC or shift it to an adjacent day. Invalid offsets remain rejected.

## Code and regression controls

- phase717_form4_purchase_footnote_semantics_census.py now parses timezone-qualified SEC XSD dates.
- test_phase717_form4_purchase_footnote_semantics_census.py covers the three observed forms, Z, +00:00, and invalid offsets.
- test_phase746_form4_probability_sample_validation.py verifies that the 2022 timezone-qualified XML dates reconcile to the bulk date set and that the calendar day is not UTC-shifted.
- The Phase 746 manifest records the control sec_xsd_date_timezone_offsets_preserved_as_calendar_dates=true.

The targeted diagnostic persists only date-field shape, date tokens, document identifiers, hashes and reconciliation flags. It does not persist raw XML, footnote text, owner names, prices or share quantities.

## Reproducibility

- Targeted diagnostic run: [GitHub Actions 46477702861](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46477702861)
- Targeted diagnostic artifact: [15405647591](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46477702861/artifacts/15405647591)
- First Phase 746 manifest with the three quarantines and two HTTP 504s: [artifact 15398681079](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46456174940/artifacts/15398681079)

## Interpretation and gate

The three date quarantines are explained by a deterministic parser limitation and have a specific, tested correction. The two earlier HTTP 504s were transient and both original submissions were recovered in the targeted retry.

This diagnostic **does not itself approve Phase 746**. The original preregistered 620-accession sample must be rerun with the corrected parser. Phase 746 remains incomplete until the full run artifact is reviewed and the acceptance checks pass.

No returns, prices, event study, OOS, bootstrap or LOO tests were run. No signal was promoted, no production code was changed, no paid data was acquired, and F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.
