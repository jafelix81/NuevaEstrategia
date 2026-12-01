# Phase 758 — SEC 13F CUSIP anomaly chronology and Q3 2025 source correction

Audit date: 2026-12-01
Status: **PASS_BOUNDED_CUSIP_ANOMALY_CHRONOLOGY_SOURCE_CORRECTED**

## Material source-integrity finding

- The SEC 2025Q3 TXT endpoint returned the same SHA-256 as the 2025Q1 TXT endpoint: **True**.
- The Q3 PDF contains **11,937** base-security CUSIPs versus **11,418** in the TXT file: **1,386** appear only in the PDF and **867** only in the TXT (symmetric difference **2,253**). The Q3 TXT file is quarantined and is not used for chronology.
- The replacement source is the SEC Q3 2025 PDF, 701 pages, current as of **2025-09-30**, generated **2025-10-01 10:03**. Run time is not a public-availability timestamp.
- Only a bounded set of row-level identifiers, source line/page references, and hashes is persisted; the PDF and full extracted list are not committed.

## Phase 757 sample re-reconciliation

- Rows rechecked: **4243**; rows whose Official List membership status changed after correcting Q3 2025: **0**.
- Original Phase 757 flagged rows: **16**; corrected flagged rows: **16**.
- Original row status counts: {"DELETED_AS_OF_LIST": 2, "LISTED_CURRENT": 4227, "NOT_LISTED_AS_FILED": 14}.
- Corrected row status counts: {"DELETED_AS_OF_LIST": 2, "LISTED_CURRENT": 4227, "NOT_LISTED_AS_FILED": 14}.
- Corrected anomalies: **16** rows across **16** unique CUSIPs.
- Corrected report-quarter statuses: **14 absent / 2 deleted**.
- Check-digit mismatches: **3**; all original CUSIP strings are preserved.

## Cross-quarter anomaly disposition

- Issuer-label alternate candidates verified in the Q3 2026 list: **6**; candidates are not accepted mappings.
- Explicit SEC *D* to *A* transition pairs verified: **2**; these are not asserted to be economically identical securities.
- CUSIPs without a reviewed alternate: **8**.
- Old CUSIPs present in at least one earlier quarter list: **4**.
- Old CUSIPs absent from all eight corrected quarter lists: **12**.

| As-filed CUSIP | Manager | As-filed issuer | Check digit | Report-quarter status | Candidate / transition | Disposition |
|---|---|---|---|---|---|---|
| 003073108 | Core Capital Management & Research, inc. | CENCORA INC CLASS SERIES A | CHECK_DIGIT_MISMATCH | 2026Q3:NOT_LISTED_AS_FILED | 03073E105 | ISSUER_LABEL_CANDIDATE_ONLY |
| 040413106 | VESTOR CAPITAL, LLC | Arista Networks Inc | CHECK_DIGIT_MATCH | 2026Q3:NOT_LISTED_AS_FILED | 040413205 | ISSUER_LABEL_CANDIDATE_ONLY |
| 075513105 | Core Capital Management & Research, inc. | RTX CORP | CHECK_DIGIT_MISMATCH | 2026Q3:NOT_LISTED_AS_FILED | 75513E101 | ISSUER_LABEL_CANDIDATE_ONLY |
| 089417113 | Core Capital Management & Research, inc. | TRAVELERS COS INC | CHECK_DIGIT_MISMATCH | 2026Q3:NOT_LISTED_AS_FILED | 89417E109 | ISSUER_LABEL_CANDIDATE_ONLY |
| 102183100 | VESTOR CAPITAL, LLC | Bowater Inc | CHECK_DIGIT_MATCH | 2026Q3:NOT_LISTED_AS_FILED | — | UNRESOLVED_NO_REVIEWED_ALTERNATE |
| 108913831 | VESTOR CAPITAL, LLC | Vanguard Small-Cap ETF 529F | CHECK_DIGIT_MATCH | 2026Q3:NOT_LISTED_AS_FILED | — | UNRESOLVED_NO_REVIEWED_ALTERNATE |
| 21925H100 | VESTOR CAPITAL, LLC | Cornerstone Bancorp Inc COM | CHECK_DIGIT_MATCH | 2026Q3:NOT_LISTED_AS_FILED | — | UNRESOLVED_NO_REVIEWED_ALTERNATE |
| 29265W207 | Capital Innovations LLC | ENEL SOCIETA PER AZIONI | CHECK_DIGIT_MATCH | 2026Q3:NOT_LISTED_AS_FILED | — | UNRESOLVED_NO_REVIEWED_ALTERNATE |
| 30231G102 | VESTOR CAPITAL, LLC | Exxon Mobil Corp Com | CHECK_DIGIT_MATCH | 2026Q3:DELETED_AS_OF_LIST | 30233Q108 | DELETE_ADD_PAIR_NOT_EQUIVALENCE |
| 431643105 | VESTOR CAPITAL, LLC | Hills Bancorp | CHECK_DIGIT_MATCH | 2026Q3:NOT_LISTED_AS_FILED | — | UNRESOLVED_NO_REVIEWED_ALTERNATE |
| 450737101 | Capital Innovations LLC | IBERDROLA SA | CHECK_DIGIT_MATCH | 2026Q3:NOT_LISTED_AS_FILED | — | UNRESOLVED_NO_REVIEWED_ALTERNATE |
| 46489V104 | VESTOR CAPITAL, LLC | Perspective Therapeutics Inc | CHECK_DIGIT_MATCH | 2026Q3:NOT_LISTED_AS_FILED | 46489V302 | ISSUER_LABEL_CANDIDATE_ONLY |
| 48208B203 | VESTOR CAPITAL, LLC | JUPITER NEUROSCIENCES ORD | CHECK_DIGIT_MATCH | 2026Q3:DELETED_AS_OF_LIST | 48208B302 | DELETE_ADD_PAIR_NOT_EQUIVALENCE |
| 512807108 | VESTOR CAPITAL, LLC | Lam Research Corp | CHECK_DIGIT_MATCH | 2026Q3:NOT_LISTED_AS_FILED | 512807306 | ISSUER_LABEL_CANDIDATE_ONLY |
| 73935A104 | Core Capital Management & Research, inc. | INVESCO QQQ TRUST SERIES 1 | CHECK_DIGIT_MATCH | 2026Q3:NOT_LISTED_AS_FILED | — | UNRESOLVED_NO_REVIEWED_ALTERNATE |
| 74975E303 | Capital Innovations LLC | RWE AKTIENGESELLSCHAFT | CHECK_DIGIT_MATCH | 2026Q3:NOT_LISTED_AS_FILED | — | UNRESOLVED_NO_REVIEWED_ALTERNATE |

