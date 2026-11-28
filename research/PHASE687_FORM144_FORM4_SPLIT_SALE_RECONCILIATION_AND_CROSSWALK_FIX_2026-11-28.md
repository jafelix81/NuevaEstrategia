# Phase 687 — Form 144 / Form 4 split-sale reconciliation and crosswalk repair

**Date:** 2026-11-28  
**Base:** `main` at `f01fc764252e7ffa7ec1c325fd8644529edef0d3`  
**Disposition:** descriptive data-integrity repair only; no signal admitted.

## 1. Preflight

Before editing, queried the latest 100 GitHub Actions runs, jobs, logs, artifacts, branches, open PRs, and the current research state.

- Latest 100 runs: 100 completed; 80 success, 16 failure, 4 cancelled; zero queued or active.
- Repository inventory: 424 branches and 86 open PRs.
- Latest relevant captures inspected:
  - Form 144: run [46155351208](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46155351208), success.
  - Form 4: run [46099559273](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46099559273), success.
  - CFTC TFF: run [46105422375](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46105422375), success.
  - FINRA Reg SHO: run [46105917821](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46105917821), success; it predates the Phase 683 rights hold.
  - 13F: run [46084129349](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46084129349), success.
- No workflow was duplicated or dispatched.

## 2. Incremental Form 4 ledger reconciliation

Compared the immutable Phase 660 transaction snapshot with the current append-only ledger by `detail_row_key`.

| Metric | Phase 660 snapshot | Current main | Added |
|---|---:|---:|---:|
| Detail rows | 464 | 517 | 53 |
| Transaction rows | 314 | 347 | 33 |
| Code-P rows, all tables | 89 | 94 | 5 |
| Non-derivative code-P rows | 88 | 93 | 5 |

No old detail rows were removed. The five new P-code rows are outside the static 335-symbol reference. The 335-symbol file is a static comparison set, **not** proof of historical F80 membership.

The 11 new transaction rows intersecting that static reference are all ANET:
- Five non-derivative code-S / disposed rows.
- Six non-derivative code-J rows.
- Zero new P-code rows in the static reference.

The current Form 4 owner sidecar has 169 rows across 150 accessions: 141 single-owner accessions and 9 multi-owner accessions. Neither of the two new ANET accessions below has a sidecar row, despite each filing header declaring one reporting owner.

## 3. ANET cross-source adjudication

### Form 144 proposed-sale notice

- Accession: `0001959173-26-008303`
- Issuer: Arista Networks, Inc. (CIK `0001596532`)
- Seller / filer CIK: Jayshree Ullal / `0001605809`
- Approximate sale date: 2026-11-25
- Proposed quantity: 13,811 common shares
- Reported aggregate market value: USD 2,182,626.91
- Dedicated plan-adoption date: 2025-11-14
- EDGAR acceptance: `2026-11-25T15:15:24Z`
- First-seen upper bound: `2026-11-25T20:14:35Z` (upper bound, not exact receipt)
- Source XML SHA-256: `298153a45435c7ab99cf564275403533e1db05170920ce81fc2cec361e91b0a3`

The Form 144 parser's `mentions_10b5_1_in_remarks` field is false, but the dedicated `plan_adoption_dates_json` field is populated. The dedicated field must not be ignored or replaced with a remarks-only proxy.

### Form 4 sale

- Accession: `0001596532-26-000299`
- Reporting owner: Jayshree Ullal, CIK `0001605809`
- Trade date: 2026-11-25
- Filing acceptance: `2026-11-27T20:40:30Z`
- First-seen upper bound: `2026-11-28T02:45:07Z`
- Five code-S / disposed rows total exactly 13,811 shares.
- All five transaction footnote flag sets identify a Rule 10b5-1 plan.
- Reconstructed gross value from the five reported weighted-average prices: USD 2,182,626.5941.
- Difference from the Form 144 reported value: USD 0.3159, consistent with displayed-price rounding.

The plan date is 2025-11-14. This is a planned sale, not evidence of discretionary informed selling.

### Separate Form 4 trust transfers

- Accession: `0001596532-26-000298`
- Reporting owner: Kenneth Duda, CIK `0001605808`
- Six code-J / other rows, all at zero price and all with trust-related footnote flags.
- Acquired: 241,852 shares; disposed: 241,852 shares; net: zero.
- These rows describe transfers among trusts / GRATs / family trusts, not open-market buys or sells.

The source transaction ledger's XML SHA-256 is `d2bb11e620230e0c6060917885d13ae3f853cb637e51792c5f18150cfcacd6de`.

## 4. Existing crosswalk defect

The prior Phase 525 crosswalk required one Form 4 transaction row to equal the Form 144 proposed quantity. Here the Form 144 has one 13,811-share aggregate, while Form 4 reports five sale rows whose sum is 13,811. Exact per-row matching therefore misses a valid descriptive reconciliation.

Two additional data/context gates matter:

1. The Form 4 owner sidecar is missing for accession `0001596532-26-000299`; current matching correctly fails closed until owner identity is present.
2. The crosswalk previously read owner-level remarks flags but not transaction-level `footnote_flags_json` or the Form 144 dedicated plan-date field. It could therefore miss a 10b5-1 classification even after owner enrichment.

## 5. Repair implemented on a draft branch

