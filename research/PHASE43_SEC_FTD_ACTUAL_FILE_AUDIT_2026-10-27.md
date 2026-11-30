# Phase 43 — SEC FTD actual-file audit

## Objective

Advance the SEC fails-to-deliver (FTD) hypothesis from feasibility to an actual-file gate without touching the frozen F80/LTM baseline.

## Source verification

SEC's official Fails-to-Deliver page currently documents coverage from February 2004 through September 2026. From July 2009 onward, each month is split into two files: first half available at month-end and second half around the 15th of the following month. The raw file is pipe-delimited and contains settlement date, CUSIP, ticker, issuer, fails quantity, and prior-day closing price.

The SEC explicitly defines the quantity as an aggregate balance outstanding at a settlement date, not a daily flow. FTD can arise from both long and short sales and is not evidence by itself of naked short selling.

Representative official files selected for parser validation:
- `https://www.sec.gov/files/data/fails-deliver-data/cnsfails201801a.zip`
- `https://www.sec.gov/files/data/fails-deliver-data/cnsfails202610b.zip`

The 2018 file tests a mature historical period; the 2026 file tests the current format.

## PIT rule

For a settlement date `D`, the earliest defensible knowledge date is the SEC publication/availability date of that half-month file, not `D`. For July 2009 onward:
- first-half file: use a conservative month-end knowledge date;
- second-half file: use a conservative 15th-of-next-month knowledge date;
- never use the settlement date as the information date.

Pre-July-2009 data remain secondary because SEC states that the monthly files are quarterly archives and accuracy is not guaranteed. Pre-2008-09-16 observations also have a 10,000-share reporting threshold.

## Required gate

1. Download representative official files.
2. Parse ZIP/text without relying on current web-page formatting.
3. Validate exact six-field schema and numeric/date types.
4. Confirm duplicate behavior and settlement-date ordering.
5. Confirm ticker/CUSIP fields are populated at usable rates.
6. Record publication/knowledge-date metadata separately from settlement date.
7. Only after the parser gate passes, measure frozen-universe coverage and ticker/CUSIP continuity.
8. Only after universe/PIT coverage passes, construct FTD hypotheses and test incremental information versus frozen LTM/F80 with identical exposure/costs and chronological OOS validation.

## Candidate features (not yet tested)

- FTD level scaled by price-implied market value or shares outstanding when an ex-ante share denominator is available.
- log(1 + FTD) level and percentile within each symbol's own history.
- change in FTD balance between successive observations.
- persistence / consecutive reporting periods with elevated FTD.
- acceleration or reversal in FTD balance.
- divergence between FTD and FINRA short interest / short flow where both are PIT-valid.

No feature will be interpreted as directional short pressure a priori.

## Decision state

`ACTUAL_FILE_GATE_TRIGGERED_2026-10-30`

The Phase 43 workflow is present on `main` and a fresh main-branch content commit has now been issued to trigger the actual-file audit. No alpha work is authorized until the workflow validates the representative files and universe/PIT coverage. No alpha conclusion. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.

## Phase 728 update — 2026-11-30

The canonical Phase 43 workflow is being hardened before the bounded two-file sample is rerun:

- The generic placeholder User-Agent is replaced with the repository's validated secret-first / Phase 401 project-contact fallback from Phase 616. The contact is neither logged nor persisted; the workflow fails closed if both sources are invalid.
- The current sample is `cnsfails201801a.zip` plus `cnsfails202610b.zip`, preserving the two-file limit while updating the late-history file to the October 2026 source identified in Phase 564.
- The new parser records response metadata, ZIP and uncompressed SHA-256, exact schema, row types, CUSIP/ticker missingness, duplicate settlement-date/CUSIP grain and exact duplicate rows. It never deduplicates.
- PR validation is offline-only. The existing push-to-main report trigger will run the bounded live sample only after the validated PR is merged.
- Raw ZIP files and the anonymized audit summary will be retained in a 90-day Actions artifact.

This remains a parser/source-integrity gate. It does not certify historical active-universe coverage, effective-dated CUSIP identity, exact historical publication time, or a directional/Smart Money signal. No returns or alpha test is authorized.

## Phase 728 integration

PR [#294](https://github.com/jafelix81/NuevaEstrategia/pull/294) merged into `main` at `787ba41cfe15de77ec8d5758e6d1d52f1f1c8498` on 2026-11-30 after 33 offline tests passed. The canonical Phase 43 live workflow is now enabled for the bounded 2018A / 2026-10B sample using the shared SEC User-Agent resolver. No full-history backfill is authorized.

## Phase 729 parser-semantics correction — 2026-11-30

The first live two-file run [46338375246](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46338375246) downloaded both SEC ZIPs successfully but quarantined them because the parser treated the literal `.` in PRICE as invalid and treated the two official trailer rows as malformed records. Inspection of the uploaded raw ZIP artifact [15341142298](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46338375246/artifacts/15341142298) showed these are source-format conventions, not source corruption.

- `PRICE='.'` is a missing-price marker; it is preserved as missing, never converted to zero.
- Each file ends with `Trailer record count` and `Trailer total quantity of shares`. Both are parsed and reconciled to data-row count and quantity sum.
- The 2018A file has 43,567 data rows and 650 missing-price markers.
- The 2026-10B file has 63,157 data rows and 412 missing-price markers.
- Both trailer row counts and total quantities match exactly. Both files have zero exact duplicate rows and zero duplicate settlement-date/CUSIP keys. All nonblank CUSIPs are nine characters; 2026-10B has one missing ticker and no missing CUSIP.

The parser correction passed 38 offline tests and the same two-file sample passed the live actual-file gate in Run 46338820516. This does not expand the sample or authorize a historical backfill.

## Phase 729 integration

PR [#295](https://github.com/jafelix81/NuevaEstrategia/pull/295) merged into `main` at `24cdf25cc9813a4778b295882d9ce75fa04b1bf4` after 38 offline tests passed. The parser now recognizes the SEC dot-price missing marker and reconciles both official trailer records. The same two-file sample is ready for one bounded live recheck; no historical backfill is authorized.

## Phase 729 final live result — 2026-11-30

The corrected parser passed the bounded live recheck:

- [Run 46338820516](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46338820516) — live job success.
- [Artifact 15340808939](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46338820516/artifacts/15340808939) — both raw ZIPs and the final JSON summary.
- 2018A: 43,567 rows; 650 missing PRICE markers; exact trailer count/quantity; zero invalid rows or duplicate keys.
- 2026-10B: 63,157 rows; 412 missing PRICE markers; exact trailer count/quantity; zero invalid rows or duplicate keys; one missing ticker.
- No row was deduplicated and no missing price was converted to zero.

Future live samples require a deliberate update to `research/SEC_FTD_LIVE_TRIGGER.md` or an explicit manual dispatch with `run_live_audit=true`. Documentation edits no longer trigger SEC downloads.
