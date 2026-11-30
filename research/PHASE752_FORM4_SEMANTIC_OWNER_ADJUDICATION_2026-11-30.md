# Phase 752 — SEC Form 4 multi-owner semantic adjudication packet

**Status:** review-packet build pending live source retrieval; no owner assignments made.

## Objective

Phase 751 found that field-specific footnotes can produce candidate owner matches, but its metadata-only artifact intentionally omitted the source language. Phase 752 creates a bounded, de-identified review packet for the same 18 multi-owner filings (32 transaction lines) selected in the frozen Phase 750 sample.

This is a targeted census of that nested sample, not a new probability sample and not a population estimator.

## Source controls

- Reuses the immutable Phase 750 and Phase 746 artifacts and their SHA-256 checks.
- Re-fetches only the 18 original SEC submissions already selected and audited.
- Verifies each primary submission against its frozen SHA-256 before parsing.
- Uses the configured SEC User-Agent and bounded retries.
- Does not fetch prices, returns, market data or commercial data.

## Review-packet construction

The live job extracts only field-specific footnote groups attached to transaction XML fields. It emits short context excerpts with:

- reporting-owner names replaced by within-filing placeholders such as OWNER_1 and OWNER_2;
- reporting-owner CIKs, issuer CIKs, other apparent personal/entity names, contact details and addresses redacted;
- prices, share quantities and ownership percentages redacted;
- transaction line index, XML field path, context flags and candidate owner placeholders retained.

The artifact is configured for one-day retention. It is not committed to the repository. No raw XML or raw footnote text is written to the artifact or repository. The artifact is a temporary review aid, not a source dataset.

## Manual adjudication rules

Each field-specific footnote group must receive exactly one of:

- TRANSACTION_ACTOR: explicit statement tying a reporting owner to the transaction itself (purchase/acquisition/sale/disposition), not merely to ownership.
- DIRECT_HOLDER: explicit direct-title/holding relationship. This is not automatically the transaction actor.
- BENEFICIAL_OWNER: explicit beneficial ownership or voting/dispositive-power relationship.
- INDIRECT_HOLDER: explicit indirect ownership/holding relationship.
- TRUSTEE_OR_RELATED_PERSON: trustee, spouse, family member, custodian, estate or other related-person context without explicit transaction-actor proof.
- PLAN_OR_FAMILY_CONTEXT: 10b5-1, family, trust or plan language that does not identify the actor.
- NON_OWNER: no supported reporting-owner relationship.
- AMBIGUOUS: more than one plausible owner or relationship.
- NOT_ADJUDICABLE: insufficient or conflicting source context.

A candidate name/CIK match is never itself an assignment. Signature blocks, owner ordering, name-order coincidence, and generic beneficial-ownership language cannot establish the transaction actor. TRANSACTION_ACTOR requires explicit transaction-specific language and a unique within-filing owner reference. Direct holder and beneficial owner are recorded separately.

## Acceptance gates

1. All 18 frozen filings retrieved with exact source hashes.
2. Reporting-owner counts match Phase 750.
3. Exactly 32 transaction lines are parsed.
4. Zero unresolved footnote references.
5. Every emitted excerpt passes the redaction leak checks.
6. Manual labels are assigned only after reviewing the redacted source context.
7. No multi-owner line is admitted to a signal unless transaction-actor attribution is explicit, unique and independently reproducible.

## Current limitations

The packet-generation phase does not complete semantic adjudication. It does not resolve cross-filing owner identity, security identity, filing availability, F80 membership or economic usefulness. Those remain separate gates.

No event study, return test, OOS validation, bootstrap, LOO or signal promotion is authorized by this phase. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.


## Live packet execution

The corrected redaction tests passed. The targeted live packet run is triggered from this branch only after the offline gate succeeds; it uses the exact frozen Phase 746/750 artifacts and one-day artifact retention.
