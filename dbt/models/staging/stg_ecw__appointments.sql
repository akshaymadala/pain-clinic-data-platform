-- eClinicalWorks appointments: MM/DD/YYYY dates, 12-hour times, coded statuses.
select
    'ECW-' || ApptID                                        as appointment_id,
    'eClinicalWorks'                                        as source_system,
    {{ patient_key("'ecw'", 'PatientID') }}                 as patient_key,
    ProviderNPI                                             as provider_npi,
    FacilityCode                                            as practice_id,
    {{ parse_date('ApptDate', '%m/%d/%Y') }}                as appt_date,
    {{ parse_timestamp("ApptDate || ' ' || ApptTime", '%m/%d/%Y %I:%M %p') }} as appt_start_at,
    {{ parse_date('CreatedDate', '%m/%d/%Y') }}             as booked_date,
    case upper(VisitType)
        when 'NEW PATIENT' then 'New Patient'
        when 'FOLLOW UP'   then 'Follow Up'
        when 'PROCEDURE'   then 'Procedure'
        when 'TELEHEALTH'  then 'Telehealth'
        else 'Other' end                                    as visit_type,
    case VisitStatus
        when 'CHK'  then 'Completed'
        when 'N/S'  then 'No Show'
        when 'CANC' then 'Cancelled'
        else 'Unknown' end                                  as appt_status,
    _source_file, _extract_date
from {{ source('raw', 'ecw__appointments') }}
{{ latest_extract('ApptID') }}
