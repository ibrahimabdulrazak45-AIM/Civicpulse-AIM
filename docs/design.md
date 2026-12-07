CivicPulse Release 1.0: Design Document

Client: Kshipra Jal Seva Limited (KJSL), Ujjain
Reference: BRD LV/DEL/BRD/2026-121 v1.0
Owner: Bhumika Gandhi
Status: Draft for approval (mentor: Chandan Mishra; client contact: Rekha Chouhan)

1. Purpose

This document proposes how Release 1.0 meets the BRD: the DuckDB tables, the row checks and their reason codes, how each raw column is handled, the measures, and the open points that block final rules. It is based on a full profile of the 12 monthly files (31,845 rows) and the targets file.

2. What the data actually contains

Finding | Count | Effect on design
Total rows across 12 files | 31,845 | Matches BRD acceptance 12.1
Exact duplicate rows (all columns same) | 209 | Set aside as DUP_EXACT
COMP_NO seen more than once in a file (different SOURCE) | 1,799 rows | Rule 7: keep one, set the rest aside as DUP_CHANNEL
COMP_NO repeated across files | 0 | Natural key is safe across months
REG_DT formats | 3 (dd-mm-yyyy HH:MM, dd/mm/yy hh:mm AM/PM, ISO yyyy-mm-ddTHH:MM:SS) | Parsed by rule, each recorded in reg_dt_format
CLOSE_DT earlier than REG_DT | 357 | Set aside as CLOSE_BEFORE_REG
COMP_TYPE raw spellings | 21 values for 9 real types | Mapped through map_complaint_type
TEST rows | 102 | Set aside as TEST_ROW (rule 6)
BILLING rows | 2,876 | Loaded, flagged is_billing, excluded from all measures (rule 4)
TANKER REQUEST rows | 1,249 | Loaded, flagged, excluded until open point 5 is answered
ZONE blank | 1,269 (4.0%) | Loaded as Unallocated (rule 5), not set aside
ZONE spellings | 22 values, incl. ZONE 7, 7A, 7B | Mapped through map_zone; Zone 7 split is a question
STATUS | 4 values in mixed case | Upper-cased
LOCALITY | 10 spellings for 8 places | Mapped (Freeganj/freeganj, Nanakheda/Nana kheda)
RESOLVED_DT | Blank Nov 2025 to Mar 2026; from Apr 2026 it is always exactly CLOSE_DT minus 72 hours | Not trusted as a clock stop; see section 8
September 2026 file | 4 rows registered outside September | Set aside as WRONG_MONTH; cause asked under open point 6

3. Pipeline and storage

data/raw (all CSV files)  (never edited, git-ignored)
load (Python, one command per month) then raw_complaints (Parquet, per month)
check (pandera rules) then rejects and stg_complaints
build (documented SQL in sql/) then all dim tables, fact_complaint, fact_incident, daily_zone_type
measures (sql/measures.sql, one place) then dashboard (Streamlit), regulator return

One command rebuilds everything: make rebuild (runs all 12 files in any order). One month: python -m civicpulse load data/raw/KJSL_complaints_2026_04.csv.

4. Tables

4.1 Load layer

raw_complaints (one row per source row, all text, personal data columns removed at load)

Column | Type | Notes
source_file | VARCHAR | File name
file_month | VARCHAR | yyyy_mm from the file name
row_number | INTEGER | Line in the file, 1 = first data row
row_hash | VARCHAR | SHA-256 of the raw row, used for idempotent reload
comp_no, reg_dt, close_dt, comp_type, zone, status, source, locality, resolved_dt | VARCHAR | As received
run_id | VARCHAR | Load that wrote the row

CONSUMER and MOBILE are never written to any table, log or Parquet file (Annexure A.3). Rows with the same COMP_NO are compared on all other columns, not on the name or phone.

run_log

Column | Type | Notes
run_id | VARCHAR | UUID
source_file | VARCHAR | 
file_sha256 | VARCHAR | Detects a changed resend of the same month
started_at, finished_at | TIMESTAMP | 
duration_s | DOUBLE | R3 time taken
rows_read | INTEGER | 
rows_loaded | INTEGER | 
rows_set_aside | INTEGER | 
balanced | BOOLEAN | rows_read = rows_loaded plus rows_set_aside (R6)
status | VARCHAR | SUCCESS, FAILED, SKIPPED_UNCHANGED

rejects (R5: nothing is dropped or silently corrected)

Column | Type | Notes
source_file, row_number | VARCHAR, INTEGER | Points back to the exact raw row
comp_no | VARCHAR | 
reason_code | VARCHAR | From section 5
reason_detail | VARCHAR | E.g. the unparseable value
run_id | VARCHAR | 

4.2 Staging

