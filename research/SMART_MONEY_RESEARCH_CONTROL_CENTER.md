# Smart Money Research — Control Center

**Purpose:** single coordination and progress source for all Smart Money Research work in `jafelix81/NuevaEstrategia`, regardless of which ChatGPT conversation or scheduled task executes it.

## Governance

- This file is the canonical cross-chat coordination record. All project chats and automations must read it before acting.
- `Smart Money Research` is the master research program. `Vigilar resultados Short Flow` is a subordinate monitoring stream; it must not maintain a separate project-wide progress percentage.
- The paused legacy `NuevaEstrategia Research` automation is not an active workstream and must not be reactivated without user instruction.
- Check current GitHub Actions, jobs, logs, artifacts, branches, PRs, and relevant research files before starting work. Do not duplicate active workflows or overlapping experiments.
- Record material results, blockers, dispositions, and next steps in the repository. Keep entries concise, dated, and auditable.
- Only notify the user for a meaningful result, material blocker requiring human action, or completed major phase.

## Single progress measure

**Current global progress estimate: pending re-baseline.** The earlier 69% was explicitly provisional and is withdrawn after this repository-wide evidence audit. A numeric estimate will be restored only after a documented gate-weighting rubric is defined; infrastructure readiness alone cannot substitute for demonstrated edge or independent OOS.

This is a project-maturity estimate, not a probability of success and not evidence that alpha exists. Do not average it with other chat estimates or increase it for infrastructure work alone. When a numeric estimate is reintroduced, derive it from a documented gate-weighting rubric and explain separately:
1. data/infrastructure readiness;
2. source feasibility and point-in-time integrity;
3. demonstrated incremental statistical/economic edge;
4. independent out-of-sample validation;
5. integration/operability.

No percentage should imply a successful strategy until robust incremental edge and independent OOS validation are demonstrated. If the current evidence does not support a precise estimate, mark it pending audit rather than inventing precision.

## Research guardrails

- Objective: discover a real statistical and economic edge with attractive return relative to risk; no imposed CAGR target and no minimum/maximum holding period.
- F80 is a reference point, not a project requirement or strategic constraint. Retain it only if it remains useful for fair benchmarking; if another approach, feature set, universe, model, or strategy produces stronger and more robust results, recommend changing direction—even if the resulting system does not use F80 at all.
- Treat all "smart money" interpretations as hypotheses, not facts.
- Enforce strict no-lookahead, ex-ante availability, effective-dated identity/universe membership, reproducible timestamps, chronological validation, and fair comparisons against appropriate baselines. Include LTM/F80 where useful, but do not privilege them or let legacy architecture dictate the research.
- For 13F, use the report-quarter Official List as the primary gate for original filings and preserve the raw as-filed value. For late amendments, also store exact membership against the latest list available on filing date; do not silently replace the report-quarter clock. The SEC rule uses “most recent list,” while each quarterly SEC PDF states the quarter to which it applies, so unresolved amendment-clock conflicts remain quarantined. SEC FAQ guidance says off-list securities should not be reported, while noting that the FAQ is staff guidance rather than a Commission rule.
- Distinguish predictive information from return-chasing. If a signal survives initial testing, require identical exposure/costs, bootstrap/leave-one-out analysis, and independent OOS validation.
- Preserve null/negative findings and kill failed hypotheses with reasons. Do not force positive results.
- No paid data, subscriptions, or vendor purchases without explicit user authorization.

## Workstream ownership

### Master: Smart Money Research
Owns overall research sequencing, cross-source synthesis, global progress, scientific standards, and final project status. Reads Short Flow updates and integrates only verified findings.

### Substream: Short Flow
Monitors new Short Flow evidence and evaluates incremental information versus frozen F80/LTM. It may create a dated evidence note for material findings, but must not independently report global project progress or modify F80 absent robust OOS evidence.

## Latest verified evidence (2026-12-01)

