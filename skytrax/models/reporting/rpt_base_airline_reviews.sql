-- rpt_base_airline_reviews
-- Grain   : one row per (airline review x comparison group the review belongs to)
-- Purpose : shared base for the rpt_* models. Defines the groups ONCE, so every report uses the
--           same definition of "British Airways", "European peers", "Global leaders" and "World".
-- Groups  : 'British Airways'  = airline_name 'British Airways'
--           'European peers'   = peer_group 'European full-service', British Airways removed
--           'Global leaders'   = peer_group 'Global premium' (Qatar, Singapore, Cathay)
--           'World'            = every airline (used only by the driver analysis)
--           A review can sit in two groups (a British Airways review is also in 'World').
-- Date    : date_flown. Reviews without a flown date (date_flown_key = -1) are dropped, and so are
--           flights before `reporting_first_complete_year` (flown dates are mostly missing before it).
-- Windows : NOT decided here. "Before Covid" and "since Covid" are chosen by the dashboard from
--           year_number, so the same rows can answer any date filter.

with reviews as (
    select
        f.review_id,
        a.airline_name,
        a.peer_group,
        d.year_number,
        c.cabin_name,
        t.traveller_type,
        f.recommended,
        f.seat_comfort,
        f.cabin_staff_service,
        f.food_and_beverages,
        f.inflight_entertainment,
        f.ground_service,
        f.wifi_and_connectivity
    from {{ ref('fct_airline_reviews') }} as f
    inner join {{ ref('dim_airline') }} as a on f.airline_key = a.airline_key
    inner join {{ ref('dim_cabin') }} as c on f.cabin_key = c.cabin_key
    inner join {{ ref('dim_date') }} as d on f.date_flown_key = d.date_key
    inner join {{ ref('dim_traveller_type') }} as t on f.traveller_type_key = t.traveller_type_key
    where
        f.date_flown_key <> -1
        and d.year_number >= {{ var('reporting_first_complete_year') }}
),

grouped as (
    select
        case
            when airline_name = 'British Airways' then 'British Airways'
            when peer_group = 'European full-service' then 'European peers'
            when peer_group = 'Global premium' then 'Global leaders'
        end as comparison_group,
        *
    from reviews
    union all
    select
        'World' as comparison_group,
        *
    from reviews
)

select
    comparison_group,
    review_id,
    airline_name,
    year_number,
    cabin_name,
    traveller_type,
    recommended,
    seat_comfort,
    cabin_staff_service,
    food_and_beverages,
    inflight_entertainment,
    ground_service,
    wifi_and_connectivity
from grouped
where comparison_group is not null
