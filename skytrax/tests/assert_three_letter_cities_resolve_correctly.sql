-- A 3-letter city is read as an airport code (Fll -> Fort Lauderdale), except real cities
-- that only look like a code (Leh is a city in India, LEH is Le Havre).
-- Returns the reviews that break this (a passing test returns no rows).

-- Review 40509: Delhi to Leh with no airport, Leh must stay Leh
select
    review_id,
    'Leh must stay Leh' as problem
from {{ ref('stg__airline_locations') }}
where review_id = 40509
    and destination_city is distinct from 'Leh'

union all

-- Review 39901: the typed code "Fll" must become Fort Lauderdale
select
    review_id,
    'Fll must become Fort Lauderdale' as problem
from {{ ref('stg__airline_locations') }}
where review_id = 39901
    and 'Fort Lauderdale' not in (origin_city, destination_city, transit_city)