### Candidate evidence in the 2026Q3 Official List

| As-filed CUSIP | Candidate CUSIP | Official List issuer / description | Line | Status |
|---|---|---|---:|---|
| 003073108 | 03073E105 | CENCORA INC | 3831 |  |
| 040413106 | 040413205 | ARISTA NETWORKS INC | 4201 |  |
| 075513105 | 75513E101 | RTX CORPORATION | 19772 |  |
| 089417113 | 89417E109 | TRAVELERS COMPANIES INC | 23529 |  |
| 30231G102 | 30233Q108 | EXXONMOBIL HOLDINGS CORP | 9206 | *A* |
| 46489V104 | 46489V302 | PERSPECTIVE THERAPEUTICS INC | 14800 |  |
| 48208B203 | 48208B302 | JUPITER NEUROSCIENCES INC | 15139 | *A* |
| 512807108 | 512807306 | LAM RESEARCH CORP | 15582 |  |

## SEC Official List versions used

| Quarter | Source type | Extracted lines / pages | Unique CUSIPs | Deleted-only | SHA-256 prefix |
|---|---|---:|---:|---:|---|
| 2024Q4 | TXT_FIXED_WIDTH | 11,419 | 11,419 | 585 | 082a2eada48a065c… |
| 2025Q1 | TXT_FIXED_WIDTH | 11,418 | 11,418 | 424 | 7393a3557aff878c… |
| 2025Q2 | TXT_FIXED_WIDTH | 11,659 | 11,659 | 443 | edeb30ea5a054c4d… |
| 2025Q3 | PDF_BASE_SECURITIES_ONLY | 26,636 | 11,937 | 443 | d4af9aa16a339509… |
| 2025Q4 | TXT_FIXED_WIDTH | 12,282 | 12,282 | 445 | 6a70489393bc1d19… |
| 2026Q1 | TXT_FIXED_WIDTH | 24,641 | 22,659 | 695 | 8c6b35079ccadbad… |
| 2026Q2 | TXT_FIXED_WIDTH | 25,333 | 23,277 | 742 | 42e524a7d6901bdb… |
| 2026Q3 | TXT_FIXED_WIDTH | 25,789 | 23,719 | 767 | bf6d2cd21d238ba2… |

## Point-in-time and interpretation limits

- The SEC describes these lists as quarterly Section 13(f) eligibility references. They are not complete issuer/security masters.
- Exact first-publication timestamps for historical list versions remain uncertified. PDF run time is a generation timestamp, not proof of first public availability.
- A valid CUSIP check digit establishes only syntactic integrity; it does not establish correct issuer/class identity or Section 13(f) eligibility.
- A CUSIP absent from the Q3 2026 Official List is not automatically an invalid identifier. The QQQ row has a valid check digit; its reportability needs separate adjudication.
- The six issuer-label candidates remain quarantined. The three malformed as-filed CUSIPs are not repaired despite plausible current-list alternatives.
- The two *D*/*A* pairs are list-level transitions, not proof of fungibility or identical economic exposure.
- No fuzzy matching, ticker inference, or automatic corporate-action repair is permitted.
- The 15-filing sample is not a broad manager-universe census; seven White Sand quarter snapshots remain one manager, not seven independent managers.
- No manager-flow feature, holdings-change signal, return test, alpha, chronological OOS, bootstrap/LOO, or independent holdout is performed.

## Disposition

Keep all corrected anomalies quarantined from holdings-change features until a separately sourced, effective-dated security master resolves issuer, class, corporate actions, and 13F eligibility. Next gate: expand the cohort across independent managers and quarters, then audit security-class and amendment completeness before any signal test.

No paid data; spend USD 0. No strategy, benchmark, exposure, or production change. F80 remains optional.

## Reproduction

~~~bash
python -m unittest -v research.test_phase758_sec13f_cusip_anomaly_chronology
python -m research.phase758_sec13f_cusip_anomaly_chronology --output-dir research
~~~
