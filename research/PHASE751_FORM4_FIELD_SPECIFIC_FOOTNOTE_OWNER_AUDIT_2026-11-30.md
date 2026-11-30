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


## Live result — Phase 751 completed

- Final live run [46524181837](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46524181837) passed. The offline gate passed 16/16 tests. Both immutable Phase 750 and Phase 746 artifact ZIP digests were verified by the Actions downloader; both extracted manifest SHA-256 values were then verified by the script.
- All **18/18** multi-owner SEC filings were re-fetched, exact source-hash matched and parsed. The targeted diagnostic contains 32 transaction rows and zero unresolved transaction-footnote references. Artifact [15429012010](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46524181837/artifacts/15429012010), ZIP SHA-256 3d0e9142896b01f2f16f6ddf4256b791af319d23a1a27a91d8f13fa178e1c2b8; contained manifest SHA-256 5b8a47fc94b05275fe8f72b382e61c8e58c2f3b660569b5473a106252f9d21ec.

### Field-specific result

Across the 18 filings / 32 transaction rows:

| Diagnostic | Count |
|---|---:|
| Row-level exact-order false-unique cases exposed by order-invariant matching | 5 |
| Unique transaction-actor/purchaser candidate fields | 4 |
| Unique direct-holder candidate fields | 6 |
| Unique beneficial/indirect candidate fields | 9 |
| Ambiguous beneficial/indirect candidate fields | 15 |
| Transaction rows with both a unique actor field and a unique beneficial/indirect field | 4 |
| Unresolved footnote references | 0 |

These are parser-screening counts within a targeted 18-filing diagnostic, not population estimates or adjudicated owner assignments.

### Two primary-document regression cases

- [SEC accession 0001144692-12-000017](https://www.sec.gov/Archives/edgar/data/9235/000114469212000017/xslF345X03/primary_doc.xml): both transaction rows now show the field distinction. The transactionShares footnote has one transaction-actor candidate; the postTransactionAmounts footnote has one beneficial/indirect candidate. The row-wide union contains two owners, exposing the exact-order false-unique. This is the intended result: purchaser and deemed/beneficial owner are not collapsed into one label.
- [SEC accession 0000899243-15-004270](https://www.sec.gov/Archives/edgar/data/801645/000089924315004270/xslF345X03/doc4.xml): ownershipNature.natureOfOwnership yields one direct-holder candidate, while no transaction-actor candidate is inferred from that field. Other indirect ownership described outside the transaction-linked footnote is not used.

The known order-inversion and direct-holder regression checks both passed. No owner names, CIKs, footnote IDs/text or raw XML were persisted. No owner assignment was performed and all multi-owner lines remain quarantined.

## Decision

- **GO:** proceed to a bounded manual semantic adjudication of the field-specific candidate set, with transaction actor, direct holder, beneficial/indirect owner and plan/price context kept separate.
- **NO-GO:** automatic multi-owner owner assignment or signal eligibility from text matching alone. Even order-invariant full-token matching is a candidate generator, not proof.
- Phase 752 should manually adjudicate the 4 actor, 6 direct-holder, 9 unique beneficial/indirect and 15 ambiguous field candidates in the 18-filing diagnostic, preserving source links and hashes but not storing names or footnote text in the repository.
- This is not a new probability sample and must not be presented as a population precision estimate.

No prices/returns, event study, alpha test, chronological OOS, bootstrap, LOO or holdout. No signal promoted, no production/portfolio change, paid data spend USD 0. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.
