# Phase 756 — SEC 13F acceptance-header and conservative point-in-time clock audit

**Date:** 2026-12-01  
**Implementation:** [PR #323 — draft, stacked on Phase 755](https://github.com/jafelix81/NuevaEstrategia/pull/323)  
**Live validation:** [Actions run 46544818293](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46544818293) — all 18 SEC acceptance headers and PIT clocks passed; [artifact 15439205025](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46544818293/artifacts/15439205025).  
**Detailed report:** [Phase 756 report](PHASE756_SEC13F_ACCEPTANCE_CLOCK_PIT_AUDIT_2026-11-30.md) · [JSON](phase756_sec13f_acceptance_clock_pit_audit_2026-11-30.json) · [CSV](phase756_sec13f_acceptance_clock_pit_audit_2026-11-30.csv)

## Verified timestamp results

- Retrieved and validated the complete-submission SGML header for all 15 canonical Phase 614 observations and all three linked chain documents: **18/18** accession, form, filing-date and ACCEPTANCE-DATETIME checks passed.
- All 15 feed observations were first seen by the Phase 614 collector at or after EDGAR acceptance: 15/15. The page-level first-seen timestamp was 2026-11-30 22:54:21 UTC (17:54:21 ET).
- The 15 feed observations had acceptance-clock buckets of 8 after-hours, 6 regular-hours and 1 premarket.
- Collector latency from EDGAR acceptance to the page-received upper bound: min 56m06s; median 1h35m20s; p90 7h53m51s; max 9h22m27s. The feed page receipt is a page-level upper bound, not an exact per-accession first-public time.
- The reproducible daily-bar rule is: availability upper bound = max(EDGAR ACCEPTANCE-DATETIME, Phase 614 page_received_at_utc); eligibility = first XNYS session open strictly after that upper bound. This was computed for 18/18 documents.
- For all 15 canonical feed observations, the conservative eligibility boundary is **2026-12-01 at 9:30 a.m. ET**, because the collector first saw the page at 17:54:21 ET on November 30.
- The seven White Sand quarterly reports were accepted within a 78-second window (16:19:01–16:20:19 ET), first seen by the collector at 17:54:21 ET, and therefore share the same conservative eligibility open: December 1, 9:30 a.m. ET.
- Report-period-to-filing-date lag across the 15 feed observations: min 61 days; median 153 days; p90 609 days; max 699 days. The seven White Sand snapshots alone span 153, 244, 334, 426, 518, 609 and 699 days after their respective quarter ends.
- The three linked chain documents also passed acceptance-header validation: Vestor original (2026-11-03 17:14:16 ET; next session open Nov 4), Vestor prior amendment (2026-11-04 11:08:20 ET; next session open Nov 5), and BI Asset Management original (2026-04-16 08:18:31 ET; same-day 9:30 ET open).

## Interpretation

The 13F source has reproducible EDGAR acceptance timestamps and a conservative daily-bar availability boundary, but the Phase 614 collector's page receipt can lag acceptance by up to 9h22m in this sample. For this daily strategy, using the next XNYS open after the later of acceptance and collector first-seen prevents lookahead; intraday use is not supported by this sample.

The 61–699 day report-period-to-filing lag, including the seven-quarter same-day White Sand batch, confirms that quarter-end is not availability time. Historical holdings must never be backdated to their report period. The seven reports remain seven distinct quarterly snapshots but one same-day filer-level disclosure batch, not seven independent manager events.

Acceptance is a lower bound and collector first-seen is an upper bound; exact first-public web receipt is **not certified**. No alpha or predictive claim follows from this timestamp audit.

## Next gate

Phase 757: audit information-table availability and coverage; map CUSIP/issuer/class with effective dates; verify Official List eligibility and historical F80 membership on each conservative availability date; measure eligible universe coverage and survivorship/mapping failures. Only then build a point-in-time manager-quarter panel and test incremental information versus frozen LTM/F80.

No holdings/security mapping, Official List membership, historical F80 membership, return/event study, incremental-alpha, chronological OOS, bootstrap/LOO or holdout test was run. No paid data was acquired; spend USD 0; no production change. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.
