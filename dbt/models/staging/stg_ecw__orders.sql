select
    'ECW-' || OrderID                                       as order_id,
    'ECW-' || EncounterID                                   as appointment_id,
    'eClinicalWorks'                                        as source_system,
    {{ patient_key("'ecw'", 'PatientID') }}                 as patient_key,
    OrderingNPI                                             as provider_npi,
    FacilityCode                                            as practice_id,
    {{ parse_date('OrderDate', '%m/%d/%Y') }}               as order_date,
    OrderName                                               as order_name,
    OrderType                                               as order_category,
    OrderStatus                                             as order_status,
    {{ parse_date('ResultDate', '%m/%d/%Y') }}              as resulted_date
from {{ source('raw', 'ecw__orders') }}
{{ latest_extract('OrderID') }}
