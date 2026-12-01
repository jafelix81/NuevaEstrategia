# Phase 762 — SEC 13F effective-dated corporate-action crosswalk

**Audit date:** 2026-12-01  
**Status:** **PASS_DETERMINISTIC_EFFECTIVE_DATED_CROSSWALK_NO_RAW_REPAIR**  
**Inputs:** Phase 760 residual identity manifest (main) and Phase 761 corporate-action adjudication manifest (Phase 761 branch)  
**Sample:** 15 Form 13F filings, report period 2026-09-30, filed 2026-11-30

## Executive result

Created a deterministic, machine-readable crosswalk separating raw as-filed CUSIP/reportability from successor identity and share-basis relationships.

- **6 bounded relationships:** one QQQ trust CUSIP replacement, four same-issuer split events, and one ExxonMobil legal-entity successor exchange.
- **4 split factors:** Arista 4:1, Perspective Therapeutics 1:10 reverse, Lam Research 10:1, and Jupiter Neurosciences 1:75 reverse.
- **1 identifier-only replacement:** QQQ old CUSIP 73935A104 to 46090E103, effective 2018-06-04; no share-basis change.
- **1 legal-entity boundary:** ExxonMobil old share to ExxonMobil Holdings share, 1:1 on 2026-07-01; do not treat as unchanged issuer/security continuity.
- **5 excluded cases:** three malformed as-filed CUSIPs with candidate IDs only, Cornerstone's non-primary CUSIP crosswalk, and unresolved Vanguard 529F.

All six 2026Q3 raw values remain off-list or deleted and signal-ineligible. A successor being listed does not repair the raw row. No aliases or share adjustments were applied to holdings.

## Effective-dated crosswalk

| Raw CUSIP | Successor | Relationship | New shares / old | Effective |
|---|---|---|---:|---|
| 73935A104 | 46090E103 | QQQ trust identifier replacement | 1/1 | 2018-06-04 |
| 46489V104 | 46489V302 | Perspective 1-for-10 reverse split | 1/10 | 2024-06-14 16:01 ET |
| 512807108 | 512807306 | Lam Research 10-for-1 split | 10/1 | 2024-10-02 17:00 ET |
| 040413106 | 040413205 | Arista 4-for-1 split; alias confidence limited | 4/1 | 2024-12-03 16:30 ET |
| 30231G102 | 30233Q108 | ExxonMobil legal-entity successor exchange | 1/1 | 2026-07-01 |
| 48208B203 | 48208B302 | Jupiter 1-for-75 reverse split | 1/75 | 2026-08-06 16:01 ET |

### Important distinctions

- **Arista:** issuer evidence confirms the 4-for-1 split and old CUSIP; the successor CUSIP is corroborated by post-split SEC filings and the Official List, but the issuer did not publish the old/new CUSIP pair in the cited Form 8937. Keep the alias manual-review only. A 2026 SEC filing still uses the old identifier, reinforcing the stale-ID warning.
- **ExxonMobil:** each old share exchanged for one ExxonMobil Holdings share. The ratio is 1:1, but the legal issuer changed; do not merge the two legal entities into one uninterrupted security identity.
- **QQQ:** the SEC-filed supplement expressly replaces the old CUSIP with 46090E103 effective 2018-06-04. Identity continuity does not override the off-list status of a stale 2026 as-filed value.

## Validation

The offline regression suite checks:
1. exact rational share factors (including 1/75, not a rounded float);
2. CUSIP check digits for all old and successor identifiers;
3. reportability remains attached to the raw as-filed CUSIP;
4. no automatic alias, repair, row drop, or signal eligibility;
5. the Arista manual-review caveat and Exxon legal-entity boundary;
6. synthetic split arithmetic: quantity multiplied by the factor and unit price divided by the factor preserve notional value for whole-ratio share quantities.

The arithmetic invariant is a unit test only. No historical price series, 13F position panel, realized return, or trading signal was tested.

## Point-in-time limitation

The crosswalk records the corporate-action effective time, not a certified first-public-disclosure timestamp. Exact SEC acceptance / dissemination clocks for the underlying corporate-action documents were not reconstructed in this phase. Therefore the crosswalk is **not** a signal-time authorization and must not be used to create ex-ante features until those public-availability clocks are separately established.

## Excluded candidates

- Cencora, RTX and Travelers: malformed as-filed check digits with corroborating candidate identifiers; no correction.
- Cornerstone Bancorp: issuer/ticker confirmed, but the CUSIP crosswalk is not issuer-primary and remains off-list.
- Vanguard Small-Cap ETF 529F: no verified mapping; do not substitute Vanguard VB's different CUSIP.

## Controls

- Raw CUSIPs preserved; zero corrections or alias applications.
- Zero share-basis adjustments applied to holdings.
- Zero rows dropped or deduplicated.
- Zero signal-eligible rows; no returns, alpha, chronological OOS, bootstrap/LOO or holdout.
- No strategy, production, exposure, costs, universe or F80 change.
- F80 remains optional.
- Data/vendor spend: **USD 0**.

## Next gate

Use this crosswalk only as a reviewable metadata layer. Next, reconcile the actual multi-quarter clean-identifier 13F cohort, retain report-quarter Official List status, and reconstruct corporate-action source availability clocks before any historical holdings normalization. Do not let the crosswalk promote off-list or stale-ID rows into features.
