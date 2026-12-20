
"""Data ingestion utilities for the Aravali Estates project."""

from __future__ import annotations

from pathlib import Path

import polars as pl


def load_complaint_register(file_path: str | Path) -> pl.DataFrame:
    """Load a complaint register from CSV or Parquet."""

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"Source file not found: {path}")

    suffix = path.suffix.lower()

    if suffix == ".csv":
        return pl.read_csv(path, try_parse_dates=True)

    if suffix == ".parquet":
        return pl.read_parquet(path)

    raise ValueError(
        f"Unsupported file format: {suffix}. Use CSV or Parquet."
    )

