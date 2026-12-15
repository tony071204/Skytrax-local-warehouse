-- rpt_recommend_cube
-- Grain   : comparison group x year flown x cabin x traveller type
-- Feeds   : dashboard sections 1 (KPI cards, group bars), 2 (trend by year) and 3 (cabins)
-- Method  : COUNTS only. The dashboard adds up the rows that pass the sidebar filters and then
--           divides, so % recommend is always right for the filter chosen. A % stored here
--           could not be added up again (average of averages is wrong).
--           recommend rate = recommended_reviews / reviews

select
    comparison_group,
    year_number,
    cabin_name,
    traveller_type,
    count(*) as reviews,
    sum(recommended) as recommended_reviews
from {{ ref('rpt_base_airline_reviews') }}
where comparison_group <> 'World'
group by comparison_group, year_number, cabin_name, traveller_type
