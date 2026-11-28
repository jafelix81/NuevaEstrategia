# Phase 688 — Form 4 purchase-event universe coverage and PIT anomaly audit

**Date:** 2026-11-28  
**Main HEAD at audit:** `f01fc764252e7ffa7ec1c325fd8644529edef0d3`  
**Disposition:** source-feasibility no-go for the current 335-name comparison set; retain prospective SEC Form 4 capture, but do not promote a purchase signal.

## 1. Preflight and repository state

- Latest 100 Actions runs: 84 success, 12 failure, 4 cancelled; all 100 were completed, with zero queued or in progress.
- Repository inventory: 425 branches and 87 open pull requests.
- Latest natural captures inspected:
  - Form 144: [46155351208](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46155351208), both jobs successful; artifact [15267855202](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46155351208/artifacts/15267855202).
  - Form 4: [46099559273](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46099559273), both jobs successful; artifact [15244348107](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46099559273/artifacts/15244348107).
  - CFTC TFF: [46105422375](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46105422375), successful; artifact [15246818963](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46105422375/artifacts/15246818963).
  - FINRA Reg SHO: [46105917821](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46105917821), successful but before the Phase 683/684 rights hold; artifact [15247531846](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46105917821/artifacts/15247531846).
  - SEC 13F: [46084129349](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46084129349), successful; artifact [15237828087](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46084129349/artifacts/15237828087).
- No workflow was dispatched, rerun, or duplicated. The main FINRA workflow has no schedule and its live job requires explicit `rights_clearance_confirmed=true`.
- PR #265 (Phase 687) remains Draft/open. Its branch is 25 commits ahead and 0 behind main at this audit. Latest Phase 403 PR CI [46179205524](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46179205524) passed 110 offline tests; Phase 476 PR CI [46179205532](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46179205532) passed 89. Both live-capture jobs were skipped. Phase 687's 18-match crosswalk is therefore branch-only; the latest natural Form 144 run on main still reports 17 proposed-sale matches and zero signal-eligible matches.

## 2. Reproducible input snapshot

All counts below were recomputed from the current main-branch CSVs, not copied from prior phase summaries.

| Input | Rows / size | Git blob SHA |
|---|---:|---|
| `research/data/sec_form4_first_seen/transaction_details.csv` | 677,276 bytes | `e453ac3aee49471c853874616b0184eb8cf59e84` |
| `research/data/sec_form4_first_seen/reporting_owners.csv` | 199,477 bytes | `6b81e24f7fb57356d4bde83b1cc73fabbaa12a6e` |
| `research/data/finra_regsho_daily_first_seen/frozen_universe_335_tickers.csv` | 1,453 bytes; 335 symbols | `7edbd62b4fb34a6123276e4ce45cb3c1c62479c7` |

The 335-symbol file is a static comparison list inherited from the FINRA work. It is **not** a date-effective F80 constituent history and must not be described as historical F80 membership.

## 3. Purchase-row census

The Form 4 transaction ledger contains 347 parsed transaction rows. The current code-P / acquired rows are:

| Grain | Rows | Accessions | Issuers |
|---|---:|---:|---:|
| All tables | 94 | 63 | 49 |
| Non-derivative only | 93 | 62 | 48 |
| Derivative only | 1 | 1 | 1 |

The 93 non-derivative rows cover 48 normalized ticker values: 47 named symbols plus one `N/A` symbol. They have **zero row overlap and zero ticker overlap** with the static 335-symbol comparison set.

This is a meaningful current-feed coverage failure for that comparison set, not proof that insiders never bought any F80 constituent. The feed is a bounded observation cohort, the 335 list is not historical F80, and the sample is not a complete historical census.

### Owner-sidecar coverage

Among the 62 accessions represented by the 93 non-derivative purchase rows:

- 54 have one parsed reporting-owner identity;
- 4 are multi-owner accessions and must remain quarantined at filing grain;
- 4 have no owner sidecar;
- 0 are counted as invalid single-owner sidecars.

Owner-role flags overlap: 44 accessions identify a director, 28 an officer, and 9 a 10% owner. These are not mutually exclusive categories and are not independent observations.

## 4. PIT and transaction-semantics controls

All 93 non-derivative purchase rows have an EDGAR acceptance timestamp and a first-seen upper bound. The latter is a conservative polling bound, **not exact public availability**. No row is public-availability-certified, and the ledger does not establish historical F80 membership.

Row-level calendar-day differences from transaction date to first-seen upper bound:

- median: 2.78 days;
- 90th percentile: 5.11 days;
- 95th percentile: 5.94 days;
- 99th percentile: 80.07 days;
- two rows exceed 30 days.

The two long-delay cases are not suitable as fresh purchase events:

1. **Crescent Private Credit Income Corp.**, accession `0001104659-26-130067`: Form 4/A, five reporting owners, ticker `N/A`, transaction date 2026-09-01 and filing date 2026-11-19; first-seen upper-bound lag 80.07 days. Treat as an amended/multi-owner disclosure, not a new, attributable open-market event.
2. **SCHMID Group N.V. (SHMD)**, accession `0002125667-26-000005`: transaction date is recorded as 2006-11-25 despite a 2026-11-25 filing and 2026-11-24 period of report. The raw and normalized price-per-share fields both read `1731429` for 60,000 shares. The parser's `parse_decimal` preserves the decimal token; it did not remove a decimal point from this raw value. However, the ledger marks the source hash as not comparable and does not retain the raw primary XML, so the filing-level anomaly is **not independently adjudicated**. Quarantine this row; do not infer a genuine 2006 purchase or use the reported price.

Footnote context is material and overlapping:

| Parsed footnote flag | Rows | Distinct accessions |
|---|---:|---:|
| Rule 10b5-1 mention | 11 | 2 |
| Trust mention | 13 | 5 |
| Compensation/vesting mention | 3 | 3 |
| Option/cashless mention | 1 | 1 |

The owner-sidecar filing-level 10b5 flag is not a substitute for transaction footnotes: the current 11 transaction-row mentions occur across two accessions even though the owner-sidecar flag is not set. Transaction code `P` is retained as a source code; it is not enough by itself to prove an exchange execution or informed discretionary buying. Code-P rows can include open-market or private purchases, and trust, plan, compensation, amendment, multi-owner, and filing-error contexts must be separated.

## 5. Research disposition

- Form 4 code-P purchase source: **not admitted as an F80 incremental signal** on this snapshot.
- Static-335 overlap: 0/93 non-derivative purchase rows.
- Signal-eligible purchase rows: 0.
- Return/alpha test: not run; no eligible universe overlap, no historical F80 membership, and no certified public-availability clock.
- OOS / bootstrap / LOO: not run.
- No holdout opened.
- No changes to baseline, universe, costs, exposure, or production logic.
- FINRA direct-CDN rights hold unchanged; no new FINRA data collected.
- Data spend: USD 0.

`F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.

## 6. Next admissible steps

1. Keep the Form 4 collector prospective and append-only; do not backdate first-seen observations.
2. Resolve the four missing owner sidecars and four multi-owner cases only where line-level attribution is supported by the source.
3. Obtain the raw SHMD primary filing and adjudicate its date/price anomaly before using that accession for any descriptive statistics.
4. Build a date-effective security master and historical F80 membership before re-running coverage. Do not substitute the static 335 list.
5. Only after adequate universe coverage and first-seen timing exist, preregister a buy-side insider hypothesis that separates direct non-derivative purchases from private placements, 10b5-1, trusts, compensation, amendments, and anomalous filings. Use next executable session after the conservative first-seen upper bound, then compare incremental information with frozen LTM/F80 under identical exposure and costs.

