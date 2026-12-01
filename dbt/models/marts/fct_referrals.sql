-- Grain: one row per inbound referral, linked to the first completed visit at the
-- receiving practice on or after the referral date (referral-to-visit conversion).
with visits as (
    select patient_key, practice_id, visit_date from {{ ref('fct_visits') }}
), first_visit as (
    select r.referral_id, min(v.visit_date) as first_visit_date
    from {{ ref('stg_referralmd__referrals') }} r
    join visits v
      on v.patient_key = r.patient_key
     and v.practice_id = r.practice_id
     and v.visit_date >= r.received_date
    group by 1
)
select
    r.referral_id, r.patient_key, r.practice_id, r.received_date, r.referral_source,
    r.referral_reason, r.referral_status, r.scheduled_date,
    fv.first_visit_date,
    {{ days_between('r.received_date', 'r.scheduled_date') }} as days_to_schedule,
    {{ days_between('r.received_date', 'fv.first_visit_date') }} as days_to_first_visit,
    case when r.referral_status = 'Scheduled' then 1 else 0 end as is_scheduled,
    case when r.referral_status in ('Pending Contact') then 1 else 0 end as is_open
from {{ ref('stg_referralmd__referrals') }} r
left join first_visit fv on fv.referral_id = r.referral_id
