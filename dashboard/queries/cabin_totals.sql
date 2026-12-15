-- cabin_totals
-- Feeds   : section 3 (recommend rate by cabin)
-- Reads   : rpt_recommend_cube per comparison group and cabin. The Cabin filter is NOT applied (the chart
--           compares the cabins); Traveller type and Year flown are.
-- Measure : recommend_pct = 100 * recommended_reviews / reviews, NULL under $min_reviews reviews
-- Params  : $traveller_types (list), $year_from, $year_to, $min_reviews

select
    comparison_group,
    cabin_name,
    sum(reviews)                                       as reviews,
    case
        when sum(reviews) >= $min_reviews
        then 100.0 * sum(recommended_reviews) / sum(reviews)
    end                                                as recommend_pct
from rpt_recommend_cube
where list_contains($traveller_types, traveller_type)
  and year_number between $year_from and $year_to
group by comparison_group, cabin_name
