"""Phase 775: fail-closed controls for independent alpha research.

This module contains deterministic accounting and point-in-time gates only.
It intentionally does not fetch market data or run a strategy.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

MEMBERSHIP_COLUMNS = {
    "security_id", "effective_from", "effective_to",
    "known_at", "superseded_at", "identity_status",
}
SIGNAL_COLUMNS = {"security_id", "signal_at", "feature_known_at", "entry_at"}
OUTCOME_COLUMNS = {
    "security_id", "last_trade_at", "is_delisted",
    "terminal_return", "known_at",
}


def turnover_from_weights(previous: dict[str, float], target: dict[str, float]) -> float:
    """One-way traded notional as a fraction of NAV: sum(abs(delta weight)).

    Buys and sells are both counted. A 100% long entry is turnover 1.0;
    opening a 100% long plus 100% short book is turnover 2.0.
    """
    keys = set(previous) | set(target)
    values = []
    for key in keys:
        old = float(previous.get(key, 0.0))
        new = float(target.get(key, 0.0))
        if not np.isfinite(old) or not np.isfinite(new):
            raise ValueError(f"non_finite_weight:{key}")
        values.append(abs(new - old))
    return float(sum(values))


def apply_transaction_costs(
    frame: pd.DataFrame,
    cost_bps_per_side: float,
    gross_return_col: str = "gross_return",
    turnover_col: str = "turnover",
) -> pd.DataFrame:
    """Apply costs to realized traded notional; never just annotate a bps value."""
    if not np.isfinite(cost_bps_per_side) or cost_bps_per_side < 0:
        raise ValueError("cost_bps_per_side_must_be_finite_nonnegative")
    missing = {gross_return_col, turnover_col} - set(frame.columns)
    if missing:
        raise ValueError(f"missing_cost_inputs:{sorted(missing)}")
    out = frame.copy()
    gross = pd.to_numeric(out[gross_return_col], errors="coerce").to_numpy(float)
    turnover = pd.to_numeric(out[turnover_col], errors="coerce").to_numpy(float)
    if not np.isfinite(gross).all():
        raise ValueError("gross_returns_must_be_finite")
    if not np.isfinite(turnover).all() or (turnover < 0).any():
        raise ValueError("turnover_must_be_finite_nonnegative")
    cost_rate = float(cost_bps_per_side) / 10000.0
    out["cost_bps_per_side"] = float(cost_bps_per_side)
    out["cost_return"] = turnover * cost_rate
    out["net_return"] = gross - out["cost_return"]
    return out



def apply_matched_transaction_costs(
    candidate: pd.DataFrame,
    baseline: pd.DataFrame,
    cost_bps_per_side: float,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Apply the identical per-side cost assumption to two date-aligned books."""
    required = {"date", "gross_return", "turnover"}
    for label, frame in (("candidate", candidate), ("baseline", baseline)):
        missing = required - set(frame.columns)
        if missing:
            raise ValueError(f"{label}_missing_cost_columns:{sorted(missing)}")
        if frame["date"].duplicated().any():
            raise ValueError(f"{label}_duplicate_cost_dates")
    left = candidate.sort_values("date").reset_index(drop=True)
    right = baseline.sort_values("date").reset_index(drop=True)
    if not left["date"].equals(right["date"]):
        raise ValueError("candidate_baseline_cost_dates_not_aligned")
    return (
        apply_transaction_costs(left, cost_bps_per_side),
        apply_transaction_costs(right, cost_bps_per_side),
    )


