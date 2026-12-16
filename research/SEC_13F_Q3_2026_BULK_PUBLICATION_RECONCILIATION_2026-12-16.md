# SEC 13F Q3 2026 bulk-publication reconciliation — 2026-12-16

## Finding

The SEC's official Form 13F Data Sets page currently lists the **2026 September–October–November** ZIP (104.09 MB), with coverage through November 2026 and page review date **2026-11-30**. The SEC DERA Data Library independently says Form 13F was last updated **2026-12-14**. The 13F third-quarter filing deadline was **2026-11-16**. These primary-source facts supersede the stale third-party status page that still says Q3 is waiting for the SEC dataset.

Sources:
- SEC Form 13F Data Sets: https://www.sec.gov/data-research/sec-markets-data/form-13f-data-sets
- SEC DERA Data Library: https://www.sec.gov/about/divisions-offices/division-economic-risk-analysis/dera-data-library
- SEC Form 13F FAQ / 2026 deadlines: https://www.sec.gov/rules-regulations/staff-guidance/frequently-asked-questions-about-form-13f
- Conflicting third-party status checked 2026-12-16: https://the13f.com/status.html

## Interpretation and PIT limits

The ZIP title describes the SEC's quarterly **filing/data publication window** (September–November), not a guarantee that every row represents a September 30 portfolio. Holdings report periods, filing acceptance timestamps, amendments, and the exact first-public time must remain separate fields. For any Q3 signal, the report date alone is not a knowledge timestamp; a conservative event clock must use the specific filing's EDGAR acceptance/public dissemination evidence and the project's own first-seen receipt bound. Amendments must remain separate vintages, never silently overwrite originals.

The SEC page says the dataset is extracted from structured EDGAR XML and presented as filed, but warns that it may omit metadata and contain extraction/compilation errors. It is a research convenience, not a substitute for the filing itself.

## Download / reconciliation status

A direct download of the listed 104.09 MB ZIP was attempted in this run but the available runtime could not retrieve the SEC archive. Therefore:
- archive bytes, SHA-256, member filenames, row counts, accession coverage, and schema were **not** independently verified here;
- no holdings were ingested and no existing Phase 768/771/772 records were reconciled against this archive;
- the SEC page's availability is admitted as a source-feasibility fact only, not as completion of the 13F lineage or PIT gate.

Next bounded action: retrieve the exact SEC ZIP in an environment with successful SEC access, record immutable archive SHA-256 and member manifest, then reconcile accession-level coverage and original/amendment lineage against the existing ledger before any use in a signal.

No paid data, account, API key, vendor contact, workflow dispatch, strategy/production change, or Short Flow work was performed.
