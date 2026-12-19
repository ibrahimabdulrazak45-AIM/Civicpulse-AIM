"""Run every SQL file in sql/ in dependency order against the DuckDB database.
Owner: Bhumika Gandhi
Usage: python sql/build.py [db_path] [as_of 'YYYY-MM-DD HH:MM']   (needs stg_complaints to exist)"""
import sys, pathlib, duckdb
ORDER = ["dim_complaint_type", "dim_zone", "dim_locality", "dim_date",
         "fact_complaint", "fact_incident", "daily_zone_type"]
db = sys.argv[1] if len(sys.argv) > 1 else "civicpulse.duckdb"
as_of = sys.argv[2] if len(sys.argv) > 2 else None
con = duckdb.connect(db)
con.execute(f"SET VARIABLE as_of_ts = {'TIMESTAMP ' + repr(as_of) if as_of else 'CAST(now() AS TIMESTAMP)'}")
for name in ORDER:
    con.execute((pathlib.Path(__file__).parent / f"{name}.sql").read_text())
    print(f"{name}: {con.execute(f'SELECT COUNT(*) FROM {name}').fetchone()[0]} rows")
