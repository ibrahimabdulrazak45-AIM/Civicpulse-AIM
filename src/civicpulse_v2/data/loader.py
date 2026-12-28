from __future__ import annotations
from pathlib import Path
import pandas as pd
from civicpulse_v2.features.pipeline import unify_zone

def load_daily_volume_panel(csv_path: str | Path = "aravali_estates/data/processed/complaints_cleaned.csv") -> pd.DataFrame:
    df = pd.read_csv(csv_path)
    df["COMP_TYPE"] = df["COMP_TYPE"].astype(str).str.strip().str.upper()
    df = df[df["COMP_TYPE"] != "BILLING"].copy()
    df["ZONE_UNIFIED"] = df["ZONE"].map(unify_zone)
    df["date"] = pd.to_datetime(df["REG_DT"], format="mixed").dt.normalize()
    counts = df.groupby(["date", "COMP_TYPE", "ZONE_UNIFIED"]).size().reset_index(name="complaints")
    all_dates = pd.date_range(counts["date"].min(), counts["date"].max(), freq="D")
    combos = counts[["COMP_TYPE", "ZONE_UNIFIED"]].drop_duplicates()
    grid = combos.assign(_k=1).merge(pd.DataFrame({"date": all_dates, "_k": 1}), on="_k").drop(columns="_k")
    panel = grid.merge(counts, on=["date", "COMP_TYPE", "ZONE_UNIFIED"], how="left")
    panel["complaints"] = panel["complaints"].fillna(0.0)
    return panel.sort_values(["COMP_TYPE", "ZONE_UNIFIED", "date"]).reset_index(drop=True)
