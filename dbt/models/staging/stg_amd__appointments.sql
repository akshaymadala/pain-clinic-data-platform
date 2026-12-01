-- AdvancedMD appointments: ISO timestamps, plain-text statuses, IDs already prefixed.
select
    appointment_id,
    'AdvancedMD'                                            as source_system,
    {{ patient_key("'amd'", 'chart_number') }}              as patient_key,
    provider_npi,
    location_code                                           as practice_id,
    cast({{ parse_timestamp('appt_start', '%Y-%m-%dT%H:%M:%S') }} as date) as appt_date,
    {{ parse_timestamp('appt_start', '%Y-%m-%dT%H:%M:%S') }} as appt_start_at,
    {{ parse_date('booked_at', '%Y-%m-%d') }}               as booked_date,
    case when appt_type in ('New Patient','Follow Up','Procedure','Telehealth')
         then appt_type else 'Other' end                    as visit_type,
    case appt_status
        when 'Checked Out' then 'Completed'
        when 'No Show'     then 'No Show'
        when 'Cancelled'   then 'Cancelled'
        else 'Unknown' end                                  as appt_status,
    _source_file, _extract_date
from {{ source('raw', 'advancedmd__appointments') }}
{{ latest_extract('appointment_id') }}
