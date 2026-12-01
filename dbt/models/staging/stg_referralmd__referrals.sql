-- ReferralMD keys patients by the practice's MRN, so the hash uses the system that
-- owns that practice. This lets referrals join to visits without exposing the MRN.
select
    r.referral_id,
    {{ patient_key("case when p.source_system = 'eClinicalWorks' then 'ecw' else 'amd' end", 'r.patient_mrn') }} as patient_key,
    r.receiving_location                                    as practice_id,
    {{ parse_date('r.received_at', '%Y-%m-%d') }}           as received_date,
    r.referral_source_type                                  as referral_source,
    r.reason_for_referral                                   as referral_reason,
    r.referral_status,
    {{ parse_date('r.appointment_scheduled_for', '%Y-%m-%d') }} as scheduled_date
from {{ source('raw', 'referralmd__referrals') }} r
left join {{ ref('practices') }} p on p.practice_id = r.receiving_location
qualify row_number() over (partition by r.referral_id order by r._extract_date desc, r._loaded_at desc) = 1
