"""Measures: one function per SQL file in dashboard/queries/.

Each function turns the sidebar `Filters` into query parameters, runs the query and shapes the answer
for the charts (index and column order only). The calculations themselves (adding up counts, dividing,
the 20-review rule, the gap and its standard error) are in the SQL files.
"""
from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from . import config
from .data import run_query
from .filters import Filters

_GROUPS = (config.BA, config.LEADERS, config.PEERS)


def _params(f: Filters, **extra) -> dict:
    """Query parameters shared by the queries: the sidebar filters plus the minimum review count."""
    return {
        "cabin": f.cabin,
        "traveller_types": list(f.traveller_types),
        "year_from": f.year_from,
        "year_to": f.year_to,
        "min_reviews": config.MIN_REVIEWS,
        **extra,
    }


def selected_years(f: Filters) -> tuple[int, int]:
    return (f.year_from, f.year_to)


def windows(years: list[int]) -> tuple[tuple[int, int], tuple[int, int]]:
    """The two fixed windows of the Covid section: (before, since), as (first year, last year)."""
    return config.PRE_YEARS, (config.POST_FIRST_YEAR, max(years))


# ---------------------------------------------------------------------------------------------
# Section 1
# ---------------------------------------------------------------------------------------------
def group_totals(f: Filters) -> pd.DataFrame:
    """Per group: reviews, recommended_reviews, recommend_pct (NaN under 20 reviews). Query: group_totals."""
    table = run_query("group_totals", _params(f)).set_index("comparison_group").reindex(list(_GROUPS))
    table[["reviews", "recommended_reviews"]] = table[["reviews", "recommended_reviews"]].fillna(0)
    return table


def group_gaps(f: Filters) -> pd.DataFrame:
    """Per other group: gap_pts and z against British Airways. Query: group_gaps."""
    return run_query("group_gaps", _params(f)).set_index("comparison_group")


@dataclass(frozen=True)
class Yearly:
    """Reviews and recommend % by flown year (rows) and comparison group (columns)."""

    reviews: pd.DataFrame
    pct: pd.DataFrame

    def within(self, year_from: int, year_to: int) -> "Yearly":
        """Same tables with the years outside the range emptied (the x axis keeps every year)."""
        keep = self.reviews.index.to_series().between(year_from, year_to)
        return Yearly(self.reviews.where(keep), self.pct.where(keep))

    def gap(self, other: str) -> pd.Series:
        """British Airways minus another group, in points, per year."""
        return self.pct[config.BA] - self.pct[other]


def yearly(f: Filters, years: list[int]) -> Yearly:
    """Per year and group, ignoring the year filter. Query: recommend_by_year."""
    long = run_query("recommend_by_year", _params(f))
    reviews = long.pivot(index="year_number", columns="comparison_group", values="reviews")
    pct = long.pivot(index="year_number", columns="comparison_group", values="recommend_pct")
    return Yearly(
        reviews=reviews.reindex(index=years, columns=list(_GROUPS)).fillna(0),
        pct=pct.reindex(index=years, columns=list(_GROUPS)),
    )


# ---------------------------------------------------------------------------------------------
# Sections 2 and 4
# ---------------------------------------------------------------------------------------------
def service_means(f: Filters, years: tuple[int, int]) -> pd.DataFrame:
    """Per (group, service area): rated_reviews and mean, for a year range. Query: service_means."""
    params = _params(f, year_from=years[0], year_to=years[1])
    return run_query("service_means", params).set_index(["comparison_group", "service_area"])


# ---------------------------------------------------------------------------------------------
# Section 3
# ---------------------------------------------------------------------------------------------
def cabin_totals(f: Filters) -> pd.DataFrame:
    """Per (group, cabin): reviews and recommend_pct. Query: cabin_totals (the cabin filter is not used)."""
    return run_query("cabin_totals", _params(f)).set_index(["comparison_group", "cabin_name"])


# ---------------------------------------------------------------------------------------------
# Section 5
# ---------------------------------------------------------------------------------------------
def driver_table(f: Filters) -> pd.DataFrame:
    """Per (service area, rating): reviews and recommend_pct. Query: driver_table."""
    params = _params(f, driver_cabins=list(config.DRIVER_CABINS))
    return run_query("driver_table", params).set_index(["service_area", "rating"])