def validate_membership_schema(membership: pd.DataFrame) -> pd.DataFrame:
    missing = MEMBERSHIP_COLUMNS - set(membership.columns)
    if missing:
        raise ValueError(f"missing_membership_columns:{sorted(missing)}")
    out = membership.copy()
    for column in ("effective_from", "effective_to", "known_at", "superseded_at"):
        original_nonnull = out[column].notna()
        parsed = pd.to_datetime(out[column], utc=True, errors="coerce")
        if (original_nonnull & parsed.isna()).any():
            raise ValueError(f"malformed_membership_timestamp:{column}")
        out[column] = parsed
    if out["security_id"].isna().any() or (out["security_id"].astype(str).str.strip() == "").any():
        raise ValueError("missing_security_id")
    if out["effective_from"].isna().any() or out["known_at"].isna().any():
        raise ValueError("missing_effective_or_known_timestamp")
    bad_interval = out["effective_to"].notna() & (out["effective_to"] <= out["effective_from"])
    if bad_interval.any():
        raise ValueError("invalid_effective_interval")
    bad_vintage = out["superseded_at"].notna() & (out["superseded_at"] <= out["known_at"])
    if bad_vintage.any():
        raise ValueError("invalid_record_vintage_interval")
    if out["identity_status"].isna().any():
        raise ValueError("missing_identity_status")
    return out


def point_in_time_universe(membership: pd.DataFrame, signal_at: str | pd.Timestamp) -> list[str]:
    """Return only memberships effective AND known at the signal timestamp.

    Membership records are bitemporal: effective_* describes economic validity;
    known_at/superseded_at describes when that version was available to the model.
    """
    asof = pd.Timestamp(signal_at)
    asof = asof.tz_localize("UTC") if asof.tzinfo is None else asof.tz_convert("UTC")
    data = validate_membership_schema(membership)
    known = data.loc[
        (data["known_at"] <= asof)
        & (data["superseded_at"].isna() | (asof < data["superseded_at"]))
    ]
    active = known.loc[
        (known["effective_from"] <= asof)
        & (known["effective_to"].isna() | (asof < known["effective_to"]))
    ].copy()
    if active["security_id"].duplicated().any():
        duplicates = sorted(active.loc[active["security_id"].duplicated(False), "security_id"].astype(str).unique())
        raise ValueError(f"multiple_active_membership_vintages:{duplicates}")
    unverified = active.loc[active["identity_status"] != "VERIFIED", "security_id"].astype(str).tolist()
    if unverified:
        raise ValueError(f"active_identity_not_verified:{sorted(unverified)}")
    return sorted(active["security_id"].astype(str).tolist())



def point_in_time_sector_map(
    sector_vintages: pd.DataFrame,
    signal_at: str | pd.Timestamp,
) -> dict[str, str]:
    """Return sector assignments that are effective and known at signal time."""
    if "sector" not in sector_vintages.columns:
        raise ValueError("missing_sector_column")
    data = validate_membership_schema(sector_vintages)
    if data["sector"].isna().any() or (data["sector"].astype(str).str.strip() == "").any():
        raise ValueError("missing_sector_assignment")
    asof = pd.Timestamp(signal_at)
    asof = asof.tz_localize("UTC") if asof.tzinfo is None else asof.tz_convert("UTC")
    known = data.loc[
        (data["known_at"] <= asof)
        & (data["superseded_at"].isna() | (asof < data["superseded_at"]))
    ]
    active = known.loc[
        (known["effective_from"] <= asof)
        & (known["effective_to"].isna() | (asof < known["effective_to"]))
    ]
    if active["security_id"].duplicated().any():
        duplicates = sorted(active.loc[active["security_id"].duplicated(False), "security_id"].astype(str).unique())
        raise ValueError(f"multiple_active_sector_vintages:{duplicates}")
    unverified = active.loc[active["identity_status"] != "VERIFIED", "security_id"].astype(str).tolist()
    if unverified:
        raise ValueError(f"active_sector_identity_not_verified:{sorted(unverified)}")
    return dict(zip(active["security_id"].astype(str), active["sector"].astype(str)))


def validate_signal_timestamps(signals: pd.DataFrame) -> None:
    missing = SIGNAL_COLUMNS - set(signals.columns)
    if missing:
        raise ValueError(f"missing_signal_columns:{sorted(missing)}")
    data = signals.copy()
    if data["security_id"].isna().any() or (data["security_id"].astype(str).str.strip() == "").any():
        raise ValueError("missing_signal_security_id")
    for column in ("signal_at", "feature_known_at", "entry_at"):
        data[column] = pd.to_datetime(data[column], utc=True, errors="coerce")
    if data[["signal_at", "feature_known_at", "entry_at"]].isna().any().any():
        raise ValueError("invalid_signal_timestamp")
    if (data["feature_known_at"] > data["signal_at"]).any():
        raise ValueError("feature_not_known_at_signal")
    if (data["entry_at"] <= data["signal_at"]).any():
        raise ValueError("entry_not_after_signal")


