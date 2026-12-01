-- Grain: one row per scheduled appointment (scheduling / access metrics).
select
    appointment_id, source_system, patient_key, provider_npi, practice_id,
    appt_date, appt_start_at, booked_date, visit_type, appt_status,
    {{ days_between('booked_date', 'appt_date') }}          as booking_lead_days,
    case when appt_status = 'Completed' then 1 else 0 end   as is_completed,
    case when appt_status = 'No Show'   then 1 else 0 end   as is_no_show,
    case when appt_status = 'Cancelled' then 1 else 0 end   as is_cancelled,
    case when visit_type = 'New Patient' then 1 else 0 end  as is_new_patient
from {{ ref('int_appointments_unioned') }}
