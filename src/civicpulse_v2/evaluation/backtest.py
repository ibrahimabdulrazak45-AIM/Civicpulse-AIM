from __future__ import annotations
from typing import Sequence
import pandas as pd
from civicpulse_v2.models.baseline import forecast_seasonal_naive

def compute_forecast_metrics(actual_df: pd.DataFrame, pred_df: pd.DataFrame) -> pd.DataFrame:
    merged = actual_df.merge(pred_df, left_on=["date", "COMP_TYPE", "ZONE_UNIFIED"], right_on=["target_date", "COMP_TYPE", "ZONE_UNIFIED"], how="inner")
    merged["abs_err"] = (merged["complaints"] - merged["predicted_complaints"]).abs()
    summary = merged.groupby(["COMP_TYPE", "ZONE_UNIFIED"]).agg(days=("date", "count"), total_actual=("complaints", "sum"), mae_per_day=("abs_err", "mean"), total_abs_err=("abs_err", "sum")).reset_index()
    summary["mae_per_day"] = summary["mae_per_day"].round(3)
    summary["wape_pct"] = ((summary["total_abs_err"] / summary["total_actual"].clip(lower=1)) * 100.0).round(1)
    return summary.drop(columns=["total_abs_err"])

def run_rolling_origin_backtest(panel_df: pd.DataFrame, origin_dates: Sequence[str | pd.Timestamp] = ("2026-07-01", "2026-08-01", "2026-09-01", "2026-10-01"), horizon_days: int = 14) -> pd.DataFrame:
    all_preds = []
    for origin in origin_dates:
        origin_ts = pd.Timestamp(origin).normalize()
        preds = forecast_seasonal_naive(panel_df, origin_date=origin_ts, horizon_days=horizon_days)
        preds["origin_date"] = origin_ts
        all_preds.append(preds)
    return compute_forecast_metrics(panel_df, pd.concat(all_preds, ignore_index=True))
