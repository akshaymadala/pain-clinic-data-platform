select referral_id, received_date, scheduled_date
from {{ ref('fct_referrals') }}
where scheduled_date < received_date
