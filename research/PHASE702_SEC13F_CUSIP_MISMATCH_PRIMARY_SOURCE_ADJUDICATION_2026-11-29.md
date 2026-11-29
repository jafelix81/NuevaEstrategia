# Phase 702 — SEC 13F CUSIP mismatch primary-source adjudication

**Date:** 2026-11-29  
**Disposition:** three candidate mappings corroborated by SEC primary documents; no correction applied  
**PR:** [#275](https://github.com/jafelix81/NuevaEstrategia/pull/275)

## Executive result

Phase 700 found 3,970 CUSIP check-digit mismatches outside explicit option-marked rows and the unclassified issue-segment diagnostic bucket. Phase 702 investigated three recurring-looking one-digit variants using both full SEC archive snapshots and six independent SEC primary documents.

All six primary documents returned HTTP 200 and contained their required issuer/CUSIP tokens. The three as-filed variants fail the CUSIP check digit; the three candidate CUSIPs pass it. The archive scan found one matching as-filed row for each pair across the two snapshots, each labelled as common equity with no PUTCALL value. Candidate CUSIPs are present in hundreds or thousands of rows with the expected issuer in those same snapshots.

These are **candidate mappings only**. No source CUSIP was replaced, no positions were deduplicated, and no signal was created.

## 1. Candidate pairs and independent evidence

| As-filed variant | Candidate (not applied) | Expected issuer | Candidate status |
|---|---|---|---|
| 28176E109 | 28176E108 | Edwards Lifesciences | Candidate passes check digit |
| 87612E109 | 87612E106 | Target Corporation | Candidate passes check digit |
| 74251V109 | 74251V102 | Principal Financial Group | Candidate passes check digit |

### Edwards Lifesciences: 28176E109 → 28176E108

- The 2018 Q1 archive contains one row with 28176E109, issuer EDWARDS LIFESCIENCES CORP COM, title Common, PUTCALL blank.
- The same archive contains 1,193 rows with candidate 28176E108 under the expected issuer; 1,074 are common-title rows with PUTCALL blank.
- A separate SEC 13G cover page identifies Edwards Lifesciences Common Stock as 28176E108.
- A separate 2023 SEC 13F XML contains both 28176E108 and 28176E109 under EDWARDS LIFESCIENCES CORP / COM. This is a direct primary-source example of conflicting CUSIP values for the same issuer/class in one filing; it is not evidence that either row can be safely rewritten.

Primary documents:
- 13G valid candidate: https://www.sec.gov/Archives/edgar/data/1099800/000110465923015841/tv0793-edwardslifesciencesco.htm
- 13F contains both values: https://www.sec.gov/Archives/edgar/data/1729094/000176538023000140/gryphon13f2023q2.xml

### Target Corporation: 87612E109 → 87612E106

- The 2018 Q1 archive contains one row with 87612E109, issuer TARGET CORP COM, title Common, PUTCALL blank.
- The same archive contains 1,823 rows with candidate 87612E106 under the expected issuer; 1,567 are common-title rows with PUTCALL blank.
- A separate SEC N-PORT-P primary filing identifies Target Corp with CUSIP 87612E106 and ticker TGT.
- A 2018 SEC 13F XML contains the as-filed 87612E109 under Target Corp.

Primary documents:
- N-PORT valid candidate: https://www.sec.gov/Archives/edgar/data/1551950/000119312525214208/primary_doc.xml
- 13F as-filed variant: https://www.sec.gov/Archives/edgar/data/1701714/000109544918000026/2017-12-table.xml

### Principal Financial Group: 74251V109 → 74251V102

- The 2026 Jun–Aug archive contains one row with 74251V109, issuer PRINCIPAL FINANCIAL GROUP IN, title COM, PUTCALL blank.
- The same archive contains 1,534 rows with candidate 74251V102 under the expected issuer; 1,369 are common-title rows with PUTCALL blank.
- A separate SEC 13G cover page identifies Principal Financial Group Common Stock as 74251V102.
- A separate 2026 SEC 13F XML contains the as-filed 74251V109 under Principal Financial Group.

Primary documents:
- 13G valid candidate: https://www.sec.gov/Archives/edgar/data/102909/000110465923016765/tv01709-principalfinancialgr.htm
- 13F as-filed variant: https://www.sec.gov/Archives/edgar/data/1297376/000199937126018771/infotable.xml

## 2. Full archive scan

| Pair | 2018 Q1 as-filed rows | 2018 candidate rows under expected issuer | 2026 Jun–Aug as-filed rows | 2026 candidate rows under expected issuer |
|---|---:|---:|---:|---:|
| 28176E109 → 28176E108 | 1 | 1,193 | 0 | 2,194 |
| 87612E109 → 87612E106 | 1 | 1,823 | 0 | 3,331 |
| 74251V109 → 74251V102 | 0 | 300 | 1 | 1,534 |

The scan processed all 5,710,005 INFOTABLE rows again (1,879,731 from 2018 Q1 and 3,830,274 from 2026 Jun–Aug). Both datasets had zero unjoined accession rows.

There were **zero same-accession overlaps between each wrong variant and its candidate CUSIP in these two archive snapshots**. The separate 2023 Edwards 13F XML is the primary-source exception where both values occur under the same issuer/class in one filing.

## 3. Interpretation

The evidence supports treating the three as-filed variants as high-priority identifier anomalies and the three candidate CUSIPs as plausible mappings. It does **not** prove that every occurrence is a typographical error or that the candidate mapping is valid for every historical date/class.

Possible explanations include filer-entered identifier errors, stale mappings, issuer/class changes, or other source-level inconsistencies. The correct disposition is quarantine plus provenance, not automatic correction.

A candidate may enter a future security master only after:
1. issuer and security-class identity are independently confirmed;
2. effective dates and corporate-action history are established;
3. any competing class or identifier is resolved;
4. historical F80 membership and public availability are separately verified.

## 4. Reproducibility

- Workflow: [run 46232454305](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46232454305)
- Offline regression: **8/8 passed**.
- Live archive scan: successful.
- Six SEC primary documents: HTTP 200 and all required tokens present.
- Artifact: [phase702-sec13f-cusip-candidate-adjudication](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46232454305/artifacts/15298173747)
- Artifact ZIP SHA-256: `969000f7f7d0cdc4762fe649415c3ee3f0f76353360c097f270a5138d200c9ca`
- 2018 archive SHA-256: `a233fd802ed028f47743af5a82974adea2e44223ac02978bb6db4ef6e2af6cff`
- 2026 archive SHA-256: `4db97d5652e262de51617971104e06313211de4d092e6bcb5d7bf34ee7efe054`
- Data spend: USD 0.

## 5. Controls

- Candidate CUSIPs are not applied.
- No source CUSIP changed; no rows dropped or deduplicated.
- No ticker or effective-dated security-master mapping created.
- No historical F80 membership or public-availability certification.
- No signal, backtest, OOS, bootstrap, LOO or holdout test.
- `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.
