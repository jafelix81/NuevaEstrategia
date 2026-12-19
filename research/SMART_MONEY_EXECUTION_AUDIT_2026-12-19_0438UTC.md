# Smart Money Research execution audit — 2026-12-19 04:38 UTC

## Repository and Actions review

- Read the canonical Control Center first, then the required 2026-12-01 cross-chat audit.
- Inspected the latest 30 repository Actions runs (latest: Form 144 run 50433286861; repository total reported 9,595), repository-wide `in_progress` and `queued` queries (both zero), latest scheduled runs, the first 100 branches, first 100 open PRs, and first 100 repository artifacts. Collection results are capped; branch/PR/artifact inventories are not claimed exhaustive.
- No workflow was dispatched, no PR or branch was modified, and Short Flow was not duplicated.
- Latest Form 144 run **50433286861**: offline-regression and live-capture jobs both succeeded. It appended four bounded first-seen events; all four XML resolutions and four acceptance reconciliations succeeded, with zero unresolved acceptance joins. Public availability certified = 0; signal eligible = 0. Seven artifacts (including 17286594779, 17286917664, 17287138008, 17287257418, 17287386537, 17287421481 and 17287640339) are present and unexpired. The live job committed append-only state to main as d87680c.
- Latest 13F run **50432982800**: both jobs succeeded; four feed snapshots were successful. The live poll observed 33 candidate feed entries but no new accession in the actual feeds; no holdings were downloaded. Public availability, research-observation eligibility and signal eligibility remain zero. Artifact 17286553292 is present and unexpired.
- CFTC TFF run **50425035326**: prospective capture job succeeded; 17/17 offline tests passed. It appended four new first-seen report observations for report date 2026-12-16: E-mini S&P 500 (13874A), Nasdaq Mini (209742), DJIA x $5 (124603), and Russell E-mini (239742). First-seen time is 2026-12-19 01:25:25 UTC. All four are research-observation eligible but signal-ineligible; no trade signal was generated. Artifact 17283801242 is present and unexpired. This is new source coverage, not an alpha result.
- Form 4 run **50419382372**: both jobs succeeded; artifact 17280757220 is present and unexpired. Its previously recorded owner/crosswalk and public-availability gates remain unchanged.
- Phase 787 baseline run **50368086836**: both jobs succeeded; offline suite passed 17/17. Artifact 17257852946 is present and unexpired.

## Phase 787 operational and evidence status

- Workflow `.github/workflows/phase787_etfiq_flow_breadth.yml` is confirmed **active** on main; its schedule is `30 1 * * 2-6` UTC. A workflow-specific run-list query and the latest 30 repository runs show no scheduled Phase 787 run for the 2026-12-19 01:30 UTC slot. Repository-wide active/queued queries are both zero.
- Do not manually dispatch: the experiment's tests make manual captures ineligible. Treat the missing scheduled event as an unresolved GitHub scheduler/dispatch omission, not a failed market observation. No human action is presently required; continue monitoring without fabricating or backfilling a sample point.
- The branch's committed ledgers still contain one eligible signal and zero completed outcomes. The 2026-12-18 signal selected SH for both candidate and momentum comparator; entry is the 2026-12-18 close and exit is the 2026-12-21 close. At this audit the exit session has not occurred, so no outcome or cost result is available. The repeated same-as-of capture is correctly ineligible and suppressed.
- Re-read `analysis.json`, `observations.jsonl` and `signals.jsonl` on the Phase 787 branch. Analysis remains `INSUFFICIENT_INDEPENDENT_OBSERVATIONS`, independent observations = 0, and cost_results = []. The signal and observation ledgers agree on the frozen feature values and hashes.

## Fresh public ETFIQ cross-check

- Fresh public lookup still identifies **2026-12-16** as the latest displayed daily ETFIQ edition. It reports 3,173 funds with daily data, 1,044 Stocks-category funds, +$23.0bn net Stocks flow and +$27.4bn total ETF flow. The public site says daily data covers 4,000 funds (62.1% of covered ETF assets), while 1,011 funds have monthly-only data.
- Phase 787's first capture remains 1,063 raw Stocks-category rows / 1,031 locally valid rows. The 19-row excess / 13-row shortfall versus the public 1,044 category count remains unreconciled. Do not impute, reclassify, or alter the frozen strategy.
- ETFIQ states flows are computed from changes in fund shares outstanding and NAV; they are net creations/redemptions, not identified beneficial-owner transactions or investment returns. ETF Channel's separate 2026-12-18 report uses a different universe and is not spliced into the ETFIQ sample.
- Sources: [ETFIQ daily report](https://etfiq.com/flows/daily/2026-12-16/), [ETFIQ daily flow page](https://etfiq.com/flows/daily/), [ETFIQ methodology](https://etfiq.com/methodology/flows), [ETF Channel 2026-12-18 report](https://www.etfchannel.com/article/202612/etf-flows-report-for-12-18-2026-ivv-iwm-dia-tfflowreport12182026.htm).

## Disposition

- No new verified Short Flow finding was available to integrate.
- Global maturity remains **15.0%**. The new CFTC batch and SEC metadata captures improve source readiness only; no candidate has passed incremental statistical edge, net economic edge, or independent chronological OOS validation.
- Phase 499 remains the controlling MOM120 standalone rejection; Phase 426 is not a fresh holdout; Phase 29 remains inadmissible for promotion until its cost/PIT defects are corrected. F80 remains optional.
- No paid data, vendor contact, production/strategy/capital change, or manual experiment dispatch.
- Next: keep Phase 787 frozen, monitor its scheduled capture without manual substitution, and label its first outcome only after the 2026-12-21 exit session and receipt of both first-seen TRI outcome points. Continue the pre-registered 30/60-observation gates.