- **Phase 746 Form 4:** latest live primary adjudication reconciled 615/620 sampled accessions exactly; three remain quarantined and two have fetch/parse failures. The sample is incomplete and no signal is eligible.
- **FINRA Short Flow:** last verified prospective observation is trade date 2026-11-27, 327/335 symbols; eight are absent (not zero). Duplicate BCPC/TPC rows remain quarantined. The direct-CDN rights hold removed scheduled polling; no new observation exists after 2026-11-27. Phase 593 remains no-go.
- **SEC 13F Phases 754–758:** 15/15 primary identities, 18/18 acceptance headers, and 15/15 Information Table XML attachments remain verified. Phase 757's 15-filing cohort contains 4,243 rows and 1,997 distinct as-filed CUSIPs. Phase 758 found that the nominal 2025Q3 TXT endpoint is byte-identical to 2025Q1; the 2025Q3 PDF contains 11,937 base-security CUSIPs versus 11,418 in TXT (1,386 PDF-only; 867 TXT-only; symmetric difference 2,253). The PDF cover says current as of 2025-09-30, generated 2025-10-01 10:03; this is not a first-publication timestamp. Rechecking all 4,243 rows, including 37 from 2025Q3, changed zero sample membership statuses; the original sample counts remain 4,227 current, 2 deleted, 14 absent, and 3 check-digit mismatches. Of 16 flagged CUSIPs, six have issuer-label candidates (not mappings), two have SEC deletion/addition pairs (not equivalence claims), and eight have no reviewed alternate; 12 are absent from all eight corrected quarter lists. Correction to the Phase 757 addendum: the ExxonMobil Holdings added CUSIP is 30233Q108, not 30233Q209. Phase 758 PR #326 remains draft; live/offline run 46560541327 passed. No signal or strategy change.
- **Phase 759 residual 13F CUSIP adjudication:** the eight cases previously lacking reviewed alternates resolve into three independently identified OTC ADRs (Enel, Iberdrola, RWE), one historical Bowater common CUSIP merged/delisted in 2007, one issuer-confirmed Hills Bancorporation common CUSIP, two cases supported only by 13F recurrence (Vanguard 529F and Cornerstone Bancorp), and one ambiguous QQQ legacy/derivative reference. All eight were absent from all eight corrected Official List snapshots; none is signal-eligible under the SEC staff FAQ eligibility guidance. No mapping, ticker inference, row deletion, or deduplication was applied. Phase 759 report and source manifest are in [draft PR #327](https://github.com/jafelix81/NuevaEstrategia/pull/327).
- **Phase 760 residual identity and eligibility-clock reconciliation:** QQQ identity is resolved through the SEC-documented 2018-06-04 successor CUSIP `46090E103`; the 2026Q3 official list includes that successor, but the raw legacy `73935A104` remains off-list and quarantined. Cornerstone issuer/ticker `CNBP` is issuer-confirmed and its `21925H100` / `US21925H1005` crosswalk is independently corroborated but not issuer-primary; it remains off-list. Vanguard `108913831` does not match Vanguard's official VB CUSIP `922908751`, so no mapping is made. The report-quarter and filing-date list screens both found 0/2,700 mismatch rows listed; 12 list-version changes produced zero membership reclassifications, and the 22 older-period rows were absent under the filing-date screen. Phase 760 report and manifest are now on main: [report](PHASE760_SEC13F_RESIDUAL_IDENTITY_AND_ELIGIBILITY_CLOCK_RECONCILIATION_2026-12-01.md), [JSON](phase760_sec13f_residual_identity_and_eligibility_clock_reconciliation_2026-12-01.json).
- **Cross-filer 13F/N-PORT audit (Phases 710B/712):** Phase 710B screened 3,830,274 INFOTABLE rows; 2,678 supported-quarter mismatch rows across 164 filers had 0/2,398 quarter-specific unique as-filed CUSIPs listed. Its retrospective N-PORT screen found 80 exact issuer + valid non-US ISIN/NSIN keys across 10 filers (nine non-Pacer), all off-list and not PIT-certified. Phase 712 screened all 2,700 mismatch rows across 167 filers using filing-date list versions; 0/1,588 unique as-filed CUSIPs were listed. The 3-filer count difference is explained by 22 older-period rows in three filers outside Phase 710B's supported-quarter cohort. PR #280 remains draft; no identity repair or signal eligibility is implied.
- Detailed evidence: [Phase 758 evidence addendum](SMART_MONEY_RESEARCH_STATE_ADDENDUM_2026-12-01_PHASE758.md) and [Phase 757 evidence snapshot](SMART_MONEY_RESEARCH_STATE_ADDENDUM_2026-12-01_PHASE757.md). The Phase 758 row-level report, JSON, and metadata-only CSV are in [draft PR #326](https://github.com/jafelix81/NuevaEstrategia/pull/326); [live/offline run 46560541327 passed](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46560541327).

## Current coordination checklist

- [x] Re-audit current default-branch state, Actions, active jobs, branches, open PRs, and latest research artifacts (2026-12-01).
- [x] Verify Phase 746 final disposition: 615/620 exact; 3 quarantined; 2 retrieval/parse failures; no signal eligibility.
- [x] Review Short Flow monitor output against the canonical poll ledger; no new observation after 2026-11-27 and no new signal.
- [x] Reconcile the global progress measure: pending re-baseline; no defensible numeric estimate is asserted.
- [x] Correct the 2025Q3 SEC Official List TXT/PDF archive inconsistency and recheck all Phase 757 rows; zero of 37 2025Q3 sample rows changed status.
- [x] Evaluate F80 as an optional benchmark only; it is not a constraint and may be abandoned if a better method wins.
- [x] Adjudicate all eight Phase 758 no-alternate CUSIPs at bounded source level; apply a report-quarter Official List eligibility quarantine without auto-mapping or dropping rows (Phase 759).
- [x] Reconcile the three residual Phase 759 identifiers and preserve both Official List clocks for late amendments without promoting any off-list raw row (Phase 760).

## Next research gates

1. Keep Vanguard `108913831` unresolved; Cornerstone's issuer/ticker is confirmed but its CUSIP crosswalk is not issuer-primary and remains off-list; QQQ's successor identity is resolved but its raw legacy CUSIP remains off-list. Independently adjudicate the six issuer-label candidates and two deletion/addition pairs. Keep all off-list positions quarantined.
2. Reconcile draft PR #280 and expand the clean-identifier 13F cohort across independent managers and historical quarters; verify report-period universe coverage, amendments, and genuine first-seen/availability timestamps. The current 710B/712 mismatch census is selected on malformed CUSIPs and is not a representative holdings sample.
3. Only after identity, reportability, and point-in-time gates pass, construct holdings-change hypotheses and test incremental information with strict no-lookahead, identical exposure/costs, chronological OOS, bootstrap/LOO, and independent holdout.
4. Keep Short Flow under its existing rights hold; do not restart direct-CDN polling without clearance.

---
*Control-center file created 2026-11-30; evidence re-audited through Phase 760 (2026-12-01 UTC). Global progress remains pending re-baseline; infrastructure and data-quality work has not demonstrated alpha or independent OOS. Update this file when material state changes; do not use chat-local estimates as independent sources of truth.*
