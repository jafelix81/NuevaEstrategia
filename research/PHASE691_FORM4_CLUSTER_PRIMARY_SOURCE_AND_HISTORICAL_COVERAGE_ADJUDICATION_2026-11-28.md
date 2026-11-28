# Phase 691 — Form 4 cluster adjudication against primary SEC filings and historical-coverage audit

**Status: descriptive source adjudication completed; no predictive signal admitted.**  
**Audit cutoff:** 2026-11-28 21:38 UTC  
**Main HEAD at start:** `c314be34aa3214a8477b15bf18da649a3ef52053`

## Executive result

A primary-source review of the PRE, HOS and ACON Form 4 purchase clusters confirms that the current 93-row code-P/acquired cohort is a bounded first-seen sample, not a complete issuer-history archive. We found earlier SEC filings for ACON and HOS that are absent from the committed `transaction_details.csv`. The missing filings materially change the size and sequencing of those issuer-level clusters.

The review also separates three economically different cases:

- **ACON:** two insiders made direct purchases explicitly described in the Form 4 footnotes as purchases on the public market. A prior CFO purchase one day earlier is absent from the current repository ledger.
- **HOS:** the CEO made repeated direct code-P purchases across four transaction dates and a director bought on the last date. The primary Form 4 footnotes describe weighted-average prices but do not explicitly state the venue. A contemporaneous 13G/A by Whitebox is an administrative reporting-person/rule amendment over a September 30 position, not a new purchase; most reported beneficial ownership is warrant-underlying shares.
- **PRE:** three executives made open-market purchases totaling 127,435 shares for approximately $1.265 million. The issuer's November 25 Form 6-K says these purchases followed the November 18 Q3 results release and occurred within the open trading window. This is a post-earnings management-endorsement case, not evidence of independent pre-announcement information.

All three tickers are absent from the frozen 335-symbol comparison file. Historical F80 membership is not certified. None of the cases is eligible for the frozen strategy.

## 1. ACON — public-market purchase confirmed; ledger backfill gap

Official Form 4 filings identify:

| Filing / transaction | Reporting person | Shares | Price | Notional |
|---|---|---:|---:|---:|
| 2026-11-19; filed 2026-11-20 (accession 0001683168-26-008971) | Gregory A. Gould, CFO | 3,388 | $1.44 | $4,878.72 |
| 2026-11-20; filed 2026-11-23 (accession 0001683168-26-009023) | Gregory A. Gould, CFO | 6,612 | $1.25 | $8,265.00 |
| 2026-11-20; filed 2026-11-23 (accession 0001683168-26-009022) | William Wesemann, director | 3,984 | $1.26 | $5,019.84 |
| **Total** | **2 insiders** | **13,984** |  | **$18,163.56** |

The primary Form 4 footnotes for all three filings explicitly state that the common stock was purchased on the public market. The CFO's November 19 filing (0001683168-26-008971) is **absent** from the current committed Form 4 transaction ledger; the November 20 transactions are present. The repository therefore understates the cluster by one filing and 3,388 shares.

The two November 20 accessions in the current ledger have first-seen upper bounds of 2026-11-24 05:22:13Z, while their EDGAR acceptance times were 2026-11-23 12:00:16Z and 12:02:03Z. Both remain `public_availability_certified=false`, `research_observation_eligible=false`, and `signal_eligible=false`. The missing November 19 filing has no repository first-seen interval.

## 2. HOS — repeated CEO accumulation; institutional filing is not a new flow

Primary Form 4 filings show the following direct, non-derivative code-P acquisitions by Todd M. Hornbeck, President & CEO:

| Transaction date(s) | Accession | Shares | Weighted-average price | Approx. notional |
|---|---|---:|---:|---:|
| Nov 10 and Nov 11, 2026 | 0001284591-26-000002 | 280,865.849 | $5.275 / $5.477 | $1,500,009.14 |
| Nov 13, 2026 | 0001284591-26-000003 | 85,912.291 | $5.8199 | $500,000.94 |
| Nov 20, 2026 | 0001284591-26-000004 | 202,300 | $5.024 | $1,016,355.20 |
| **CEO subtotal** |  | **569,078.140** |  | **$3,016,365.28** |

On November 20, director Benjamin M. Fink (accession 0001312482-26-000001) acquired another 47,000 shares at a reported weighted-average price of $4.90, approximately $230,300. Combined primary-source total: **616,078.140 shares and approximately $3,246,665.28**.

The November 12 and November 16 CEO accessions are absent from the current repository transaction ledger; the November 20 CEO and director filings are present. The older forms' primary footnotes disclose weighted-average execution-price ranges but do not explicitly say “public market.” The code-P/direct classification is not sufficient to certify venue because code P can include open-market or private purchases. The 10b5-1 box is not checked in the reviewed forms, but that alone does not establish discretionary information advantage.

### Whitebox Schedule 13G/A cross-check

Whitebox Advisors filed Schedule 13G/A accession 0000905148-26-004954 on November 16, accepted at 16:49:08Z. The filing reports a September 30, 2026 position and explains that the amendment removes two former reporting persons after an internal reorganization effective September 10 and changes the reporting basis from Rule 13d-1(c) to Rule 13d-1(b).

