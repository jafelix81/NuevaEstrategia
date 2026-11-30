# Phase 738 — SEC Series/Class primary-document identity audit

**Date:** 2026-11-30  
**Status:** COMPLETED; Phase 739 supersedes the initial text-match aggregation with exact submitted-document selection.

## Result

- The corrected live run retrieved all 11 bounded accessions and matched all 11 accession headers to the expected accession.
- The parser was corrected to support the actual SEC tags OWNER-CIK and CLASS-CONTRACT-TICKER-SYMBOL, and to fall back to the accession .hdr.sgml file when the HTML index-header endpoint returned HTTP 404.
- The first live attempt (Run 46390141443) exposed the 404/tag-schema issue. Phase738B added the fallback and parser regression tests; the corrected live run (Run 46390628185) succeeded.
- The first primary-source crosswalk adjudication supported IEFA Class C000119715 → Series S000038930 and IXUS Class C000119716 → Series S000038931.

## Important refinement

The Phase 738 manifest's initial text-match aggregation included SEC index pages as well as submitted filing documents. It must not be interpreted as a primary-document-only match. Phase 739 fixes this by selecting exact submitted-document filenames from each accession's index.json and excluding index pages from submitted-document matches.

## GitHub

- PR #303 merged; PR #304 merged with the SEC header-schema correction.
- Corrected live run: https://github.com/jafelix81/NuevaEstrategia/actions/runs/46390628185
- Phase 738 artifact: https://github.com/jafelix81/NuevaEstrategia/actions/runs/46390628185/artifacts/15363814091
- Final exact-document evidence and crosswalk overlay: see [Phase 739 report](PHASE739_SEC_PRIMARY_DOCUMENT_EVIDENCE_SEPARATION_2026-11-30.md).

No prices, returns, holdings or event-study data were accessed. No first-seen time, ticker-effective date or historical F80 membership was inferred. No signal or production change.
