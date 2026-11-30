# Phase 735 — SEC Investment Company Series/Class annual snapshot history audit

**Audit date:** 2026-11-30  
**Base main HEAD:** `fa027d96bfc227a4488670add1b4a1c7f9d76400`  
**Status:** LIVE AUDIT PENDING; no historical PIT or signal admission.

- Initial live attempt [46376601433](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46376601433) passed offline tests and frozen-input verification but stopped before any SEC request because the repository secret was empty. The script now reuses the validated shared SEC User-Agent resolver from Phase 616 / Phase 401; no new contact value or secret was introduced.
- The first authenticated source read exposed a legacy 2010 header vocabulary (`CIK Number`, `Entity Org Type`). The parser now explicitly supports those documented schema aliases and has an offline regression fixture; this is a schema compatibility correction, not a data repair.
- The first legacy-header fixture had literal escaped newlines and failed its own regression; the fixture was corrected and the offline suite passed before the next live attempt.
- The 2012 CSV URL initially returned a request-form response; adding the official SEC page as the HTTP Referer resolved that retrieval issue on the next run. The 2012 endpoint is no longer treated as a gap.
- The 2013 file uses the legacy `ORGTYPE` and `FILENO` header vocabulary; the parser now supports those aliases and has a dedicated offline fixture.
- The 2015 file also contains a legacy preamble; after bounded header-row detection it parsed normally. The earlier blank-header diagnosis was a parser limitation, not a source outage.
- The 2016 CSV uses `ClassTickerSymbol` and `RepFileNum`; both aliases are now covered by an offline regression fixture.
- The 2017 CSV begins with a title line and blank row before its schema header. The parser now scans a bounded ten-row preamble for the required schema and has a dedicated regression fixture.
- The live runner now logs only per-year source status, byte count, SHA-256 and row/class counts. A listed URL returning HTTP 404 is recorded as unavailable with its exact year/URL instead of aborting the remaining source panel.
- The SEC's current 2024–2026 links use mixed path and filename conventions. The live check identified incorrect local URL transcription; all three URLs are now matched to the current SEC page's exact links and locked in offline tests.

## 1. Research question

Can the SEC's annual Investment Company Series/Class CSV releases add reproducible historical observations to the current identifier-role work for the frozen 335-symbol comparison list, without misrepresenting annual snapshots as row-level effective dates?

The audit is deliberately limited to identity and source coverage. It does not reconstruct historical F80 membership.

## 2. Preflight

- Reviewed the latest 100 GitHub Actions runs, all returned open PRs, the current main branch, Phase 734's live and PR runs, jobs, steps, logs and artifact metadata.
- Phase 734's canonical live run [46366228651](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46366228651) completed both jobs successfully; its metadata-only artifact is [15353110153](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46366228651/artifacts/15353110153). The latest Phase 734 PR run [46366809156](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46366809156) passed offline regression and correctly skipped the live job.
- No workflow was active or queued at preflight. No existing collector was dispatched, rerun or duplicated.
- The static comparison file is `research/data/finra_regsho_daily_first_seen/frozen_universe_335_tickers.csv`, 335 unique symbols, Git blob `7edbd62b4fb34a6123276e4ce45cb3c1c62479c7`. It is not a date-effective F80 membership ledger.
- Phase 685/686 have current SEC header evidence for 28 fund-class identities and seven corporate issuer identities among the previously unmapped symbols. Those header observations do not establish historical effective dates.

## 3. Official source and known limitations

Official SEC page: [Investment Company Series and Class Information](https://www.sec.gov/data-research/sec-markets-data/investment-company-series-class-information).

The page currently displays annual CSV/XML snapshots from January 2010 through June 2026. It documents CIK, Series ID, Class ID, optional Class Ticker, and Organization Type. The SEC warns that registrant-maintained fields are not guaranteed accurate, the report is not comprehensive for N-2 closed-end funds or S-6 UITs, and records can include not-yet-publicly-selling or ceased classes not yet marked inactive.

The SEC page gives no publication date for the 2010, 2011, 2012 and 2022 CSV entries. These dates will remain unknown rather than inferred from the year in the filename. For other snapshots, the page's displayed update date is retained as a snapshot-availability bound, not a row-level effective date.

## 4. Frozen audit design

The live workflow will attempt all 17 annual CSV snapshots, 2010–2026, sequentially with the established SEC User-Agent resolver and bounded retries. Each response is hashed in memory; valid CSVs are parsed and discarded. The HTTP request includes the official SEC page as Referer. The 2012 endpoint then parsed. The 2015 file also parsed after bounded preamble detection; the 2024–2026 URL transcription was corrected against the current SEC page.

For every annual file, the audit will record only:
- URL, published update date if displayed, retrieval timestamp, HTTP metadata, byte count and SHA-256;
- total rows, valid identity rows, invalid CIK/Series/Class IDs, blank tickers;
- distinct CIKs, Series IDs and Class IDs;
- duplicate Class IDs, conflicting identity tuples and tickers mapped to multiple Class IDs;
- exact ticker overlap with the frozen 335-symbol comparison list;
- exact CIK + Series ID + Class ID + ticker matches for the 28 Phase 685/686 header-confirmed fund classes;
- class-ID presence with a changed tuple/ticker, separately from an exact match.

The seven corporate issuer identities from Phase 686 are kept in a separate role. Their presence as a ticker in a fund-class dataset is reported only as a cross-category collision diagnostic, never as proof of a fund-class identity.

## 5. Interpretation rules

- Presence in an annual file means only that the class/ticker tuple was observed in that particular published snapshot.
- Absence is `UNKNOWN`, not inactive, delisted, nonexistent or outside F80.
- A later snapshot is not backdated to an earlier transaction or filing date.
- Ticker matches do not override CIK/Series/Class identity.
- A Class ID with a changed CIK, Series ID or ticker is reported as a conflict/version, not silently repaired.
- The SEC annual files do not provide exact listing/delisting intervals, CUSIP/ISIN history, first-public receipt, complete class continuity or historical F80 constituent membership.

## 6. Research guardrails

No prices or forward returns are accessed. No event study, alpha, chronological OOS, bootstrap/LOO or holdout test is performed. No signal promotion, production change, parameter/universe/exposure/cost/capital/holding-period change or data purchase is permitted. Raw SEC rows, names, addresses and source bytes are not persisted in the repository or artifact. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen; data spend is USD 0.

## 7. Live result

Pending. The audit is not complete until all 17 source files have been downloaded, hashed and parsed, the target input hashes are verified, and the aggregate-only artifact is inspected.

## 8. Next gate

Use the annual snapshots only as dated identity observations. Before any Form 4/13F return test, obtain independent evidence for effective-date and record-known intervals, corporate-action continuity, historical listing status, security-class/CUSIP linkage and actual historical universe membership. If the public annual snapshots cannot establish those fields, retain the gap as unresolved and do not backfill it with current tickers.