Branch: `phase687-form144-form4-aggregate-split-sales`

The crosswalk now:

- Aggregates code-S / disposed Form 4 rows by accession, issuer, owner, transaction table, transaction date, and security.
- Sums shares and gross proceeds while preserving constituent row count and row indices.
- Keeps derivative and non-derivative transaction tables separate.
- Quarantines duplicate-row groups and groups with inconsistent filing/first-seen clocks.
- Merges owner remarks flags with transaction-linked footnote flags.
- Carries Form 144 plan-adoption dates into context only for the proposed-sale event, not the prior-sale history rows.
- Continues to set `signal_eligible=false`, `historical_f80_membership_verified=false`, and `alpha_test_authorized=false`.

New offline tests cover split-sale aggregation, table separation, transaction-level 10b5-1 footnotes, dedicated Form 144 plan dates, and a regression fixture using the actual ANET quantities/prices/clocks. The ANET fixture reconciles 13,811 shares and USD 2,182,626.5941 gross proceeds, while remaining explicitly non-signal.

## 6. Actual-ledger crosswalk result

The PR's offline Phase 403 run [46179106215](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46179106215) executed the updated crosswalk against the committed Form 144, Form 4, and owner-sidecar ledgers. It completed without live capture.

- Form 144 proposed-sale rows considered: 987.
- Descriptive proposed-sale matches: 18 across 16 Form 4 accessions.
- Form 4 sale-disposition rows: 96, consolidated into 49 accession/issuer/owner/table/date/security groups.
- Split-sale groups: 16, covering 49 constituent rows.
- Ambiguous transaction-reuse groups quarantined: 3.
- Form 4 sale accessions still missing a single-owner sidecar: 7.
- Acceptance-clock unresolved matched rows: 2.
- Signal-eligible matches: 0.

The aggregation recovered a second useful case: **Life360**, Form 144 accession `0001959173-26-008283` matched to Form 4 accession `0001581760-26-000191`.

- One Form 144 proposed sale: 130,000 shares.
- Two Form 4 code-S / disposed rows: 104,517 + 25,483 = 130,000 shares.
- Form 4 calculated gross proceeds: USD 5,303,508.85.
- Form 144 approximate aggregate market value: USD 5,299,406.98; difference: USD 4,101.87. The Form 144 figure is an approximate market value, not an execution-proceeds field, so the crosswalk matches on issuer, owner, date, security, and quantity rather than forcing dollar equality.
- Transaction footnotes flag compensation/vesting context. The filing also describes previously granted RSUs and fully vested/exercisable options; this does not prove that every share sold was an RSU or that the sale was discretionary.
- No 10b5-1 plan date is present for this proposed-sale event.

The Life360 Form 144 was accepted at `2026-11-24T21:16:58Z` (16:16:58 ET, after the 16:00 ET close), with first-seen upper bound `2026-11-25T01:08:13Z`. The Form 4 was accepted at `2026-11-25T23:19:19Z` (18:19:19 ET, after close), with first-seen upper bound `2026-11-26T05:08:30Z`. The approximate sale date is 2026-11-24. Both public-observation clocks are after the sale date, so this is retrospective reconciliation only.

The updated classifier now reports `COMPENSATION_OR_VESTING_CONTEXT_MENTIONED` rather than the prior generic `NO_SPECIFIC_REMARKS_FLAG`. This prevents compensation/vesting-related insider dispositions from being silently treated as context-free open-market activity.

The ANET Form 144/Form 4 pair remains unmatched in the committed ledger because the Form 4 owner sidecar for accession `0001596532-26-000299` is still absent. The five-row ANET regression fixture verifies that the new aggregate matcher reconciles the pair once a verified single-owner sidecar is supplied. The actual-ledger workflow continues to fail closed on the missing sidecar.

## 7. CI validation

- Phase 403 PR run [46179106215](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46179106215): 110 tests passed; committed-ledger crosswalk assertions passed; live-capture job skipped; artifact [15276049366](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46179106215/artifacts/15276049366).
- Phase 476 PR run [46179106171](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46179106171): 89 tests passed; live-capture job skipped.
- An initial test run exposed a missing `table_type` value in a synthetic fixture. The fixture was corrected and subsequent Phase 403 / Phase 476 runs passed. No live SEC capture was triggered.

## 8. Point-in-time decision

The Form 144 first-seen upper bound is on 2026-11-25, but it is only an upper bound, not exact public receipt. Same-day intraday use remains unauthorized. The next full XNYS session after that conservative upper bound was 2026-11-27 (2026-11-26 was Thanksgiving), after the approximate 2026-11-25 sale date. The Form 4 first-seen upper bound is after the trade date as well.

Therefore this is a retrospective source-reconciliation case, **not a tradable event**. The actual ANET pair remains unmatched in the current ledger until its missing single-owner sidecar is backfilled. The new aggregation logic will then permit the descriptive match; it does not bypass the owner-identity gate.

## 9. Research disposition

- New signals promoted: 0.
- Incremental alpha demonstrated: none.
- New OOS / bootstrap / LOO results: 0.
- Holdout opened: no.
- Changes to baseline, parameters, exposure, costs, or universe: none.
- FINRA rights hold: unchanged.
- Data spend: USD 0.

`F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen. This phase improves event identity and semantic classification only.
