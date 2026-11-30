# Phase 751 — SEC Form 4 field-specific footnote and owner-name order diagnostic

**Date:** 2026-11-30  
**Status:** preregistered; live primary-source diagnostic not yet run  
**Base MAIN:** 1190fecc1d8cc9a65651c387f51c2599e43679d0  
**Branch:** phase751-form4-field-specific-footnote-owner-audit

## Why this phase exists

Phase 750's nested probability sample found 18 multi-owner filings among 100 sampled lexical purchase candidates. A first-pass footnote screen flagged 16 unique-candidate transaction lines, but manual primary-source spot-checks showed two important limitations:

1. Reporting-owner names can be stored surname-first in XML while the same person is named given-name-first in footnotes. Exact sequence matching can therefore create a false-unique owner candidate.
2. A transaction row can contain distinct footnotes for the purchasing actor, post-transaction beneficial owner and direct/indirect holder. Taking the union of all row footnotes loses those distinctions.

Phase 751 reprocesses only the 18 multi-owner filings already selected in Phase 750. This is a targeted diagnostic census, not a new probability sample and not a population-prevalence estimate.

## Frozen inputs

- Phase 750 live run: [46522132859](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46522132859), artifact [15427722782](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46522132859/artifacts/15427722782).
- Phase 750 artifact ZIP SHA-256: 233bcd0c857390483d8785778d53f89c04202b58ac4ebb6ba4b035d0a49c90c0; manifest SHA-256: a82f86ce088366b2fe6e98cf0489c1b32026b98283500eaa6f82a9445344fa45.
- Phase 746 live run: [46478165613](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46478165613), artifact [15407438094](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46478165613/artifacts/15407438094).
- Phase 746 artifact ZIP SHA-256: 4f0cc01e5e5e67f1c44f422815a793d84c46d6f03bac7b18dbdb7658e1a7a0ea; manifest SHA-256: 722b7241aca21eb53f7ec4987318c31372955e40b6701a3d91e6e5134e92cb52.
- Phase 750 selected 18 multi-owner accessions; Phase 751 will re-fetch only these 18 from the original SEC complete-submission URLs and require exact Phase 746 source hashes.

## Field-specific method

For each non-derivative or derivative transaction line:

1. Preserve the exact XML field path to each referenced footnote (for example, transactionAmounts.transactionShares, postTransactionAmounts.sharesOwnedFollowingTransaction, or ownershipNature.natureOfOwnership).
2. Resolve only footnotes referenced inside that transaction line. Remarks, signature blocks and other filing-level text are excluded.
3. Match reporting owners using:
   - exact normalized full-name sequence;
   - order-invariant full-token containment, to detect surname-first/given-name-first variation;
   - exact CIK token, where present.
4. Keep all matches as candidate counts only. No owner index, name, CIK, footnote ID or footnote text is persisted.
5. Classify footnote context with separate flags:
   - transaction actor/purchaser/seller;
   - direct holder;
   - beneficial or indirect owner;
   - Rule 10b5-1/plan context;
   - price/quantity context;
   - other.
6. Report unique and ambiguous candidate counts separately by field and context. A unique purchaser candidate is not automatically the sole beneficial owner; a direct-holder candidate is not automatically a unique reporting owner.

## Fixed diagnostic regression targets

- Accession 0001144692-12-000017: known order-inversion case. The exact-order matcher missed a second owner mentioned in transaction-linked post-transaction footnotes. Phase 751 must detect a row-level exact-order unique / order-invariant multi-owner discrepancy.
- Accession 0000899243-15-004270: known direct-holder case. A transaction-linked ownership-nature footnote identifies a direct holder while filing remarks describe other indirect ownership. Phase 751 must identify a unique direct-holder field candidate without treating it as a unique beneficial-owner assignment.

If either known diagnostic fails, the phase is incomplete and the partial artifact must be preserved for investigation.

## Acceptance criteria

- Both frozen input artifacts match their committed ZIP and manifest hashes.
- Exactly 18 Phase 750 multi-owner accessions join to Phase 746 primary submission URLs and hashes.
- All 18 original SEC complete submissions return HTTP 200, exact SHA-256 match and parse.
- Field-specific footnote reference paths are preserved.
- Both fixed regression targets are detected.
- No owner assignment is created and no multi-owner line is admitted to a signal cohort.
- No raw XML, owner names/CIKs, footnote IDs/text, transaction prices or share quantities are persisted.

## Guardrails

No prices/returns, event study, alpha test, chronological OOS, bootstrap, LOO or holdout. No production or portfolio change, no paid data, no provider quote request. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.

**Decision gate:** if the field-specific diagnostic is reliable, a later manually adjudicated owner-role schema may be considered. If not, keep multi-owner filings quarantined and proceed only with the single-owner filing-grain cohort, effective-dated security identity and conservative PIT clocks.


## Offline gate

The first push validation completed 15/15 offline tests successfully in run [46523808875](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46523808875). The frozen 18-accession live diagnostic is authorized by the following commit; no second-stage sample or accession selection will be changed.


## First live attempt diagnostic

Run [46523916621](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46523916621) downloaded both frozen artifacts successfully and verified their ZIP digests in the Actions downloader, but the Python step initially expected ZIP files while actions/download-artifact had already extracted the JSON members. The script stopped at input validation before any SEC filing request. The reader now accepts either a ZIP or an extracted JSON member and always verifies the immutable manifest SHA-256. The offline suite includes a regression for the extracted-member path.


## Corrected offline gate

The extracted-artifact reader regression passed 16/16 tests in run [46524086014](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46524086014). Both immutable input ZIP digests were verified by the Actions downloader and both extracted JSON manifest digests are checked by the script. The frozen 18-filing diagnostic is authorized by the following commit.
