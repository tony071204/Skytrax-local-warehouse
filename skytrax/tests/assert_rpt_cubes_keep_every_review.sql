-- The cubes must neither lose nor invent reviews: for every comparison group, the review count and
-- the recommended count in rpt_recommend_cube must equal the base table, and each service's rated
-- count in rpt_service_cube must equal the number of non-blank ratings in the base table.
-- Returns the groups that do not match (a passing test returns no rows).

with base as (
    select
        comparison_group,
        count(*)                       as reviews,
        sum(recommended)               as recommended_reviews,
        count(ground_service)          as ground_rated,
        count(wifi_and_connectivity)   as wifi_rated
    from {{ ref('rpt_base_airline_reviews') }}
    where comparison_group <> 'World'
    group by comparison_group
),

recommend_cube as (
    select comparison_group, sum(reviews) as reviews, sum(recommended_reviews) as recommended_reviews
    from {{ ref('rpt_recommend_cube') }}
    group by comparison_group
),

service_cube as (
    select
        comparison_group,
        sum(rated_reviews) filter (where service_area = 'ground_service')          as ground_rated,
        sum(rated_reviews) filter (where service_area = 'wifi_and_connectivity')   as wifi_rated
    from {{ ref('rpt_service_cube') }}
    group by comparison_group
)

select b.comparison_group
from base as b
join recommend_cube as r using (comparison_group)
join service_cube   as s using (comparison_group)
where b.reviews             <> r.reviews
   or b.recommended_reviews <> r.recommended_reviews
   or b.ground_rated        <> s.ground_rated
   or b.wifi_rated          <> s.wifi_rated
