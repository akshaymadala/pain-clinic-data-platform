-- A payment larger than the billed charge usually means a duplicate posting or a
-- mis-mapped column in the extract.
select charge_id, charge_amount, payment_amount
from {{ ref('fct_charges') }}
where payment_amount > charge_amount
