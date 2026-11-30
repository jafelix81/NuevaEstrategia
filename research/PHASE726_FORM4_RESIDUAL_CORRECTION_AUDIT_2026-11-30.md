# Phase 726 — SEC Form 4/A residual anomaly cross-code and footnote-context audit

**Status:** COMPLETE — live primary-source audit passed; all 38 candidate filings were retrieved and adjudicated.

## Scope

Phase 725 resolved 16 of the 17 future-dated P/A rows covered by seven same-owner/same-period Form 4/Form 4/A pairs. Nine rows remain unresolved: the unmatched 2020 row in that seven-pair set plus eight rows in target filings without a relevant same-owner/same-period correction candidate.

Phase 726 freezes a deterministic residual sample comprising:

- 9 original Form 4 target filings containing 9 remaining future-dated P/A rows.
- 38 later issuer-level Form 4/A candidate filings from the Phase 724 submissions-history census.
- One candidate that failed retrieval/parsing in Phase 724 is explicitly retained for retry.
- One target has no later Form 4/A candidate in the Phase 724 issuer-history search.

Source lineage:
- Phase 722 target manifest: research/phase722_form4_after_filing_date_target_manifest_2026-11-29.json
- Phase 724 live run 46325369769, artifact 15335806953, ZIP digest sha256:fb6ed2ec84f2e7743064e88822d3c5b9054dcc7817d93a865fcfebcfde1a5715
- Phase 725 live run 46326086038, artifact 15335572298

## Method

The live audit will:

1. Re-fetch all nine original Form 4 submissions and require their XML SHA-256 hashes, issuer CIK, reporting-owner node count, period of report and future P/A row count to match the frozen target manifest.
2. Re-fetch all 38 later Form 4/A candidates and validate accession, filing date, acceptance header, form type and issuer.
3. Compare each anomalous original P/A row against all non-derivative transaction rows in every candidate amendment, not only candidate P/A rows.
4. Use two match layers:
   - Strict non-date fingerprint: transaction code, acquired/disposed code, security title, shares, price and ownership.
   - Relaxed economic fingerprint: security title, shares and price, to detect possible corrected transaction code, acquired/disposed or ownership fields.
5. Reject ambiguous duplicate matches as proof. Flag any cross-code/ownership match for manual review.
6. Inspect remarks and footnotes referenced by matched candidate rows, while storing only boolean context flags and counts.
7. Preserve each candidate Form 4/A acceptance timestamp as the first verified knowledge time for its correction. Never backdate corrected facts to the original filing or reported transaction date.

Numeric values are normalized to two decimals using half-up rounding, consistent with the prior primary-source reconciliation convention. A relaxed match is only a candidate link; it is not proof of transaction identity, legal correction, execution or informed intent.

## Validation and execution

- GitHub Actions run 46327207840: offline regression passed 162 tests; the live job failed before any SEC request because `SEC_USER_AGENT` was empty.
- Root cause was a Phase 726 transport inconsistency: it read the secret directly, whereas the established Phase 616/635/662 resolver prefers a valid secret and otherwise reuses the already-declared Phase 401 project contact.
- Phase 726 now calls that shared resolver. It validates a descriptive contact-bearing value, never prints or persists it, and fails closed before network access if both the secret and shared project contact are invalid. No contact string was copied into Phase 726 source.
- Run 46327842744 passed the code-only regression (163 tests). Run 46327854180 passed **166 tests**, including three new cases for empty-secret fallback, valid-secret precedence and fail-closed behavior when both sources are invalid. The live job was skipped on these non-`[run-live]` commits.
- Live run [46327949437](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46327949437) completed: all nine original XML hashes matched; 37/38 candidate filings were retrieved; the 37 retrieved candidates had zero strict non-date matches and zero relaxed economic matches. One candidate failed at its previously known retrieval point.
- The failed accession `0001415889-23-004868` is not an amendment of the target issuer. Its official SEC filing index identifies issuer CIK `0001380936`, while its target filing issuer is CIK `0001864208`; it entered the candidate set because it appeared in the reporting owner's submission history. See the [SEC filing index](https://www.sec.gov/Archives/edgar/data/1380936/000141588923004868/0001415889-23-004868-index.htm).
- The candidate manifest records the primary-source issuer CIK and URL. The final live run retrieved the document using its actual issuer CIK, verified the mismatch, and recorded it as `CROSS_ISSUER_CANDIDATE_EXCLUDED` rather than a failed same-issuer amendment.
- The shared SEC User-Agent fallback worked: the Actions secret remained empty, but the established Phase 401 project contact was accepted by the shared resolver. No human configuration was required.

## Final result

Final live run [46328307471](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46328307471) completed successfully; metadata-only artifact [15337510862](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46328307471/artifacts/15337510862) was downloaded and independently inspected.

| Audit metric | Result |
|---|---:|
| Original Form 4 filings re-fetched and XML hashes matched | 9/9 |
| Candidate Form 4/A documents retrieved | 38/38 |
| Same-issuer candidates reviewed | 37 |
| Cross-issuer owner-history candidates excluded | 1 |
| Strict non-date row matches among same-issuer candidates | 0 |
| Relaxed security/shares/price matches | 0 |
| Row-linked date-correction text | 0 |
| Targets with no later candidate in the frozen owner-history census | 1 |
| Residual future-dated P/A rows resolved | 0/9 |

The nine residual observations remain unresolved. The search found no row-level correction evidence among the 37 same-issuer candidates, but it does not prove that no other amendment exists outside the frozen owner-history candidate set, nor does it prove that the original transaction dates are erroneous. They remain quarantined and must not be treated as executed purchases.

## Research disposition

- The 16 Phase 725 high-confidence correction candidates remain a separate versioned layer; corrected facts are knowable only from their Form 4/A acceptance timestamps.
- No source row is overwritten or deleted.
- No reporting-owner identifiers/names, transaction dates, shares, prices, footnote IDs/text, remarks or raw XML are persisted.
- No signal or model feature is created or promoted.
- No returns, alpha, OOS, bootstrap/LOO or holdout test is run.
- No data is purchased; spend remains USD 0.
- F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.