def validate_terminal_return_coverage(
    positions: pd.DataFrame,
    security_outcomes: pd.DataFrame,
    label_cutoff: str | pd.Timestamp,
) -> None:
    """Fail if any held security delists before exit without a known terminal return."""
    if not {"security_id", "exit_at"} <= set(positions.columns):
        raise ValueError("missing_position_exit_columns")
    missing = OUTCOME_COLUMNS - set(security_outcomes.columns)
    if missing:
        raise ValueError(f"missing_outcome_columns:{sorted(missing)}")
    cutoff = pd.Timestamp(label_cutoff)
    cutoff = cutoff.tz_localize("UTC") if cutoff.tzinfo is None else cutoff.tz_convert("UTC")
    pos = positions.copy()
    out = security_outcomes.copy()
    pos["exit_at"] = pd.to_datetime(pos["exit_at"], utc=True, errors="coerce")
    for column in ("last_trade_at", "known_at"):
        out[column] = pd.to_datetime(out[column], utc=True, errors="coerce")
    if pos["exit_at"].isna().any() or out[["last_trade_at", "known_at"]].isna().any().any():
        raise ValueError("invalid_terminal_return_timestamp")
    if out["is_delisted"].isna().any() or not out["is_delisted"].isin([True, False, 0, 1]).all():
        raise ValueError("invalid_delisting_status")
    out["terminal_return"] = pd.to_numeric(out["terminal_return"], errors="coerce")
    if out["security_id"].duplicated().any():
        raise ValueError("duplicate_security_outcome")
    joined = pos.merge(out, on="security_id", how="left", validate="many_to_one")
    if joined["last_trade_at"].isna().any():
        missing_ids = sorted(joined.loc[joined["last_trade_at"].isna(), "security_id"].astype(str).unique())
        raise ValueError(f"missing_terminal_coverage:{missing_ids}")
    delisted_before_exit = joined["is_delisted"].astype(bool) & (joined["last_trade_at"] <= joined["exit_at"])
    missing_return = joined["terminal_return"].isna() | ~np.isfinite(
        pd.to_numeric(joined["terminal_return"], errors="coerce").to_numpy(float)
    )
    unavailable_label = joined["known_at"] > cutoff
    bad = delisted_before_exit & (missing_return | unavailable_label)
    if bad.any():
        ids = sorted(joined.loc[bad, "security_id"].astype(str).unique())
        raise ValueError(f"delisted_position_without_known_terminal_return:{ids}")


def assert_matched_exposure(candidate: pd.DataFrame, baseline: pd.DataFrame, tolerance: float = 1e-10) -> None:
    required = {"date", "gross_exposure", "net_exposure", "rebalance_flag"}
    for label, frame in (("candidate", candidate), ("baseline", baseline)):
        missing = required - set(frame.columns)
        if missing:
            raise ValueError(f"{label}_missing_exposure_columns:{sorted(missing)}")
        if frame["date"].duplicated().any():
            raise ValueError(f"{label}_duplicate_dates")
    left = candidate.sort_values("date").reset_index(drop=True)
    right = baseline.sort_values("date").reset_index(drop=True)
    if not left["date"].equals(right["date"]):
        raise ValueError("candidate_baseline_dates_not_aligned")
    if not left["rebalance_flag"].equals(right["rebalance_flag"]):
        raise ValueError("candidate_baseline_rebalance_calendar_mismatch")
    for column in ("gross_exposure", "net_exposure"):
        a = pd.to_numeric(left[column], errors="coerce").to_numpy(float)
        b = pd.to_numeric(right[column], errors="coerce").to_numpy(float)
        if not np.isfinite(a).all() or not np.isfinite(b).all():
            raise ValueError(f"non_finite_{column}")
        if not np.allclose(a, b, atol=tolerance, rtol=0.0):
            raise ValueError(f"candidate_baseline_{column}_mismatch")


