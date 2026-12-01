select
    {{ patient_key("'amd'", 'chart_number') }}              as patient_key,
    'AdvancedMD'                                            as source_system,
    {{ parse_date('birth_date', '%Y-%m-%d') }}              as birth_date,
    gender                                                  as sex,
    substr(zip_code, 1, 3)                                  as zip3,
    home_location                                           as home_practice_id,
    primary_carrier                                         as primary_payer
from {{ source('raw', 'advancedmd__patients') }}
{{ latest_extract('chart_number') }}
