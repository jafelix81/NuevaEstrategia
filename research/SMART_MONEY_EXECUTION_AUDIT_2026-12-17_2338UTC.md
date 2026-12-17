# Smart Money Research execution audit — 2026-12-17 23:38 UTC

## Coordination and current repository evidence

- Read `research/SMART_MONEY_RESEARCH_CONTROL_CENTER.md` first, then `research/SMART_MONEY_RESEARCH_CROSS_CHAT_AUDIT_2026-12-01.md`.
- Re-read the current Phase 786 report, parser, tests and workflow on `phase786-sec-companyfacts-pit-feasibility`.
- PR [#349](https://github.com/jafelix81/NuevaEstrategia/pull/349) remains open and Draft. Current comparison against `main`: **8 commits ahead / 3 behind; diverged**. Do not merge based on the previous 8/0 snapshot.
- Exact tested head `8fd2021675a19081911e487794d2df413b29f979): push run [50175451927](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50175451927) and pull_request run [50175459724](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50175459724) are completed/successful. Each has one successful `offline-tests` job; both logs show 8/8 tests. Neither run produced artifacts.
- The available GitHub connector exposes commit-specific run lookup and job/artifact inspection, but not a repository-wide latest-run/active-queue inventory. Therefore this audit does **not** claim a fresh exhaustive Actions status or assert that no unrelated workflow is active. No workflow was dispatched and Short Flow was not run or duplicated.
- PR #349 code currently has no automated historical-submissions-file resolver; `accession_acceptance_index` reads only `filings.recent`. The parser otherwise enforces exact accession, timezone-aware acceptance clock, form/date consistency, preserves amendment accessions separately, and quarantines missing/conflicting metadata. The immutable snapshot helper retains response headers, receipt time and digest.
- The snapshot helper's exclusive-create behavior prevents silent overwrite, but a failure between creating the raw and metadata files can leave a one-sided snapshot pair; this is a minor robustness issue to cover before any live evidence capture.
- No SEC live request or raw payload was captured. No operator contact/User-Agent was supplied in this run. Do not invent one. No historical filings JSON was fetched, no issuer/security identity mapping was established, and no broad cross-sectional coverage claim is justified.
- SEC's official EDGAR API documentation, checked this run, confirms data.sec.gov submissions and XBRL APIs are public/no-key and updated as filings are disseminated; the SEC also says submissions typically update in under a second and XBRL APIs in under a minute, with longer delays possible. This does not prove exact first-consumer/public-market availability for each fact. See [SEC EDGAR APIs](https://www.sec.gov/search-filings/edgar-application-programming-interfaces) (last reviewed April 8, 2025) and [SEC access guidance](https://www.sec.gov/search-filings/edgar-search-assistance/accessing-edgar-data).
- No new Form 4, Form 144 or 13F run was discoverable through the available commit-specific workflow lookup; prior evidence remains unchanged and is not represented as newly re-polled.

## Disposition

- Phase 786 remains a parser/source-feasibility scaffold only. No panel admission, feature selection, backtest, return calculation, alpha, net economics or independent OOS result.
- Global maturity remains **15.0%**. Statistical edge, net economic edge and independent chronological OOS gates remain zero.
- Phase 499 remains the controlling MOM120 rejection; Phase 426 is not a fresh holdout; F80 remains optional.
- Next useful bounded step: reconcile/rebase PR #349 onto current `main`, add safe historical-submissions resolution and crash-safe paired snapshot handling, then validate the exact new head. A live SEC sample still requires an explicitly authorized contact string. Do not expand to a full universe or calculate returns until historical issuer/security identity and cross-sectional coverage are demonstrated.
- No paid data, vendor contact, account/key, production, capital, strategy or portfolio changes.
