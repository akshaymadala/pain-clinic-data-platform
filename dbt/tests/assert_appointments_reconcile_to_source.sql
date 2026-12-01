-- Metric validation against the source system: every distinct appointment in the raw
-- extracts must land in fct_appointments exactly once, per source. Any difference fails.
with src as (
    select 'eClinicalWorks' as source_system, count(distinct ApptID) as n
    from {{ source('raw', 'ecw__appointments') }}
    union all
    select 'AdvancedMD', count(distinct appointment_id)
    from {{ source('raw', 'advancedmd__appointments') }}
), mart as (
    select source_system, count(*) as n from {{ ref('fct_appointments') }} group by 1
)
select s.source_system, s.n as source_count, m.n as mart_count
from src s left join mart m on m.source_system = s.source_system
where m.n is null or m.n <> s.n
