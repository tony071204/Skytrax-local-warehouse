"""Data access: the only module that talks to DuckDB.

Every number on the page comes from a SQL file in dashboard/queries/ (the "measures", the job a DAX
measure does in Power BI). This module only runs a file against the rpt_ tables with the filter values
as parameters and hands back a DataFrame. No business calculation happens in Python.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import duckdb
import pandas as pd
import streamlit as st

from . import config

_QUERIES = Path(__file__).resolve().parents[1] / "queries"


@st.cache_resource(show_spinner=False)
def _connection() -> duckdb.DuckDBPyConnection:
    """One read-only connection for the whole server. Opening a connection per query cost ~70 ms each."""
    return duckdb.connect(str(config.DB_PATH), read_only=True)


@st.cache_resource(show_spinner=False)
def _sql_text(name: str) -> str:
    """Text of dashboard/queries/<name>.sql, read once."""
    return (_QUERIES / f"{name}.sql").read_text(encoding="utf-8")


@st.cache_data(show_spinner=False, ttl=None)   # the data is fixed: each filter combination is computed once per server
def run_query(name: str, params: dict[str, Any] | None = None) -> pd.DataFrame:
    """Run dashboard/queries/<name>.sql with named parameters ($cabin, $year_from, ...). Cached until the server restarts."""
    sql = _sql_text(name)
    # DuckDB refuses parameters a query does not use, so pass each query only the ones it names.
    used = {key: value for key, value in (params or {}).items() if f"${key}" in sql}
    with _connection().cursor() as cursor:   # a cursor per call keeps concurrent sessions safe
        return cursor.execute(sql, used).df()


@dataclass(frozen=True)
class DashboardData:
    """What the page needs before any filter is chosen: the filter options and the airline groups."""

    years: list[int]               # every flown year with reviews, oldest first
    traveller_types: list[str]     # every traveller type with reviews
    airline_groups: pd.DataFrame   # which airline sits in which comparison group


def load_dashboard_data() -> DashboardData:
    """Load the filter options and the group list."""
    return DashboardData(
        years=run_query("filter_years")["year_number"].tolist(),
        traveller_types=run_query("filter_traveller_types")["traveller_type"].tolist(),
        airline_groups=run_query("airline_groups"),
    )