stg_complaints: one row per loaded raw row with typed and standardised values: comp_no, reg_ts, close_ts, resolved_ts, type_code, zone_code, status, source, locality_code, reg_dt_format, corrections (list of rules applied, e.g. ZONE_MAPPED, TYPE_MAPPED), source_file, row_number.

4.3 Dimensions

dim_complaint_type

type_code | type_name | time_allowed_hrs | clock | in_measures
LEAKAGE | Leakage | 24 | WORKING | yes
NO_WATER | No water | 12 | 24X7 | yes
LOW_PRESSURE | Low pressure | 48 | WORKING | yes
SEWER_OVERFLOW | Sewer overflow | 8 | 24X7 | yes
CONTAMINATED | Contaminated water | 24 | 24X7 | yes
METER_FAULT | Meter fault | 72 | WORKING | yes
BILLING | Billing | none | none | no (rule 4)
TANKER | Tanker request | none | none | no, pending open point 5

Plus valid_from, valid_to so a target change (open point 3) can be added without code changes.

map_complaint_type (seed CSV, raw value to type_code): LEAKAGE, Leakage, LEAKAGE., Leak, Leakage - Main Line to LEAKAGE; NO WATER, No Water, NO WATER SUPPLY, No supply to NO_WATER; LOW PRESSURE, Low Pressure, LOW PR. to LOW_PRESSURE; SEWER OVERFLOW, Sewer Overflow, SEWERAGE OVERFLOW, Chamber overflow to SEWER_OVERFLOW. "Leakage - Main Line" and "Chamber overflow" are to be confirmed with the client (section 8).

dim_zone: zone_code (Z01 to Z12, UNALLOC), zone_name. map_zone maps ZONE 4, Zone 4, Z-04, ZONE-4 to Z04 and blank to UNALLOC. ZONE 7A and 7B are held as their own codes under parent Z07 until the client answers.

dim_locality: locality_code, locality_name, from a seed map of the 10 spellings.

dim_date: date, year_month, weekday, is_working_day (Mon to Sat, not a public holiday), is_holiday, work_start 10:00, work_end 17:30 (rule 3, R21).

4.4 Facts

fact_complaint (grain: one complaint)

Column | Notes
comp_no | Key
reg_ts, reg_date, reg_month | Rule 1: month of registration
stop_ts | Clock stop, from CLOSE_DT or RESOLVED_DT per open point 1
type_code, zone_code, locality_code, source | 
status | OPEN, IN PROGRESS, RESOLVED, CLOSED
is_open | No stop_ts
hours_elapsed | Clock hours, registration to stop
hours_counted | Working or 24x7 hours per type clock
time_allowed_hrs | From dim_complaint_type valid on reg_date
due_ts | Registration plus time allowed on that clock
within_time | hours_counted is not more than time_allowed_hrs
incident_id | From fact_incident
in_measures | False for billing, tanker

fact_incident (grain: one incident, R15)

Complaints of the same type, zone and locality whose registration is within 6 hours of the previous complaint in the group form one incident (rolling chain, documented as a choice).

Column | Notes
incident_id | type-zone-locality-first reg_ts
type_code, zone_code, locality_code | 
first_reg_ts, last_reg_ts | 
complaint_count | 
stop_ts | Last complaint resolved (R17), pending open point 2
within_time | Measured from first_reg_ts

daily_zone_type (R9, R14)

date, zone_code, type_code, opened, closed, open_at_end_of_day, overdue_at_end_of_day, open_age_0_1d, open_age_1_3d, open_age_3_7d, open_age_7d_plus, for complaints and again for incidents (unit column: COMPLAINT or INCIDENT).

regulator_return_snapshot (R22, R23)

return_month, type_code, registered, within_time, late, pending, pct_within_time, frozen_at, run_id. When a month's return is produced it is written once and never recomputed. Later loads cannot change it; acceptance 12.6 is tested on April 2026.

5. Row checks and reason codes

A row is set aside only when it cannot be a valid complaint. Fixable presentation problems (case, spelling, date format, blank zone) are loaded with the correction recorded in corrections.

