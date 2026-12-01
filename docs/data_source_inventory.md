# Data-source inventory

| Source | System | Entities | Delivery | Frequency | Owner | PHI | Status |
|---|---|---|---|---|---|---|---|
| ecw | eClinicalWorks | patients, providers, appointments, orders, charges | Scheduled report export to SFTP | Weekly | Practice Ops (GA) | Yes | Live (demo) |
| advancedmd | AdvancedMD | patients, providers, appointments, orders, charges | API extract | Weekly | Practice Ops (TN/MS) | Yes | Live (demo) |
| referralmd | ReferralMD | referrals | API extract | Weekly | Patient Access | Yes | Live (demo) |
| athenahealth | athenahealth (acquired practices) | appointments, charges | Data View / API | Weekly → daily | IT | Yes | Planned |
| sage_intacct | Sage Intacct | GL, budget | API | Monthly close | Finance | No | Planned |
| ukg | UKG | headcount, hours, labor cost | API | Bi-weekly payroll | HR | Employee PII | Planned |

Expected columns for every live entity are in `ingestion/sources.yml`; that file is
what the loader validates against.

## Adding a source (e.g. athenahealth for a newly acquired practice)
1. Add the entity and expected columns to `ingestion/sources.yml`.
2. Land a sample extract, run `python ingestion/load.py`, confirm the raw table.
3. Write `stg_athena__<entity>.sql` mapping to the standard columns.
4. Add one `union all` branch in the matching `int_*_unioned` model.
5. Add the practice to `dbt/seeds/practices.csv` and its users to `user_practice_access.csv`.
6. `dbt build` (reconciliation tests now include the new source), tie out one week
   against an athena report, then update this inventory.
