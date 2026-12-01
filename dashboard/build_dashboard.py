"""Build a self-contained HTML dashboard from the dbt marts.

The page is a lightweight stand-in for the Power BI report so the project can be
viewed in a browser (e.g. GitHub Pages) without a Power BI licence. It includes a
"View as" selector that applies the same row-level security mapping
(analytics.dim_user_practice_access) the Power BI RLS role uses.

    python dashboard/build_dashboard.py   ->  dashboard/index.html
"""
from __future__ import annotations

import json
import os
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
DB = Path(os.getenv("DUCKDB_PATH", ROOT / "data" / "warehouse.duckdb"))


def rows(con, sql):
    cur = con.execute(sql)
    cols = [d[0] for d in cur.description]
    out = []
    for r in cur.fetchall():
        out.append({c: (float(v) if hasattr(v, "as_tuple") else
                        (v.isoformat() if hasattr(v, "isoformat") else v))
                    for c, v in zip(cols, r)})
    return out


def main():
    con = duckdb.connect(str(DB), read_only=True)
    data = {
        "as_of": "2026-11-29",
        "practices": rows(con, "select practice_id, practice_name, region from analytics.dim_practice order by region, practice_id"),
        "access": rows(con, "select user_email, practice_id from analytics.dim_user_practice_access order by 1, 2"),
        "weekly": rows(con, """
            select practice_id, week_start, scheduled, completed, no_shows, new_patients,
                   gross_charges, collections
            from analytics.mart_practice_weekly_kpis order by week_start"""),
        "charges": rows(con, """
            select practice_id, count(*) as lines, sum(is_denied) as denied,
                   sum(open_ar_amount) as open_ar
            from analytics.fct_charges group by 1"""),
        "aging": rows(con, """
            select practice_id, ar_aging_bucket as bucket, sum(open_ar_amount) as amount
            from analytics.fct_charges where ar_aging_bucket is not null group by 1, 2"""),
        "denials": rows(con, """
            select practice_id, denial_reason as reason, count(*) as n
            from analytics.fct_charges where is_denied = 1 group by 1, 2"""),
        "referrals": rows(con, """
            select practice_id, count(*) as received, sum(is_scheduled) as scheduled,
                   count(first_visit_date) as seen, avg(days_to_schedule) as avg_days
            from analytics.fct_referrals group by 1"""),
        "load_log": rows(con, """
            select source, count(*) as files, sum(row_count) as rows_loaded,
                   max(regexp_extract(file_name, '\\d{4}-\\d{2}-\\d{2}')) as latest_extract
            from raw.load_log where status = 'loaded' group by 1 order by 1"""),
    }
    con.close()
    tpl = (Path(__file__).parent / "template.html").read_text()
    out = Path(__file__).parent / "index.html"
    out.write_text(tpl.replace("/*__DATA__*/null", json.dumps(data)))
    print(f"Wrote {out.relative_to(ROOT)} ({out.stat().st_size/1024:.0f} KB)")


if __name__ == "__main__":
    main()
