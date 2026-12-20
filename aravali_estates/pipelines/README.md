# Pipeline orchestration

Prefect flows will be introduced after the initial ingestion and validation steps are stable.

Planned stages:

1. Read source exports without modifying the originals.
2. Validate file structure and required fields.
3. Standardise timestamps, identifiers and categories.
4. Write validated data to Parquet.
5. Query analytical tables with DuckDB.
6. Generate reproducible SLA and zone-level outputs.

Every run should record its input files, run time, validation results and output locations.