The reported 37,873,696 beneficially owned shares / 15.1% comprises 8,239,303 common shares plus 29,634,393 shares underlying warrants. The filing says the warrants are subject to a beneficial-ownership limitation and that, under the stated limitation, they were then exercisable for up to 21,424,988 shares. The filing's certification describes ordinary-course ownership and no purpose/effect of changing or influencing control.

**Interpretation:** this is institutional ownership context, not evidence of a new November accumulation. The 15.1% headline must not be treated as 15.1% outright common shares or as a fresh trade. The amendment is principally administrative and warrant-heavy.

## 3. PRE — issuer confirms open-market purchases after public results

The repository's three Form 4 accessions contain eight direct purchase rows across three reporting persons:

- Danny Sheng Wu Yeung, CEO: 75,000 shares, approximately $733,000.
- Brian J. Rosin, IM8 CFO and Prenetics CFO-designate: 40,000 shares, approximately $404,000.
- Stephen Lo, CFO: 12,435 shares, approximately $127,000.

The issuer's November 25, 2026 Form 6-K and Exhibit 99.1 explicitly describe **127,435 open-market shares purchased for approximately $1.265 million**, at an average price of approximately $9.92, between November 20 and 24. The release says the purchases occurred within the open trading window following the November 18 third-quarter results release.

This is stronger venue evidence than code P alone, but the timing is a major confound: the purchases followed a public earnings release and were subsequently promoted in an issuer press release. Any future test must distinguish an insider-endorsement effect from post-earnings momentum, earnings surprise, and return-chasing.

The three Form 4 accessions have bounded first-seen intervals but no certified public-availability timestamps. Their first-seen upper bounds are 2026-11-24 17:53:15Z for the first accession and 2026-11-25 22:37:40Z for the later two; the rows remain ineligible for signal use.

## 4. Universe and historical coverage

The committed frozen comparison file contains exactly 335 unique tickers. A direct exact-match check confirms:

- ACON: absent
- HOS: absent
- PRE: absent

The 335-symbol list is not a historical F80 membership panel. No historical membership is inferred.

The current Phase 689 screen found 93 code-P/acquired non-derivative rows across 62 accessions and 48 issuers. This phase proves that the current committed transaction ledger omits known earlier primary SEC filings for at least ACON and HOS. Therefore the 93-row cohort cannot be treated as a complete historical Form 4 census, and cluster counts based on it are lower bounds for the reviewed cases.

## 5. Data and model decision

**No signal is promoted.** The cases are useful for source semantics and parser/backfill validation, not for a return test:

- Universe overlap with the frozen 335-symbol comparison set: 0/3.
- Historical F80 membership: unverified.
- Public availability certified in the repository for the current candidate rows: 0.
- Research-observation-eligible candidate rows: 0.
- Signal-eligible candidate rows: 0.
- Return/alpha test: not performed.
- OOS, bootstrap and LOO: not performed.
- Holdout: untouched.

A future Form 4 study should require a historical accession census/backfill for the target issuer universe, effective-dated issuer/security identity, explicit distinction between open-market and private purchases, direct versus indirect ownership, plan/compensation/trust exclusions, and a conservative knowledge clock. A cluster hypothesis should be tested against matched non-cluster controls and a post-earnings/momentum control, with returns beginning only after the conservative availability session. The model must be evaluated incrementally versus frozen LTM/F80 with identical exposure, costs, chronological OOS, bootstrap and LOO.

The HOS 13G/A parser should separately preserve common shares, warrant-underlying shares, exercise limitations, event date, filing date, amendment reason, reporting rule and control-intent certification. Administrative amendments must not be interpreted as fresh institutional buying.

## 6. Repository and Actions preflight

Before research, reviewed the latest 100 Actions runs, jobs, logs and artifacts, the current branch inventory, open PRs, the main state file and relevant workflows.

- 8,434 total Actions runs; latest 100: 84 success, 12 failure, 4 cancelled; zero active/queued.
- 427 branches across five API pages; 86 open PRs.
- Main HEAD at audit start: `c314be34aa3214a8477b15bf18da649a3ef52053`.
- Latest known natural runs reviewed: Form 144 46155351208; Form 4 46099559273; CFTC TFF 46105422375; FINRA Reg SHO 46105917821; SEC 13F 46084129349. Their jobs/logs/artifacts were inspected.
- Form 4's scheduled workflow runs weekdays at minute 17 UTC; this audit occurred Saturday, so no scheduled weekday capture was due.
- Form 144 runs hourly at minute 47 UTC; the next scheduled minute was later than this audit cutoff. No duplicate run was started.
- FINRA's Phase 469 workflow has no scheduled trigger; its live job requires manual dispatch with `rights_clearance_confirmed=true`. The last known FINRA run predates the rights hold.
- Phase 616 SEC 13D/G remains manual `workflow_dispatch` with `run_live_sample=true`; the connected GitHub actions expose no dispatch operation.
- PR #230 (137 ahead / 777 behind main) and PR #262 (145 ahead / 777 behind main) remain divergent stacked 13F drafts; do not merge automatically. The older SEC 13D/G pilot PR #219 and Series/Class PR #220 are also divergent from current main and are not needed to run Phase 616.

No workflow was dispatched, no capture was repeated, no paid data was purchased, and no production code or strategy parameter was changed.

## Decision

`F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen. Signals promoted: **0**. Incremental alpha demonstrated: **none**. Data spend: **USD 0**.