def assert_untouched_holdout(
    discovery_end: str,
    validation_end: str,
    embargo_start: str,
    embargo_end: str,
    holdout_start: str,
    previously_inspected_through: str,
) -> None:
    dates = [pd.Timestamp(x).normalize() for x in (
        discovery_end, validation_end, embargo_start, embargo_end,
        holdout_start, previously_inspected_through,
    )]
    d_end, v_end, e_start, e_end, h_start, inspected = dates
    if not d_end < v_end < e_start <= e_end < h_start:
        raise ValueError("chronological_split_order_invalid")
    if h_start <= inspected:
        raise ValueError("holdout_overlaps_previously_inspected_period")



def residual_low_volatility_scores(
    asset_returns: pd.DataFrame,
    market_returns: pd.Series,
    sector_returns: pd.DataFrame,
    sector_vintages: pd.DataFrame,
    signal_at: str | pd.Timestamp,
    window: int = 60,
    min_observations: int = 50,
) -> pd.Series:
    """Cross-sectional negative residual volatility using prior completed sessions only.

    Date-only daily rows from the signal session are excluded because their
    exact close/availability time is not carried in this interface.
    Each security is regressed on the market and its point-in-time sector return.
    The sector map must itself be effective-dated and known at signal time.
    Missing history or sector identity fails closed rather than shrinking the
    cross-section silently.
    """
    if window < 2 or min_observations < 3 or min_observations > window:
        raise ValueError("invalid_residual_volatility_window")
    asof = pd.Timestamp(signal_at)
    asof = asof.tz_localize("UTC") if asof.tzinfo is None else asof.tz_convert("UTC")
    assets = asset_returns.copy()
    market = market_returns.copy()
    sectors = sector_returns.copy()
    for label, frame in (("assets", assets), ("sectors", sectors)):
        idx = pd.to_datetime(frame.index, utc=True, errors="coerce")
        if idx.isna().any() or idx.duplicated().any() or not idx.is_monotonic_increasing:
            raise ValueError(f"invalid_{label}_date_index")
        frame.index = idx
    market_index = pd.to_datetime(market.index, utc=True, errors="coerce")
    if market_index.isna().any() or market_index.duplicated().any() or not market_index.is_monotonic_increasing:
        raise ValueError("invalid_market_date_index")
    market.index = market_index
    if assets.columns.duplicated().any():
        raise ValueError("duplicate_asset_columns")
    # These inputs are daily rows keyed only by session date, not by a
    # certified close/availability timestamp. Exclude the signal session
    # even for a post-close signal; otherwise a midnight-normalized date can
    # leak that session's full-day return into an intraday decision.
    session_cutoff = asof.normalize()
    eligible_index = assets.index[assets.index.normalize() < session_cutoff]
    if len(eligible_index) < min_observations:
        raise ValueError("insufficient_cross_section_history")
    rows = eligible_index[-window:]
    market_prior = market.loc[market.index.normalize() < session_cutoff]
    market_window = market_prior.reindex(rows)
    if market_window.isna().any():
        raise ValueError("market_control_history_incomplete")
    sector_by_security = point_in_time_sector_map(sector_vintages, asof)
    scores = {}
    for security_id in assets.columns.astype(str):
        sector = sector_by_security.get(security_id)
        if not sector or sector not in sectors.columns:
            raise ValueError(f"missing_pit_sector_mapping:{security_id}")
        aligned = pd.concat(
            [
                assets[security_id].rename("asset"),
                market_window.rename("market"),
                sectors.loc[sectors.index.normalize() < session_cutoff, sector].reindex(rows).rename("sector"),
            ],
            axis=1,
        ).dropna().tail(window)
        if len(aligned) < min_observations:
            raise ValueError(f"insufficient_asset_history:{security_id}")
        y = aligned["asset"].to_numpy(float)
        x = np.column_stack([
            np.ones(len(aligned)),
            aligned["market"].to_numpy(float),
            aligned["sector"].to_numpy(float),
        ])
        if not np.isfinite(y).all() or not np.isfinite(x).all():
            raise ValueError(f"non_finite_residual_inputs:{security_id}")
        residual = y - x @ np.linalg.lstsq(x, y, rcond=None)[0]
        scores[security_id] = -float(np.std(residual, ddof=1))
    return pd.Series(scores, name="residual_low_vol_score").sort_index()