Code | Meaning | Check stage
BAD_STRUCTURE | Wrong number of columns or row cannot be parsed as CSV | Structure
MISSING_COMP_NO | Complaint number is blank | Structure
BAD_COMP_NO | Complaint number does not match KJ followed by 6 digits | Structure
MISSING_REG_DT | Registration date is blank | Structure
BAD_REG_DT | Registration date matches none of the three known formats | Valid values
BAD_CLOSE_DT | Close date is present but cannot be parsed | Valid values
UNKNOWN_TYPE | Complaint type is not in the type map | Valid values
UNKNOWN_ZONE | Zone is not blank and not in the zone map | Valid values
UNKNOWN_STATUS | Status is not OPEN, IN PROGRESS, RESOLVED or CLOSED in any case | Valid values
TEST_ROW | Complaint type is TEST, not a complaint (rule 6) | Valid values
CLOSE_BEFORE_REG | Close time is earlier than registration time | Sense
STATUS_DATE_CONFLICT | Status OPEN or IN PROGRESS with a close date, or CLOSED or RESOLVED without one | Sense
FUTURE_DATE | A date is after the file's export date | Sense
WRONG_MONTH | Registration date falls outside the month in the file name | Sense
DUP_EXACT | Row is identical to an earlier row in the same file | Duplicates
DUP_CHANNEL | Same COMP_NO as an earlier row with the same details, logged through another channel (rule 7); the first row by file order is kept | Duplicates
DUP_CONFLICT | Same COMP_NO as an earlier row but different date, type or zone; both rows set aside for review | Duplicates

Every code has a pandera rule and a unit test (Annexure A.4). The monthly data quality note (R7) is a query over rejects: count by code with three example row references, no personal data.

6. Reloads and idempotency (R1, R2)

1. A load is keyed on file_month. Reloading a month deletes that month's rows from raw, staging and rejects and writes them again inside one DuckDB transaction.
2. If file_sha256 is unchanged the load is logged as SKIPPED_UNCHANGED and nothing changes.
3. Facts and the daily table are rebuilt from staging after each load, so order does not matter.
4. Frozen regulator returns are never touched by a reload.
5. Test: load April twice and assert identical row counts and table hashes.

7. Measures (defined once in sql/measures.sql)

Measure | Definition
Registered | Complaints with reg_date in the period, in_measures = true
Resolved | Complaints with stop_ts in the period
Open backlog | Complaints with reg_ts at or before end of day and no stop_ts by then
Backlog age | End of day minus reg_ts, bucketed
Time to resolve | Median and 90th percentile of hours_elapsed, in hours, resolved complaints only
Within time % | within_time / resolved, 1 decimal; whole number in the return (rule 8)
Overdue | Open and now past due_ts, oldest first, by zone (R20)

Each is computed for unit = COMPLAINT and unit = INCIDENT (R16).

Working-hours clock: only time between 10:00 and 17:30, Monday to Saturday, excluding holidays, is counted. A complaint registered at 08:12 starts counting at 10:00.

8. Questions for the client (blocking final rules)

1. Clock stop (open point 1). From April 2026, RESOLVED_DT is always exactly 72 hours before CLOSE_DT, and in about 86% of those rows it falls before the registration time. It looks back-calculated from the 3-day auto-close, not a real time. We propose stopping the clock at CLOSE_DT for all 12 months, so all months are measured the same way. Please confirm.
2. Incident resolution (open point 2). We propose: an incident is resolved when its last complaint is resolved. Is that acceptable to Ms. Joshi?
3. Targets (open point 3). Did any time allowed change between Nov 2025 and Oct 2026?
4. Zone 7, 7A, 7B. About 4,000 rows use the three labels. Is Zone 7 now split into 7A and 7B, and from when? Should they count as one zone of the 12?
5. Tanker requests (open point 5). 1,249 rows. Are they complaints?
6. September 2026 (open point 6). What changed in this export? We found 4 rows registered outside September.
7. Duplicates. When the same COMP_NO comes through two channels, which channel's row should be kept?
8. Mapping. Is "Leakage - Main Line" a leakage complaint, and is "Chamber overflow" a sewer overflow?
9. Holidays (R21). We have not received the public holiday list due on 28 November.
10. Non-consumers (open point 4). Is there a field that identifies non-consumers? Blank zones go to Unallocated for now.

9. Measurable targets (BRD section 10)

Expectation | Target
Readable on a projector | Minimum 18 pt text, max 6 elements per page
Fast filters (R27) | Every figure within 2 s on the full 12 months
Next month loads without code change | November 2026 file loads with only a file drop
Rebuild in front of the client | make rebuild from clean clone in under 5 minutes
No personal data | CI test greps all outputs and the repo for names and 10-digit numbers
Explain differences row by row | Every set-aside row traceable to file and line

10. Risks

Risk | Mitigation
Clock stop not agreed in time | Both stop columns kept; measure switches by one config value
Zone 7 split changes zone ranking | Zone parent column allows both views
Incident window splits a long burst | Rolling-chain rule documented; checked against a hand count (acceptance 12.4)
Personal data leaks into logs | Columns dropped at read, before any logging
Return restated after a reload | Frozen snapshot table, test on April 2026

11. Decision log

Kept in docs/decisions.md. Each answer from the client is recorded with date, question, answer and the code change it caused.
