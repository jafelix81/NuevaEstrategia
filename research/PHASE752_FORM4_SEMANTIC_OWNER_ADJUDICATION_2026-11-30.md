# Phase 752 — SEC Form 4 multi-owner semantic adjudication packet

**Status:** COMPLETED — the structured-only packet passed its acceptance gates. Phase 752 itself made no owner assignments; the two strict actor-slot candidate contexts were independently adjudicated in [Phase 753](PHASE753_FORM4_PRIMARY_SOURCE_OWNER_ADJUDICATION_2026-11-30.md). Remaining multi-owner lines stay quarantined.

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

The live job extracts only field-specific footnote groups attached to transaction XML fields. The initial implementation emitted short free-text context excerpts. A post-run review found that its regex redaction was incomplete: accession identifiers and some issuer/organization names remained in the excerpts. The artifact therefore failed the de-identification acceptance gate despite the automated checks. It must not be used for manual adjudication. A one-time cleanup workflow successfully deleted that artifact; a follow-up artifact-list check returned no artifacts for the run.

The replacement emits only sentence-scoped, allowlisted structured cues: candidate owner placeholders, a finite set of role phrases, context flags and a sentence index. It emits no source text, accession, filing date, source hash, owner/issuer/entity name or CIK. The structured packet is a triage aid only; candidate matches remain unassigned and multi-owner lines remain quarantined.

The initial implementation's intended excerpt controls were:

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


## Phase 752A — fail-closed artifact de-identification correction

- The first live run [46531299247](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46531299247) produced artifact 15431597950. All 18 source submissions passed their frozen hash checks and parsed, but a manual output inspection found residual issuer/organization names and accession identifiers in free-text excerpts. The artifact's automated leak check only checked reporting-owner names/CIKs and a subset of numeric fields; it did not substantiate the broader de-identification claim.
- The first artifact is **not approved for manual review**. No semantic labels or owner assignments were made from it. A one-time cleanup workflow [46532182548](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46532182548) successfully deleted artifact 15431597950; a subsequent artifact-list check returned an empty list.
- Replaced free-text excerpts with sentence-scoped allowlisted evidence only: candidate owner labels, role phrases from a fixed vocabulary, Phase 751 context flags and sentence index. Removed accession, filing date and source hash from the packet. No source sentence or unrecognized token is serialized.
- Added tests for issuer/entity-name exclusion, amount/quantity exclusion, reversed owner-name candidates, sentence-scoped context, and rejection of any unexpected free-text field.
- The structured output is not an owner assignment. A candidate label in the same sentence as a role phrase remains a screening cue only; multi-owner lines remain quarantined pending independent primary-source review.
- Next gate: run offline tests on the final branch head, then create a fresh structured-only packet. Inspect the artifact schema and scan it for any unexpected fields before considering manual adjudication.


## Phase 752A final offline gate

- Structured-only replacement passed 7/7 offline tests on the final code/test head: push run [46532375458](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46532375458); PR regression [46532384002](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46532384002) also passed.
- The report-only final-head regression [46532546666](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46532546666) passed; the live job was intentionally skipped because its commit message was not the explicit live trigger.
- The PR remains draft. The next live packet run is explicitly triggered from this reviewed code and will be inspected for schema-only output before any semantic review.


## Phase 752A strict owner-candidate matching

- Replaced the order-invariant token-set candidate matcher with a stricter rule: full contiguous normalized owner name in forward or reversed token order, or exact CIK. Partial surname/token-set coincidence is rejected.
- Added a negative fixture where a shared surname and unrelated first-name token appear in the same sentence; it must not create an owner candidate.
- Final offline suite: 8/8 passed on the current code/test head; PR check [46532892314](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46532892314) succeeded.
- The next live packet will use this stricter match rule. Candidate labels remain screening cues only and never constitute owner assignment.


## Phase 752B — strict structured review result

- Live run [46533096345](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46533096345) completed successfully. Artifact 15432907812 contains 18/18 hash-matched and parsed source submissions, 32 transaction lines, 86 field-specific footnote groups and zero unresolved footnote references.
- The independent artifact scan found no accession pattern, 10-digit CIK, filing date, source hash, raw text field or sampled residual entity-name strings. No free-text excerpt is present.
- Across the 86 groups, 67 contain context flags and 41 contain at least one strict owner candidate.
- Fourteen sentence-level contexts carry the Phase 751 transaction-actor flag. Five have exactly one full-name (forward/reversed) or exact-CIK candidate; zero have multiple candidates; nine have no owner candidate. Those five candidate sentences span five transaction lines in three filings, with repeated footnote references across two of the filings.
- This is a **candidate subset only**, not completed owner adjudication. The artifact intentionally omits source text and identity mappings; no final owner assignments were made, no multi-owner line was admitted to a signal, and no return data was accessed.
- Final strict-match PR regression [46533120882](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46533120882) succeeded; the live push run and offline tests succeeded. The PR remains draft pending a controlled primary-source confirmation step.


## Phase 752C — transaction-actor slot gate

- Added a second, stricter predicate distinct from same-sentence owner mention: a full owner name must occupy the explicit `by <owner>` actor slot within the transaction-verb clause (or exact CIK in that actor clause).
- Generic owner mention elsewhere in the sentence does not qualify. Negated transaction clauses are quarantined.
- Added positive and negative fixtures for explicit actor position, another entity as purchaser, and negated language.
- Final offline suite: 9/9 passed on the current branch head; push [46533577743](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46533577743) and PR [46533588348](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46533588348) both succeeded.
- The prior strict structured artifact (15432907812) predates this actor-slot predicate and is not an adjudication result. The next live packet is triggered from the new predicate and will be independently inspected.


## Phase 752D — explicit actor-slot result

- Live run [46533684510](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46533684510) completed successfully. Artifact 15433208134 was generated from the strict actor-slot predicate.
- 18/18 source submissions hash-matched and parsed; 32 transaction lines; 86 field-specific footnote groups; zero unresolved footnote references.
- The independent artifact scan again found no accession pattern, 10-digit CIK, filing date, source hash, raw text field or sampled residual entity-name strings.
- Fourteen sentence-level contexts carry a transaction-actor flag. Exactly four transaction lines have one full owner name/exact CIK in the explicit `by <owner>` actor slot; these four lines arise from two footnote contexts repeated across two filings. Ten actor contexts have no exact owner in that slot; zero have multiple candidates.
- This is stronger than a same-sentence mention but remains a candidate, not a final attribution. The packet reports `manual_adjudication_completed=false` and `owner_assignment_performed=false`; no multi-owner line is admitted to a signal.
- Final strict-code PR check [46533704875](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46533704875) succeeded. The PR remains draft until a controlled primary-source confirmation step is complete.
