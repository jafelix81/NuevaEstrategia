# Phase 747 — Phase 746 Form 4 acceptance and XNYS clock extension

**Date:** 2026-11-30. **Status at branch creation:** 20 offline tests pass; live 620-record run pending.

## Frozen input and preflight
- Phase 746 run [46478165613](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46478165613), artifact [15407438094](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46478165613/artifacts/15407438094).
- Artifact ZIP SHA-256: \`4f0cc01e5e5e67f1c44f422815a793d84c46d6f03bac7b18dbdb7658e1a7a0ea\`.
- Manifest SHA-256: \`722b7241aca21eb53f7ec4987318c31372955e40b6701a3d91e6e5134e92cb52\`.
- Frozen probability sample: 620 accessions (300 lexical-positive, 120 buy-without-venue, 100 private-purchase, 100 mixed/ambiguous), 437 distinct issuer CIKs and 183 repeated accession observations beyond the first per issuer.
- Filing dates: 2006-01-27 to 2026-09-24. 0/620 overlap the separate Phase 715 60-accession sample. 0/620 have a bulk P/A transaction date later than filing date.
- The prospective Phase 476 feed baseline began 2026-11-18; all Phase 746 filings predate it, so no first-seen timestamp is imputed. Open PR #218/Phase602 concerns the recent prospective ledger, not this historical sample.

## Method
The workflow downloads the immutable Phase 746 artifact, verifies its manifest hash, role counts, primary reconciliation and 620 source hashes, then re-fetches the 620 original SEC complete-submission text files. Each response SHA-256 must exactly match Phase 746 before header parsing.

The parser validates accession, Form 4, filed-as-of date and timezone-aware EDGAR acceptance datetime. Same-date headers pass. A previous-date acceptance strictly after 22:00 ET is accepted only if the next SEC business day equals the filed date; this is labeled as consistent with the Form 4 10 p.m. rule, with transmission commencement time explicitly unobserved. Other mismatches are quarantined. SEC business days use weekdays excluding recurring federal holidays and EDGAR-specific closure dates documented by SEC: 2007-01-02; 2018-12-05 and 2018-12-24; 2019-12-24; 2020-12-24; 2021-06-18, 2021-12-24 and 2021-12-31; 2024-12-24; 2025-01-09, 2025-12-24 and 2025-12-26. This is distinct from XNYS sessions: Good Friday is a SEC business day even though the exchange is closed. Official examples: [2007 Jan. 2](https://www.sec.gov/newsroom/press-releases/2006-223-sec-close-tuesday-jan-2-2007-observance-national-day-mourning-former-president-gerald-r-ford), [2018 Dec. 5](https://www.sec.gov/newsroom/whats-new/edgar-be-closed-wednesday-december-5-2018), [2018 Dec. 24](https://www.sec.gov/newsroom/whats-new/december-24-2018-federal-holiday-edgar-filing-purposes), [2019 Dec. 24](https://www.sec.gov/submit-filings/edgar-news-announcements), [2020 Dec. 24](https://www.sec.gov/filergroup/announcements-old/edgar-holiday-closure-2020), [2021 Jun. 18](https://www.sec.gov/filergroup/announcements-old/edgar-closed-june-18-2021), [2021 Dec. 24 and 31](https://www.sec.gov/filergroup/announcements-old/edgar-will-be-closed-friday-december-24-2021-friday-december-31-2021), [2024 Dec. 24](https://www.sec.gov/submit-filings/edgar-news-announcements), [2025 Jan. 9](https://www.sec.gov/newsroom/whats-new/edgar-closed-january-9-2025), and [2025 Dec. 24–26](https://www.sec.gov/newsroom/whats-new/edgar-will-be-closed-december-24-2025-through-december-26-2025).

Regulatory reference: [17 CFR 232.13](https://www.govinfo.gov/content/pkg/CFR-2025-title17-vol3/xhtml/CFR-2025-title17-vol3-part232.html), especially (a)(2) and (a)(4). The Form 3/4/5 same-day exception applies to submissions commencing on or before 10 p.m.; the acceptance header does not expose commencement time.

Using pinned \`exchange_calendars==4.13.1\`, each valid acceptance is mapped to (1) next XNYS open, (2) first completed daily bar, (3) next open after that bar, and (4) next XNYS open after the end of the official filing date. The conservative daily-bar entry is the later of (3) and (4). It is not a guaranteed fill or certified public-availability timestamp.

## Guardrails
No exact first-public receipt, same-day intraday use, security-class identity, historical F80 membership, owner attribution, discretion, or exchange execution is inferred. No prices/returns, event study, alpha, OOS, bootstrap, LOO or holdout. No signal or production change, no paid data. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.

The live job is gated behind passing offline tests and an explicit commit message. A metadata-only artifact is uploaded even on partial failure; nonresponses are not silently dropped.

## Live-run activation note

- The final PR-head offline regression completed successfully on run [46492330242](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46492330242): 20 tests passed.
- The preceding push run [46492004464](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46492004464) also passed offline, but its live job was correctly skipped because its commit message did not satisfy the explicit live-run gate.
- This follow-up commit uses the exact gated message to start one live execution after its own offline regression succeeds. It reuses the immutable Phase 746 artifact and does not redraw or alter the sample.
- The live output is metadata-only. Partial retrievals or any header/hash/calendar mismatch remain quarantined and must be reported; no acceptance or clock is promoted merely because the workflow ran.

## Additional PIT hardening and dissemination-source feasibility

### Form 4 cutoff interpretation tightened

The SEC Form 4 same-day exception is tied to the time a transmission **commences**, not merely the later EDGAR acceptance timestamp. The complete-submission header exposes acceptance date/time but not transmission commencement. Therefore an acceptance date different from the official filed-as-of date is now quarantined; the 10 p.m. rule is not inferred from acceptance time. Acceptance timestamps after 22:00 ET are also quarantined as outside the documented EDGAR processing window.

The parser additionally reads `DATE AS OF CHANGE`. A missing/invalid value or a value different from `FILED AS OF DATE` is quarantined pending post-acceptance-correction review. Only same-date records with a matching date-as-of-change field are eligible for the Phase 747 clock mapping. This does not certify first public receipt.

### SEC PDS is not a zero-cost historical solution

The SEC confirms that PDS requires a paid subscription. The updated subscriber documentation says filings are posted to sec.gov before being disseminated to PDS; the FTP pull archive retains only five business days. PDS therefore offers no demonstrated earlier public-availability clock for this project and no usable long historical archive without paid access. No subscription inquiry, quote request or purchase was initiated.

Free SEC `Oldloads` and `Feed` daily archives are publicly browsable from 1996/1995 through 2026. They are useful as day-level completeness/reconciliation sources, but not per-filing first-public timestamps. The 2006Q1 Oldloads directory contains daily concatenated files from roughly 64 MB to 424 MB; the 2026Q3 Feed files are commonly around 0.8–2.8 GB. Their directory modification times describe batch archive publication, not each accession's first public receipt. They are therefore not suitable for exact intraday PIT reconstruction and are not being bulk-downloaded.

### Validation history and current gate

- Run [46494183161](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46494183161): offline regression passed after strict date/clock changes; live was intentionally skipped because this was not the explicit live-trigger commit.
- Run [46494198527](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46494198527): final PR-head offline regression passed.
- Earlier live attempt [46493082059](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46493082059) stopped before any SEC request because the cross-run artifact download received a bad token. The workflow had an escaped GitHub token expression; this was corrected and both the subsequent push and PR offline checks passed.
- The next exact-gated push run will re-use the frozen Phase 746 artifact. It must preserve a metadata-only artifact even if any records are quarantined; quarantine is not converted to acceptance.

## Final parser clarification before live re-adjudication

The SEC PDS specification defines `DATE-OF-FILING-DATE-CHANGE` as an **optional** header tag: it records the date of the last post-acceptance correction (PAC). The parser now supports both the SGML tag and the human-readable header label. If the optional field is absent, the record is treated as having no PAC date reported; if present but invalid or different from `FILED AS OF DATE`, it remains quarantined for PAC review. This avoids incorrectly treating normal absence of an optional field as a failed filing.

The Form 4 10 p.m. exception in 17 CFR 232.13(a)(4) depends on when the direct transmission **commences**. Since the acceptance header records acceptance time, not commencement time, any acceptance-date/filed-date mismatch stays unresolved and is not promoted through a guessed rule. The SEC also states that no timestamp records the first moment filing content becomes available on sec.gov; typical 1–3 minute lag is not guaranteed. Our XNYS mapping is therefore a conservative execution floor, not a certified first-public timestamp.

### Current validation and retry history

- [Run 46494806112](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46494806112): PR-head offline regression passed, **25/25 tests**.
- [Run 46494793225](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46494793225): push offline regression passed, 25/25 tests; live correctly skipped because the commit message was not the explicit live trigger.
- [Run 46494338742](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46494338742): cross-run Phase 746 artifact download succeeded after the token fix, but the script stopped before any SEC request because direct script invocation could not import the repository package. The workflow now invokes the module from repository root (`python -m research.phase747_form4_acceptance_clock_extension`).
- The next exact-gated push run reuses the same immutable Phase 746 sample artifact. No sample redraw, SEC purchase, or data-provider request is involved.


## Live adjudication diagnostic and correction

### First full-sample run

- Push run [46495214175](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46495214175) retrieved all **620/620** original SEC complete-submission files.
- All **620/620** response hashes matched the immutable Phase 746 primary-submission hashes; HTTP retrieval and payload integrity were not the source of the failure.
- The parser marked 620/620 headers HEADER_MISMATCH_OR_INVALID, with accession and Form 4 type matching and the reported DATE AS OF CHANGE matching the SEC header date.
- Root cause: Phase 746 stores its sample filing_date as DD-MMM-YYYY (for example, 31-MAR-2009), while Phase 747 initially compared it directly with the normalized SEC header date YYYY-MM-DD. This was a representation mismatch in our parser, not a 620-record SEC source discrepancy.
- The failed run uploaded metadata-only artifact [15414972584](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46495214175/artifacts/15414972584), preserving the 620 response hashes, raw acceptance datetimes, normalized header dates, date-as-of-change fields, retrieval bounds and quarantine statuses.

### Parser correction

- Added strict normalization for the Phase 746 date formats DD-MMM-YYYY, YYYYMMDD and ISO YYYY-MM-DD; invalid dates fail closed.
- The normalized sample filing date is retained as sample_filing_date_iso in each result.
- XNYS filing-date-end mapping now uses the normalized date, without shifting the calendar day or inferring transmission commencement.
- Added regression cases for the Phase 746 month-name format, compact numeric dates, ISO compatibility and invalid-date rejection.
- Final offline regression after the correction: **28/28 tests passed** on push run [46500986234](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46500986234) and PR run [46501000235](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46501000235).

### Re-adjudication gate

The next exact-gated push run reuses the same frozen Phase 746 sample, seed, role counts, source hashes and inclusion weights. It does not redraw the sample. The live result must retain every nonresponse or mismatch and must not equate acceptance time with certified first-public receipt. The first failed run remains in the audit trail; it is not overwritten or relabeled as successful.

No prices or returns were used. No transaction-owner attribution, effective-dated security identity or historical F80 membership is inferred. No event study, alpha, chronological OOS, bootstrap, LOO or holdout test was run. No signal or production change; paid-data spend remains USD 0 and F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.
