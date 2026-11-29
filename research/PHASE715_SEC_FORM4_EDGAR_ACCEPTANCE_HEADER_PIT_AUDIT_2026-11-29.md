# Phase 715 — SEC Form 4 EDGAR acceptance-header PIT audit

**Date:** 2026-11-29  
**Status:** PASS_SAMPLE_ACCEPTANCE_HEADER_AUDIT  
**Source:** SEC Insider Transactions bulk archives and original EDGAR complete-submission text  
**Prior coverage gate:** Phase 714 (83/83 quarterly archives, 2006Q1–2026Q3).

## Research question

Can EDGAR's original acceptance timestamp be reproducibly recovered for original Form 4 P/A accession events across older and current archive eras, and is it consistent with the quarterly bulk filing record?

## Sampling design

- Six stratified quarters: 2006Q1, 2012Q1, 2023Q1, 2023Q2, 2025Q3 and 2026Q3.
- 646 candidate original Form 4 accessions with at least one Table-I non-derivative P/A row in the immutable 335-symbol snapshot.
- Deterministic SHA-256 accession ordering; one accession per symbol and ten accessions per quarter.
- 60 sampled accessions across 47 unique symbols.
- Original EDGAR complete-submission text fetched using issuer CIK and accession. Header accession, form type and filed-as-of date were cross-checked with the bulk archive.
- `ACCEPTANCE-DATETIME` was parsed from its SGML tag, interpreted in `America/New_York`, and converted to UTC.
- Only accession-level metadata, response hashes and aggregate results were retained. No raw filings, reporting-owner names or transaction rows were committed.

## Live result

**60/60 acceptance headers passed.**
- HTTP errors: 0.
- Network errors: 0.
- Missing/invalid acceptance timestamps: 0.
- Accession, form-type, filed-date and acceptance-date mismatches: 0.
- All six quarter samples contributed exactly ten accessions.
- The six source ZIPs totalled 72,730,570 bytes and their hashes are recorded below and in the Actions artifact.

Acceptance clock buckets (descriptive clock times only; not exchange-session classification):
- After 16:00 ET: **40/60 (66.7%)**.
- 09:30–16:00 ET: **18/60 (30.0%)**.
- Before 09:30 ET: **2/60 (3.3%)**.

Using the latest transaction date within each sampled accession, transaction-to-filing-date lag had a median of **1 calendar day**, 90th percentile **4 days**, and maximum **188 days**. The maximum is one older CAT accession (18 P/A rows; transaction dates 2003-12-03 through 2005-09-15, filed 2006-03-22). This is a sample-level data-quality warning, not a signal; transaction date and filing availability must remain separate fields.

### Parser correction / audit trail

The first live attempt returned 60 apparent missing timestamps because the parser expected a colon-delimited label. SEC complete-submission text encodes `ACCEPTANCE-DATETIME` as an SGML tag (`<ACCEPTANCE-DATETIME>...`). The parser was corrected to accept the SGML tag while retaining colon-format compatibility; a regression test was added. The corrected live run then passed 60/60. The first result was a parser-format false negative, not missing SEC coverage.

## What the timestamp means — and does not mean

The original EDGAR acceptance timestamp is now reproducibly recoverable for this stratified sample. It is **not** a separately certified first-public-web-receipt timestamp.

The SEC's EDGAR Public Dissemination Service specification states that accepted public submissions are disseminated to subscribers and that acceptance/dissemination usually takes no longer than two minutes from receipt ([PDS Technical Specification](https://www.sec.gov/info/edgar/specifications/pds-dissemination-spec030314.pdf)). The same specification defines acceptance date and time in the dissemination control block. Regulation S-T specifies Eastern Standard Time or Eastern Daylight Saving Time, whichever is currently in effect, and provides a 10 p.m. same-business-day filing rule for Forms 3, 4 and 5 ([17 CFR 232.12–232.13](https://www.govinfo.gov/content/pkg/CFR-2024-title17-vol3/xhtml/CFR-2024-title17-vol3-part232.html)).

For conservative historical trading availability, the next gate is to compute the **next XNYS session open after acceptance**, rather than assume that the acceptance instant equals first public receipt or use the date-only bulk `FILING_DATE`. No next-session calendar was computed in this phase.

## Reproducibility and Actions

- Corrected live run: [46268227076](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46268227076), both jobs successful.
- Offline regression: **21/21 tests passed**, including Phase 713 regressions.
- Metadata-only artifact: [15312882281](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46268227076/artifacts/15312882281).
- Artifact ZIP SHA-256: `98263c01e3de93700f6a87dbe49dba4e3e4e5643d95c114ccd7edab7f20f84db`.
- Artifact JSON SHA-256: `4157bbb5028a1c18611953166e316c90b2de964109b7d236aa9ddd84ad502ae2`.
- First parser attempt (superseded): [46267947324](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46267947324); the 60 missing values were caused by the colon-vs-SGML parser mismatch and are not treated as source failures.

| Quarter | Archive bytes | Archive SHA-256 |
|---|---:|---|
| 2006Q1 | 17,306,804 | `62becdadbe5eaff68f03edefe2ba2357c8bb498a1f825b697003e087cf98e6ce` |
| 2012Q1 | 14,219,288 | `0cac6f943813dae94c20ecc8bca63fda692e2b8ac6d02ce2c322ab411f45c357` |
| 2023Q1 | 13,882,049 | `0b476188f52a0862e71886eb31a81f6345fc6616403b52188484aef0438cfcfb` |
| 2023Q2 | 10,742,628 | `7e636787231ae0f00accf5c3627298402dedd1aefffd7c50fb48292e5d3a8fbb` |
| 2025Q3 | 7,956,025 | `9c57f272b7230500771f661bc1fe181527ed6b76a6f45d23a910c7fc7e9fcfa4` |
| 2026Q3 | 8,660,776 | `a4e6a681cfcfa43a3d9e4ca9cfec1fd26a59d0a01eac7e9f7b5a0122092c90f3` |

## Decision and next gate

The SEC Form 4 archive passes the acceptance-header recoverability feasibility gate for the sampled periods. Next:
1. Compute a reproducible XNYS next-session-open timestamp from acceptance date/time, including holidays and early closes.
2. Compare acceptance metadata with live capture first-seen timestamps for overlapping recent filings.
3. Parse footnotes and original filings to separate open-market purchases from private P-code transactions.
4. Resolve multi-owner accessions without duplicating or misattributing trades.
5. Build an effective-dated security master and historical F80 membership.
6. Only then test insider features against frozen LTM/F80 with chronological validation, identical exposure/costs, bootstrap/LOO and untouched holdout.

This phase did not test returns or alpha, did not run OOS/bootstrap/LOO, and did not touch the holdout. No signal was promoted, no production or strategy parameters changed, data spend was USD 0, and `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.
