-- rpt_airline_groups
-- Grain : one row per airline that sits in a comparison group
-- Feeds : the "Airline groups" note at the top of the dashboard sidebar
-- Reads : which airlines make up 'European peers' and 'Global leaders', so the note can never
--         drift from the groups used in every other report. `reviews` = reviews used since the
--         first trusted year.

select
    comparison_group,
    airline_name,
    count(*) as reviews
from {{ ref('rpt_base_airline_reviews') }}
where comparison_group <> 'World'
group by comparison_group, airline_name
