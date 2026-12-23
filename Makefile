.PHONY: rebuild test

rebuild:
	python report/run_findings.py

test:
	cd aravali_estates && pytest
