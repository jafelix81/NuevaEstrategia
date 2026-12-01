# Phase 760 — SEC 13F residual identity and eligibility-clock reconciliation

**Date:** 2026-12-01  
**Status:** SOURCE ADJUDICATION COMPLETE; one security identifier remains unresolved  
**Scope:** Three residual Phase 758 identifiers and the temporal basis for SEC Official List eligibility. This is a data-integrity audit, not signal or alpha research.

## Executive result

- **QQQ:** The 2026Q3 row's as-filed CUSIP `73935A104` is a legacy identifier for the PowerShares/Invesco QQQ Trust. An SEC-filed supplement dated 2018-05-31 states that, effective 2018-06-04, the trust's new CUSIP is `46090E103` and all references to the prior CUSIP are replaced. The current CUSIP appears on the 2026Q3 Official List. Identity is resolved through an effective-dated corporate-action crosswalk; the raw 2026 as-filed value remains unchanged and off-list, so the row stays quarantined from 13F signal features.
- **Cornerstone Bancorp:** Issuer identity and OTCID ticker `CNBP` are confirmed by the issuer's own investor-relations page and an issuer-verified OTC Markets profile. FFIEC independently identifies the active bank holding company. The CUSIP/ISIN pair `21925H100` / `US21925H1005` is corroborated by independent security-data sources and multiple SEC 13F filings, but the issuer's own page does not publish the CUSIP. Treat the crosswalk as strongly corroborated, not issuer-primary. The CUSIP is absent from the 2026Q3 Official List; quarantine it from 13F features.
- **Vanguard Small-Cap ETF 529F:** The as-filed CUSIP `108913831` does not match Vanguard's official CUSIP for its current VB product, `922908751`. No authoritative source found in this review ties `108913831` to VB or another Vanguard security. Do not map it; retain quarantine.

No raw CUSIP was rewritten, no row was dropped, no ticker was inferred for the Vanguard item, and no signal was promoted.

## 1. Residual identifier adjudication

| As-filed CUSIP | As-filed label | Adjudication | 2026Q3 eligibility disposition |
|---|---|---|---|
| `73935A104` | Invesco QQQ Trust Series 1 | Legacy CUSIP → current trust CUSIP `46090E103`, effective 2018-06-04 | Current successor is listed; raw legacy value remains off-list and quarantined |
| `21925H100` | Cornerstone Bancorp Inc/IL | Issuer/ticker confirmed; CUSIP/ISIN crosswalk corroborated, but not printed on issuer primary page | Off-list; quarantined |
| `108913831` | Vanguard Small-Cap ETF 529F | No verified mapping; differs from Vanguard's official VB CUSIP `922908751` | Off-list; quarantined |

### QQQ — identity mapping is not a raw-data repair

The SEC supplement is explicit: effective June 4, 2018, the trust adopted CUSIP `46090E103`, and references to the prior CUSIP were replaced. A 2020 SEC Form 13F information table also shows the old and new identifiers against the QQQ trust name. The 2026Q3 Official List contains `46090E103` (page 381, lines 13728–13730 of the PDF text extraction), with its call and put entries.

Disposition: store an effective-dated alias from the legacy QQQ CUSIP to `46090E103` for issuer/security identity only. Preserve `73935A104` as filed. Do not let the alias silently convert an off-list raw value into a reportable as-filed CUSIP.

### Cornerstone — issuer identity is stronger than the primary CUSIP evidence

The issuer identifies Cornerstone Bancorp, Inc. as the parent of Cornerstone National Bank & Trust Company and links the company to OTCID ticker CNBP. OTC Markets' profile identifies CNBP common stock and labels the profile issuer-verified. FFIEC independently identifies CORNERSTONE BANCORP, INC. as an active bank holding company (RSSD 2929383; LEI 549300UQI3DHGR7T9I76). Third-party security references associate CNBP with CUSIP `21925H100` and ISIN `US21925H1005`; SEC 13F filings use the same CUSIP and issuer label.

The evidence is enough to stop treating the issuer as unknown, but it is not a primary issuer-issued CUSIP crosswalk. More importantly, `21925H100` is not on the 2026Q3 Official List. Identity confidence does not override the reportability gate.

### Vanguard — do not infer VB from a similar issuer label

Vanguard's official product page identifies Vanguard Morningstar Small-Cap ETF (ticker VB) and gives CUSIP `922908751`. The Phase 758 filing row instead uses `108913831` with the label “Vanguard Small-Cap ETF 529F”. The CUSIPs differ, and this review found no primary source linking the as-filed identifier to VB. Keep the item unresolved and quarantined; do not substitute `922908751`.

## 2. Official List time-basis reconciliation

There are two relevant clocks, and the existing evidence should not be collapsed into a single undocumented rule:

