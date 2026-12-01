-- Grain: one row per completed visit (encounter), with its charges and orders rolled up.
with charges as (
    select appointment_id,
           sum(charge_amount)  as charge_amount,
           sum(payment_amount) as payment_amount,
           max(case when cpt_code not like '992%' then 1 else 0 end) as has_procedure
    from {{ ref('int_charges_unioned') }}
    group by 1
), orders as (
    select appointment_id, count(*) as order_count
    from {{ ref('int_orders_unioned') }}
    group by 1
)
select
    a.appointment_id                                        as visit_id,
    a.source_system, a.patient_key, a.provider_npi, a.practice_id,
    a.appt_date                                             as visit_date,
    a.visit_type,
    case when a.visit_type = 'New Patient' then 1 else 0 end as is_new_patient,
    coalesce(c.has_procedure, 0)                            as has_procedure,
    coalesce(c.charge_amount, 0)                            as charge_amount,
    coalesce(c.payment_amount, 0)                           as payment_amount,
    coalesce(o.order_count, 0)                              as order_count
from {{ ref('int_appointments_unioned') }} a
left join charges c on c.appointment_id = a.appointment_id
left join orders  o on o.appointment_id = a.appointment_id
where a.appt_status = 'Completed'
