select practice_id, practice_name, region, state, source_system,
       cast(joined_resolve_date as date) as joined_resolve_date
from {{ ref('practices') }}
