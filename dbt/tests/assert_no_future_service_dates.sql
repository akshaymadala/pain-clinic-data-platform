select charge_id, service_date
from {{ ref('fct_charges') }}
where service_date > cast('{{ var("as_of_date") }}' as date)
