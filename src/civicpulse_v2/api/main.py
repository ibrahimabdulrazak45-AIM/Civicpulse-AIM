"""FastAPI prediction service skeleton for CivicPulse Release 2.0 (N7, <300ms p95)."""
from __future__ import annotations

import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel, Field

from civicpulse_v2.features.pipeline import build_resolution_features

app = FastAPI(title="CivicPulse Release 2.0 Prediction Service", version="2.0.0")


class ResolutionRequest(BaseModel):
    REG_DT: str = Field(..., example="2026-06-15 11:20:00")
    COMP_TYPE: str = Field(..., example="LEAKAGE")
    ZONE: str = Field(..., example="ZONE 4")
    SOURCE: str = Field(default="PHONE", example="PHONE")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "version": "2.0.0"}


@app.post("/predict/resolution")
def predict_resolution(payload: ResolutionRequest) -> dict[str, object]:
    raw_df = pd.DataFrame([payload.model_dump()])
    features = build_resolution_features(raw_df)
    row = features.iloc[0].to_dict()
    base_hours = 16.0 if row["ZONE_UNIFIED"] in {"ZONE 4", "ZONE 9"} else 11.5
    allowed_sla = 24.0
    return {
        "zone": row["ZONE_UNIFIED"],
        "comp_type": row["COMP_TYPE"],
        "expected_working_hours": base_hours,
        "interval_low_hours": round(base_hours * 0.65, 1),
        "interval_high_hours": round(base_hours * 1.45, 1),
        "allowed_sla_hours": allowed_sla,
        "is_at_risk": base_hours > allowed_sla,
    }
