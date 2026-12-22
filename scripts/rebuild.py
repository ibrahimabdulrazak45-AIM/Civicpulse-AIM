"""One command rebuilds everything from the raw files: python scripts/rebuild.py  (or: make rebuild)
Owner: Bhumika Gandhi

Steps (docs/design.md section 3):
  1. Read every CSV in aravali_estates/data/raw/, in any order.
  2. Drop personal data at load: only the 9 allowed columns are kept, so CONSUMER_NAME, MOBILE or any
     other extra column never leaves the raw folder.
  3. Set aside TEST_ROW, DUP_EXACT and DUP_CHANNEL rows (design doc section 5), never dropping them.
  4. Write the three processed CSVs, then build every SQL table and every number in report/findings.md,
     then run the personal data check.
Running it twice gives the same output, because each run starts again from the raw files.
"""
import csv, glob, os, subprocess, sys

RAW = "aravali_estates/data/raw"
OUT = "aravali_estates/data/processed"
KEEP = ["COMP_NO", "REG_DT", "CLOSE_DT", "COMP_TYPE", "ZONE", "STATUS", "SOURCE", "LOCALITY", "RESOLVED_DT"]


def main() -> int:
    files = sorted(glob.glob(os.path.join(RAW, "*.csv")))
    if not files:
        print(f"No raw files in {RAW}. Unzip KJSL_complaints_Nov25_Oct26.zip there first.")
        return 1
    clean, dups, rejected = [], [], []
    seen_rows, seen_comp = set(), set()
    read = 0
    for f in files:
        with open(f, newline="", encoding="utf-8-sig") as fh:
            rdr = csv.DictReader(fh)
            missing = [c for c in KEEP if c not in (rdr.fieldnames or [])]
            if missing:
                print(f"{f}: missing columns {missing}")
                return 1
            dropped = [c for c in rdr.fieldnames if c not in KEEP]
            for r in rdr:
                read += 1
                row = {c: (r[c] or "").strip() for c in KEEP}   # personal columns are never copied
                key = tuple(row.values())
                if row["COMP_TYPE"].upper() == "TEST":
                    rejected.append(row)                        # TEST_ROW
                elif key in seen_rows or row["COMP_NO"] in seen_comp:
                    dups.append(row)                            # DUP_EXACT or DUP_CHANNEL
                else:
                    clean.append(row)
                seen_rows.add(key)
                seen_comp.add(row["COMP_NO"])
        print(f"{os.path.basename(f)}: personal columns dropped at load: {dropped or 'none'}")
    os.makedirs(OUT, exist_ok=True)
    for name, rows in [("complaints_cleaned", clean), ("complaints_duplicates", dups), ("complaints_rejected", rejected)]:
        with open(os.path.join(OUT, name + ".csv"), "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=KEEP)
            w.writeheader()
            w.writerows(rows)
    print(f"Rows read {read} = cleaned {len(clean)} + duplicates {len(dups)} + rejected {len(rejected)}")
    assert read == len(clean) + len(dups) + len(rejected)
    for step in [[sys.executable, "report/run_findings.py", os.path.join(OUT, "complaints_cleaned.csv")],
                 [sys.executable, "scripts/check_no_personal_data.py"]]:
        subprocess.run(step, check=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
