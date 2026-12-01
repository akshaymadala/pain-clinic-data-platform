# Runbook: weekly data load

**Schedule:** Monday 6:17 AM ET (GitHub Actions `weekly-pipeline`; Azure or Snowflake
tasks in production). Power BI refresh follows at 7:00 AM.

## Normal run
`load.py` loads new files only → `dbt build` (models + tests) → dashboard/Power BI refresh.
Success = workflow green, `raw.load_log` shows this week's files as `loaded`, no ERROR
rows in `raw.alert_log`.

## When an alert fires
| Alert | Meaning | What to do |
|---|---|---|
| `schema_drift` ERROR | Vendor renamed/removed a column. File was **not** loaded. | Compare the file header to `sources.yml`. If the vendor changed the report, update `sources.yml` and the staging model, then re-run `load.py` (it picks up the rejected file because it was never logged as loaded). Dashboards still show last week's data; tell report owners. |
| `schema_drift` WARN | New extra column. File loaded. | Decide with the requester whether to model it; otherwise ignore. |
| `row_count` WARN | File has < 50% of the trailing 4-week average. | Check for a holiday or partial export. If partial, ask the practice to re-export; the new file (new hash) loads and staging keeps the latest extract per key. |
| `freshness` WARN | No new file in 8+ days. | Check the export schedule / SFTP / API credentials with the source owner. |
| `load_failure` ERROR | Warehouse write failed. | Check warehouse status and credentials; re-run `load.py` (idempotent). |
| dbt test failure | Data broke a rule (duplicate key, unknown status, reconciliation off). | Run `dbt test --select <model>`; inspect failing rows with `dbt show`; fix the mapping or raise with the source owner. Do not refresh Power BI on a failed build. |

## Re-running safely
- `load.py` skips files whose content hash is already in `raw.load_log`, so re-runs
  never double-load.
- Staging keeps only the latest extract per primary key, so a corrected re-export
  replaces the earlier version.

## Access
- Loader, dbt and Power BI use separate service users with least-privilege roles
  (`snowflake/01_setup.sql`).
- PHI columns in RAW are masked for every role except `PHI_VIEWER_ROLE`
  (`snowflake/02_masking_policies.sql`).
- Practice-level access: `dbt/seeds/user_practice_access.csv` → Power BI RLS and the
  Snowflake row access policy.
