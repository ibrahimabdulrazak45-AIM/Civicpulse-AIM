from __future__ import annotations
import sys, time
from pathlib import Path
import numpy as np
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from civicpulse_v2.data.loader import load_daily_volume_panel
from civicpulse_v2.evaluation.backtest import run_rolling_origin_backtest
from civicpulse_v2.api.main import app

def test_real_data_rolling_origin_backtest() -> None:
    panel = load_daily_volume_panel(ROOT / "aravali_estates" / "data" / "processed" / "complaints_cleaned.csv")
    assert "BILLING" not in set(panel["COMP_TYPE"]) and "ZONE 7A" not in set(panel["ZONE_UNIFIED"])
    results = run_rolling_origin_backtest(panel)
    assert len(results) > 0 and (results["days"] == 56).all()

def test_api_endpoints_and_p95_latency_under_300ms() -> None:
    client = TestClient(app)
    assert client.get("/health").status_code == 200
    latencies_ms = []
    for _ in range(25):
        t0 = time.perf_counter()
        resp = client.post("/predict/volume", json={"zone": "ZONE 4", "category_group": "LEAKAGE", "origin_date": "2026-10-15", "horizon_days": 14})
        latencies_ms.append((time.perf_counter() - t0) * 1000.0)
        assert resp.status_code == 200 and len(resp.json()["forecast"]) == 14
    assert float(np.percentile(latencies_ms, 95)) < 300.0
