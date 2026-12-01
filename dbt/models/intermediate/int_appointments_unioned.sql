-- One standard shape across source systems. A new EMR (e.g. athenahealth from an
-- acquired practice) is added by writing its staging model and one more union branch.
select * from {{ ref('stg_ecw__appointments') }}
union all
select * from {{ ref('stg_amd__appointments') }}
