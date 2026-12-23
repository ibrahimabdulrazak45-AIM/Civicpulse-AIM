# Client Decision Log (Aravali Estates / KJSL)

| Date | Open Point | Question | Current Interim Rule / Status | Code Impact |
| :--- | :--- | :--- | :--- | :--- |
| 2026-12 | Open Point 1 | Clock stop (CLOSE_DT vs RESOLVED_DT) | Pending client confirmation; both timestamps retained in staging (RESOLVED_DT shows 72h auto-close offset from Apr 2026). | sql/fact_complaint.sql, aravali_estates/app.py |
| 2026-12 | Open Point 2 | Incident resolution rule | Proposed: incident resolves when its last complaint resolves. | sql/fact_incident.sql |
| 2026-12 | Open Point 4 | Blank zones / non-consumers | Blank zones mapped to UNALLOC (Unallocated). | seeds/map_zone.csv, sql/dim_zone.sql |
| 2026-12 | Zone 7 Split | ZONE 7, 7A, 7B classification | Held as distinct codes under parent Z07 awaiting confirmation. | seeds/map_zone.csv |
| 2026-12 | Holiday List | Official public holiday calendar | Using published MP holiday calendar including lunar dates (seeds/holidays.csv). | seeds/holidays.csv, sql/dim_date.sql |
