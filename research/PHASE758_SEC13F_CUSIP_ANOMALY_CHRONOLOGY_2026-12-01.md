# Phase 758 — SEC 13F CUSIP anomaly chronology

Audit date: 2026-12-01
Status: **PASS_BOUNDED_CUSIP_ANOMALY_CHRONOLOGY**

## Scope and point-in-time boundary

- Reuses the frozen, metadata-only Phase 757 row census; the input CSV SHA-256 is pinned in the JSON output.
- Re-downloads all eight quarter-specific SEC Official Lists (2024Q4–2026Q3) and preserves each source SHA-256 and fixed-width source line.
- Recomputes the as-filed CUSIP check digit through the existing Phase 700 implementation.
- Candidate alternates are manual review hypotheses. No CUSIP is repaired, rewritten, merged, or used as a ticker/security mapping.
- The SEC describes the Official List as a quarterly eligibility reference for preparing Section 13(f) reports. It is not a complete issuer/security master.
- Exact first-publication timestamps for historical list versions remain uncertified. Cross-quarter chronology is ex-post identity research only and is not a PIT trading feature.
- No raw holdings quantities, values, voting amounts, or source XML are persisted.

## Results

- Flagged rows: **16** across **16** unique as-filed CUSIPs.
- Report-quarter statuses: **14 absent / 2 deleted**.
- Check-digit mismatches: **3** (all preserved as filed).
- Issuer-label alternate candidates verified in the Q3 2026 list: **6**.
- Explicit SEC *D* to *A* transition pairs verified: **2**.
- CUSIPs without a reviewed alternate: **8**.
- Old CUSIPs present in at least one earlier quarter list: **4**.
- Old CUSIPs absent from all eight lists: **12**.

### Row-level disposition

| As-filed CUSIP | Manager | As-filed issuer | Check digit | Q3 status | Prior-list presence | Candidate / transition | Disposition |
|---|---|---|---|---|---|---|---|
| 003073108 | Core Capital Management & Research, inc. | CENCORA INC CLASS SERIES A | CHECK_DIGIT_MISMATCH | NOT_LISTED_AS_FILED | none | 03073E105 | ISSUER_LABEL_CANDIDATE_ONLY |
| 040413106 | VESTOR CAPITAL, LLC | Arista Networks Inc | CHECK_DIGIT_MATCH | NOT_LISTED_AS_FILED | 2024Q4 | 040413205 | ISSUER_LABEL_CANDIDATE_ONLY |
| 075513105 | Core Capital Management & Research, inc. | RTX CORP | CHECK_DIGIT_MISMATCH | NOT_LISTED_AS_FILED | none | 75513E101 | ISSUER_LABEL_CANDIDATE_ONLY |
| 089417113 | Core Capital Management & Research, inc. | TRAVELERS COS INC | CHECK_DIGIT_MISMATCH | NOT_LISTED_AS_FILED | none | 89417E109 | ISSUER_LABEL_CANDIDATE_ONLY |
| 102183100 | VESTOR CAPITAL, LLC | Bowater Inc | CHECK_DIGIT_MATCH | NOT_LISTED_AS_FILED | none | — | UNRESOLVED_NO_REVIEWED_ALTERNATE |
| 108913831 | VESTOR CAPITAL, LLC | Vanguard Small-Cap ETF 529F | CHECK_DIGIT_MATCH | NOT_LISTED_AS_FILED | none | — | UNRESOLVED_NO_REVIEWED_ALTERNATE |
| 21925H100 | VESTOR CAPITAL, LLC | Cornerstone Bancorp Inc COM | CHECK_DIGIT_MATCH | NOT_LISTED_AS_FILED | none | — | UNRESOLVED_NO_REVIEWED_ALTERNATE |
| 29265W207 | Capital Innovations LLC | ENEL SOCIETA PER AZIONI | CHECK_DIGIT_MATCH | NOT_LISTED_AS_FILED | none | — | UNRESOLVED_NO_REVIEWED_ALTERNATE |
| 30231G102 | VESTOR CAPITAL, LLC | Exxon Mobil Corp Com | CHECK_DIGIT_MATCH | DELETED_AS_OF_LIST | 2024Q4, 2025Q1, 2025Q2, 2025Q3, 2025Q4, 2026Q1, 2026Q2 | 30233Q108 | DELETE_ADD_PAIR_NOT_EQUIVALENCE |
| 431643105 | VESTOR CAPITAL, LLC | Hills Bancorp | CHECK_DIGIT_MATCH | NOT_LISTED_AS_FILED | none | — | UNRESOLVED_NO_REVIEWED_ALTERNATE |
| 450737101 | Capital Innovations LLC | IBERDROLA SA | CHECK_DIGIT_MATCH | NOT_LISTED_AS_FILED | none | — | UNRESOLVED_NO_REVIEWED_ALTERNATE |
| 46489V104 | VESTOR CAPITAL, LLC | Perspective Therapeutics Inc | CHECK_DIGIT_MATCH | NOT_LISTED_AS_FILED | none | 46489V302 | ISSUER_LABEL_CANDIDATE_ONLY |
| 48208B203 | VESTOR CAPITAL, LLC | JUPITER NEUROSCIENCES ORD | CHECK_DIGIT_MATCH | DELETED_AS_OF_LIST | 2024Q4, 2025Q1, 2025Q2, 2025Q3, 2025Q4, 2026Q1, 2026Q2 | 48208B302 | DELETE_ADD_PAIR_NOT_EQUIVALENCE |
| 512807108 | VESTOR CAPITAL, LLC | Lam Research Corp | CHECK_DIGIT_MATCH | NOT_LISTED_AS_FILED | 2024Q4 | 512807306 | ISSUER_LABEL_CANDIDATE_ONLY |
| 73935A104 | Core Capital Management & Research, inc. | INVESCO QQQ TRUST SERIES 1 | CHECK_DIGIT_MATCH | NOT_LISTED_AS_FILED | none | — | UNRESOLVED_NO_REVIEWED_ALTERNATE |
| 74975E303 | Capital Innovations LLC | RWE AKTIENGESELLSCHAFT | CHECK_DIGIT_MATCH | NOT_LISTED_AS_FILED | none | — | UNRESOLVED_NO_REVIEWED_ALTERNATE |

