-- rpt_service_cube
-- Grain   : comparison group x year flown x cabin x traveller type x service area
-- Feeds   : dashboard section 2 (before / after Covid dots) and section 4 (British Airways vs leaders)
-- Method  : COUNTS and SUMS only, so the dashboard can add rows up for any filter.
--           average rating = score_sum / rated_reviews
--           A blank rating is not a zero: unpivot drops it, so it is left out of both numbers.
--           Only the six core service areas are kept (value_for_money is another way of asking
--           "was it worth it", so it is not ranked).

with long_ratings as (
    -- one row per review x service area
    unpivot (
        select
            comparison_group,
            year_number,
            cabin_name,
            traveller_type,
            seat_comfort,
            cabin_staff_service,
            food_and_beverages,
            inflight_entertainment,
            ground_service,
            wifi_and_connectivity
        from {{ ref('rpt_base_airline_reviews') }}
        where comparison_group <> 'World'
    )
    on seat_comfort, cabin_staff_service, food_and_beverages,
    inflight_entertainment, ground_service, wifi_and_connectivity
    into name service_area value rating
)

select
    comparison_group,
    year_number,
    cabin_name,
    traveller_type,
    service_area,
    count(*) as rated_reviews,
    sum(rating) as score_sum
from long_ratings
group by comparison_group, year_number, cabin_name, traveller_type, service_area
