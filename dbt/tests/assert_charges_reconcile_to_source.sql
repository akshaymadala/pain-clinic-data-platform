-- Gross charges in the mart must equal the latest extract totals in the source.
with src as (
    select sum(cast(ChargeAmt as decimal(14,2))) as amt from (
        select ChargeAmt, row_number() over (partition by ChargeID order by _extract_date desc) as rn
        from {{ source('raw', 'ecw__charges') }}) where rn = 1
    union all
    select sum(cast(fee as decimal(14,2))) from (
        select fee, row_number() over (partition by charge_id order by _extract_date desc) as rn
        from {{ source('raw', 'advancedmd__charges') }}) where rn = 1
)
select (select sum(amt) from src) as source_total,
       (select sum(charge_amount) from {{ ref('fct_charges') }}) as mart_total
where abs((select sum(amt) from src) - (select sum(charge_amount) from {{ ref('fct_charges') }})) > 0.01
