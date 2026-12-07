-- filter_traveller_types
-- Feeds   : the Traveller type pills in the sidebar (only types that have reviews)

select distinct traveller_type
from rpt_recommend_cube
order by traveller_type
