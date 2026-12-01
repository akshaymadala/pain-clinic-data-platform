select NPI as provider_npi, ProviderName as provider_name, Credential as credential,
       FacilityCode as practice_id, 'eClinicalWorks' as source_system
from {{ source('raw', 'ecw__providers') }}
{{ latest_extract('NPI') }}
