# Smart Money Research execution audit — 2026-12-19 16:38 UTC

## Control and Actions
Read `research/SMART_MONEY_RESEARCH_CONTROL_CENTER.md` first and the 2026-12-01 cross-chat audit second. Global maturity remains **15.0%**; no evidence gate changed. Phase 499 remains the controlling MOM120 rejection; Phase 426 is not a fresh holdout; F80 remains optional.

The latest 30 repository Actions runs were inspected (9,601 total). Repository-wide `in_progress` and `queued` queries both returned **0**. Newest run is coordinator dry-run [50506856349](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50506856349), event `schedule`, completed successfully at 15:46:59 UTC. Its sole job 155842234470 succeeded; the decoded log confirms observational-only mode, zero other active/queued runs, zero research workflows dispatched, zero vendor/data requests and zero production/strategy changes. It uploaded no artifact.

Relevant recent runs were rechecked:
- Phase 787 [50454912145](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50454912145): both offline-regression and live-capture jobs succeeded. Artifact [17295954000](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50454912145/artifacts/17295954000) is unexpired (539,524 bytes; SHA-256 `871a59434100cc39d69406e79959454aebd4b9ce6cacd986acf71a2924651b3a`). The live log records one signal, zero completed outcomes, flow as-of 2026-12-16 at age two XNYS sessions, TRI through 2026-12-17, 1,031 valid stock ETF rows and positive-flow breadth 0.20368574199806014. The new observation is correctly ineligible for stale flow. The sole eligible Dec. 18 close / Dec. 21 close observation remains SH vs SH; outcome is not yet available at this cutoff.
- SEC 13F [50432982800](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50432982800): both jobs succeeded; artifact 17286553292 unexpired. The live log confirms all feed continuity gates passed; no new holdings were downloaded.
- CFTC TFF [50425035326](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50425035326): capture job succeeded; artifact 17283801242 unexpired.
- Form 4 [50419382372](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50419382372): both jobs succeeded; artifact 17280757220 unexpired.
- Form 144 [50500420870](https://github.com/jafelix81/NuevaEstrategia/actions/runs/50500420870): both jobs succeeded; seven artifacts remain unexpired. Its 50 feed-observation rows yielded zero new accessions and zero new parsed detail rows; 13,457 sale events reconcile, but public availability certified and signal-eligible accessions remain zero.

The first 100 branches, first 100 artifacts and first 100 open PRs were inspected; these are partial inventories. Current open PR first page is led by #349 (CompanyFacts), #348 (Market History), #342 (ETFIQ pilot), and #339–#341 (independent-alpha lab), all draft/unmerged. No branch or PR was changed. No Short Flow evidence was newly verified or integrated.

## ETFIQ public-source clarification
Fresh web search on this run confirms the latest daily edition remains **2026-12-17**: +$44.1bn across 3,534 funds. The homepage's Stocks figure (+$40.3bn, 1,111 funds) is the **one-day** asset-class view. The weekly page's Stocks figure (+$62.5bn, 999 funds) is the **one-week** category view. The different category counts/totals are therefore different window-specific coverage, not evidence by themselves of an unresolved same-window contradiction. Do not compare them as if they were the same population. This clarifies the prior audits' apparent homepage-versus-weekly discrepancy; row-level coverage still must be reconciled against the collector's 1,063 raw / 1,031 valid rows before admitting a feature.

The official one-day report excludes 185 funds whose Dec. 17 count spans two sessions (+$7.8bn); including them produces the weekly page's +$51.9bn daily series, which is not the clean one-session total. Six extreme fund-days remain held pending a second share-count reading. Weekly total is +$83.6bn across 3,620 funds. ETFIQ methodology describes flows from changes in shares outstanding and NAV; these data do not identify beneficial buyers/sellers or measure returns. No public values were manually injected into Phase 787.

Sources:
- https://etfiq.com/flows/daily/2026-12-17/
- https://etfiq.com/flows/
- https://etfiq.com/methodology/flows
- https://etfiq.com/

## Conclusion
No new alpha, completed Phase 787 outcome, net economic result, independent chronological OOS validation or verified Short Flow finding. The only substantive clarification is that the previously cited homepage/weekly ETFIQ Stocks difference is due to 1-day versus 1-week windows; the collector-to-public row coverage question remains open. Global maturity stays **15.0%**. No paid data, vendor contact, manual dispatch, strategy, exposure, production or capital change.
