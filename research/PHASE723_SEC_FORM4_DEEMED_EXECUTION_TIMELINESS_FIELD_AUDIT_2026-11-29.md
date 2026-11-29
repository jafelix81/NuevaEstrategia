# Phase 723 — SEC Form 4 deemed-execution and transaction-timeliness field audit

Date: 2026-11-29

## Disposition

**PASS — all 25 future-dated P/A rows in the 15 Phase 722 filings were rechecked against the same original XML hashes. None reports a nonblank deemedExecutionDate or transactionTimeliness value.**

This strengthens the quarantine decision. It does not establish that the reported future dates are executed purchases, prove a violation, or establish insider intent.

## Live evidence

- GitHub Actions: [run 46319401573](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46319401573)
- Artifact: [15333092430](https://github.com/jafelix81/NuevaEstrategia/actions/runs/46319401573/artifacts/15333092430)
- Artifact ZIP SHA-256: `62ef3f9778ce84d17884d67f2b1143cd9bb88b36355d6334af12960d50b6c26f`
- Extracted JSON SHA-256: `4c119fe900277c89594bf16f71cd96807ce25f8a0626624aa6e64ba2525750d0`
- Fifteen submissions re-fetched; all 15 original XML hashes match Phase 722.
- All EDGAR headers, Form type 4, issuer CIK, owner counts, P/A row counts and future-row counts passed 15/15.
- Offline regression: **121 tests passed**.

## Results across the 25 rows

| Field | Result |
|---|---:|
| Nonblank `deemedExecutionDate` values | **0/25** |
| Tag absent | 15 |
| Tag present but empty | 10 |
| Nonblank `transactionTimeliness` values | **0/25** |
| Tag absent | 16 |
| Tag present but empty | 9 |
| `transactionFormType = 4` | 25/25 |
| `equitySwapInvolved = 0` | 25/25 |
| Common-stock security category | 25/25 |
| Direct ownership | 22 |
| Indirect ownership | 3 |

There is no reported Column 2A deemed-execution date for any of these rows, and no nonblank timeliness marker. Thus the special deemed-execution mechanism in Rule 16a-3(g)(2)–(3) is **not documented in the XML for this sample**. The earlier Phase 722 keyword flags and `AFF10B5ONE` values do not substitute for a Column 2A date.

## Primary-document spot checks

A manual review of representative SEC submissions confirms that these are literal XML values, not bulk-only parsing artifacts:

- A 2018 Lindblad filing accepted on March 6 contains a P/A row dated March 6, 2019 — exactly one year after filing — while the row's deemed-execution field is empty. A year typo is one possible hypothesis, not a confirmed correction. [Original SEC submission](https://www.sec.gov/Archives/edgar/data/1246840/000114036118012288/0001140361-18-012288.txt)
- A 2018 Oceaneering filing contains a P/A row dated September 13, 2018, months after the February 21 filing; no deemed-execution date is shown. [Original SEC submission](https://www.sec.gov/Archives/edgar/data/73756/000153785418000023/0001537854-18-000023.txt)
- A 2020 AbbVie filing contains a P/A row dated March 30, after the March 20 filing, with no deemed-execution date shown. [Original SEC submission](https://www.sec.gov/Archives/edgar/data/1551152/000117911020004028/0001179110-20-004028.txt)
- A 2024 New Peoples Bankshares filing contains a P/A row dated March 31, after the March 15 filing; `AFF10B5ONE` is explicitly false and no deemed-execution date is populated. [Original SEC submission](https://www.sec.gov/Archives/edgar/data/1163389/000190359624000118/0001903596-24-000118.txt)

These examples show why the 25 rows cannot be treated as clean executed purchases. Some may be typographical errors, advance/contractual reporting or other unusual filing circumstances; the available evidence does not decide among them.

## Regulatory interpretation

The current Form 4 form labels Column 2A as “Deemed Execution Date, if any” and instructs that it be populated only when the execution date is determined under Rule 16a-3(g)(2) or (g)(3). Rule 16a-3(g)(1) generally requires filing before the end of the second business day following execution; for the specified plan-administered/discretionary transactions, the notification date may be deemed the execution date, but if notification occurs later than the third business day after trade, the deemed date is capped at that third business day.

Official sources:
- [SEC Form 4 — Table I and General Instructions](https://www.sec.gov/about/forms/form4.pdf)
- [17 CFR § 240.16a-3(g)](https://www.govinfo.gov/content/pkg/CFR-2025-title17-vol4/xhtml/CFR-2025-title17-vol4-sec240-16a-3.html)

The absence of a deemed date does not prove that no plan existed, and we do not infer a regulatory violation. It does mean the standard notification-based exception cannot be used as an observed explanation for these 25 records. If `transactionDate` is the actual execution date, the filing-before-date ordering is inconsistent with the ordinary timing rule.

## Guardrails and next gate

- All 25 rows remain quarantined from insider-signal candidates.
- Do not substitute `periodOfReport`, `filing_date` or EDGAR acceptance for transaction execution or first public availability.
- Do not infer open-market execution from code P; it can represent an exchange or private purchase.
- No raw XML, owner names/IDs, transaction dates at row level, footnote IDs/text, shares or prices are persisted.
- No return/alpha/OOS/bootstrap/LOO/holdout test; no signal promotion; no production change; no paid data.
- `F80_TOP20_PARTIAL50_BASELINE_C20` remains frozen; data spend USD 0.

Next: search for subsequent Form 4/A corrections or later filings by the same reporting owners around the future dates, then adjudicate whether each row is a typo, advance/contractual report, or another exception. Only fully resolved rows may enter a later feature panel.
