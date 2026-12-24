"""Seasonal-naive 14-day daily volume baseline (same weekday in prior weeks, N2)."""
from __future__ import annotations

import pandas as pd


def forecast_seasonal_naive(
    history_df: pd.DataFrame,
    origin_date: str | pd.Timestamp,
    horizon_days: int = 14,
) -> pd.DataFrame:
    """Predict daily complaint counts per (COMP_TYPE, ZONE_UNIFIED) using trailing 4-week same-weekday median."""
    origin = pd.Timestamp(origin_date).normalize()
    df = history_df.copy()
    df["date"] = pd.to_datetime(df["date"]).dt.normalize()
    df = df[(df["date"] < origin) & (df["COMP_TYPE"] != "BILLING")]
    df["dow"] = df["date"].dt.day_of_week

    trailing_start = origin - pd.Timedelta(days=28)
    recent = df[df["date"] >= trailing_start]
    grouped = (
        recent.groupby(["COMP_TYPE", "ZONE_UNIFIED", "dow"])["complaints"]
        .median()
        .reset_index(name="predicted_complaints")
    )

    future_dates = pd.date_range(origin, periods=horizon_days, freq="D")
    combos = recent[["COMP_TYPE", "ZONE_UNIFIED"]].drop_duplicates()
    grid = combos.assign(_k=1).merge(
        pd.DataFrame({"target_date": future_dates, "_k": 1}), on="_k"
    ).drop(columns="_k")
    grid["dow"] = grid["target_date"].dt.day_of_week

    preds = grid.merge(grouped, on=["COMP_TYPE", "ZONE_UNIFIED", "dow"], how="left")
    preds["predicted_complaints"] = preds["predicted_complaints"].fillna(0.0)
    return preds[["target_date", "COMP_TYPE", "ZONE_UNIFIED", "predicted_complaints"]]