### Candidate evidence

| As-filed CUSIP | Candidate CUSIP | SEC Q3 2026 issuer / class | List line | Candidate status |
|---|---|---|---:|---|
| 003073108 | 03073E105 | CENCORA INC / COM | 3831 |  |
| 040413106 | 040413205 | ARISTA NETWORKS INC / COM SHS | 4201 |  |
| 075513105 | 75513E101 | RTX CORPORATION / COM | 19772 |  |
| 089417113 | 89417E109 | TRAVELERS COMPANIES INC / COM | 23529 |  |
| 30231G102 | 30233Q108 | EXXONMOBIL HOLDINGS CORP / COM SHS | 9206 | *A* |
| 46489V104 | 46489V302 | PERSPECTIVE THERAPEUTICS INC / COM NEW | 14800 |  |
| 48208B203 | 48208B302 | JUPITER NEUROSCIENCES INC / COM NEW | 15139 | *A* |
| 512807108 | 512807306 | LAM RESEARCH CORP / COM NEW | 15582 |  |

### SEC Official List versions

| Quarter | Lines | Unique CUSIPs | Deleted-only CUSIPs | Repeated CUSIP lines | SHA-256 prefix |
|---|---:|---:|---:|---:|---|
| 2024Q4 | 11,419 | 11,419 | 585 | 0 | 082a2eada48a065c… |
| 2025Q1 | 11,418 | 11,418 | 424 | 0 | 7393a3557aff878c… |
| 2025Q2 | 11,659 | 11,659 | 443 | 0 | edeb30ea5a054c4d… |
| 2025Q3 | 11,418 | 11,418 | 424 | 0 | 7393a3557aff878c… |
| 2025Q4 | 12,282 | 12,282 | 445 | 0 | 6a70489393bc1d19… |
| 2026Q1 | 24,641 | 22,659 | 695 | 1,982 | 8c6b35079ccadbad… |
| 2026Q2 | 25,333 | 23,277 | 742 | 2,056 | 42e524a7d6901bdb… |
| 2026Q3 | 25,789 | 23,719 | 767 | 2,070 | bf6d2cd21d238ba2… |

## Interpretation

- A valid CUSIP check digit establishes only syntactic integrity; it does not establish current Section 13(f) eligibility or correct issuer/class identity.
- A CUSIP absent from the Official List is not automatically an invalid identifier. The QQQ row has a valid check digit but is absent from the Q3 2026 list; its earlier-quarter presence is reported separately, and reportability requires separate adjudication.
- Six issuer-label candidates are not accepted mappings. The three malformed as-filed CUSIPs remain quarantined despite plausible current-list alternatives.
- The two *D*/*A* pairs are list-level transitions, not proof that old and new identifiers represent economically identical securities.
- Rows without a reviewed alternate remain unresolved. No fuzzy matching, ticker inference, or automatic corporate-action repair is permitted.
- The 15-filing sample is not a broad manager-universe census; seven quarter snapshots from White Sand remain one manager, not seven independent managers.
- No manager flow, holdings-change feature, return test, alpha, chronological OOS, bootstrap/LOO, or independent holdout is performed.

## Disposition

Keep all 16 as-filed CUSIPs quarantined from holdings-change features until a separately sourced, effective-dated security master resolves issuer, class, corporate actions, and 13F eligibility. Next gate: expand the cohort across independent managers and quarters, then audit security-class and amendment completeness before any signal test.

No paid data; spend USD 0. No strategy, benchmark, exposure, or production change. F80 remains optional.

## Reproduction

~~~bash
python -m unittest -v research.test_phase758_sec13f_cusip_anomaly_chronology
python -m research.phase758_sec13f_cusip_anomaly_chronology --output-dir research
~~~
