# Aravali Estates Maintenance Analytics

A data engineering and analytics project to assess maintenance performance across sites and zones, identify late repairs, and produce traceable SLA evidence.

## Technology

- Python 3.11+
- DuckDB for analytical queries
- Parquet for durable analytical storage
- Polars for data preparation
- Pandera for data validation
- Streamlit for the dashboard
- scikit-learn, LightGBM and MLflow for a later predictive-analytics stage
- FastAPI for a later API stage
- Prefect for workflow orchestration
- Docker and GitHub Actions for reproducible execution and CI

## Project principles

1. Preserve source files unchanged.
2. Keep personal information such as resident names and mobile numbers out of analytical outputs.
3. Make SLA calculations deterministic, documented and reproducible.
4. Keep every reported breach traceable to its source complaint and calculation inputs.
5. Separate confirmed facts from assumptions, exclusions and data-quality limitations.
6. Do not use machine-learning predictions as a substitute for contractual SLA calculations.

## Project layout

- `data/raw/`: source exports. Do not commit confidential client data.
- `data/processed/`: cleaned and transformed datasets. Generated files are ignored by Git.
- `data/reference/`: approved reference tables such as site, zone and SLA mappings.
- `src/aravali_estates/`: reusable Python package and pipeline logic.
- `tests/`: automated tests.
- `app/`: Streamlit dashboard.
- `pipelines/`: orchestration workflows.

## Setup

Requires Python 3.11 or newer.

```bash
cd aravali_estates
python -m venv .venv
```

Activate the environment:

- Windows PowerShell: `.venv\Scripts\Activate.ps1`
- macOS/Linux: `source .venv/bin/activate`

Install the project:

```bash
python -m pip install --upgrade pip
pip install -e ".[dev]"
```

Run the starter pipeline:

```bash
python -m aravali_estates.pipeline
```

Run tests:

```bash
pytest
```

Run the dashboard:

```bash
streamlit run app/streamlit_app.py
```

## Current status

Foundation stage only. The starter pipeline confirms that the package can be executed. No complaint data has been loaded and no SLA performance figures have been calculated.

## Before analysis begins

The original Business Requirements Document, Annexure A.3, complaint-register exports, SLA targets, site/zone mappings and approved calculation rules must be supplied and validated. Do not infer contractual targets from complaint priority labels alone.
