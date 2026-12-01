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
