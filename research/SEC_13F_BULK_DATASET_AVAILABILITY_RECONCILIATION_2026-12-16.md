# SEC 13F bulk-dataset availability reconciliation — 2026-12-16

## Finding

A fresh check of the SEC's official Form 13F Data Sets page on 2026-12-16 shows a downloadable **2026 September–October–November Form 13F dataset (104.09 MB)**. The SEC page says the datasets are updated quarterly and includes filings after 5:30 p.m. ET on the last business day of a quarter in the subsequent quarterly posting. The page was last reviewed/updated November 30, 2026.

The SEC DERA Data Library independently lists the Form 13F dataset as last updated **December 14, 2026**. This is consistent with a current official bulk dataset being available, but does not itself prove the exact first-public timestamp of every row or that the project's own accession/holdings ledger has ingested it.

A third-party status page, The 13F, still said on December 15 that Q3 2026 was waiting for the SEC quarterly dataset. That status conflicts with the SEC's current public catalogue and should not be treated as authoritative for SEC publication status. The official SEC source takes precedence.

## Project implications

1. This is a concrete no-cost official source route for closing the current 13F holdings-ingestion gap. It is materially different from merely polling the Atom metadata feeds.
2. Next bounded task: inspect the official ZIP's schema, accession coverage, report-period coverage, row counts, raw/as-filed preservation, and amendment handling; hash the downloaded archive and every derived manifest. Join by accession to the existing filing/acceptance ledger, retaining first-seen/publication bounds separately. Do not infer row-level first-public time from the dataset's latest-updated date.
3. Reconcile the bulk dataset against the existing 61-filing/86-event cohort and Phase 768/771/772 lineage. Preserve all existing seven quarantines and do not deduplicate, repair CUSIPs, or promote off-list rows.
4. Dataset coverage does not solve the Official List first-public clock, late-amendment list-clock ambiguity, holdings identity, stock price PIT, delisted terminal returns, or signal eligibility. It does not justify an alpha test by itself.

## Current execution evidence

The latest directly inspected internal SEC 13F capture is run [49732084820](https://github.com/jafelix81/NuevaEstrategia/actions/runs/49732084820), on main commit `7128fd8506ffe324856163b23c6bff9aa1a7d1c7`. Both offline-regression and live-capture jobs completed successfully; the artifact `16969315003` is unexpired and its SHA-256 matches the upload log. That workflow is an Atom first-seen metadata poll, not a holdings download: its scheduled summary reports zero holdings rows downloaded and zero research/signal-eligible observations. Do not mistake its success for holdings ingestion.

The latest inspected Form 4 run [49730847551](https://github.com/jafelix81/NuevaEstrategia/actions/runs/49730847551) also completed both jobs successfully; 92 offline tests passed and artifact `16967793679` is unexpired with matching SHA-256.

## Sources checked 2026-12-16

- SEC Form 13F Data Sets: https://www.sec.gov/data-research/sec-markets-data/form-13f-data-sets
- SEC DERA Data Library (Form 13F last updated December 14, 2026): https://www.sec.gov/about/divisions-offices/division-economic-risk-analysis/dera-data-library
- Conflicting third-party processing status, The 13F (checked December 15, 2026): https://the13f.com/status.html

## Disposition

**ADMIT as an official source candidate for a bounded ingestion/coverage reconciliation, not as a PIT signal source.** No dataset was downloaded in this audit, no workflow was dispatched, no paid source was used, no production/strategy change was made, and no progress score is changed. Short Flow was not run or duplicated.
