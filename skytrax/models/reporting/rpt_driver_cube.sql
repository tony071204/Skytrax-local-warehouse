-- rpt_driver_cube
-- Grain    : cabin x traveller type x year flown x service area x rating (1 to 5)
-- Feeds    : dashboard section 5 "What Makes Passengers Say Yes?" (heatmap)
-- Question : which service area decides whether a passenger recommends the airline?
-- Method   : for each service area, compare the recommend rate of passengers who rated it 1 star
--            with those who rated it 5 stars, while holding the OTHER five areas at a similar level.
--            Why: passengers who dislike a flight tend to rate every area low at the same time, so
--            without this step all six areas would look equally important.
-- Scope    : all airlines (comparison group 'World'), flights from `driver_min_year`, reviews that
--            rated all six areas, and whose other five areas average between `driver_others_avg_min`
--            and `driver_others_avg_max` (see dbt_project.yml).
-- Counts   : reviews and recommended_reviews, so the dashboard can add up any filter before dividing.
--            recommend rate = recommended_reviews / reviews
-- Reads    : an area whose recommend rate climbs steeply from 1 to 5 stars decides the answer;
--            a flat area barely matters. This shows association, not proven cause.

with complete_reviews as (
    select
        review_id,
        cabin_name,
        traveller_type,
        year_number,
        recommended,
        seat_comfort,
        cabin_staff_service,
        food_and_beverages,
        inflight_entertainment,
        ground_service,
        wifi_and_connectivity
    from {{ ref('rpt_base_airline_reviews') }}
    where
        comparison_group = 'World'
        and year_number >= {{ var('driver_min_year') }}
        and seat_comfort is not null
        and cabin_staff_service is not null
        and food_and_beverages is not null
        and inflight_entertainment is not null
        and ground_service is not null
        and wifi_and_connectivity is not null
),

long_ratings as (
    -- one row per review x service area; the other columns travel along
    unpivot complete_reviews
    on seat_comfort, cabin_staff_service, food_and_beverages, inflight_entertainment,
    ground_service, wifi_and_connectivity
    into name service_area value rating
),

with_others as (
    select
        *,
        -- average of the other five areas: (sum of all six - this one) / 5
        (sum(rating) over (partition by review_id) - rating) / 5.0 as others_avg
    from long_ratings
)

select
    cabin_name,
    traveller_type,
    year_number,
    service_area,
    rating::integer as rating,
    count(*) as reviews,
    sum(recommended) as recommended_reviews
from with_others
where
    others_avg >= {{ var('driver_others_avg_min') }}
    and others_avg < {{ var('driver_others_avg_max') }}
group by cabin_name, traveller_type, year_number, service_area, rating
