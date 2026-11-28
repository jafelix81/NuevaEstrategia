# Phase 689 — Form 4 purchase-universe overlap correction and multi-reporting-person cluster triage

**Audit date:** 2026-11-28  
**Base:** main at b681056994f121f053ff58b9d6cc6e92a56c9959  
**Status:** descriptive audit; no alpha test or strategy change.  
**Purpose:** independently recompute the Phase 688 static-universe overlap and separate potential multi-reporting-person purchase clusters from contextual, ambiguous, and quarantined rows.

## 1. Important correction to Phase 688

Phase 688 stated that zero of 93 non-derivative code-P/acquired Form 4 rows overlapped the static 335-symbol comparison list. Directly joining the committed source columns disproves that statement.

The correct overlap is:

- **11 of 93 transaction rows** (11.83%);
- **2 of 335 static comparison tickers:** TEAM and UPST;
- **3 Form 4 accessions**;
- **82 rows across 46 tickers** remain outside that static list.

The error is recorded as a correction, not silently rewritten into the old Phase 688 report or manifest. The Phase 688 zero-overlap claim must no longer be used.

### Overlap details

| Ticker | Rows | Accessions | Reporting person(s) | Economic context |
|---|---:|---:|---|---|
| TEAM | 9 | 1 | Michael Cannon-Brookes | Indirect; trust; Rule 10b5-1 mention |
| UPST | 2 | 2 | Paul Gu; Dave Girouard | Both indirect; trust context |

Neither overlap is a clean discretionary-purchase signal:
- TEAM's nine rows are all indirect and carry trust plus Rule 10b5-1 context.
- UPST's two rows are indirect trust holdings, one each for two reporting persons.
- All 11 rows remain public-availability-uncertified, research-observation-ineligible, and signal-ineligible in the source ledger.
- The static 335-symbol file is not historical F80 membership. This correction does not establish historical F80 overlap.

## 2. Source files and reproducibility

The audit reads only committed SEC metadata ledgers and the static comparison list; it does not request new data.

| Input | Git blob SHA |
|---|---|
| research/data/sec_form4_first_seen/transaction_details.csv | e453ac3aee49471c853874616b0184eb8cf59e84 |
| research/data/sec_form4_first_seen/reporting_owners.csv | 6b81e24f7fb57356d4bde83b1cc73fabbaa12a6e |
| research/data/sec_form4_first_seen/footnote_references.csv | 760a925353a1f12f6cc1be48aa35618c2749a3e7 |
| research/data/finra_regsho_daily_first_seen/frozen_universe_335_tickers.csv | 7edbd62b4fb34a6123276e4ce45cb3c1c62479c7 |
| Prior Phase 688 manifest | 37932bd3dfe4c7ba523e8f6af7dcce4ed7b6754d |

The new script explicitly reads the Ticker column and compares it with issuer_trading_symbol_normalized. It emits row-level, issuer-level and summary outputs. The workflow is offline-only.

## 3. Owner-sidecar integrity

Among the 93 purchase rows:
- 88 rows have matching xml_sha256 / source_xml_sha256 and submission_sha256 across the transaction and owner sidecars.
- Five rows across four accessions have no matching owner sidecar: API (two rows), NGS, QTRX and TRMD.
- The four multi-owner accessions remain filing-grain only and are not treated as transaction-line owner attribution.

This is an internal cross-ledger hash-pair check. It does not retroactively certify public availability or substitute for a source-hash comparison with the earlier event ledger.

## 4. Multi-reporting-person cluster screen

The screen groups parsed non-derivative Form 4 rows with transaction code P and acquired/disposed code A by issuer. A candidate tier is descriptive only. It is not a signal or a finding that the purchase was informed.

### Higher-priority descriptive candidates

| Ticker | Rows | Accessions | Distinct single-owner CIKs | Shares | Gross reported value |
|---|---:|---:|---:|---:|---:|
| PRE | 8 | 3 | 3 | 127,435 | $1,264,440.00 |
| HOS | 2 | 2 | 2 | 249,300 | $1,246,655.20 |
| ACON | 2 | 2 | 2 | 10,596 | $13,284.84 |

All three groups have direct non-derivative code-P rows, one reporting owner per accession, matching transaction/owner XML and submission hash pairs, no detected exclusionary footnote/remarks flags, no non-empty nature-of-ownership field, original filings, and first-seen/acceptance timestamps.

Important qualifications:
- **PRE:** three distinct reporting persons (CEO/director, CFO, and CFO of IM8 (US) LLC) across three accessions and three trade dates. They are distinct reporting-person CIKs, not proven independent decision-makers.
- **HOS:** CEO Todd M. Hornbeck and director Benjamin Matthew Fink reported same-date direct acquisitions. The two resolved footnotes describe weighted-average prices and ranges ($4.915–$5.04 and $4.899–$4.90); they do not establish execution venue.
- **ACON:** CFO Gregory A. Gould and director William Wesemann; the aggregate reported gross value is comparatively small.

### Mixed/context groups

PICS has three single-owner accessions and three reporting persons, but one transaction is indirect through Bravar Developments Ltda. SEI includes compensation/vesting and spouse context. TROX includes trust ownership. UPST consists of two indirect trust transactions. These remain mixed/context, not clean candidates.

### Other dispositions

The deterministic issuer-level tiers are:
- 3 MULTI_REPORTING_PERSON_DIRECT_UNFLAGGED_CANDIDATE;
- 4 MULTI_REPORTING_PERSON_MIXED_OR_CONTEXT;
- 8 QUARANTINE_OWNER_IDENTITY;
- 29 SINGLE_REPORTING_PERSON_OBSERVATION;
- 3 REPEAT_SINGLE_REPORTING_PERSON;
- 1 QUARANTINE_DATE_OR_SYMBOL_ANOMALY.

The 2006 SHMD transaction-date anomaly and the 2026 Crescent Private Credit Form 4/A long-lag/multi-owner case remain quarantined. No transaction is reclassified as a confirmed open-market purchase.

## 5. Availability and signal discipline

All 93 purchase rows have an EDGAR acceptance timestamp and a first-seen upper bound, but:
- exact public-availability certification: **0/93**;
- research-observation-eligible: **0/93**;
- signal-eligible: **0/93**.

Form 4 transaction code P is defined as an open-market or private purchase. The available fields do not prove execution venue. A clean descriptive cluster therefore remains a candidate for source/identity review only.

No price series, forward returns, costs, benchmark returns or historical F80 membership were read. No event study, OOS, bootstrap, LOO or holdout analysis was performed. No parameter, exposure, universe, holding period or production setting changed.

## 6. Decision

1. Correct Phase 688's static 335 overlap from zero to **11 rows / 2 tickers / 3 accessions**.
2. Retain TEAM and UPST in the overlap count but exclude their indirect trust/10b5 context from a discretionary purchase hypothesis.
3. Preserve PRE, HOS and ACON as descriptive multi-reporting-person candidates for later identity/venue/PIT coverage work; do not call them signals.
4. Do not run a return test until the source, security identity, historical universe membership and conservative public-availability gates are satisfied.
5. Keep F80_TOP20_PARTIAL50_BASELINE_C20 frozen.

**Outcome:** one prior data-coverage conclusion corrected; three descriptive candidate clusters identified; zero signals promoted; no incremental alpha demonstrated; data spend USD 0.
