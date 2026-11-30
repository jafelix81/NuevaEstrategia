# Phase 753 — SEC Form 4 primary-source owner adjudication

**Date:** 2026-11-30  
**Base:** `05f83a7a547e1f4ee8f393c37ec17ec233331d8c`  
**Disposition:** two targeted candidate contexts confirmed; no individual-insider signal admitted.

## 1. Scope and frozen inputs

This phase independently reviewed the two original SEC Form 4 submissions that produced the four explicit actor-slot candidates in Phase 752D. The cases are retained only as the de-identified Phase 752 labels CASE_006 and CASE_007. No new sample was drawn.

- Phase 746: 620-document probability sample and primary-source reconciliation.
- Phase 750: 100-document owner-breadth audit; 18 multi-owner filings.
- Phase 752D: 18/18 source hash matches, 32 transaction lines, 86 field-specific footnote groups, zero unresolved references; four strict actor-slot candidates in two filings.
- Phase 752D artifact: 15433208134. The artifact is a triage aid, not an owner assignment.

## 2. Primary-source adjudication

Both original submissions contain two reporting owners in the same order: a corporate reporting owner and an individual reporting owner. Each filing contains two non-derivative transaction rows.

For all four rows:

- transaction code is `P`;
- acquired/disposed code is `A`;
- the transaction-shares field references the same purchase footnote within that filing;
- the footnote expressly identifies the corporate reporting owner as the purchaser in an open-market transaction;
- the post-transaction share fields reference separate footnotes describing the individual reporting owner as someone who may be deemed the beneficial owner of shares held by the corporate reporting owner.

The explicit purchaser is therefore the corporate reporting owner (`OWNER_1`), not the individual reporting owner (`OWNER_2`). The individual is described in a beneficial-ownership relationship; that is not evidence that the individual personally initiated or executed the purchase.

The two filings repeat the same structure for the same issuer and same corporate purchaser. Four transaction rows are therefore **one issuer-level cluster**, not four independent insider observations. The two repeated purchase-footnote contexts are independent filing contexts but not independent issuer events.

### De-identified adjudication ledger

| Case | Transaction lines | Actor | Separate relationship |
|---|---:|---|---|
| CASE_006 | 1–2 | OWNER_1 — corporate reporting owner | OWNER_2 — deemed beneficial owner of entity-held shares |
| CASE_007 | 1–2 | OWNER_1 — corporate reporting owner | OWNER_2 — deemed beneficial owner of entity-held shares |

No names, CIKs, accessions, source hashes, filing dates, transaction dates, prices, quantities or source-text excerpts are persisted in the summary.

## 3. Universe and availability gates

- The as-filed issuer symbol does not exactly match the frozen 335-symbol comparison file.
- That 335-symbol file is a static reference, not a date-effective historical F80 constituent/security master. Its non-match does **not** prove that the issuer was never historically eligible.
- Historical F80 membership and effective-dated security/class identity remain unresolved.
- SEC acceptance headers are present in the original submissions, but acceptance time is not treated as certified first public availability. The Phase 747 conservative public-availability gate remains open.
- The source documents establish the stated purchaser and transaction codes; they do not establish that the purchase was informed, discretionary, or predictive.

## 4. Decision

**OWNER ATTRIBUTION:** confirmed for these two targeted filings only.  
**INDIVIDUAL INSIDER PURCHASE:** not confirmed; the individual is not the named purchaser in the transaction footnote.  
**CORPORATE / 10% OWNER PURCHASE:** confirmed as the reported purchaser.  
**INDEPENDENT EVENTS:** one issuer cluster, four transaction rows.  
**SIGNAL ELIGIBILITY:** NO-GO.

The case is useful as a classification correction: multi-owner Form 4 purchases must distinguish a corporate reporting owner that is the transaction actor from an associated individual who is only described as a deemed beneficial owner. It is not evidence of a predictive “smart money” effect.

## 5. Next gates

1. Resolve effective-dated issuer, security-class, ticker and listing identity for the issuer.
2. Determine whether it belonged to the historical F80 universe at the relevant dates; do not infer this from the static 335-symbol file.
3. Apply the conservative public-availability clock and amendment/correction lineage.
4. Only if both universe and PIT gates pass, consider this as one issuer-level corporate-holder event. Do not count its four rows or two filings as independent observations.
5. Keep the remaining multi-owner cases quarantined until transaction-actor attribution is independently supported.

No prices or forward returns were accessed for this phase. No event study, incremental-alpha test, chronological OOS, bootstrap, LOO or holdout test was run. No signal was promoted, no production or portfolio setting changed, and no paid data was acquired. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.

## 6. Reproduction

```bash
python -m unittest -v research.test_phase753_form4_primary_source_owner_adjudication
python -m research.phase753_form4_primary_source_owner_adjudication research/phase753_form4_primary_source_owner_adjudication_2026-11-30.json
```
