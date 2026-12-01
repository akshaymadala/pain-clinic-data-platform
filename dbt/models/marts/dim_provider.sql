select provider_npi, provider_name, credential,
       case when credential in ('MD','DO') then 'Physician' else 'APP' end as provider_type,
       practice_id, source_system
from {{ ref('int_providers_unioned') }}
