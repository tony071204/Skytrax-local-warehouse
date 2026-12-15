-- group_gaps
-- Feeds   : section 1 (the two "Gap to ..." KPI cards)
-- Reads   : rpt_recommend_cube for the sidebar filters, one row per comparison group other than British Airways
-- Measure : gap_pts = British Airways recommend rate minus the other group's, in points
--           z       = gap / standard error of the gap (two proportions). Above 2 in absolute value the gap
--                     is called real. NULL when either group has fewer than $min_reviews reviews.
-- Params  : $cabin (NULL = all cabins), $traveller_types (list), $year_from, $year_to, $min_reviews

with totals as (
    select
        comparison_group,
        sum(reviews)                          as reviews,
        sum(recommended_reviews)              as recommended
    from rpt_recommend_cube
    where list_contains($traveller_types, traveller_type)
      and ($cabin is null or cabin_name = $cabin)
      and year_number between $year_from and $year_to
    group by comparison_group
),

rates as (
    select comparison_group, reviews, 1.0 * recommended / reviews as p
    from totals
)

select
    other.comparison_group,
    100.0 * (ba.p - other.p)                                           as gap_pts,
    case
        when ba.reviews >= $min_reviews and other.reviews >= $min_reviews
        then (ba.p - other.p)
             / sqrt(ba.p * (1 - ba.p) / ba.reviews + other.p * (1 - other.p) / other.reviews)
    end                                                                as z
from rates as other
cross join (select * from rates where comparison_group = 'British Airways') as ba
where other.comparison_group <> 'British Airways'
