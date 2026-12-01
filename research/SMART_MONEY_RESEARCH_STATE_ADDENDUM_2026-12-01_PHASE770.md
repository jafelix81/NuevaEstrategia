# Smart Money Research State Addendum — Phase 770

Date: 2026-12-01  
Phase: 770 — SEC Form 4 late-feed insertion and updated-time anomaly  
Status: confirmed anomaly; retained unbounded; no signal.

## Evidence

- Prior completed poll: run [46529394489](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46529394489), 2026-11-30 22:40:35–22:41:07 UTC. Feed 4 succeeded, its prior watermark was found, and the poll covered 21 pages / 847 accession-observation rows. Accession `0001628280-26-076297` is absent from the entire prior-poll accession-observation set.
- Current completed poll: run [46640917600](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46640917600), 2026-12-01 11:54:36–11:54:46 UTC. The accession appears at feed page offset 500, first received 11:54:39 UTC.
- Atom `updated`: 2026-11-30 22:40:32 UTC, 35 seconds before the prior poll ended. The timestamp is 13h14m07s before first receipt; first receipt is 13h13m32s after the prior poll ended.
- Page offset 500 changed between polls: prior SHA-256 `41368cbbbfcfa832b535ade30bbf23229968de959d4df61a9a9571e64200a9f2` (53 parsed accession occurrences) versus current `904d965b1cdbb1810c9f9945b69dabad43bd5a51ed779682f405092eea51bb48` (47 parsed accession occurrences).
- The current poll recorded two entity observations for one accession: reporting owner CIK 0002062727 and issuer CIK 0001831097. No Form 4 XML or transaction details were downloaded.
- The current 4,396-event ledger contains exactly one `FEED_TIMESTAMP_NOT_AFTER_PREVIOUS_POLL` event; 4,360 are bounded metadata-only and 35 are initial baselines without a lower bound.

## Disposition

The existing fail-closed gate is correct. Preserve the accession with no interval lower bound, first-seen upper bound 2026-12-01 11:54:39 UTC, and status `FEED_TIMESTAMP_NOT_AFTER_PREVIOUS_POLL`. Public availability certified, research-observation eligible, and signal eligible all remain false. Do not backdate to the feed `updated` value or assume the previous poll end is a public-availability lower bound.

The prior poll was watermark-bounded, not a full snapshot of the entire EDGAR system. Its absence proves only that this Atom-feed poll did not observe the accession; it does not prove that the direct EDGAR filing index was unavailable. Page hashes and accession-level page observations are preserved, but raw Atom page bodies are not, so the exact insertion mechanism/time remains unknown. Delayed feed visibility and pagination/snapshot drift are both plausible; neither is established as the cause.

## Next gate

Continue scheduled capture and preserve the fail-closed rule. Monitor for repeat late insertions and compare accession-level page offsets/order across consecutive polls. No manual poll, transaction inference, signal, production change, or paid data purchase. Phase 770 is an evidence/clock audit only; global progress remains pending re-baseline.

## Repository evidence

- [Phase 770 report and JSON manifest — draft PR #337](https://github.com/jafelix81/NuevaEstrategia/pull/337)
- Prior poll artifact: 15431175831; current poll artifact: 15484448441.
