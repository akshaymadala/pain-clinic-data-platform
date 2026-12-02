-- ============================================================================
-- Dynamic data masking for PHI in RAW. Run AFTER the first load creates the tables.
-- Only PHI_VIEWER_ROLE sees real values; everyone else (including dbt) sees a mask.
-- dbt never needs names or exact DOB, so masking them costs nothing downstream.
-- Run as ACCOUNTADMIN: attaching a policy to tables owned by LOADER_ROLE needs the
-- account-level APPLY MASKING POLICY privilege.
-- ============================================================================
use role accountadmin;
-- Fully qualified names throughout, so the script works in any worksheet context.

create masking policy if not exists pain_analytics.raw.mask_phi_text as (val string) returns string ->
    case when is_role_in_session('PHI_VIEWER_ROLE') then val else '***MASKED***' end;

create masking policy if not exists pain_analytics.raw.mask_phi_dob as (val string) returns string ->
    case when is_role_in_session('PHI_VIEWER_ROLE') then val
         -- dbt needs DOB for age bands. current_role() (not is_role_in_session) so roles that
         -- merely inherit TRANSFORMER_ROLE, like SYSADMIN/ACCOUNTADMIN, still see it masked.
         when current_role() = 'TRANSFORMER_ROLE' then val
         else null end;

alter table pain_analytics.raw.ecw__patients        modify column firstname  set masking policy pain_analytics.raw.mask_phi_text;
alter table pain_analytics.raw.ecw__patients        modify column lastname   set masking policy pain_analytics.raw.mask_phi_text;
alter table pain_analytics.raw.ecw__patients        modify column dob        set masking policy pain_analytics.raw.mask_phi_dob;
alter table pain_analytics.raw.advancedmd__patients modify column first_name set masking policy pain_analytics.raw.mask_phi_text;
alter table pain_analytics.raw.advancedmd__patients modify column last_name  set masking policy pain_analytics.raw.mask_phi_text;
alter table pain_analytics.raw.advancedmd__patients modify column birth_date set masking policy pain_analytics.raw.mask_phi_dob;
