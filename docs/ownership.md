# Release 2.0 Area Ownership Roster (Team No. 10)

| Area | Primary Owner | Backup Owner | Release 2.0 Scope |
| :--- | :--- | :--- | :--- |
| **Features** | Bhumika Gandhi | Adigun Adeolu Olushola | Shared training/serving feature pipeline, supply rota joins, 9 AM batch spread, Zone 7 unification, and leakage tests (`N10`–`N12`). |
| **Forecasting** | Adigun Adeolu Olushola | Bhumika Gandhi | 14-day daily complaint volume forecast per `(category group, zone)` and same-weekday seasonal-naive baseline (`N1`–`N2`). |
| **Backtest** | Tejashree Somnath Hake | Adigun Adeolu Olushola | Rolling-origin time-ordered replay evaluation and error reporting by category group and zone (`N3`). |
| **Resolution Model** | Bhumika Gandhi | Tejashree Somnath Hake | Creation-time expected working-hours resolution model with prediction interval, morning at-risk list, and zone error analysis (`N4`–`N6`). |
| **Service** | Abdulrazak Ibrahim Mustapha | Tejashree Somnath Hake | FastAPI prediction endpoints (`/predict/volume`, `/predict/resolution`, `/at-risk`), input validation, and `< 300 ms` p95 latency (`N7`). |
| **Deployment** | Abdulrazak Ibrahim Mustapha | Bhumika Gandhi | MLflow experiment/model registry integration, Docker containerization, GitHub Actions CI, and Streamlit forecast vs. actual view (`N8`–`N9`). |
