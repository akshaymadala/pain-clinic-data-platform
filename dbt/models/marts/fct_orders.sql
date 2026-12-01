-- Grain: one row per order (imaging, labs, therapy, diagnostics).
select
    order_id, appointment_id as visit_id, source_system, patient_key, provider_npi,
    practice_id, order_date, order_name, order_category, order_status, resulted_date,
    case when order_status = 'Resulted'
         then {{ days_between('order_date', 'resulted_date') }} end as turnaround_days,
    case when order_status = 'Open' then 1 else 0 end       as is_open
from {{ ref('int_orders_unioned') }}
