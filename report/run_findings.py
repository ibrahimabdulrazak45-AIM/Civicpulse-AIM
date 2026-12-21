"""Rebuild every number in report/findings.md.
Owner: Bhumika Gandhi
Usage (from repo root): python report/run_findings.py [path to complaints_cleaned.csv]"""
import sys, duckdb
src = sys.argv[1] if len(sys.argv) > 1 else "aravali_estates/data/processed/complaints_cleaned.csv"
con = duckdb.connect()
con.execute("SET VARIABLE as_of_ts = TIMESTAMP '2026-10-31 23:59'")
con.execute(f"SET VARIABLE src_csv = '{src}'")
for f in ["sql/dim_complaint_type.sql", "sql/dim_zone.sql", "sql/dim_locality.sql", "sql/dim_date.sql",
          "report/stg_complaints.sql", "sql/fact_complaint.sql", "sql/fact_incident.sql",
          "sql/daily_zone_type.sql", "report/findings_queries.sql"]:
    con.execute(open(f).read())
for v in ["q5_totals", "q7_late_split", "q1_zone_late", "q6_month_group", "q3_open_overdue", "q4_how_late", "q8_return_terms"]:
    print(f"\n== {v}"); print(con.sql(f"SELECT * FROM {v}").df().to_string(index=False))
