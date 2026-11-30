# Phase 747 — Phase 746 Form 4 acceptance and XNYS clock extension

**Date:** 2026-11-30. **Status at branch creation:** 16 offline tests pass; live 620-record run pending.

## Frozen input and preflight
- Phase 746 run [46478165613](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46478165613), artifact [15407438094](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46478165613/artifacts/15407438094).
- Artifact ZIP SHA-256: \`4f0cc01e5e5e67f1c44f422815a793d84c46d6f03bac7b18dbdb7658e1a7a0ea\`.
- Manifest SHA-256: \`722b7241aca21eb53f7ec4987318c31372955e40b6701a3d91e6e5134e92cb52\`.
- Frozen probability sample: 620 accessions (300 lexical-positive, 120 buy-without-venue, 100 private-purchase, 100 mixed/ambiguous), 437 distinct issuer CIKs and 183 repeated accession observations beyond the first per issuer.
- Filing dates: 2006-01-27 to 2026-09-24. 0/620 overlap the separate Phase 715 60-accession sample. 0/620 have a bulk P/A transaction date later than filing date.
- The prospective Phase 476 feed baseline began 2026-11-18; all Phase 746 filings predate it, so no first-seen timestamp is imputed. Open PR #218/Phase602 concerns the recent prospective ledger, not this historical sample.

## Method
The workflow downloads the immutable Phase 746 artifact, verifies its manifest hash, role counts, primary reconciliation and 620 source hashes, then re-fetches the 620 original SEC complete-submission text files. Each response SHA-256 must exactly match Phase 746 before header parsing.

The parser validates accession, Form 4, filed-as-of date and timezone-aware EDGAR acceptance datetime. Same-date headers pass. A previous-date acceptance strictly after 22:00 ET is accepted only if the next SEC business day equals the filed date; this is labeled as consistent with the Form 4 10 p.m. rule, with transmission commencement time explicitly unobserved. Other mismatches are quarantined. SEC business days use weekdays excluding federal holidays and the documented one-off federal closure days 2007-01-02, 2018-12-05 and 2025-01-09, not XNYS sessions: Good Friday is an SEC business day even though the exchange is closed.

Regulatory reference: [17 CFR 232.13](https://www.govinfo.gov/content/pkg/CFR-2025-title17-vol3/xhtml/CFR-2025-title17-vol3-part232.html), especially (a)(2) and (a)(4). The Form 3/4/5 same-day exception applies to submissions commencing on or before 10 p.m.; the acceptance header does not expose commencement time.

Using pinned \`exchange_calendars==4.13.1\`, each valid acceptance is mapped to (1) next XNYS open, (2) first completed daily bar, (3) next open after that bar, and (4) next XNYS open after the end of the official filing date. The conservative daily-bar entry is the later of (3) and (4). It is not a guaranteed fill or certified public-availability timestamp.

## Guardrails
No exact first-public receipt, same-day intraday use, security-class identity, historical F80 membership, owner attribution, discretion, or exchange execution is inferred. No prices/returns, event study, alpha, OOS, bootstrap, LOO or holdout. No signal or production change, no paid data. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.

The live job is gated behind passing offline tests and an explicit commit message. A metadata-only artifact is uploaded even on partial failure; nonresponses are not silently dropped.
