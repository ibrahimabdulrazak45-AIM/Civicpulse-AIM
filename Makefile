# Owner: Bhumika Gandhi
# One command rebuilds everything from the raw files (docs/design.md section 3).
rebuild:
	python scripts/rebuild.py

check-privacy:
	python scripts/check_no_personal_data.py

.PHONY: rebuild check-privacy
