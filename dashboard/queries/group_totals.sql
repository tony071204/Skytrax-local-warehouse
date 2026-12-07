-- group_totals
-- Feeds   : section 1 (KPI cards, the two group bars)
-- Reads   : rpt_recommend_cube, the rows that pass the sidebar filters, added up per comparison group
-- Measure : recommend_pct = 100 * recommended_reviews / reviews
--           left NULL when the group has fewer than $min_reviews reviews (nothing is drawn for it)
-- Params  : $cabin (NULL = all cabins), $traveller_types (list), $year_from, $year_to, $min_reviews

select
    comparison_group,
    sum(reviews)                                       as reviews,
    sum(recommended_reviews)                           as recommended_reviews,
    case
        when sum(reviews) >= $min_reviews
        then 100.0 * sum(recommended_reviews) / sum(reviews)
    end                                                as recommend_pct
from rpt_recommend_cube
where list_contains($traveller_types, traveller_type)
  and ($cabin is null or cabin_name = $cabin)
  and year_number between $year_from and $year_to
group by comparison_group
