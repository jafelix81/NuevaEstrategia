# Phase 764 — SEC 13F after-hours filing-date and dissemination-clock reconciliation

**Audit date:** 2026-12-01  
**Status:** **PASS_63_OF_63_CLOCKS_RECONCILED**  
**Parent:** Phase 763, merged PR #330, main commit `64d215ca00c44f244151d089d5acd121e27c111e`  
**Disposition:** correct three apparent calendar-date mismatches; metadata-only, no signal promotion.

## Executive result

Phase 763 verified 63/63 SEC submissions identities and acceptance timestamps, but its calendar comparison left one event flagged for review and two events where the UTC date matched the filing date while the Eastern date was the prior day.

All three are consistent with EDGAR's general **5:30 p.m. ET filing cutoff**:

- Two `13F-HR/A` amendments and one `13F-NT` notice were accepted on Tuesday, **2026-11-24 after 5:30 p.m. ET**.
- All three carry the SEC `filingDate` of Wednesday, **2026-11-25**, the next business day.
- The SEC's guide says most live submissions begun after 5:30 p.m. and accepted by EDGAR receive a filing date of **6:00 a.m. ET on the next business day** and are not disseminated until that next business day.
- 17 CFR 232.13(a)(2) sets the general 5:30 p.m. rule. The same-day exceptions in 232.13(a)(4) do not include Form 13F or Form 13F-NT.

This resolves the Phase 763 calendar-review flag; it is not evidence of an incorrect SEC timestamp. The public submissions record does not expose transmission-start time, so the observed acceptance timestamp plus next-business-day filing date is consistent with the rule but does not independently prove when transmission began.

## Primary authority

1. [SEC — Determine the Status of My Filing](https://www.sec.gov/submit-filings/filer-support-resources/how-do-i-guides/determine-status-my-filing), section “Filing Date of Electronically-transmitted Submissions”: EDGAR operating hours are 6:00 a.m.–10:00 p.m. ET; most submissions begun after 5:30 p.m. receive a 6:00 a.m. next-business-day filing date and are not disseminated until that day.
2. [17 CFR Part 232 — Regulation S-T](https://www.govinfo.gov/content/pkg/CFR-2024-title17-vol3/xhtml/CFR-2024-title17-vol3-part232.html), §232.13(a)(2) and (a)(4): general next-business-day rule after 5:30 p.m. and enumerated exceptions. Form 13F and Form 13F-NT are not enumerated exceptions.

The SEC rule is keyed to when direct transmission **commences**, not merely the acceptance timestamp. We do not infer an unavailable transmission-start time.

## Three reconciled records

| Accession | Form / filer | Acceptance (ET) | SEC filing date | Prior lower bound (UTC) | Revised lower bound (UTC) | Interval width |
|---|---|---|---|---|---|---:|
| `0000895421-26-000360` | 13F-HR/A — Morgan Stanley | 2026-11-24 18:10:27 | 2026-11-25 | 2026-11-24 23:10:27 | 2026-11-25 11:00:00 | 141,540 → 98,967 sec |
| `0001577774-26-000011` | 13F-HR/A — Regal Partners Ltd | 2026-11-24 21:01:07 | 2026-11-25 | 2026-11-25 02:01:07 | 2026-11-25 11:00:00 | 131,300 → 98,967 sec |
| `0001761875-26-000007` | 13F-NT — REGAL FUNDS MANAGEMENT ASIA PTE Ltd | 2026-11-24 21:18:25 | 2026-11-25 | 2026-11-25 02:18:25 | 2026-11-25 11:00:00 | 130,263 → 98,968 sec |

The revised legal dissemination floor is **2026-11-25 06:00 ET = 11:00 UTC**. The first Atom page receipt remains the conservative upper bound: 2026-11-26 14:29:27–28 UTC. The 13F-NT remains a notice, not a holdings portfolio.

## Full-cohort reconciliation

| Metric | Phase 763 | Phase 764 |
|---|---:|---:|
| Events | 63 | 63 |
| Same-day acceptance / filing-date relations | 60 | 60 |
| Prior-evening acceptance / next-business-day filing-date relations | 2 UTC-date matches + 1 review flag | **3 resolved under 5:30 p.m. rule** |
| Unresolved calendar relations | 1 review flag | **0** |
| Lower bounds revised | 0 | 3 |
| Public availability certified | 0 | 0 |
| Research-observation eligible | 0 | 0 |
| Signal eligible | 0 | 0 |

All 60 same-day events retain their existing lower bounds. The three prior-evening events use the later of the existing lower bound and the 6:00 a.m. ET next-business-day floor. Their knowledge intervals narrow, but the cohort-level width statistics do not change:

- minimum: 1,527 seconds;
- median: 24,142 seconds;
- p90 (nearest rank): 159,022 seconds;
- maximum: 173,721 seconds.

The three affected records were below the cohort p90 and maximum, so the distribution summary is unchanged.

## Research interpretation and limitations

- The Phase 763 metadata census remains valid: 63/63 filer identities, SEC form/filing-date records, acceptance timestamps and first-seen provenance were reconciled.
- Phase 764 improves the conservative lower bound for three after-hours events; it does **not** certify exact first-public availability.
- The 26 `13F-HR/A` amendment events remain semantically unresolved in the Phase 763 cohort except where earlier phases independently adjudicated them. This phase does not parse cover pages or Information Tables.
- No raw 13F XML, holdings rows, prices or returns were downloaded or persisted here.
- No holdings feature, event study, alpha, chronological OOS, bootstrap/LOO, or production change was created.
- The 13F-NT event remains a notice and is not interpreted as zero holdings.
- No data were purchased; spend remains USD 0. F80 remains an optional benchmark.

## Reproduction

```bash
python -m unittest -v research.test_phase764_sec13f_afterhours_filing_clock_reconciliation
python -m research.phase764_sec13f_afterhours_filing_clock_reconciliation --check
```

The committed JSON is deterministically rebuilt from the merged Phase 763 source:
`research/phase763_sec13f_acceptance_clock_filer_identity_2026-12-01.json`.

## Decision

**`RECLASSIFY_THREE_PRIOR_EVENING_ACCEPTANCES_AS_EXPECTED_NEXT_BUSINESS_DAY_FILINGS; KEEP_ALL_EVENTS_METADATA_ONLY`.**

Next: parse the 61 Form 13F-HR/13F-HR/A cover pages and Information Tables, but reuse the Phase 755/757 and Phase 666–668 evidence rather than redoing completed identity/availability work. Resolve amendment sequences and parent filings, preserve each vintage, and apply the correct Official List/reportability gate before any holdings-change hypothesis.
