select
    charge_id,
    visit_id                                                as appointment_id,
    'AdvancedMD'                                            as source_system,
    {{ patient_key("'amd'", 'chart_number') }}              as patient_key,
    rendering_npi                                           as provider_npi,
    location_code                                           as practice_id,
    {{ parse_date('service_date', '%Y-%m-%d') }}            as service_date,
    procedure_code                                          as cpt_code,
    procedure_description                                   as cpt_description,
    cast(fee as decimal(12,2))                              as charge_amount,
    cast(units as integer)                                  as units,
    carrier                                                 as payer_name,
    {{ parse_date('claim_sent_date', '%Y-%m-%d') }}         as claim_submitted_date,
    upper(substr(claim_status, 1, 1)) || substr(claim_status, 2) as claim_status,
    denial_reason,
    {{ parse_date('paid_date', '%Y-%m-%d') }}               as payment_date,
    cast(coalesce(paid_amount, '0') as decimal(12,2))       as payment_amount,
    cast(coalesce(adjustment, '0') as decimal(12,2))        as adjustment_amount
from {{ source('raw', 'advancedmd__charges') }}
{{ latest_extract('charge_id') }}
