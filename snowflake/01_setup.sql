-- ============================================================================
-- Snowflake setup: database, schemas, warehouses and least-privilege roles.
-- Run once as ACCOUNTADMIN (or SYSADMIN + SECURITYADMIN) in a Snowflake trial.
-- ============================================================================
use role sysadmin;

create database if not exists pain_analytics;
create schema if not exists pain_analytics.raw;        -- loader writes here (all text)
create schema if not exists pain_analytics.staging;    -- dbt views
create schema if not exists pain_analytics.reference;  -- dbt seeds
create schema if not exists pain_analytics.analytics;  -- dbt marts (Power BI reads only this)

-- Small, auto-suspending warehouses keep a trial (and real budgets) cheap.
create warehouse if not exists load_wh      warehouse_size = xsmall auto_suspend = 60 auto_resume = true initially_suspended = true;
create warehouse if not exists transform_wh warehouse_size = xsmall auto_suspend = 60 auto_resume = true initially_suspended = true;
create warehouse if not exists bi_wh        warehouse_size = xsmall auto_suspend = 60 auto_resume = true initially_suspended = true;

use role securityadmin;

-- One role per job, nothing more than each job needs.
create role if not exists loader_role;       -- ingestion/load.py: write RAW only
create role if not exists transformer_role;  -- dbt: read RAW, write STAGING/REFERENCE/ANALYTICS
create role if not exists bi_reader_role;    -- Power BI service account: read ANALYTICS only
create role if not exists phi_viewer_role;   -- rare, audited: may see unmasked PHI in RAW

grant role loader_role, transformer_role, bi_reader_role to role sysadmin;
-- PHI_VIEWER_ROLE is deliberately NOT granted to SYSADMIN: admins see masked PHI too.
-- Grant it to a named user only when there is a documented need, e.g.
--   grant role phi_viewer_role to user <compliance_analyst>;

grant usage on database pain_analytics to role loader_role;
grant usage on database pain_analytics to role transformer_role;
grant usage on database pain_analytics to role bi_reader_role;
grant usage on warehouse load_wh      to role loader_role;
grant usage on warehouse transform_wh to role transformer_role;
grant usage on warehouse bi_wh        to role bi_reader_role;

-- LOADER: create/insert in RAW only
-- write_pandas stages files through a temporary stage + file format, so those too
grant usage, create table, create stage, create file format on schema pain_analytics.raw to role loader_role;
grant select, insert on future tables in schema pain_analytics.raw to role loader_role;

-- TRANSFORMER: read RAW, build everything downstream
grant create schema on database pain_analytics to role transformer_role;
grant usage on schema pain_analytics.raw to role transformer_role;
grant select on future tables in schema pain_analytics.raw to role transformer_role;
grant select on all tables in schema pain_analytics.raw to role transformer_role;
grant usage, create table, create view on schema pain_analytics.staging   to role transformer_role;
grant usage, create table, create view on schema pain_analytics.reference to role transformer_role;
grant usage, create table, create view on schema pain_analytics.analytics to role transformer_role;

-- BI READER: ANALYTICS only. It never sees RAW (names, DOB, MRNs) or STAGING.
grant usage on schema pain_analytics.analytics to role bi_reader_role;
grant select on future tables in schema pain_analytics.analytics to role bi_reader_role;
grant select on all tables in schema pain_analytics.analytics to role bi_reader_role;

-- Service users (use key-pair auth in production; passwords only for a trial)
create user if not exists svc_loader    default_role = loader_role      default_warehouse = load_wh      password = 'ChangeMe_Loader1!'    must_change_password = false;
create user if not exists svc_dbt       default_role = transformer_role default_warehouse = transform_wh password = 'ChangeMe_Dbt1!'       must_change_password = false;
create user if not exists svc_powerbi   default_role = bi_reader_role   default_warehouse = bi_wh        password = 'ChangeMe_PowerBI1!'   must_change_password = false;
grant role loader_role      to user svc_loader;
grant role transformer_role to user svc_dbt;
grant role bi_reader_role   to user svc_powerbi;
