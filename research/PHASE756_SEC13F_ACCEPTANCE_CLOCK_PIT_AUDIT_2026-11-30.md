# Phase 756 — SEC 13F EDGAR acceptance-header and conservative PIT clock audit

Generated: 2026-12-01T00:26:21Z
Phase 755 source: research/phase755_sec13f_primary_document_identity_census_2026-11-30.json

## Results

- Acceptance headers passed: 18/18 (15 feed observations; 3 linked chain documents).
- Feed first-seen timestamps at or after acceptance: 15/15.
- Next XNYS session open computed: 18/18.
- Collector latency (seconds): {'count': 15, 'min': 3366.0, 'median': 5720.0, 'p90': 28431.0, 'max': 33747.0}.
- Report-period-to-filing-date lag (days, feed observations): {'count': 15, 'min': 61.0, 'median': 153.0, 'p90': 609.0, 'max': 699.0}.

## Same-day multi-period batch

- White Sand Wealth Management LLC: 7 quarter snapshots; acceptance window 2026-11-30T21:19:01Z to 2026-11-30T21:20:19Z; feed first-seen upper bound 2026-11-30T22:54:21Z; conservative eligibility 2026-12-01T09:30:00-05:00.

## Point-in-time disposition

- For feed observations, the information-time upper bound is the later of EDGAR ACCEPTANCE-DATETIME and Phase 614 page_received_at_utc.
- For linked parent documents without a Phase 614 observation, the acceptance timestamp is used.
- The conservative daily eligibility time is the first XNYS session open strictly after that upper bound.
- This does not certify exact first-public web receipt. Acceptance is not assumed to equal first public availability.
- Report-period quarter-end is never substituted for filing/acceptance availability.

## Reproduction

~~~bash
pip install exchange_calendars==4.13.1
python -m unittest -v research.test_phase756_sec13f_acceptance_clock_pit_audit
python -m research.phase756_sec13f_acceptance_clock_pit_audit --phase755-json research/phase755_sec13f_primary_document_identity_census_2026-11-30.json --output-dir research
~~~

No holdings/security mapping, Official List eligibility, historical F80 membership, return/event study, OOS, bootstrap/LOO, or holdout test was run. No paid data was acquired; no production change; F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.
