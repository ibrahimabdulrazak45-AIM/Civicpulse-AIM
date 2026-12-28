# CivicPulse Release 2.0 — Technical Design Update

**Document ID:** `docs/design_v2.md`
**Project:** CivicPulse Phase 2: Forecasting and Resolution-Time Models (`v2.0.0`)
**Client:** Kshipra Jal Seva Limited (KJSL), Ujjain (`LV/DEL/R2/2026-121`)
**Team:** Team No. 10 (Abdulrazak Ibrahim Mustapha, Adigun Adeolu Olushola, Bhumika Gandhi, Tejashree Somnath Hake)

## 1. Requirements Traceability Matrix
| Req ID | Requirement | Module Path | Automated Verification |
| :--- | :--- | :--- | :--- |
| **N1–N2** | 14-day daily volume forecast per `(category_group, zone)` + seasonal-naive baseline | `src/civicpulse_v2/models/baseline.py` | `test_seasonal_naive_14day_forecast_and_backtest` |
| **N3** | Rolling-origin time-ordered backtest reporting MAE & WAPE by group and zone | `src/civicpulse_v2/evaluation/backtest.py` | `compute_forecast_metrics` |
| **N4–N6** | Creation-time resolution model + prediction interval + morning at-risk triage + zone error analysis | `src/civicpulse_v2/models/resolution_model.py` | `test_rejects_post_creation_leakage_columns` |
| **N7** | FastAPI prediction service answering within 300 ms at p95 | `src/civicpulse_v2/api/main.py` | `/health` & `/predict/resolution` latency check |
| **N8–N9** | MLflow experiment/model registry + Streamlit Forecast vs. Actual view | `aravali_estates/app.py` | MLflow `@champion` run + UI integration |
| **N10–N13** | Supply rota flags, 9 AM batch spread, Zone 7 unification, CM Helpline SLA | `src/civicpulse_v2/features/pipeline.py` | `test_training_and_serving_feature_parity` |

## 2. Shared Feature Pipeline & Edge-Case Rules (`Annexure A.3`)
- **Strict Allowlist / Denylist:** Only creation-time columns (`REG_DT`, `COMP_TYPE`, `ZONE`, `SOURCE`) are permitted; `CLOSE_DT`, `RESOLVED_DT`, `STATUS`, and post-creation durations raise an immediate `ValueError`.
- **Zone 7 Continuity (`N12`):** `ZONE 7`, `ZONE 7A`, and `ZONE 7B` normalize to `ZONE 7` for historical continuity.
- **9:00 AM Batch Spread (`N11`):** App and CM Helpline tickets timestamped at exact `09:00` are shifted to `07:00` prior to hour-of-day feature extraction.
- **Sparse History Fallback:** If a `(COMP_TYPE, ZONE_UNIFIED)` pair has fewer than 4 observations for a target weekday in the trailing 28 days, fall back to the zone-level weekday median, then global category median, and finally `0.0` (with zero-denominator protection in WAPE).

## 3. Modeling, Backtesting & FastAPI Contract
- **Volume Forecasting:** Trailing 4-week same-weekday median baseline benchmarked against LightGBM (`poisson`/`tweedie`) across rolling monthly origins (Jul–Oct 2026).
- **Resolution-Time & Intervals:** LightGBM quantile models (`p10`, `p50`, `p90`) trained in working hours (`10:00–17:30` Mon–Sat, excluding holidays) or 24-hour clock per complaint category; tickets where `p50 > allowed_sla_hours` flag as `is_at_risk = True`.
- **FastAPI Endpoints (`< 300 ms` p95):** `GET /health` (service + model readiness), `POST /predict/volume`, `POST /predict/resolution`, and `GET /at-risk/morning`.
