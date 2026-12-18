# Smart Money execution audit — 2026-12-18 20:38 UTC

## Phase 787 status
No new completed outcome is available. The frozen prospective experiment still has one signal (entry 2026-12-18 close; scheduled exit 2026-12-21 close); no return label, inference, cost estimate or alpha conclusion can yet be calculated. Do not duplicate the post-close capture: the nightly workflow is already on main and the current check is before the next scheduled post-close collection window.

## GitHub verification
- PR #350 is merged; branch `phase787-etfiq-equity-flow-breadth-oos` is the Phase 787 branch.
- Run 50367601677: both offline-regression and live-capture jobs succeeded; artifact 17256899600 is present and unexpired.
- Run 50368086836: both jobs succeeded; offline suite 17/17, live capture and append-only sanitized commit succeeded; duplicate signal suppression was exercised; artifact 17257852946 is present and unexpired.
- Main-branch source runs 50369546674 (SEC 13F first-seen) and 50369900858 (Form 144/Form 4) had both offline and live jobs succeed. These are metadata/source work, not economic evidence. Artifacts are present and unexpired.
- The available GitHub connector does not provide a repository-wide latest-runs/active-run inventory. No claim is made that all workflows were enumerated.

## Fresh public ETFIQ cross-check
ETFIQ's public Daily ETF Flows report, as of 2026-12-16, says it tracked 3,173 funds with daily data and lists 1,044 Stocks funds. The Phase 787 captured file was recorded as 1,063 Stocks-category rows, of which 1,031 passed row validation. Thus the capture's row count is 19 above the public category count, while its valid count is 13 below it. These may reflect different inclusion/eligibility definitions, but that has not been demonstrated. Keep the distinction explicit; do not silently reconcile, impute, or alter the preregistered signal from this comparison.
- ETFIQ daily report: https://etfiq.com/flows/daily/ (data as of Dec 16, 2026).
- ETFIQ methodology: https://etfiq.com/methodology/flows (daily flow derives from share-count changes and prior NAV; source coverage and estimated/held observations have explicit handling).
- ETFIQ open-data index: https://etfiq.com/data/ (current files as of Dec 17, 2026; rebuilt each trading night).

## Decision
No parameter change, no new signal, no return test, no promotion and no progress-score change. Before relying on ETF breadth counts beyond the frozen signal, reconcile the raw captured row set against the public report's category definition and the data index, retaining the exact as-of snapshot and first-receipt clock. The one-signal/zero-outcome limitation remains controlling. Phase 499 MOM120 rejection remains unchanged; Phase 426 is not a fresh holdout; F80 remains optional. No paid data or vendor contact.
