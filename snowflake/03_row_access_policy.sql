-- ============================================================================
-- Row access policy: a Regional Business Manager querying Snowflake directly sees only
-- their practices. Same mapping table Power BI RLS uses (analytics.dim_user_practice_access),
-- so there is one source of truth for "who can see what".
--
-- dbt rebuilds mart tables every run, which drops attached policies, so the policy is
-- re-applied by a dbt post-hook (macros/row_access.sql). This script creates it once.
-- Order: run AFTER the first `dbt build` (the policy reads dim_user_practice_access),
-- then run `dbt build` again so the post-hook attaches it to the fact tables.
-- ============================================================================
use role sysadmin;

create row access policy if not exists pain_analytics.analytics.practice_rap as (practice_id varchar) returns boolean ->
    is_role_in_session('TRANSFORMER_ROLE')
    or is_role_in_session('PHI_VIEWER_ROLE')
    -- Power BI service account: filtering is enforced by Power BI RLS on top
    or is_role_in_session('BI_READER_ROLE')
    or exists (
        select 1 from pain_analytics.analytics.dim_user_practice_access m
        where upper(m.user_email) = upper(current_user())
          and m.practice_id = practice_id
    );

grant apply on row access policy pain_analytics.analytics.practice_rap to role transformer_role;
