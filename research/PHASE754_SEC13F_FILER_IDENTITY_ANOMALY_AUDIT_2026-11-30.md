# Phase 754 — SEC 13F filer-identity anomaly audit

**Date:** 2026-11-30  
**Disposition:** accession-prefix equality is not a valid filer-identity rule. Preserve the SEC filing-path CIK as an unverified feed field until primary-document confirmation; do not infer filer CIK from the first ten accession digits.

## Scope

Audited the 15 canonical metadata observations emitted by Phase 614 run [46531580233](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46531580233): 13 Form 13F-HR and 2 Form 13F-HR/A records, all first observed in the 2026-11-30 poll. The original poll completed all four feeds successfully; it did not download filing XML/text or holdings rows. Its 15 records are metadata observations only, not 15 independent managers or portfolios.

## Metadata reconciliation

- 15/15 canonical observations retained from the successful bounded poll.
- 14/15 SEC filing-path CIKs equal the first ten digits of the accession.
- 1/15 differs: accession prefix `0001580642`, filing path CIK `0001861796`.
- The discrepant accession is `0001580642-26-007949`, filed as Form 13F-HR on 2026-11-30. The SEC primary document identifies filer CIK `0001861796`, filing manager NewEdge Wealth, LLC, and report period 2026-09-30. This independently confirms that the path CIK is the filer identity in this case, while the accession prefix is not.
- The official SEC entity page independently identifies NewEdge Wealth, LLC as CIK 0001861796.

Primary-source references:
- SEC original 13F primary document: https://www.sec.gov/Archives/edgar/data/1861796/000158064226007949/primary_doc.xml
- SEC EDGAR entity page: https://www.sec.gov/edgar/browse/?CIK=0001861796

## Repeated filer observations

The 13 original 13F-HR records include seven accessions with the same filing-path CIK, `0002164859`, on the same filing date. This is not enough to classify them as duplicates, separate portfolios, separate managers, or amendments. Their original cover pages and information tables must be reconciled before counting independent manager-quarter observations. The two 13F-HR/A records must likewise be linked to their parent report period and amendment type before any holdings delta is computed.

Across all 15 observations there are nine distinct filing-path CIK values. This is a metadata-level count only; it is not a verified count of independent institutional managers.

## Methodological decision

1. Never derive manager CIK from accession prefix alone.
2. Preserve three separate identifiers: accession, SEC archive path CIK, and primary-document filer CIK.
3. Verify primary-document filer CIK against the EDGAR header and cover page before promoting manager identity.
4. Resolve the seven same-path-CIK 13F-HR records by report period, filing-manager name, 13F file number, report type, and any other included manager fields.
5. Link each 13F-HR/A to its parent report; do not treat amendments as independent portfolios or infer position changes from amendment presence.
6. Keep feed `updated`, poll first-seen interval, acceptance datetime, and first public availability as separate clocks.
7. No holding or security rows are admitted until original filing XML and information-table files are hash-pinned and parsed with schema/value reconciliation.

## Decision and limits

**GO:** a narrowly scoped primary-document identity audit for the 15 recent observations.  
**NO-GO:** institutional flow features, portfolio-change signals, or any return test.

No filing XML or holdings rows were downloaded by the Phase 614 workflow; this phase used the SEC primary document for the single CIK-prefix anomaly and existing feed metadata for the 15-record denominator. The other 14 records remain unverified at primary-document level. No security mapping, historical F80 membership, public-availability certification, price/return data, event study, OOS, bootstrap, LOO, or holdout test was performed. No signal was promoted, no paid data was acquired, and no production or portfolio setting changed. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen.

## Reproduction inputs

- Phase 614 run: https://github.com/jafelix81/NuevaEstrategia/actions/runs/46531580233
- Phase 614 artifact: 15431922370 (poll summary only; 864-byte ZIP)
- Repository metadata: `research/data/sec_13f_first_seen/accession_observations.csv`
- Primary-source anomaly: accession `0001580642-26-007949`, SEC archive path CIK `1861796`, filer CIK `1861796`.
