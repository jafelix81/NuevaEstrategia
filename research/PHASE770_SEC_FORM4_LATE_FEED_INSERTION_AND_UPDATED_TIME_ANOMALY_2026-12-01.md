# Phase 770 — SEC Form 4 late-feed insertion and updated-time anomaly

Audit date: 2026-12-01  
Status: `PASS_LATE_FEED_INSERTION_CONFIRMED_UNBOUNDED`  
Scope: accession `0001628280-26-076297`; compare the completed Form 4 polls `46529394489` and `46640917600`.

## Finding

The accession was absent from the prior successful watermark-bounded Form 4 poll, but appeared in the next successful poll with a feed-updated timestamp that predates the prior poll's end. The existing gate correctly retained it as unbounded rather than backdating it.

- Prior poll `46529394489`: 2026-11-30 22:40:35–22:41:07 UTC; feed 4 poll succeeded, prior watermark found, 21 pages observed, 847 accession-observation rows. The target accession is absent from every prior-poll accession observation.
- Prior page offset 500: 100 raw entries, 53 parsed accession occurrences, SHA-256 `41368cbbbfcfa832b535ade30bbf23229968de959d4df61a9a9571e64200a9f2`, received 22:40:39 UTC.
- Current poll `46640917600`: 2026-12-01 11:54:36–11:54:46 UTC; feed 4 poll succeeded, prior watermark found, six pages observed. The target appears at offset 500, first received 11:54:39 UTC.
- Current page offset 500: 100 raw entries, 47 parsed accession occurrences, SHA-256 `904d965b1cdbb1810c9f9945b69dabad43bd5a51ed779682f405092eea51bb48`.
- The target's Atom `updated` value is 2026-11-30 22:40:32 UTC: 35 seconds before the prior poll ended. It is 13h14m07s before our first receipt. The first receipt is 13h13m32s after the prior poll ended.

The append-only event ledger has 4,396 canonical events: 4,360 `BOUNDED_METADATA_ONLY`, 35 `INITIAL_BASELINE_NO_LOWER_BOUND`, and exactly one `FEED_TIMESTAMP_NOT_AFTER_PREVIOUS_POLL`—this accession.

## Entity and payload scope

The current poll produced two entity observations for this accession: reporting owner CIK `0002062727` and issuer CIK `0001831097`. These are distinct roles for one accession, not duplicate transaction events. The capture did not download the filing XML or transaction details. No transaction semantics are adjudicated in this phase.

## Disposition

- Preserve the event and both entity observations append-only.
- Keep `first_seen_interval_lower_bound_utc` blank and `first_seen_interval_upper_bound_utc` at 2026-12-01 11:54:39 UTC.
- Keep `FEED_TIMESTAMP_NOT_AFTER_PREVIOUS_POLL`; do not replace the feed timestamp with an assumed public-availability time.
- `public_availability_certified=false`, `research_observation_eligible=false`, `signal_eligible=false`.
- No manual poll, backdating, row deletion, deduplication, production change, or paid data purchase.

## Interpretation and limitation

The evidence confirms late appearance in the captured Atom-feed observation sequence relative to the prior successful poll. It is consistent with delayed feed visibility or pagination/snapshot drift, but does not identify which mechanism caused the insertion or the exact moment the accession became publicly accessible. Page hashes differ, while raw Atom page bodies are not retained; the accession-level observation ledger is sufficient to prove prior absence and later presence, but not to reconstruct the feed's internal change history.

The prior poll was watermark-bounded, not a claim that the entire SEC filing system was snapshotted. Absence from that feed poll does not prove that the filing's direct EDGAR index page was unavailable. Accordingly, the prior poll end is **not** promoted to a public-availability lower bound. The existing fail-closed disposition remains correct.

## Reproducibility

- Prior poll artifact: run [46529394489](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46529394489), artifact 15431175831.
- Current poll artifact: run [46640917600](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46640917600), artifact 15484448441.
- Current canonical event: `research/data/sec_form4_first_seen/events.csv`.
- Accession observations: `research/data/sec_form4_first_seen/accession_observations.csv`.
- Feed page observations: `research/data/sec_form4_first_seen/feed_observations.csv`.
- Entity observations: `research/data/sec_form4_first_seen/entity_observations.csv`.

## Next gate

Continue scheduled capture and preserve the fail-closed timestamp rule. Monitor for additional accessions whose feed-updated time predates the prior successful poll end; compare prior/current accession-level page offsets and observation order before any adjudication. Do not create a signal or infer an exact public timestamp from Atom `updated` alone.

