-- driver_table
-- Feeds   : section 5 (what makes passengers say yes)
-- Reads   : rpt_driver_cube per service area and star rating. The cube already holds only reviewers whose
--           other five areas average 2.5-3.5, flights from 2018, all airlines (see rpt_driver_cube.sql).
-- Measure : recommend_pct = 100 * recommended_reviews / reviews, NULL under $min_reviews reviews
-- Params  : $cabin (NULL = every supported cabin), $driver_cabins (cabins with enough data),
--           $traveller_types (list), $year_from, $year_to, $min_reviews

select
    service_area,
    rating,
    sum(reviews)                                       as reviews,
    case
        when sum(reviews) >= $min_reviews
        then 100.0 * sum(recommended_reviews) / sum(reviews)
    end                                                as recommend_pct
from rpt_driver_cube
where list_contains($driver_cabins, cabin_name)
  and ($cabin is null or cabin_name = $cabin)
  and list_contains($traveller_types, traveller_type)
  and year_number between $year_from and $year_to
group by service_area, rating
