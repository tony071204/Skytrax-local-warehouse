-- recommend_by_year
-- Feeds   : section 1 (the small area charts) and section 2 (British Airways trend by year)
-- Reads   : rpt_recommend_cube per comparison group and flown year. The Year filter is NOT applied here:
--           the charts keep every year on the axis and the page greys out the years outside the range.
-- Measure : recommend_pct = 100 * recommended_reviews / reviews, NULL under $min_reviews reviews
-- Params  : $cabin (NULL = all cabins), $traveller_types (list), $min_reviews

select
    comparison_group,
    year_number,
    sum(reviews)                                       as reviews,
    sum(recommended_reviews)                           as recommended_reviews,
    case
        when sum(reviews) >= $min_reviews
        then 100.0 * sum(recommended_reviews) / sum(reviews)
    end                                                as recommend_pct
from rpt_recommend_cube
where list_contains($traveller_types, traveller_type)
  and ($cabin is null or cabin_name = $cabin)
group by comparison_group, year_number
