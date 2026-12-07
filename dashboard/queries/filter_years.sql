-- filter_years
-- Feeds   : the Year flown boxes in the sidebar (every flown year that has reviews, oldest first)

select distinct year_number
from rpt_recommend_cube
order by year_number
