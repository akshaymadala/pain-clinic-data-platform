-- Row-level security map: which practices each user may see. Used by the Power BI RLS
-- role and mirrored by the Snowflake row access policy (snowflake/03_row_access_policy.sql).
select u.user_email, p.practice_id
from {{ ref('user_practice_access') }} u
join {{ ref('dim_practice') }} p
  on u.access_level = 'all'
  or (u.access_level = 'region'   and p.region      = u.region)
  or (u.access_level = 'practice' and p.practice_id = u.practice_id)
