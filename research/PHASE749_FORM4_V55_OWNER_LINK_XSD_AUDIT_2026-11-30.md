# Phase 749 — SEC Ownership v5.5 XSD transaction-owner link feasibility audit

**Date:** 2026-11-30  
**Status:** implementation and live official-schema audit pending.  
**Base MAIN:** `f3f4bb6105a8560070850335c11362cdad1b6285`

## Research question

Can the SEC's official Ownership XML schema represent an explicit link from each Form 4 transaction line to a particular reporting owner, or are reporting-owner blocks and transaction tables structurally separate?

This audit follows Phase 459/460, which removed unverified synthetic owner-reference tags and retained a fail-closed multi-owner policy. It does not attempt to infer owner assignment from block order, signatures, roles, names, or proximity.

## Official schema vintages

The SEC Technical Specifications index lists:
- Ownership v5.4 final, 2023-07-17.
- Ownership v5.5 final, 2026-03-18.
- Ownership v5.6 draft, 2026-11-06, planned for EDGAR Release 26.4 on 2026-12-07; draft only, not effective.

Official index: https://www.sec.gov/submit-filings/technical-specifications

Direct SEC ZIPs:
- https://www.sec.gov/info/edgar/specifications/ownershipxmltechspec-v5-4.zip
- https://www.sec.gov/files/edgar/filer-information/specifications/ownershipxmltechspec-v5-5.zip
- https://www.sec.gov/files/edgar/filer-information/specifications/ownershipxmltechspec-v5-6-draft.zip

## Method

The live workflow downloads the three public SEC ZIPs sequentially using the repository's established SEC_USER_AGENT configuration, validates HTTP status, ZIP CRCs and SHA-256, inventories every file, parses every XSD, and records:
- element and attribute declarations with owner-related names/types;
- declarations nested under nonDerivativeTransaction or derivativeTransaction;
- IDREF/IDREFS types under transaction nodes;
- xs:key/xs:unique/xs:keyref selectors and fields, including any transaction-to-owner key relationship;
- paths of reportingOwner and transaction nodes;
- exact per-XSD hashes and version-to-version differences.

Only schema metadata, filenames, file hashes, declaration paths and aggregate findings are retained. Raw ZIPs/XSD bodies, filing XML, owner names and transaction rows are not committed.

## Decision rule

A schema-defined line-owner link is considered present only if the official XSD contains an owner identifier/reference under a transaction node, an IDREF/IDREFS transaction field, or an explicit keyref connecting transaction nodes to a reporting-owner key. Owner-related fields elsewhere in the document do not qualify.

A candidate requires manual review; no attribution is enabled automatically. If no such mechanism exists in v5.5, multi-owner transaction lines remain quarantined. Single-owner filings may be associated with the sole reporting owner only at filing grain, not at execution-account grain.

## Guardrails

No owner-to-transaction attribution is performed in this phase. No raw SEC filing data, personal names, prices or returns are downloaded. No event study, alpha, OOS, bootstrap, LOO or holdout. No signal or production change; data spend USD 0. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.

## Live result

Pending. The metadata-only artifact and exact XSD hashes will be recorded here after the official ZIP audit completes.


## Pre-live validation history

- Initial push run [46517711305](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46517711305) found one fixture expectation error: the test expected one owner-related path but the synthetic schema correctly yielded both the `reportingOwner` element and nested `reportingOwnerId` element. The other six tests passed. The live SEC job was skipped because offline regression failed; no SEC request was made.
- Corrected the fixture assertion without changing the schema-link detection rule. Push run [46517826751](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46517826751) passed **7/7 offline tests**. The live job was intentionally skipped because the commit did not use the explicit live trigger.
- The next exact-gated push performs the official v5.4/v5.5/draft-v5.6 ZIP audit.


## First live transport diagnostic — XSD filename suffix correction

Run [46517931096](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46517931096) downloaded the current v5.5 and draft v5.6 ZIPs successfully (HTTP 200, valid ZIP CRC), but the first scanner recognized only filenames ending exactly in .xsd. The SEC package uses schema filenames with a compound .xsd.xml suffix, so the first artifact contained zero recognized XSD files. **That artifact is invalid for any owner-link conclusion and is not evidence that the schema lacks a link.**

The v5.4 archive URL returned HTML rather than a ZIP and is retained as unavailable; no inferred alternate URL is substituted. The scanner is corrected to recognize .xsd, .xsd.xml and .xsd.txt, retain a complete filename/hash inventory, and fail closed if the final v5.5 archive contains no parseable XSDs. A new exact-gated run will repeat the three small official schema downloads; no filing XML is requested.


The corrected suffix detector and fail-closed empty-XSD rule passed **8/8 offline tests** on push run [46518209295](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46518209295). The live job was skipped because this was a diagnostic commit; the next exact-gated push runs the corrected SEC ZIP audit.


