-- airline_groups
-- Feeds   : the "Airline groups" note in the sidebar (which airline sits in which comparison group)

select comparison_group, airline_name
from rpt_airline_groups
order by comparison_group, airline_name
