-- Charge lines with their latest claim/payment status (newest extract wins).
select
    'ECW-' || ChargeID                                      as charge_id,
    'ECW-' || EncounterID                                   as appointment_id,
    'eClinicalWorks'                                        as source_system,
    {{ patient_key("'ecw'", 'PatientID') }}                 as patient_key,
    RenderingNPI                                            as provider_npi,
    FacilityCode                                            as practice_id,
    {{ parse_date('DOS', '%m/%d/%Y') }}                     as service_date,
    CPT                                                     as cpt_code,
    CPTDesc                                                 as cpt_description,
    cast(ChargeAmt as decimal(12,2))                        as charge_amount,
    cast(Units as integer)                                  as units,
    PrimaryIns                                              as payer_name,
    {{ parse_date('ClaimDate', '%m/%d/%Y') }}               as claim_submitted_date,
    ClaimStatus                                             as claim_status,
    DenialReason                                            as denial_reason,
    {{ parse_date('PmtDate', '%m/%d/%Y') }}                 as payment_date,
    cast(coalesce(PmtAmt, '0') as decimal(12,2))            as payment_amount,
    cast(coalesce(AdjAmt, '0') as decimal(12,2))            as adjustment_amount
from {{ source('raw', 'ecw__charges') }}
{{ latest_extract('ChargeID') }}
