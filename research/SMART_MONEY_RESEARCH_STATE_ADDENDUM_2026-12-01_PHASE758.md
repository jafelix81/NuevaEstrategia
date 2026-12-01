# Smart Money Research — evidence addendum (2026-12-01, Phase 758)

## Executive disposition

Phase 758 completed a corrected, reproducible SEC 13F identifier-chronology audit. It exposed a material SEC archive inconsistency in the 2025Q3 TXT endpoint and replaced that quarter's stale text payload with the quarter-specific SEC PDF. This is a source-quality/data-readiness milestone, **not** evidence of a predictive signal or economic edge.

No signal was promoted. No alpha, return test, chronological OOS, bootstrap/LOO, or independent holdout was performed. No strategy, universe, model, parameters, exposure, costs, holding-period policy, benchmark, or production logic changed. Data spend remains USD 0.

The single global progress measure remains **pending re-baseline**. Phase 758 does not justify changing it: it improves source integrity and confirms the prior 15-filing sample counts, but adds no demonstrated edge or independent OOS evidence.

## SEC 13F — Phase 758 source-integrity correction

The reproducible implementation and outputs are in [PR #326](https://github.com/jafelix81/NuevaEstrategia/pull/326), with the successful live/offline run [46560541327](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46560541327). The PR remains draft and is stacked on the Phase 757 branch.

### 2025Q3 archive inconsistency

The SEC archive page lists quarter-specific PDF and TXT files for the Section 13(f) Official List ([SEC Official List page](https://www.sec.gov/rules-regulations/staff-guidance/official-list-section-13f-securities)). The nominal 2025Q3 TXT endpoint:

- has the same SHA-256 as the 2025Q1 TXT endpoint;
- contains 11,418 unique CUSIPs;
- differs from the 2025Q3 PDF-derived base-security set by 2,253 CUSIPs: 1,386 appear only in the PDF and 867 only in the TXT.

The quarter-specific [2025Q3 SEC PDF](https://www.sec.gov/files/investment/13flist2025q3.pdf) contains 11,937 base-security CUSIPs (11,494 active and 443 deleted-only). Its cover says the list is current as of 2025-09-30 and was generated 2025-10-01 at 10:03. The run timestamp is not proof of first public availability. The stale TXT endpoint is quarantined; the PDF is parsed in memory. No raw PDF or full extracted list is committed.

### Phase 757 sample re-reconciliation

All 4,243 Phase 757 Information Table rows were rechecked against the corrected quarter lists. Thirty-seven rows belong to 2025Q3; **zero of those 37 changed Official List membership status**. Therefore the Phase 757 sample's aggregate classifications remain unchanged:

- 4,227 current-list rows;
- 2 deletion-status rows;
- 14 rows absent from the report-quarter list;
- 3 CUSIP check-digit mismatches.

The 15-filing sample still contains 1,997 distinct as-filed CUSIPs. The correction fixes the historical source chronology without changing the sample's row-level eligibility classifications.

## Cross-quarter CUSIP anomaly disposition

Across the 16 flagged as-filed CUSIPs:

- **6 issuer-label candidates** were verified in the 2026Q3 Official List, but none is accepted as a mapping or repair:
  - 040413106 → 040413205 (Arista Networks);
  - 512807108 → 512807306 (Lam Research);
  - 46489V104 → 46489V302 (Perspective Therapeutics);
  - 003073108 → 03073E105 (Cencora; as-filed check digit fails);
  - 075513105 → 75513E101 (RTX; as-filed check digit fails);
  - 089417113 → 89417E109 (Travelers; as-filed check digit fails).
- **2 SEC deletion/addition pairs** were verified, without asserting security equivalence:
  - 30231G102 (EXXON MOBIL CORP, *D*) → 30233Q108 (EXXONMOBIL HOLDINGS CORP, *A*);
  - 48208B203 (JUPITER NEUROSCIENCES, *D*) → 48208B302 (JUPITER NEUROSCIENCES, *A*).
- **8 CUSIPs have no reviewed alternate**: 102183100 (Bowater), 108913831 (Vanguard Small-Cap ETF 529F), 21925H100 (Cornerstone Bancorp), 29265W207 (Enel ADR), 431643105 (Hills Bancorp), 450737101 (Iberdrola ADR), 73935A104 (Invesco QQQ Trust Series 1), and 74975E303 (RWE ADR).
- Twelve of the 16 old CUSIPs are absent from all eight corrected quarter lists. Four have earlier list history: Arista and Lam Research were already marked deleted in 2024Q4; the old Exxon and Jupiter CUSIPs were listed through 2026Q2 and marked deleted in 2026Q3.

**Correction to the Phase 757 addendum:** the SEC 2026Q3 added CUSIP for ExxonMobil Holdings is **30233Q108**, not 30233Q209. The Phase 758 row-level evidence and source-line check use 30233Q108.

The 8 no-alternate CUSIPs remain unresolved. A valid CUSIP check digit proves only syntactic integrity; absence from the Section 13(f) list is not proof that a CUSIP is invalid. The Official List is not a complete issuer/security master. No fuzzy mapping, ticker inference, corporate-action repair, or holdings deduplication is allowed.

The full bounded report, JSON, and metadata-only CSV are in PR #326:
- `research/PHASE758_SEC13F_CUSIP_ANOMALY_CHRONOLOGY_2026-12-01.md`
- `research/phase758_sec13f_cusip_anomaly_chronology_2026-12-01.json`
- `research/phase758_sec13f_cusip_anomaly_chronology_2026-12-01.csv`

## Short Flow — no new verified evidence

The subordinate monitor's latest check found no new prospective FINRA observation after trade date 2026-11-27. The existing 327/335 symbol coverage, eight missing-symbol semantics, BCPC/TPC quarantine, and direct-CDN rights hold remain unchanged. No new Short Flow result is integrated and no separate progress measure is created.

## Next gates

1. Resolve the eight no-alternate CUSIPs and independently adjudicate the six issuer-label candidates and two deletion/addition pairs against original filings and an effective-dated issuer/class/security source.
2. Expand the 13F cohort across independent managers and historical quarters; verify report-period universe coverage, amendments, and genuine first-seen/availability timestamps.
3. Only after identity and point-in-time gates pass, construct holdings-change hypotheses and test incremental information against appropriate baselines with strict no-lookahead, identical exposure/costs, chronological OOS, bootstrap/LOO, and independent holdout.
4. Keep Short Flow under its existing rights hold; do not restart the direct-CDN collector without clearance.

*This addendum supersedes any Phase 757 cross-quarter chronology that relied on the stale 2025Q3 TXT payload. It does not change the Phase 757 sample counts or establish a trading signal. No paid data; USD 0 spend.*
