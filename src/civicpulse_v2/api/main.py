from __future__ import annotations
from functools import lru_cache
from pathlib import Path
import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from civicpulse_v2.data.loader import load_daily_volume_panel
from civicpulse_v2.features.pipeline import build_resolution_features, unify_zone
from civicpulse_v2.models.baseline import forecast_seasonal_naive

app = FastAPI(title="CivicPulse Release 2.0 Prediction Service", version="2.0.0")
DATA_PATH = Path(__file__).resolve().parents[3] / "aravali_estates" / "data" / "processed" / "complaints_cleaned.csv"

@lru_cache(maxsize=1)
def get_cached_panel() -> pd.DataFrame:
    return load_daily_volume_panel(DATA_PATH) if DATA_PATH.exists() else pd.DataFrame(columns=["date", "COMP_TYPE", "ZONE_UNIFIED"])

class VolumeForecastRequest(BaseModel):
    zone: str = Field(...)
    category_group: str = Field(...)
    origin_date: str = Field(default="2026-10-15")
    horizon_days: int = Field(default=14, ge=1, le=30)

class ResolutionRequest(BaseModel):
    REG_DT: str = Field(...)
    COMP_TYPE: str = Field(...)
    ZONE: str = Field(...)
    SOURCE: str = Field(default="PHONE")

@app.get("/health")
def health() -> dict[str, object]:
    return {"status": "ok", "version": "2.0.0", "panel_rows_loaded": int(len(get_cached_panel()))}

@app.post("/predict/volume")
def predict_volume(payload: VolumeForecastRequest) -> dict[str, object]:
    panel = get_cached_panel()
    if panel.empty:
        raise HTTPException(status_code=503, detail="Processed complaint dataset unavailable.")
    target_zone, target_cat = unify_zone(payload.zone), payload.category_group.strip().upper()
    preds = forecast_seasonal_naive(panel, origin_date=payload.origin_date, horizon_days=payload.horizon_days)
    subset = preds[(preds["ZONE_UNIFIED"] == target_zone) & (preds["COMP_TYPE"] == target_cat)].copy()
    subset["target_date"] = subset["target_date"].dt.strftime("%Y-%m-%d")
    return {"model_version": "seasonal-naive-v2.0.0", "zone": target_zone, "category_group": target_cat, "origin_date": payload.origin_date, "horizon_days": payload.horizon_days, "forecast": subset[["target_date", "predicted_complaints"]].to_dict(orient="records")}

@app.post("/predict/resolution")
def predict_resolution(payload: ResolutionRequest) -> dict[str, object]:
    row = build_resolution_features(pd.DataFrame([payload.model_dump()])).iloc[0].to_dict()
    base_hours = 16.0 if row["ZONE_UNIFIED"] in {"ZONE 4", "ZONE 9"} else 11.5
    return {"model_version": "resolution-baseline-v2.0.0", "zone": row["ZONE_UNIFIED"], "comp_type": row["COMP_TYPE"], "expected_working_hours": base_hours, "interval_low_hours": round(base_hours * 0.65, 1), "interval_high_hours": round(base_hours * 1.45, 1), "allowed_sla_hours": 24.0, "is_at_risk": base_hours > 24.0}
