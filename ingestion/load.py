"""Weekly loader: landing files -> raw schema, with checks and alerts.

For every source/entity in sources.yml it:
  1. finds new extract files (already-loaded files are skipped by content hash, so a
     re-run is safe and never double-loads)
  2. checks the file's columns against the expected schema
       - missing / renamed column -> ERROR: file is NOT loaded, alert raised
       - unexpected extra column  -> WARN: file is loaded, alert raised
  3. checks row count against the trailing average (sudden drops usually mean a
     broken export, not a quiet week)
  4. appends rows to raw.<source>__<entity> with lineage columns
  5. checks freshness (newest file older than freshness_days -> alert)
Every file outcome goes to raw.load_log; every alert goes to raw.alert_log.

Exit code is 1 if any ERROR was raised, so a scheduler (GitHub Actions, Azure, cron)
marks the run as failed.

    python ingestion/load.py
    WAREHOUSE=snowflake python ingestion/load.py
"""
from __future__ import annotations

import hashlib
import os
import re
import sys
import uuid
from datetime import date, datetime, timezone
from pathlib import Path

import pandas as pd
import yaml

sys.path.insert(0, str(Path(__file__).parent))
from alerts import AlertSink  # noqa: E402
from warehouse import connect  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
LANDING = ROOT / "data" / "landing"
DATE_RE = re.compile(r"(\d{4}-\d{2}-\d{2})\.csv$")


def file_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def loaded_hashes(wh) -> set[str]:
    df = wh.query("select file_hash from raw.load_log where status = 'loaded'")
    return set(df["file_hash"]) if len(df) else set()


def trailing_avg_rows(wh, source: str, entity: str) -> float | None:
    df = wh.query(f"""
        select avg(row_count) as avg_rows from (
            select row_count from raw.load_log
            where source = '{source}' and entity = '{entity}' and status = 'loaded'
            order by loaded_at desc, file_name desc limit 4)""")
    v = df["avg_rows"].iloc[0] if len(df) else None
    return None if v is None or pd.isna(v) else float(v)


def run() -> int:
    cfg = yaml.safe_load((Path(__file__).parent / "sources.yml").read_text())
    defaults = cfg["defaults"]
    wh = connect()
    wh.bootstrap()
    sink = AlertSink()
    run_id = uuid.uuid4().hex[:12]
    done = loaded_hashes(wh)
    log_rows: list[dict] = []
    print(f"Load run {run_id} -> {wh.kind}")

    for source, scfg in cfg["sources"].items():
        for entity, ecfg in scfg["entities"].items():
            files = sorted((LANDING / source / entity).glob("*.csv"))
            expected = ecfg["columns"]
            new = [f for f in files if file_hash(f) not in done]
            loaded_n = 0
            for f in new:
                h = file_hash(f)
                df = pd.read_csv(f, dtype=str, keep_default_na=False, na_values=[""])
                cols = list(df.columns)
                missing = [c for c in expected if c not in cols]
                extra = [c for c in cols if c not in expected]
                status, msg = "loaded", ""

                if missing:
                    status = "rejected"
                    msg = (f"{f.name}: expected column(s) {missing} not found"
                           + (f"; new column(s) {extra}" if extra else "")
                           + ". File not loaded. Check for a vendor report change.")
                    sink.raise_("ERROR", "schema_drift", source, entity, msg)
                else:
                    if extra:
                        sink.raise_("WARN", "schema_drift", source, entity,
                                    f"{f.name}: new column(s) {extra} loaded but not modeled yet")
                        df = df[expected + extra]
                    avg = None if ecfg.get("snapshot") else trailing_avg_rows(wh, source, entity)
                    if avg and len(df) < avg * defaults["min_row_ratio"]:
                        sink.raise_("WARN", "row_count", source, entity,
                                    f"{f.name}: {len(df):,} rows vs trailing avg {avg:,.0f}")
                    m = DATE_RE.search(f.name)
                    df["_extract_date"] = m.group(1) if m else None
                    df["_source_file"] = f.name
                    df["_file_hash"] = h
                    df["_loaded_at"] = datetime.now(timezone.utc).isoformat()
                    try:
                        wh.append(df, "raw", f"{source}__{entity}")
                        loaded_n += 1
                    except Exception as exc:
                        status, msg = "failed", f"{f.name}: {exc}"
                        sink.raise_("ERROR", "load_failure", source, entity, msg)

                log_rows.append({
                    "run_id": run_id, "source": source, "entity": entity, "file_name": f.name,
                    "file_hash": h, "row_count": len(df), "status": status, "message": msg,
                    "loaded_at": datetime.now(timezone.utc).replace(tzinfo=None),
                })
                # write the log as we go so trailing averages include this run's files
                wh.append(pd.DataFrame([log_rows[-1]]), "raw", "load_log")

            # freshness on the newest file present
            if files:
                m = DATE_RE.search(files[-1].name)
                newest = date.fromisoformat(m.group(1)) if m else None
                as_of = date.fromisoformat(os.getenv("AS_OF_DATE", date.today().isoformat()))
                age = (as_of - newest).days if newest else None
                limit = ecfg.get("freshness_days", defaults["freshness_days"])
                if age is not None and age > limit:
                    sink.raise_("WARN", "freshness", source, entity,
                                f"newest extract is {age} days old (limit {limit})")
            else:
                sink.raise_("ERROR", "freshness", source, entity, "no extract files found")

            print(f"  {source}.{entity}: {loaded_n} new file(s) loaded, "
                  f"{len(files) - len(new)} already loaded")

    if sink.alerts:
        wh.append(pd.DataFrame([{
            "run_id": run_id, "level": a.level, "check_name": a.check, "source": a.source,
            "entity": a.entity, "message": a.message,
            "created_at": datetime.fromisoformat(a.created_at).replace(tzinfo=None),
        } for a in sink.alerts]), "raw", "alert_log")

    summary = pd.DataFrame(log_rows)
    if len(summary):
        print(summary.groupby("status")["row_count"].agg(["count", "sum"])
              .rename(columns={"count": "files", "sum": "rows"}).to_string())
    print(f"Done: {len(sink.alerts)} alert(s), "
          f"{'FAILED' if sink.has_errors else 'OK'}")
    wh.close()
    return 1 if sink.has_errors else 0


if __name__ == "__main__":
    sys.exit(run())
