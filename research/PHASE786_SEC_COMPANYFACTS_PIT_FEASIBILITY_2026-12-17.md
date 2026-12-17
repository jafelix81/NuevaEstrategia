# Phase 786 — SEC CompanyFacts accession-clock feasibility pilot

**Date:** 2026-12-17  
**Disposition:** bounded parser/snapshot pilot proposed for review; no source admission, no signal, no backtest.

## Rationale

The latest master audit identified SEC CompanyFacts as a no-key fundamentals route with accession-linked observations. SEC's official API documentation says CompanyFacts aggregates non-custom taxonomies for facts applying to the entire filing entity; it does not provide every company-specific extension or all segment/footnote detail. The official submissions API exposes filing history, and SEC says these JSON APIs update as filings are disseminated. See [SEC EDGAR APIs](https://www.sec.gov/search-filings/edgar-application-programming-interfaces).

## Implementation boundary

This pilot adds:
- Exact accession-to-acceptance-time indexing from the SEC submissions `filings.recent` columns.
- Strict timezone validation; no localization of naive timestamps and no fallback to period end or filing date.
- Fact-to-submission checks on accession, form and filing date.
- Separate preservation of original and amended accession vintages; no overwrite/latest-value selection.
- Explicit quarantine for facts without a matching acceptance clock or with metadata conflicts.
- Immutable raw-byte snapshot naming by SHA-256, response headers and receipt time, with exclusive-create overwrite protection.
- A sequential, identified SEC fetch helper restricted to `data.sec.gov`; it requires an operator-supplied User-Agent/contact and performs no parallel fan-out.

## Limits / unresolved gates

- This is not yet a live capture. The SEC client must be run only with an actual operator contact in the User-Agent; no identity or email is invented by this change.
- `filings.recent` is bounded (at least one year or 1,000 most recent filings); older accession metadata may require the referenced historical submissions JSON files. The current helper does not fetch those files automatically.
- CompanyFacts omits custom taxonomy extensions and facts that do not apply to the filing entity as a whole.
- Accession acceptance time is a conservative EDGAR dissemination clock, not proof of when a market participant first consumed a fact; trading-session mapping and a buffer policy remain to be specified.
- CIK is an issuer identifier, not a security identifier. Effective-dated CIK-to-security/listing history, delisted issuer coverage, ticker/class identity and cross-sectional coverage remain untested.
- No economic feature is selected. Do not treat accounting period end or filing date as the knowledge time.

## Validation

The deterministic offline suite covers exact accession clocks, timezone rejection, form/date mismatches, missing acceptance quarantine, amendment-vintage preservation and immutable snapshots. Passing it validates parser controls only. It does not validate live endpoint compatibility, cross-sectional coverage, PIT security identity, alpha, net returns or independent OOS.

## Decision

Keep global maturity at **15.0%**. This is a bounded source-feasibility scaffold, not a material change to any statistical/economic evidence gate. Do not merge or promote until current-head CI passes and a separately reviewed live, small-cohort capture confirms real SEC payload compatibility and historical submissions coverage. No paid data, vendor contact, account/key, strategy or production change.
