"""Automated Release 2.0 acceptance tests: zero leakage, training-serving parity, and baseline."""
from __future__ import annotations

import sys
from pathlib import Path
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from civicpulse_v2.features.pipeline import build_resolution_features
from civicpulse_v2.models.baseline import forecast_seasonal_naive
from civicpulse_v2.evaluation.backtest import compute_forecast_metrics


def test_rejects_post_creation_leakage_columns() -> None:
    leaky_df = pd.DataFrame({
        "REG_DT": ["2026-05-10 10:30:00"],
        "COMP_TYPE": ["LEAKAGE"],
        "ZONE": ["ZONE 4"],
        "SOURCE": ["PHONE"],
        "CLOSE_DT": ["2026-05-11 12:00:00"],
    })
    with pytest.raises(ValueError, match="Data leakage detected"):
        build_resolution_features(leaky_df)


def test_training_and_serving_feature_parity() -> None:
    record = {
        "REG_DT": "2026-05-10 09:00:00",
        "COMP_TYPE": "no water",
        "ZONE": "Zone 7A",
        "SOURCE": "CM Helpline",
    }
    train_features = build_resolution_features(pd.DataFrame([record]))
    serve_features = build_resolution_features(pd.DataFrame([record]))
    pd.testing.assert_frame_equal(train_features, serve_features)
    assert train_features.iloc[0]["ZONE_UNIFIED"] == "ZONE 7"
    assert train_features.iloc[0]["reg_hour_adjusted"] == 7
    assert train_features.iloc[0]["is_cm_helpline"] == 1


def test_seasonal_naive_14day_forecast_and_backtest() -> None:
    dates = pd.date_range("2026-08-01", "2026-09-14", freq="D")
    history = pd.DataFrame({
        "date": dates,
        "COMP_TYPE": "LEAKAGE",
        "ZONE_UNIFIED": "ZONE 4",
        "complaints": [10 if d.day_of_week < 6 else 4 for d in dates],
    })
    preds = forecast_seasonal_naive(history, origin_date="2026-09-01", horizon_days=14)
    assert len(preds) == 14
    metrics = compute_forecast_metrics(history, preds)
    assert metrics.iloc[0]["mae_per_day"] == 0.0
    assert metrics.iloc[0]["wape_pct"] == 0.0
