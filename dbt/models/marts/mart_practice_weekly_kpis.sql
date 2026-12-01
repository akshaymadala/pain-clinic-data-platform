-- Board / executive summary: one row per practice per week (Monday start).
with appts as (
    select practice_id, date_trunc('week', appt_date) as week_start,
           count(*) as scheduled, sum(is_completed) as completed,
           sum(is_no_show) as no_shows, sum(is_new_patient * is_completed) as new_patients
    from {{ ref('fct_appointments') }} group by 1, 2
), chg as (
    select practice_id, date_trunc('week', service_date) as week_start,
           sum(charge_amount) as gross_charges, sum(payment_amount) as collections,
           sum(is_denied) as denied_lines, count(*) as charge_lines
    from {{ ref('fct_charges') }} group by 1, 2
), refs as (
    select practice_id, date_trunc('week', received_date) as week_start,
           count(*) as referrals_received, sum(is_scheduled) as referrals_scheduled
    from {{ ref('fct_referrals') }} group by 1, 2
)
select
    a.practice_id, cast(a.week_start as date) as week_start,
    a.scheduled, a.completed, a.no_shows, a.new_patients,
    round(1.0 * a.no_shows / nullif(a.scheduled, 0), 4)            as no_show_rate,
    coalesce(c.gross_charges, 0) as gross_charges,
    coalesce(c.collections, 0)   as collections,
    round(1.0 * c.denied_lines / nullif(c.charge_lines, 0), 4)    as denial_rate,
    coalesce(r.referrals_received, 0) as referrals_received,
    round(1.0 * r.referrals_scheduled / nullif(r.referrals_received, 0), 4) as referral_conversion_rate
from appts a
left join chg  c on c.practice_id = a.practice_id and c.week_start = a.week_start
left join refs r on r.practice_id = a.practice_id and r.week_start = a.week_start