def volatility_target_weight(
    daily_returns: pd.Series,
    signal_at: str | pd.Timestamp,
    window: int = 20,
    target_annual_volatility: float = 0.10,
    max_weight: float = 1.0,
) -> float:
    """Long-only broad-market weight from prior completed daily sessions only.

    The date-only signal session is excluded because this interface has no
    per-observation close/availability timestamp.
    if window < 2 or target_annual_volatility <= 0 or max_weight < 0:
        raise ValueError("invalid_volatility_target_parameters")
    asof = pd.Timestamp(signal_at)
    asof = asof.tz_localize("UTC") if asof.tzinfo is None else asof.tz_convert("UTC")
    returns = daily_returns.copy()
    idx = pd.to_datetime(returns.index, utc=True, errors="coerce")
    if idx.isna().any() or idx.duplicated().any() or not idx.is_monotonic_increasing:
        raise ValueError("invalid_market_return_date_index")
    returns.index = idx
    # Daily session-date labels do not certify the time the close became
    # available. Conservatively exclude the entire signal session.
    sample = pd.to_numeric(
        returns.loc[returns.index.normalize() < asof.normalize()], errors="coerce"
    ).dropna().tail(window)
    if len(sample) < window:
        raise ValueError("insufficient_realized_volatility_history")
    values = sample.to_numpy(float)
    if not np.isfinite(values).all():
        raise ValueError("non_finite_market_returns")
    annualized_vol = float(np.std(values, ddof=1) * np.sqrt(252.0))
    if annualized_vol <= 0:
        return float(max_weight)
    return float(min(max_weight, target_annual_volatility / annualized_vol))


def insider_cluster_scores(
    events: pd.DataFrame,
    signal_at: str | pd.Timestamp,
    lookback_days: int = 20,
    minimum_distinct_owners: int = 2,
) -> pd.Series:
    """Count distinct verified insiders with public-known open-market purchases.

    Unknown first-public timestamps, derivative transactions, unverified owner
    identity, and events first observed after the signal are never counted.
    """
    required = {
        "security_id", "owner_id", "transaction_date", "first_public_at",
        "is_open_market_purchase", "execution_verified", "is_derivative", "identity_status",
    }
    missing = required - set(events.columns)
    if missing:
        raise ValueError(f"missing_insider_event_columns:{sorted(missing)}")
    if lookback_days < 1 or minimum_distinct_owners < 1:
        raise ValueError("invalid_insider_cluster_parameters")
    asof = pd.Timestamp(signal_at)
    asof = asof.tz_localize("UTC") if asof.tzinfo is None else asof.tz_convert("UTC")
    data = events.copy()
    for column in ("transaction_date", "first_public_at"):
        data[column] = pd.to_datetime(data[column], utc=True, errors="coerce")
    data = data.loc[
        data["transaction_date"].notna()
        & data["first_public_at"].notna()
        & (data["transaction_date"] <= asof)
        & (data["transaction_date"] >= asof - pd.Timedelta(days=lookback_days))
        & (data["first_public_at"] <= asof)
        & (data["is_open_market_purchase"] == True)
        & (data["execution_verified"] == True)
        & (data["is_derivative"] == False)
        & (data["identity_status"] == "VERIFIED")
        & data["security_id"].notna()
        & data["owner_id"].notna()
        & (data["owner_id"].astype(str).str.strip() != "")
    ]
    counts = data.groupby("security_id")["owner_id"].nunique()
    counts = counts.loc[counts >= minimum_distinct_owners]
    counts.name = "insider_cluster_distinct_owners"
    return counts.sort_index()



def paired_incremental_summary(
    candidate_net_returns: pd.Series,
    baseline_net_returns: pd.Series,
    block_lengths: tuple[int, ...] = (2, 4, 8),
    bootstrap_samples: int = 5000,
    seed: int = 775,
    minimum_independent_rebalances: int = 30,
) -> dict:
    """Paired net-return inference on identical rebalance dates.

    Daily rows must not be substituted for independent rebalance observations.
    Below the minimum count the function returns descriptive/LOO statistics but
    deliberately withholds bootstrap promotion intervals.
    """
    if not candidate_net_returns.index.equals(baseline_net_returns.index):
        raise ValueError("candidate_baseline_return_dates_not_aligned")
    if candidate_net_returns.index.has_duplicates or not candidate_net_returns.index.is_monotonic_increasing:
        raise ValueError("invalid_paired_rebalance_index")
    candidate = pd.to_numeric(candidate_net_returns, errors="coerce").to_numpy(float)
    baseline = pd.to_numeric(baseline_net_returns, errors="coerce").to_numpy(float)
    if candidate.shape != baseline.shape or not np.isfinite(candidate).all() or not np.isfinite(baseline).all():
        raise ValueError("invalid_paired_net_returns")
    if minimum_independent_rebalances < 2 or bootstrap_samples < 100:
        raise ValueError("invalid_inference_sample_settings")
    difference = candidate - baseline
    n = int(len(difference))
    if n < 2:
        raise ValueError("insufficient_paired_rebalance_observations")
    loo = (difference.sum() - difference) / (n - 1)
    result = {
        "independent_rebalance_observations": n,
        "mean_net_excess_per_rebalance": float(difference.mean()),
        "positive_rebalance_fraction": float(np.mean(difference > 0)),
        "loo_mean_min": float(loo.min()),
        "loo_mean_max": float(loo.max()),
        "loo_positive_fraction": float(np.mean(loo > 0)),
        "minimum_independent_rebalances": int(minimum_independent_rebalances),
        "status": "INSUFFICIENT_INDEPENDENT_REBALANCES",
        "block_bootstrap_95": {},
    }
    if n < minimum_independent_rebalances:
        return result
    intervals = {}
    for block in block_lengths:
        if block < 1 or block > n:
            raise ValueError(f"invalid_bootstrap_block_length:{block}")
        rng = np.random.default_rng(seed + int(block))
        means = np.empty(bootstrap_samples, dtype=float)
        for iteration in range(bootstrap_samples):
            indices = []
            while len(indices) < n:
                start = int(rng.integers(0, n))
                indices.extend(((start + np.arange(block)) % n).tolist())
            means[iteration] = float(np.mean(difference[np.asarray(indices[:n])]))
        low, median, high = np.quantile(means, [0.025, 0.5, 0.975])
        intervals[str(block)] = {
            "ci95_low": float(low),
            "median": float(median),
            "ci95_high": float(high),
        }
    result["block_bootstrap_95"] = intervals
    result["status"] = "BOOTSTRAP_AVAILABLE_NOT_PROMOTION"
    return result


CANDIDATE_HYPOTHESES = {
    "RESIDUAL_LOW_VOL": {
        "family": "cross_sectional",
        "direction": "lower idiosyncratic residual volatility is preferred",
        "inputs": ["PIT daily returns", "PIT market/sector controls", "PIT security membership"],
        "baseline": ["same-date F80/LTM where comparable", "market beta", "sector-neutral equal weight"],
        "status": "HYPOTHESIS_NOT_TESTED",
    },
    "VOL_TARGETED_MARKET_BETA": {
        "family": "time_series",
        "direction": "scale broad-market exposure using lagged realized volatility",
        "inputs": ["reproducible broad-market total-return series", "lagged realized volatility", "first-seen timestamps"],
        "baseline": ["buy-and-hold market", "same-exposure unscaled control"],
        "status": "HYPOTHESIS_NOT_TESTED",
    },
    "INSIDER_CLUSTER_BUYING": {
        "family": "event_driven",
        "direction": "cluster of verified non-derivative open-market insider purchases",
        "inputs": ["Form 4 transaction semantics", "first-public availability", "PIT owner/issuer identity", "PIT security returns"],
        "baseline": ["market", "same-issuer non-event dates", "F80/LTM where comparable"],
        "status": "BLOCKED_BY_PUBLIC_AVAILABILITY_AND_IDENTITY_GATES",
    },
}
