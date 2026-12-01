# Phase 759 — SEC 13F residual CUSIP identity and eligibility adjudication

**Audit date:** 2026-11-30 (America/Hermosillo; 2026-12-01 UTC)  
**Status:** **COMPLETED_BOUNDED_RESIDUAL_CUSIP_ELIGIBILITY_ADJUDICATION**  
**Parent evidence:** Phase 758 draft PR #326; 16 residual anomalies from the Phase 757 15-filing cohort.

## Executive result

The eight Phase 758 cases without a reviewed alternate are not one homogeneous class of unresolved CUSIP errors:

- **3** are independently identified foreign ADRs traded OTC: Enel, Iberdrola and RWE.
- **1** is a historical Bowater common-stock CUSIP whose shares converted in a 2007 merger and whose NYSE listing was delisted.
- **1** is an issuer-confirmed Hills Bancorporation common-stock CUSIP, but it remains absent from the Section 13(f) Official List.
- **2** recur in SEC 13F records but still lack an independent issuer/security-master crosswalk: Vanguard Small-Cap ETF 529F and Cornerstone Bancorp Inc/IL.
- **1** has ambiguous legacy/derivative-reference evidence: Invesco QQQ Trust CUSIP 73935A104.

The SEC staff FAQ states that securities not on the Official List should not be reported on Form 13F. It also clarifies that the FAQ reflects staff views and is not a rule, regulation, or Commission-approved statement. EDGAR acceptance does not certify substantive correctness. The eight CUSIPs were absent from all eight corrected quarter-list snapshots in Phase 758. Consequently, **none is eligible for a Section 13(f) holdings signal in this cohort as currently adjudicated**.

This is an eligibility/data-quality disposition, not a finding that the CUSIP strings are syntactically invalid. All source identifiers and filing rows remain preserved.

## Case-by-case adjudication

| CUSIP | As-filed issuer | Evidence result | Disposition |
|---|---|---|---|
| 102183100 | Bowater Inc | SEC 13D identifies historical common stock; SEC 8-K records 2007 merger conversion and NYSE delisting | Historical/terminated; no successor mapping |
| 108913831 | Vanguard Small-Cap ETF 529F | Repeats in several Vestor 13F filings, all same filer; no independent security master | Quarantine; recurrence is not independent identity evidence |
| 21925H100 | Cornerstone Bancorp Inc/IL | Appears in SEC 13F records from different managers; no issuer-level security master located | Quarantine; reporting recurrence only |
| 29265W207 | Enel | BNY identifies ENLAY OTC ADR, underlying ISIN IT0003128367 | Confirmed ADR; not Section 13(f)-listed |
| 431643105 | Hills Bancorp | SEC Schedule 13G identifies Hills Bancorporation common stock | Issuer identity confirmed; not Section 13(f)-listed |
| 450737101 | Iberdrola S.A. | Citi identifies active IBDRY OTC ADR, ratio 4:1 | Confirmed ADR; not Section 13(f)-listed |
| 73935A104 | Invesco QQQ Trust Series 1 | SEC N-PORT derivative reference plus historical 13F “N/C 6/4/18 46090E103” label | Ambiguous legacy/derivative reference; no mapping |
| 74975E303 | RWE Aktiengesellschaft | BNY identifies RWEOY OTC ADR, underlying ISIN DE0007037129 | Confirmed ADR; not Section 13(f)-listed |

### Important distinctions

1. **Foreign ADRs:** BNY/Citi depositary directories establish the instrument type and depositary identifiers. They do not turn an OTC ADR into a Section 13(f)-listed security.
2. **Bowater:** the 2007 transaction converted each outstanding Bowater common share into a right to receive 0.52 AbitibiBowater common shares; Bowater common stock was delisted from NYSE before the 2007-10-29 open. This supports a legacy-security disposition, but not a direct current successor CUSIP mapping.
3. **Vanguard:** repeated reports by Vestor are not independent confirmation. Do not replace 108913831 with a different Vanguard ETF CUSIP.
4. **Cornerstone:** 13F recurrence across managers confirms repeated reporting, not issuer-level identity or current reportability.
5. **Hills Bancorporation:** the issuer filing supports identity; it does not override absence from the Official List.
6. **QQQ:** do not map 73935A104 to 46090E103. The N-PORT derivative reference and historical 13F description are not enough to establish the effective-dated share class in the 2026 holding.

## Research disposition

- Keep all eight original CUSIPs and raw filing rows unchanged.
- Add a separate **13F eligibility quarantine** flag; do not treat absence as an identifier correction.
- Exclude these eight from holdings-change features unless a future official-list snapshot and effective-dated security-master review establish eligibility.
- Do not deduplicate, drop, ticker-map, or successor-map any position.
- Do not use 13F filer recurrence as an independent security master.
- Preserve the distinction between valid historical/security identity and current Section 13(f) eligibility.

## PIT limitations

- Phase 758 used the corrected 2025Q3 PDF and eight quarter snapshots, but exact first-publication timestamps for the historical lists remain uncertified.
- The SEC FAQ is staff guidance, not a Commission rule.
- This audit does not prove that the 2026 filings are substantively wrong; it identifies a reportability mismatch against the relevant Official List and SEC staff guidance.
- No prices, returns, holdings-change features, alpha, chronological OOS, bootstrap/LOO or independent holdout were tested.

## Reproduction and source register

The case-level source URLs and bounded findings are stored in `research/phase759_sec13f_residual_cusip_eligibility_adjudication_2026-11-30.json`. Core sources:

- SEC Form 13F FAQ, Q7 and Q30: https://www.sec.gov/rules-regulations/staff-guidance/frequently-asked-questions-about-form-13f
- SEC Official List archive: https://www.sec.gov/rules-regulations/staff-guidance/official-list-section-13f-securities
- Bowater 2006 Schedule 13D: https://www.sec.gov/Archives/edgar/data/1374170/000137417006000006/bowater_030806.txt
- Bowater 2007 merger/delisting Form 8-K: https://www.sec.gov/Archives/edgar/data/743368/000119312507233641/d8k.htm
- BNY Enel DR: https://www.adrbny.com/directory/dr-details.29265W207.html
- Citi Iberdrola DR: https://depositaryreceiptsuat.citi.com/adr/notices/pgm_dispCA.aspx?cusip=450737101&pageId=15&subpageID=112
- BNY RWE DR: https://www.adrbny.com/directory/dr-details.74975E303.html

**No mappings applied. No signal promoted. No strategy or production changes. Data spend: USD 0.**
