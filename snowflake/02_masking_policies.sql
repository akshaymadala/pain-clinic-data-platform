-- ============================================================================
-- Dynamic data masking for PHI in RAW. Run AFTER the first load creates the tables.
-- Only PHI_VIEWER_ROLE sees real values; everyone else (including dbt) sees a mask.
-- dbt never needs names or exact DOB, so masking them costs nothing downstream.
-- Run as ACCOUNTADMIN: attaching a policy to tables owned by LOADER_ROLE needs the
-- account-level APPLY MASKING POLICY privilege.
-- ============================================================================
use role accountadmin;
use schema pain_analytics.raw;

create masking policy if not exists mask_phi_text as (val string) returns string ->
    case when is_role_in_session('PHI_VIEWER_ROLE') then val else '***MASKED***' end;

create masking policy if not exists mask_phi_dob as (val string) returns string ->
    case when is_role_in_session('PHI_VIEWER_ROLE') then val
         when is_role_in_session('TRANSFORMER_ROLE') then val   -- needed for age band only
         else null end;

alter table ecw__patients        modify column firstname  set masking policy mask_phi_text;
alter table ecw__patients        modify column lastname   set masking policy mask_phi_text;
alter table ecw__patients        modify column dob        set masking policy mask_phi_dob;
alter table advancedmd__patients modify column first_name set masking policy mask_phi_text;
alter table advancedmd__patients modify column last_name  set masking policy mask_phi_text;
alter table advancedmd__patients modify column birth_date set masking policy mask_phi_dob;
