"""Thin warehouse adapter so the same loader runs on DuckDB (local/CI) or Snowflake.

    WAREHOUSE=duckdb     (default) -> data/warehouse.duckdb
    WAREHOUSE=snowflake            -> uses SNOWFLAKE_ACCOUNT, SNOWFLAKE_USER,
                                      SNOWFLAKE_PASSWORD, SNOWFLAKE_ROLE (LOADER_ROLE),
                                      SNOWFLAKE_WAREHOUSE, SNOWFLAKE_DATABASE
Raw tables are all-text on purpose: typing happens in dbt staging, so a bad value in an
extract becomes a test failure we can see, not a load crash at 2 a.m.
"""
from __future__ import annotations

import os
from datetime import date, datetime
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


class Warehouse:
    kind: str

    def query(self, sql: str) -> pd.DataFrame: ...
    def execute(self, sql: str) -> None: ...
    def append(self, df: pd.DataFrame, schema: str, table: str) -> None: ...
    def close(self) -> None: ...

    def bootstrap(self):
        if self.kind == "duckdb":  # in Snowflake the schema comes from 01_setup.sql
            self.execute("create schema if not exists raw")
        self.execute("""
            create table if not exists raw.load_log (
                run_id varchar, source varchar, entity varchar, file_name varchar,
                file_hash varchar, row_count integer, status varchar, message varchar,
                loaded_at timestamp)""")
        self.execute("""
            create table if not exists raw.alert_log (
                run_id varchar, level varchar, check_name varchar, source varchar,
                entity varchar, message varchar, created_at timestamp)""")


class DuckDBWarehouse(Warehouse):
    kind = "duckdb"

    def __init__(self, path: Path | None = None):
        import duckdb
        self.path = path or Path(os.getenv("DUCKDB_PATH", ROOT / "data" / "warehouse.duckdb"))
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.con = duckdb.connect(str(self.path))

    def query(self, sql):
        return self.con.execute(sql).df()

    def execute(self, sql):
        self.con.execute(sql)

    def append(self, df, schema, table):
        self.con.register("_incoming", df)
        exists = self.con.execute(
            "select count(*) from information_schema.tables where table_schema=? and table_name=?",
            [schema, table]).fetchone()[0]
        if exists:
            self.con.execute(f'insert into {schema}."{table}" by name select * from _incoming')
        else:
            self.con.execute(f'create table {schema}."{table}" as select * from _incoming')
        self.con.unregister("_incoming")

    def close(self):
        self.con.close()


class SnowflakeWarehouse(Warehouse):
    kind = "snowflake"

    def __init__(self):
        import snowflake.connector
        from snowflake.connector.pandas_tools import write_pandas
        self._write_pandas = write_pandas
        self.con = snowflake.connector.connect(
            account=os.environ["SNOWFLAKE_ACCOUNT"], user=os.environ["SNOWFLAKE_USER"],
            password=os.environ["SNOWFLAKE_PASSWORD"],
            role=os.getenv("SNOWFLAKE_ROLE", "LOADER_ROLE"),
            warehouse=os.getenv("SNOWFLAKE_WAREHOUSE", "LOAD_WH"),
            database=os.getenv("SNOWFLAKE_DATABASE", "PAIN_ANALYTICS"),
        )

    def query(self, sql):
        cur = self.con.cursor()
        cur.execute(sql)
        df = cur.fetch_pandas_all()
        df.columns = [c.lower() for c in df.columns]
        return df

    def execute(self, sql):
        self.con.cursor().execute(sql)

    def append(self, df, schema, table):
        df = df.copy()
        # write_pandas ships pandas datetimes as integer epochs, which Snowflake refuses to
        # put into TIMESTAMP columns. Send them as ISO text; Snowflake casts text cleanly.
        for c in df.columns:
            if pd.api.types.is_datetime64_any_dtype(df[c]) or (
                    df[c].dtype == object and len(df) and isinstance(df[c].iloc[0], (datetime, date))):
                df[c] = df[c].map(lambda v: v.isoformat(sep=" ") if hasattr(v, "isoformat") and v == v else None)
        df.columns = [c.upper() for c in df.columns]
        self._write_pandas(self.con, df, table_name=table.upper(), schema=schema.upper(),
                           auto_create_table=True, quote_identifiers=False)

    def close(self):
        self.con.close()


def connect() -> Warehouse:
    kind = os.getenv("WAREHOUSE", "duckdb").lower()
    return SnowflakeWarehouse() if kind == "snowflake" else DuckDBWarehouse()
