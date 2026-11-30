# Smart Money Research addendum — Phase 725 (2026-11-29)

Phase 725 completed XML-level adjudication of all seven original Form 4 / candidate Form 4/A pairs from Phase 724.

- 14/14 original/candidate XML documents validated; all original hashes matched Phase 722 and all candidate Form 4/A acceptance headers passed.
- 17 future-dated P/A rows existed across the seven pairs. Sixteen matched one-to-one on all non-date fields, and every candidate replacement date was on/before the original filing date. None of the 16 remained future-dated relative to the original filing.
- Five pairs had complete P/A row-set equality with transactionDate as the only changed field; one was a partial date-correction match; one 2020 pair had no economic-row match.
- Four of seven candidates contained explicit transaction-date correction language in remarks/referenced footnotes; all seven had some correction/error/amendment language flags. Text flags are heuristic, not legal conclusions.
- Candidate Form 4/A acceptance occurred 1–206 calendar days after the original Form 4 filing. Corrected information must be available only from the Form 4/A acceptance clock, not backdated.
- The seven pairs cover 17 of the 25 Phase 722 anomalies. Sixteen are high-confidence date-correction candidates; nine of the 25 remain unresolved (one unmatched in the seven pairs plus eight rows outside the seven pairs).

The 16 candidate corrections remain a separate adjudication layer; raw SEC rows are preserved. No authoritative prior-accession pointer was found, so the lineage inference is based on issuer, exact owner set, period and row fingerprints. No signals or model features were created.

Live run 46326086038, artifact 15335572298; 148 offline tests passed. No alpha/OOS/bootstrap/LOO/holdout, no production change, no data spend. F80_TOP20_PARTIAL50_BASELINE_C20 remains frozen.

Next: investigate the remaining nine rows, preserve original and amendment knowledge clocks, then complete effective-dated security identity and historical F80 membership before any predictive test.
