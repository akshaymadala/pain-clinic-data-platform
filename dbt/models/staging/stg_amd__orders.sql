select
    order_id,
    visit_id                                                as appointment_id,
    'AdvancedMD'                                            as source_system,
    {{ patient_key("'amd'", 'chart_number') }}              as patient_key,
    ordering_npi                                            as provider_npi,
    location_code                                           as practice_id,
    {{ parse_date('ordered_on', '%Y-%m-%d') }}              as order_date,
    order_description                                       as order_name,
    order_category,
    upper(substr(status, 1, 1)) || substr(status, 2)        as order_status,
    {{ parse_date('resulted_on', '%Y-%m-%d') }}             as resulted_date
from {{ source('raw', 'advancedmd__orders') }}
{{ latest_extract('order_id') }}
