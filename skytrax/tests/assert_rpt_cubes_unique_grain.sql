-- Each cube must have exactly one row per combination of its grain columns; a duplicate would be
-- counted twice when the dashboard adds rows up. Returns the duplicated combinations
-- (a passing test returns no rows).

select 'rpt_recommend_cube' as cube, count(*) as copies
from {{ ref('rpt_recommend_cube') }}
group by comparison_group, year_number, cabin_name, traveller_type
having count(*) > 1

union all

select 'rpt_service_cube', count(*)
from {{ ref('rpt_service_cube') }}
group by comparison_group, year_number, cabin_name, traveller_type, service_area
having count(*) > 1

union all

select 'rpt_driver_cube', count(*)
from {{ ref('rpt_driver_cube') }}
group by cabin_name, traveller_type, year_number, service_area, rating
having count(*) > 1