## Second live transport diagnostic — nested schema ZIP

The second corrected run [46518291743](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46518291743) recognized compound .xsd.xml files in the v5.6 draft, but the final v5.5 package stores its XSDs inside a nested file named 'EDGAR Reduced Content XML Schema Files.zip'. The top-level v5.5 package itself contains a PDF plus two nested ZIPs. Therefore v5.5 still had zero scanned XSDs and the run correctly failed closed with INCOMPLETE_V55_SCHEMA_AUDIT. The draft-only no-link result is not used as a final-schema conclusion. The scanner now recursively inspects nested ZIPs (maximum depth 3), verifies their CRCs, and records nested paths and hashes. An additional offline test covers this package structure.


Recursive nested-ZIP traversal passed **9/9 offline tests** on [run 46518497161](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46518497161). The nested archive fixture proves the schema files are discovered under the SEC package's inner ZIP. The live job was skipped on this diagnostic commit; the next exact-gated push runs the corrected official audit.


## Third live parser diagnostic — transaction complex-type path normalization

The first nested-ZIP run [46518581752](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46518581752) successfully extracted and parsed all eight final v5.5 XSD files. It found no direct owner-link candidates, no transaction IDREFs and no keyrefs. However, review of the inventory exposed a path-normalization gap: the schema names transaction complex types NONDERIVATIVE_TRANSACTION and DERIVATIVE_TRANSACTION, while the first detector recognized only camel-case element names. That could miss an owner-like declaration nested in those complex types. The same artifact also compared v5.5 and draft v5.6 using archive-prefixed paths, falsely reporting all files as added/removed. The no-link conclusion from that run is therefore provisional and not accepted.

The detector now normalizes punctuation/underscores when identifying transaction ancestry, and version comparisons normalize to the XSD basename. A new regression explicitly places rptOwnerCik inside NONDERIVATIVE_TRANSACTION and requires detection. The next live pass is the first one eligible for a final v5.5 disposition.


The first path-normalization regression run [46518828386](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46518828386) passed the new underscore-transaction detection test but exposed an inconsistent synthetic fixture: its v5.4 and v5.5 file basenames differed, so the comparison correctly reported add/remove rather than changed. The fixture now uses the same basename under different archive prefixes to test hash-only change detection. No live SEC request occurred because offline regression failed.


The path-normalization test run [46518915666](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46518915666) passed the new transaction-context regression but retained one stale expected filename from the prior fixture. The comparison correctly normalized all three test paths to the common basename a.xsd; the expected changed filename is now corrected to a.xsd. No live SEC request occurred because offline regression failed.


The next comparison-test run [46519025621](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46519025621) showed the fixture used identical v5.5/v5.6 hashes while asserting a changed file. The implementation correctly reported no changed XSD. The fixture now gives the normalized same-basename file distinct hashes so the expected changed-file assertion tests the intended path-normalization behavior. No live SEC request occurred because offline regression failed.


The corrected transaction-context and normalized-version comparison suite passed **10/10 offline tests** on [run 46519120033](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46519120033). The next exact-gated push runs the final v5.5 XSD scan.


## Final false-negative guard — nested reporting-owner object

A final code review identified one additional conservative edge case: an explicit nested element named reportingOwner/rptOwner, or a transaction child typed as REPORTING_OWNER, must count as a candidate even if it is not named ownerCik/ownerRef. The detector now treats those exact owner-object names/types as candidates only when nested in a transaction complex type; root-level reportingOwner blocks remain non-candidates. An offline regression exercises a nested REPORTING_OWNER object. The next live scan rechecks the final v5.5 schema with this stricter detector.


The final nested-reporting-owner false-negative guard passed **11/11 offline tests** on [run 46519477115](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46519477115). The next exact-gated push rechecks the official v5.5 XSDs using the strictest detector.


## Fourth live parser diagnostic — distinguish ownership nature from owner identity

The stricter detector in run [46519554332](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46519554332) correctly detected nested reporting-owner objects, but its broad substring token 'owner' also classified the legitimate transaction field ownershipNature as an owner identity link. The schema has eight ownershipNature declarations inside transaction complex types; these describe direct/indirect ownership nature, not the reporting person's identity. The resulting candidate status is a false positive and is not accepted as a line-owner link. The detector now uses exact normalized owner-object names (owner, rptOwner, reportingOwner, beneficialOwner) plus explicit identifier/reference patterns; ownershipNature is separately covered by a negative regression. The next live run rechecks the same official XSDs.


The corrected exact-name owner-object detector and ownershipNature negative control passed **12/12 offline tests** on [run 46519774631](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46519774631). The next exact-gated push reruns the official v5.5/draft-v5.6 XSD audit.
