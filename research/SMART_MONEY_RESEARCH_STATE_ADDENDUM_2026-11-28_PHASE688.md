# Smart Money Research — Phase 688 addendum (2026-11-28)

- Recomputed the current Form 4 code-P / acquired ledger from the committed transaction and owner CSVs: 94 rows overall (93 non-derivative, 1 derivative). The 93 non-derivative rows span 62 accessions and 48 issuers; there are 48 normalized ticker values (47 named plus one N/A).
- Zero of the 93 non-derivative purchase rows overlap the static 335-symbol FINRA comparison list. That file is not a date-effective F80 security master, so this is a current-feed coverage no-go for the comparison set, not proof of zero historical F80 insider buying.
- Owner-sidecar status for the 62 purchase accessions: 54 single-owner, 4 multi-owner, 4 missing. Roles overlap (44 director, 28 officer, 9 ten-percent-owner accessions).
- All 93 rows have acceptance and first-seen upper-bound timestamps, but none is public-availability-certified. Median transaction-to-upper-bound lag is 2.78 calendar days; two cases exceed 30 days.
- Quarantine Crescent Private Credit Form 4/A (80.07-day lag, five owners, N/A ticker) and SHMD accession 0002125667-26-000005 (2006 transaction date in a 2026 filing; raw price field 1,731,429; source XML hash not comparable and raw XML not retained).
- Footnote flags: 11 Rule 10b5-1 rows across 2 accessions, 13 trust rows across 5, 3 compensation/vesting rows across 3, and 1 option/cashless row. These categories overlap; code P alone does not prove an exchange execution or informed discretionary buying.
- No signal, return/alpha, OOS, bootstrap or LOO test is promoted. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen; no data spend.
- Full report: [Phase 688](PHASE688_FORM4_PURCHASE_UNIVERSE_COVERAGE_AND_PIT_ANOMALY_AUDIT_2026-11-28.md).
