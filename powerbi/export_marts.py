"""Export the dbt marts from the local DuckDB warehouse to CSV for Power BI Desktop.

    python powerbi/export_marts.py   ->  powerbi/csv/<table>.csv
"""
from pathlib import Path
import duckdb

ROOT = Path(__file__).resolve().parents[1]
out = Path(__file__).parent / "csv"
out.mkdir(exist_ok=True)
con = duckdb.connect(str(ROOT / "data" / "warehouse.duckdb"), read_only=True)
tables = [r[0] for r in con.execute(
    "select table_name from information_schema.tables where table_schema = 'analytics' order by 1").fetchall()]
for t in tables:
    con.execute(f"copy analytics.{t} to '{out / (t + '.csv')}' (header, delimiter ',')")
    print(f"  {t}.csv")
print(f"Exported {len(tables)} tables to {out.relative_to(ROOT)}")
