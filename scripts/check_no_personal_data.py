"""Check that no personal data appears outside the raw files.
Owner: Bhumika Gandhi
Usage: python scripts/check_no_personal_data.py   (exit code 1 if anything is found)

Looks at every file git tracks (data/raw is git-ignored, so raw files are never tracked) and fails if:
  - a raw file is tracked by git,
  - a CSV has a column named like a person or contact field (consumer, customer, name, mobile, phone, email, address), or
  - any file holds a 10-digit Indian mobile number (starting 6 to 9).
"""
import csv, io, re, subprocess, sys

PERSONAL_COL = re.compile(r"^(CONSUMER.*|CUSTOMER.*|NAME|FULL_NAME|PERSON_NAME|.*MOBILE.*|.*PHONE.*|.*EMAIL.*|.*ADDRESS.*|AADHAAR.*)$", re.I)
MOBILE = re.compile(r"(?<!\d)(?:\+?91[- ]?)?[6-9]\d{9}(?!\d)")

files = subprocess.run(["git", "ls-files"], capture_output=True, text=True, check=True).stdout.split("\n")
files = [f for f in files if f]
problems = []
for f in files:
    if "/data/raw/" in f and not f.endswith(".gitkeep"):
        problems.append(f"{f}: a raw file is tracked by git")
        continue
    try:
        text = open(f, encoding="utf-8").read()
    except (UnicodeDecodeError, IsADirectoryError, FileNotFoundError):
        continue
    if f.endswith(".csv"):
        header = next(csv.reader(io.StringIO(text)), [])
        bad = [c for c in header if PERSONAL_COL.search(c)]
        if bad:
            problems.append(f"{f}: personal columns {bad}")
    for n, line in enumerate(text.splitlines(), 1):
        if MOBILE.search(line):
            problems.append(f"{f}:{n}: looks like a mobile number")
            break
print(f"Checked {len(files)} tracked files.")
if problems:
    print("Personal data found:")
    print("\n".join(problems))
    sys.exit(1)
print("No personal data found outside the raw files.")
