"""Rolling-origin time-ordered backtest harness (N3 & Section 7 Rule 5)."""
from __future__ import annotations

import pandas as pd


def compute_forecast_metrics(actual_df: pd.DataFrame, pred_df: pd.DataFrame) -> pd.DataFrame:
    """Compute MAE (complaints/day) and WAPE (%) per (COMP_TYPE, ZONE_UNIFIED)."""
    merged = actual_df.merge(
        pred_df,
        left_on=["date", "COMP_TYPE", "ZONE_UNIFIED"],
        right_on=["target_date", "COMP_TYPE", "ZONE_UNIFIED"],
        how="inner",
    )
    merged["abs_err"] = (merged["complaints"] - merged["predicted_complaints"]).abs()
    summary = (
        merged.groupby(["COMP_TYPE", "ZONE_UNIFIED"])
        .agg(
            days=("date", "count"),
            total_actual=("complaints", "sum"),
            mae_per_day=("abs_err", "mean"),
            total_abs_err=("abs_err", "sum"),
        )
        .reset_index()
    )
    summary["wape_pct"] = (
        (summary["total_abs_err"] / summary["total_actual"].clip(lower=1)) * 100.0
    ).round(1)
    return summary.drop(columns=["total_abs_err"])