1. **Rule text:** 17 CFR 240.13f-1(c) permits a manager to rely on the “most recent list” published by the Commission and says only securities on that list shall be reported.
2. **Quarter-specific SEC list:** the 2026Q3 Official List says it is current as of 2026-09-30 and may be relied on by managers filing Form 13F for the calendar quarter ending 2026-09-30.
3. **SEC staff FAQ:** Question 7 says securities not on the Official List should not be reported. This is staff guidance, not a Commission rule.

For original filings, retain the report-quarter Official List as the primary research eligibility gate because the SEC list itself expressly identifies the quarter to which it applies. For late amendments to older periods, preserve a second exact-membership field using the latest list available on the amendment filing date. The rule text supports considering that later list, but the material reviewed here does not conclusively settle whether it supersedes the quarter-specific list for every historical amendment. Until that interpretation is resolved, do not overwrite one clock with the other; quarantine conflicts.

### Verified Phase 710B / Phase 712 comparison

- Phase 710B report-quarter screen: 2,678 supported-quarter mismatch rows, 2,398 quarter-specific unique as-filed CUSIPs, 164 supported filer CIKs; **0 listed**.
- Phase 712 filing-date screen: all 2,700 mismatch rows, 1,588 unique as-filed CUSIPs, 167 filer CIKs; **0 listed**.
- Of the 2,678 comparable rows, 12 used a different list version under the filing-date clock (7 transitioned 2025Q4 → 2026Q2; 5 transitioned 2026Q1 → 2026Q2), but **zero rows changed membership classification**.
- The additional three filer CIKs in Phase 712 occur only in the 22 older-report-period rows outside Phase 710B's supported-quarter set. This explains 164 versus 167; it is not a conflicting count.
- All 22 older-period rows were absent under the filing-date screen. This does not turn the filing-date method into a universal legal conclusion; it establishes that the two screens produced the same quarantine result for this sample.

## 3. Cross-source context — useful identity evidence, not PIT evidence

The Phase 710B N-PORT screen matched 80 exact normalized-issuer + valid non-US ISIN/NSIN keys, covering 77 distinct CUSIPs and 99 Form 13F rows across 10 reporting-manager CIKs. Nine of the 10 were not Pacer. All 80 keys were absent from the 2026Q2 Official List. The N-PORT archive was selected retrospectively using a report-date + 75-day filing cutoff; its first public availability is not certified. These matches are identity clues only, not CUSIP repairs, class-equivalence decisions, reportability exceptions, or trading signals.

The broader Phase 707–710B PR #280 remains draft. Its unresolved Pacer residual and its lack of a certified PIT availability clock must be addressed before integration into a holdings feature set.

## 4. Reproducibility and controls

- Phase 710B live run: [46259670408](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46259670408); offline tests 9/9 passed; artifact ZIP SHA-256 `55ce5de56692c1e17c18aa5d76324fcbba90946f81d07e9b256f63352f05c121`.
- Phase 712 live run: [46261206699](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46261206699); offline tests 8/8 passed; artifact ZIP SHA-256 `a3170edb43e73ad6407856f36d1280554f9b023999c0030416dabc19d976afb8`.
- Phase 758 latest successful live/offline run: [46560541327](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46560541327).
- Phase 759 residual audit remains in [draft PR #327](https://github.com/jafelix81/NuevaEstrategia/pull/327). The broader N-PORT/13F audit remains in [draft PR #280](https://github.com/jafelix81/NuevaEstrategia/pull/280).

Controls retained: preserve all as-filed values; no CUSIP repairs, fuzzy matching, ADR substitutions, row deletion, or production changes; no historical F80 membership or PIT certification; no return/alpha/OOS/bootstrap/LOO/holdout test; data spend USD 0; F80 remains optional and unchanged.

## 5. Disposition and next gates

1. Keep `108913831` unresolved. Seek only public/issuer-primary evidence; do not purchase a CUSIP data service.
2. Independently adjudicate the six Phase 758 issuer-label candidates and two deletion/addition pairs. Preserve distinctions between same-issuer label, successor security, and true class equivalence.
3. Reconcile draft PR #280 and extend the cross-filer cohort beyond the check-digit-mismatch subset. Expand historical quarters and manager coverage, then certify actual first-seen availability before any signal test.
4. For late amendments, keep both Official List clocks in the audit schema until the temporal interpretation is documented. Continue using report-quarter membership as the conservative primary gate for original filings.
5. Only after security identity, eligibility, historical universe, and public-availability gates pass, construct holdings-change hypotheses and test incremental information chronologically against appropriate baselines and costs.

**Research conclusion:** Phase 760 resolves the QQQ identity successor, substantially improves Cornerstone issuer identity, and confirms that Vanguard's as-filed identifier cannot safely be mapped to VB. None of these rows is promoted to a signal. No evidence of statistical or economic edge, no independent OOS result, and no strategy or production change.
