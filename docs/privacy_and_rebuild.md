<!-- Owner: Bhumika Gandhi -->
# Personal data and one-command rebuild: check results

Owner: Bhumika Gandhi. Checked on 22 Dec 2026 against the main branch.

## 1. No personal data outside the raw files

The raw complaint files have two personal columns, CONSUMER_NAME and MOBILE. They are allowed only in `aravali_estates/data/raw/`, which git ignores, so they are never committed.

What was checked:

| Check | Result |
|---|---|
| Raw files tracked by git, now or in any past commit | None. Only `data/raw/.gitkeep` |
| Personal columns in the three processed CSVs | None. All three keep only the 9 allowed columns |
| 10-digit mobile numbers in any tracked file | None found |
| Personal columns in SQL tables, the report and the dashboard | None. They all read the processed CSVs |

`python scripts/check_no_personal_data.py` repeats these checks on every tracked file and fails if it finds a personal column, a mobile number, or a raw file added to git. It runs at the end of every rebuild.

## 2. One command rebuilds everything

```
make rebuild
```

(or `python scripts/rebuild.py` where `make` isn't installed)

1. Reads every CSV in `aravali_estates/data/raw/`, in any order.
2. Keeps only the 9 allowed columns, so personal data is dropped at load.
3. Sets aside TEST_ROW, DUP_EXACT and DUP_CHANNEL rows instead of dropping them.
4. Writes the three processed CSVs and checks rows read = cleaned + duplicates + rejected.
5. Builds every table in `sql/` and every number in `report/findings.md`.
6. Runs the personal data check.

Tested on the full year: rows read 31,845 = cleaned 30,945 + duplicates 798 + rejected 102, the same counts as the files already in the repo. Running it twice gives identical files.

## 3. Still to do

- The design document plans pandera checks for every reason code. This rebuild covers TEST_ROW and the two duplicate codes; the other codes are applied later, in `report/stg_complaints.sql`, or not yet.
- `aravali_estates/src/aravali_estates/pipeline.py` is still a stub. `make rebuild` is the working entry point until it is replaced.
