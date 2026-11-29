# Phase 718 — live rerun diagnostic note (2026-11-29)

## Why the first live sample was inconclusive

The first live attempt selected 170 accessions and completed the workflow, but it produced 0/170 parsed ownership XML documents. Artifact inspection showed 169 failures at the XML-extraction stage and one transient HTTP 504. The 169 cases were not HTTP 404s: complete-submission retrieval had returned a body, but the XML extractor could not find `ownershipDocument`.

Code review identified a reproducible transport-layer defect: the client explicitly requested `gzip, deflate` but treated the encoded response bytes as decoded SGML. Python `urllib` does not automatically decompress those bodies. This made valid compressed SEC complete-submission files appear to contain no XML.

## Correction

- Added explicit gzip, zlib-deflate, and raw-deflate decoding.
- Added wire/decoded byte counts, hashes, content encoding/type, and marker-only parse diagnostics; no submission body or personal filing text is persisted.
- Increased retry attempts for transient HTTP/network errors.
- Added unit tests for identity, gzip, zlib-deflate, raw-deflate, and unsupported content encodings.
- Offline Phase 713–718 regression passed 73/73 on commit `3087f8d33899f753c2f21f3db5f1ca233f293b9e`.

## Rerun gate

The next live run repeats the same deterministic 170-accession sample only after the prior attempt has completed. Success requires primary XML retrieval/parsing, exact issuer/owner/transaction/footnote reconciliation, and a clean artifact validation. A retrieval success without XML reconciliation is not a pass.

This is source-adjudication work only. It does not establish transaction venue, intent, alpha, or first-public availability. No raw submissions, XML, footnote/remarks text, or reporting-owner names are committed. No signal, OOS test, bootstrap/LOO, or holdout use is authorized by this phase. `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen; data spend USD 0.
