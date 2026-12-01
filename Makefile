# One command per pipeline step. `make all` runs the full weekly cycle locally.
.PHONY: all data load transform dashboard drift-demo clean

all: data load transform dashboard

data:
	python generate/generate_data.py

load:
	python ingestion/load.py

transform:
	cd dbt && DBT_PROFILES_DIR=. dbt build

dashboard:
	python dashboard/build_dashboard.py

# Simulate a vendor renaming a column: the loader rejects the file and alerts.
drift-demo:
	python generate/generate_data.py --inject-drift
	-python ingestion/load.py
	python generate/generate_data.py

clean:
	rm -rf data dbt/target dbt/logs powerbi/csv
