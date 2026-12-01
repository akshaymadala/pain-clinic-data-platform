select npi as provider_npi, full_name as provider_name, credential,
       location_code as practice_id, 'AdvancedMD' as source_system
from {{ source('raw', 'advancedmd__providers') }}
{{ latest_extract('npi') }}
