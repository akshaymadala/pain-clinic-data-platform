# Power BI report: build guide

The `.pbix` is not committed (binary, and it would hold a data snapshot). Build it in
about 30 minutes from the Snowflake marts with the steps below.

## 1. Connect
1. Power BI Desktop → **Get data → Snowflake**.
2. Server: `<account>.snowflakecomputing.com`, Warehouse: `BI_WH`.
3. Sign in as `svc_powerbi` (role `BI_READER_ROLE`). That role can only read the
   `ANALYTICS` schema, so raw PHI is never reachable from the report.
4. Select from `PAIN_ANALYTICS.ANALYTICS`:
   `dim_practice, dim_provider, dim_patient, fct_appointments, fct_visits, fct_orders,
   fct_referrals, fct_charges, mart_practice_weekly_kpis, dim_user_practice_access`.
5. Storage mode: **Import** (small data, fast visuals). Switch large facts to
   DirectQuery or composite later if volume demands it.

> No Snowflake? Run the pipeline locally, then export the marts to CSV with
> `python powerbi/export_marts.py` and use **Get data → Text/CSV** instead.

## 2. Model (star schema)
Create a **Date** table (DAX at the bottom of `measures.dax`) and mark it as a date table.

| From (many) | To (one) | Key |
|---|---|---|
| fct_appointments, fct_visits, fct_orders, fct_referrals, fct_charges | dim_practice | practice_id |
| fct_appointments, fct_visits, fct_orders, fct_charges | dim_provider | provider_npi |
| fct_appointments, fct_visits, fct_orders, fct_referrals, fct_charges | dim_patient | patient_key |
| fct_appointments[appt_date], fct_visits[visit_date], fct_charges[service_date], fct_referrals[received_date], fct_orders[order_date] | Date | Date |
| dim_user_practice_access | dim_practice | practice_id (single direction, user table → practice) |

All relationships single-direction from dimension to fact. Hide keys and the
`dim_user_practice_access` table from report view.

## 3. Measures
Paste everything in `measures.dax` into a `_Measures` table. Format rates as %,
currency as $ with no decimals.

## 4. Row-level security
Modeling → **Manage roles** → new role `Practice Access`, table `dim_practice`:

```DAX
[practice_id] IN
    CALCULATETABLE (
        VALUES ( dim_user_practice_access[practice_id] ),
        dim_user_practice_access[user_email] = USERPRINCIPALNAME ()
    )
```

Because every fact filters through `dim_practice`, one rule secures every page.
Test with **View as → Other user** = `rbm.georgia@example-resolve.com` (should see only
the 3 Georgia practices) and `manager.savannah@example-resolve.com` (1 practice).
After publishing, assign Entra ID users or groups to the role in the Power BI service.
Access is managed in one seed file (`dbt/seeds/user_practice_access.csv`), the same
source the Snowflake row access policy uses.

## 5. Pages (one per audience)
| Page | Audience | Visuals |
|---|---|---|
| Executive summary | CEO, board | KPI cards (Completed Visits, No-Show Rate, Gross Charges, Collections, Denial Rate, Open AR, Referral Conversion), weekly visits line by region, practice scorecard matrix |
| Operations | RBMs, practice managers | No-show rate by practice/provider, booking lead time, visit type mix, open orders |
| Revenue cycle | Finance, billing | Charges vs collections by month, A/R aging stacked bar, denials by reason and payer, days to payment |
| Referrals | Patient access, marketing | Funnel (received → scheduled → seen), conversion by referral source, days to schedule |

## 6. Publish and administer
- Publish to a workspace per environment (e.g. `Analytics [Staging]`, `Analytics`),
  promote with a deployment pipeline.
- Workspace roles: data team = Member, report owners = Contributor, everyone else
  consumes through the **app** (Viewer). RLS applies to Viewers.
- Scheduled refresh after the weekly dbt run (e.g. Monday 7:00 AM).
- Embedding in the internal portal: Power BI Embedded / "App owns data" with an
  effective identity so RLS follows the signed-in portal user.
