# Phase 761 — SEC 13F effective-dated CUSIP corporate-action adjudication

**Audit date:** 2026-12-01  
**Status:** **PASS_BOUNDED_EFFECTIVE_DATED_CUSIP_ADJUDICATION_NO_RAW_REPAIR**  
**Parent evidence:** Phase 758 draft PR #326; Phase 760 on main  
**Sample:** 15 Form 13F filings, report period 2026-09-30, filed 2026-11-30

## Executive result

The six Phase 758 issuer-label candidates and two explicit Official List deletion/addition pairs are now explained at a bounded source level:

- **Three malformed as-filed identifiers** have strong SEC filing corroboration for candidate CUSIPs: Cencora, RTX and Travelers. Their as-filed CUSIPs fail the check-digit test; no correction is applied.
- **Three pre-split identifiers** are explained by issuer-confirmed stock splits: Arista (4-for-1 forward), Perspective Therapeutics (1-for-10 reverse) and Lam Research (10-for-1 forward).
- **Two SEC *D*/*A* pairs** are explained by ExxonMobil's 1-for-1 redomiciliation share exchange and Jupiter Neurosciences' 1-for-75 reverse split.

This resolves the eight previously unadjudicated relationships; it does **not** make any raw 2026Q3 Form 13F row signal-eligible. The as-filed identifiers remain absent or deleted in the report-quarter Official List. All source rows remain immutable and quarantined.

## Case dispositions

| As-filed CUSIP | Candidate / successor | Issuer | New shares per old share | Effective date | Evidence / disposition |
|---|---|---|---:|---|---|
| 003073108 | 03073E105 | Cencora | — | — | As-filed check digit fails (expected 3, observed 8). SEC 13G and N-PORT independently identify Cencora common stock with 03073E105. Candidate only; no repair. |
| 075513105 | 75513E101 | RTX | — | — | As-filed check digit fails (expected 1, observed 5). 2026 SEC 13G filings identify RTX common stock with 75513E101. Candidate only; no repair. |
| 089417113 | 89417E109 | Travelers | — | — | As-filed check digit fails (expected 7, observed 3). 2026 SEC 13G filings identify Travelers common stock with 89417E109. Candidate only; no repair. |
| 040413106 | 040413205 | Arista | 4.0 | 2024-12-03 16:30 ET | Issuer 8-K and Form 8937 confirm 4-for-1 split and old CUSIP; new CUSIP appears in post-split SEC 13G/13F and 2026Q3 Official List. One 2026 13G still uses the old CUSIP, a stale-ID warning. Crosswalk is strong but the issuer Form 8937 does not explicitly print the new CUSIP. |
| 46489V104 | 46489V302 | Perspective Therapeutics | 0.1 | 2024-06-14 16:01 ET | SEC 8-K explicitly confirms the 1-for-10 reverse split, new CUSIP and June 17 split-adjusted trading. |
| 512807108 | 512807306 | Lam Research | 10.0 | 2024-10-02 17:00 ET | SEC 8-K explicitly confirms the 10-for-1 forward split, new CUSIP and October 3 split-adjusted trading. |
| 30231G102 (*D*) | 30233Q108 (*A*) | Exxon Mobil / ExxonMobil Holdings | 1.0 | 2026-07-01 | SEC 8-K confirms each old share was exchanged for one Holdings share; SEC Form 25 identifies both CUSIPs and the old class's July 13 delisting. This is a legal-entity/redomiciliation change, not an unchanged issuer identity. |
| 48208B203 (*D*) | 48208B302 (*A*) | Jupiter Neurosciences | 0.0133333333 | 2026-08-06 16:01 ET | SEC 8-K explicitly confirms a 1-for-75 reverse split, new CUSIP and August 7 split-adjusted trading. |

### Important Arista inconsistency

Arista's issuer Form 8937 identifies the pre-split CUSIP 040413106 and confirms each old share became four shares. Post-split SEC filings and the current Official List use 040413205. However, one Vanguard Schedule 13G filed in 2026 still reports 040413106. This is direct evidence that an accepted SEC filing can carry a stale identifier; it is not grounds for silently correcting a 13F row.

## Research interpretation

The eight anomalies illustrate why two separate dimensions are required:

1. **Reportability:** whether the raw as-filed CUSIP appears on the Official List applicable to the report period.
2. **Economic identity:** whether an effective-dated issuer/corporate-action relationship connects an old identifier to a successor security, including the share-basis conversion.

A future normalized holdings panel may use a separate corporate-action crosswalk to reconcile historical share units, but only after independent review. It must retain the raw CUSIP, report-quarter eligibility status, action effective timestamp, conversion factor, and mapping provenance. An alias must never convert an off-list raw row into an eligible filing row by itself.

## Controls and limitations

- All eight relationships adjudicated; **zero** raw CUSIP corrections applied.
- No ticker inference, automatic mapping, row deletion, deduplication, or holdings-feature construction.
- All eight as-filed rows remain **signal-ineligible** under the current report-quarter eligibility screen.
- No prices, returns, alpha, chronological OOS, bootstrap/LOO, or independent holdout tested.
- No strategy, production, exposure, costs, universe, or benchmark changed.
- F80 remains optional, not a strategic constraint.
- Data/vendor spend: **USD 0**.

The three malformed CUSIPs remain uncorrected even though candidate identifiers are corroborated. Arista's old/new CUSIP link is strong but not explicitly stated as a pair in the issuer Form 8937. These caveats are preserved in the JSON manifest.

## Primary-source register

- [SEC 2026Q3 Official List](https://www.sec.gov/files/investment/13flist2026q3.pdf)
- Cencora: [SEC Schedule 13G/A](https://www.sec.gov/Archives/edgar/data/102909/000010290926000928/primary_doc.xml) · [SEC N-PORT-P](https://www.sec.gov/Archives/edgar/data/1506213/000100472626009406/primary_doc.xml)
- RTX: [SEC Schedule 13G/A](https://www.sec.gov/Archives/edgar/data/101829/000210011926001059/primary_doc.xml)
- Travelers: [SEC Schedule 13G/A](https://www.sec.gov/Archives/edgar/data/86312/000010290926000496/primary_doc.xml)
- Arista: [SEC Form 8-K](https://www.sec.gov/Archives/edgar/data/1596532/000159653224000402/anet-20241203.htm) · [Issuer Form 8937](https://s21.q4cdn.com/861911615/files/doc_downloads/2024/Form-8937-Arista_Signed-Dec-4-2024.pdf) · [post-split SEC 13G](https://www.sec.gov/Archives/edgar/data/1596532/000210011926000141/primary_doc.xml) · [stale-ID SEC 13G](https://www.sec.gov/Archives/edgar/data/102909/000010290926000644/xslSCHEDULE_13G_X02/primary_doc.xml)
- Perspective Therapeutics: [SEC Form 8-K](https://www.sec.gov/Archives/edgar/data/728387/000095017024073631/catx-20240611.htm) · [2026 SEC Schedule 13G](https://www.sec.gov/Archives/edgar/data/728387/000110465926096145/xslSCHEDULE_13G_X02/primary_doc.xml)
- Lam Research: [SEC Form 8-K](https://www.sec.gov/Archives/edgar/data/707549/000070754924000123/lrcx-20241002.htm) · [2026 SEC Schedule 13G](https://www.sec.gov/Archives/edgar/data/102909/000010290926001646/xslSCHEDULE_13G_X02/primary_doc.xml)
- ExxonMobil: [SEC Form 8-K](https://www.sec.gov/Archives/edgar/data/34088/000119312526291986/d70995d8k.htm) · [SEC Form 25](https://www.sec.gov/Archives/edgar/data/876661/000087666126000593/ruleprovisionnotice.htm)
- Jupiter Neurosciences: [SEC Form 8-K](https://www.sec.gov/Archives/edgar/data/1679628/000149315226036279/form8-k.htm)

**Reproduction:** case-level accession, identifier, check-digit, Official List, effective-date, share-conversion and source evidence are in `phase761_sec13f_effective_dated_cusip_corporate_action_adjudication_2026-12-01.json`.

**Disposition:** data-integrity milestone only. No signal promoted; global project progress remains pending re-baseline.
