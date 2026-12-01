-- Grain: one row per charge line. Revenue cycle: billed, collected, denied, open A/R.
{% set as_of = "cast('" ~ var('as_of_date') ~ "' as date)" %}
select
    charge_id, appointment_id as visit_id, source_system, patient_key, provider_npi,
    practice_id, service_date, cpt_code, cpt_description,
    case when cpt_code like '992%' then 'E/M' else 'Procedure' end as service_category,
    payer_name, claim_submitted_date, claim_status, denial_reason, payment_date,
    charge_amount, payment_amount, adjustment_amount,
    case when claim_status = 'Denied' then 1 else 0 end      as is_denied,
    case when claim_status = 'Submitted' then charge_amount else 0 end as open_ar_amount,
    {{ days_between('service_date', 'claim_submitted_date') }} as days_to_submit,
    case when payment_date is not null
         then {{ days_between('service_date', 'payment_date') }} end as days_to_payment,
    case when claim_status = 'Submitted'
         then {{ days_between('service_date', as_of) }} end  as open_ar_age_days,
    case
        when claim_status <> 'Submitted' then null
        when {{ days_between('service_date', as_of) }} <= 30 then '0-30'
        when {{ days_between('service_date', as_of) }} <= 60 then '31-60'
        when {{ days_between('service_date', as_of) }} <= 90 then '61-90'
        else '90+' end                                       as ar_aging_bucket
from {{ ref('int_charges_unioned') }}
