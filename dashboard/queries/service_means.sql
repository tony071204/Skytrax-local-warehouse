-- service_means
-- Feeds   : the service ratings popup, section 2 (before / after dots) and section 4 (British Airways vs leaders)
-- Reads   : rpt_service_cube for a year range, per comparison group and service area
-- Measure : mean = score_sum / rated_reviews (average rating, 1 to 5)
--           NULL when fewer than $min_reviews ratings stand behind it
-- Params  : $cabin (NULL = all cabins), $traveller_types (list), $year_from, $year_to, $min_reviews

select
    comparison_group,
    service_area,
    sum(rated_reviews)                                 as rated_reviews,
    case
        when sum(rated_reviews) >= $min_reviews
        then 1.0 * sum(score_sum) / sum(rated_reviews)
    end                                                as mean
from rpt_service_cube
where list_contains($traveller_types, traveller_type)
  and ($cabin is null or cabin_name = $cabin)
  and year_number between $year_from and $year_to
group by comparison_group, service_area
