# Pain Clinic Data Platform

An end-to-end data platform for a multi-site interventional pain management group, the
kind of setup a management services organization runs for its practices: weekly
extracts from **eClinicalWorks**, **AdvancedMD** and **ReferralMD** are loaded with
automated checks, modeled in **Snowflake** with **dbt**, secured with role-based and
row-level security, and reported in **Power BI**.

> **All data is synthetic.** No real patients, providers or practices. The generator
> mimics the shape and quirks of real vendor extracts so the pipeline has real problems
> to solve.

**Live dashboard:** published to GitHub Pages by the CI workflow (see *Settings → Pages*).

```mermaid
flowchart LR
  subgraph Sources[Weekly extracts]
    A[eClinicalWorks<br/>GA practices]
    B[AdvancedMD<br/>TN / MS practices]
    C[ReferralMD]
  end
  A & B & C --> L[Python loader<br/>schema-drift, row-count,<br/>freshness checks]
  L -->|alerts| T[Teams webhook<br/>+ raw.alert_log]
  L --> R[(RAW<br/>all-text, PHI masked)]
  R --> S[dbt staging<br/>typing, standard codes,<br/>patient IDs hashed]
  S --> M[(ANALYTICS marts<br/>visits, scheduling, orders,<br/>referrals, revenue cycle)]
  M --> P[Power BI<br/>RLS by practice/region]
  M --> D[HTML dashboard<br/>GitHub Pages]
```

## The Power BI report

Four pages built on the dbt marts in Snowflake, with row-level security by practice and region. All numbers are synthetic.

**Executive summary:** network health at a glance

![Executive summary](docs/screenshots/01_executive_summary.png)

**Operations:** no-shows by practice and visit type, provider workload, open orders

![Operations](docs/screenshots/02_operations.png)

**Revenue cycle:** charges vs collections, A/R aging, denials by reason and CPT

![Revenue cycle](docs/screenshots/03_revenue_cycle.png)

**Referrals:** funnel, conversion by source and practice, follow-up list

![Referrals](docs/screenshots/04_referrals.png)

What the data shows: three practices run at or above 10% no-shows and new patients no-show at nearly twice the rate of established ones; prior authorization is the top denial reason and procedures are denied about twice as often as office visits; about 1,000 referrals are pending or unreachable.

## What it does

| Area | Implementation |
|---|---|
| **Automated loads** | `ingestion/load.py` loads only new files (content-hash idempotency), adds lineage columns, logs every file to `raw.load_log`. Runs weekly in GitHub Actions. |
| **Monitoring and alerts** | Missing/renamed column → file rejected + ERROR alert. New column, row-count drop vs 4-week average, stale source → WARN. Alerts go to `raw.alert_log` and optionally a Teams channel. Non-zero exit fails the scheduled run. |
| **Two EMRs, one model** | eCW (`MM/DD/YYYY`, coded statuses like `CHK`, `N/S`) and AdvancedMD (ISO timestamps, `Checked Out`) mapped to one standard shape in dbt staging. Adding athenahealth for an acquired practice = one staging model + one union branch. |
| **Reporting model** | Star schema: `fct_appointments`, `fct_visits`, `fct_orders`, `fct_referrals`, `fct_charges` (A/R aging, denials, days to payment), conformed dims, and a weekly practice KPI mart for the board. |
| **Data quality** | 36 dbt tests: keys, relationships, accepted values, payments ≤ charges, no future service dates, and **reconciliation to source** (appointment counts and charge totals must match the raw extracts exactly). |
| **Metric governance** | One written definition per metric (`docs/metric_definitions.md`) with a change log; Power BI measures aggregate dbt columns rather than re-deriving logic. |
| **HIPAA-aware security** | Least-privilege Snowflake roles per job (loader / dbt / Power BI); dynamic masking on names and DOB in RAW; MRNs replaced by a one-way hash before the reporting layer; names never leave staging. |
| **Row-level security** | One access map (`user_practice_access.csv`) drives both the Power BI RLS role and a Snowflake row access policy. Regional Business Managers see only their region. |
| **CI/CD** | Every push runs generate → load → idempotency re-run → `dbt build` → dashboard → deploy. A failed test blocks the release. |
| **Cross-platform** | Same code runs on DuckDB (local/CI, free) or Snowflake (`WAREHOUSE=snowflake`, `DBT_TARGET=snowflake`). |

## Quick start (local, about 2 minutes)

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
make all                 # generate → load → dbt build → dashboard
open dashboard/index.html
make drift-demo          # watch the loader reject a file with a renamed column
```

Without `make`: run the four commands in the `Makefile` in order.

## Run on Snowflake (free trial)

1. Run `snowflake/01_setup.sql` as ACCOUNTADMIN (database, schemas, warehouses, roles, service users). Change the passwords.
2. `pip install "snowflake-connector-python[pandas]" dbt-snowflake`
3. Load:
   ```bash
   export WAREHOUSE=snowflake SNOWFLAKE_ACCOUNT=<acct> SNOWFLAKE_USER=svc_loader \
          SNOWFLAKE_PASSWORD=... SNOWFLAKE_ROLE=LOADER_ROLE
   python ingestion/load.py
   ```
4. Run `snowflake/02_masking_policies.sql` (needs the RAW tables from step 3).
5. Transform, either locally:
   ```bash
   export DBT_TARGET=snowflake SNOWFLAKE_USER=svc_dbt SNOWFLAKE_PASSWORD=...
   cd dbt && DBT_PROFILES_DIR=. dbt build
   ```
   or from CI: add repository secrets `SNOWFLAKE_ACCOUNT` and `SNOWFLAKE_PASSWORD`
   (svc_dbt), then Actions → **dbt-snowflake** → Run workflow. It also runs every Monday.
6. Run `snowflake/03_row_access_policy.sql`, then `dbt build` again so the policy is attached to the fact tables.
7. Build the Power BI report: `powerbi/README.md`.

## Repository layout

```
generate/        synthetic eCW / AdvancedMD / ReferralMD weekly extracts
ingestion/       sources.yml (expected schemas), load.py, alerts.py, warehouse.py
dbt/             staging → intermediate → marts, tests, seeds, cross-db macros
snowflake/       setup, masking policies, row access policy
powerbi/         DAX measures, RLS role, model + page build guide, CSV export
dashboard/       static HTML dashboard built from the marts
docs/            metric definitions, data-source inventory, runbook, AI-assisted development
.github/         weekly pipeline + GitHub Pages deploy
```

## Roadmap
- athenahealth staging models for acquired practices; Sage Intacct (GL) and UKG (labor) sources.
- Move extracts from files to vendor APIs where available.
- Internal portal on Azure (App Service + PostgreSQL, Entra ID sign-in) with the Power BI report embedded and RLS following the signed-in user.

## How this was built
Built with an AI coding assistant as a pair programmer, with tests and reconciliation
deciding what ships. See `docs/ai_assisted_development.md`.
